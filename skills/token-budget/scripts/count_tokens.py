#!/usr/bin/env python3
"""Per-step and per-turn token accounting for agent transcripts (JSONL).

MEASURED vs ESTIMATED
- If a transcript line carries real usage fields (input_tokens, output_tokens,
  cache_read*, cache_creation*, prompt_tokens, completion_tokens, total_tokens,
  cost_usd ...), they are summed under `measured` and never mixed with estimates.
- Everything else is an ESTIMATE from text size: tiktoken (cl100k_base) when it is
  installed, otherwise chars/4. The method is recorded in every output.

Transcript format expected (one JSON object per line):
  {"role": "user"|"assistant"|"tool", "message": {"content": [ {type: text|tool_use|tool_result, ...} ]}}
A turn starts at each `user` line. Each `assistant` line is counted as one model call.

Stdlib only. Usage:
  count_tokens.py FILE.jsonl [FILE2.jsonl ...] [--json] [--by turn|tool]
"""
import argparse
import hashlib
import json
import re
import sys
from datetime import datetime, timedelta, timezone

# Use the host's local timezone so this template is not tied to one location.
LOCAL_TZ = datetime.now().astimezone().tzinfo or timezone.utc

try:  # optional, better estimate
    import tiktoken  # type: ignore
    _ENC = tiktoken.get_encoding("cl100k_base")
    EST_METHOD = "estimate:tiktoken-cl100k"
except Exception:
    _ENC = None
    EST_METHOD = "estimate:chars/4"


def est_tokens(text_or_len):
    """Estimated tokens for a string (or a char length when only the size is known)."""
    if isinstance(text_or_len, int):
        return (text_or_len + 3) // 4
    if _ENC is not None:
        try:
            return len(_ENC.encode(text_or_len, disallowed_special=()))
        except Exception:
            pass
    return (len(text_or_len) + 3) // 4


MEASURED_KEY = re.compile(
    r"^(input_?tokens|output_?tokens|inputTokens|outputTokens|cache_?read\w*|cacheRead\w*|"
    r"cache_?creation\w*|cacheWrite\w*|cache_?write\w*|prompt_?tokens|completion_?tokens|"
    r"total_?tokens|totalTokens|reasoning_?tokens|cost_?usd|costUsd|total_cost_usd)$")


def scan_measured(obj, acc):
    """Sum numeric usage fields found anywhere in obj into acc (dict key->number)."""
    if isinstance(obj, dict):
        for k, v in obj.items():
            if isinstance(v, (int, float)) and not isinstance(v, bool) and MEASURED_KEY.match(k):
                acc[k] = acc.get(k, 0) + v
            elif isinstance(v, (dict, list)):
                scan_measured(v, acc)
    elif isinstance(obj, list):
        for x in obj:
            scan_measured(x, acc)
    return acc


TS_TAG = re.compile(r"<timestamp>\w+, (\w{3}) (\d{1,2}), (\d{4}), (\d{1,2}):(\d{2}) (AM|PM) \(UTC([+-]\d{1,2})\)</timestamp>")
FIRED = re.compile(r"fired (?:for )?(\d{1,2})/(\d{1,2})/(\d{4}),? (\d{1,2}):(\d{2})(?::(\d{2}))? ?(AM|PM)")
ROUTINE = re.compile(r'\[routine\] "([^"]{1,80})"')
MONTHS = {m: i + 1 for i, m in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split())}


def _h24(h, ap):
    h = int(h) % 12
    return h + 12 if ap == "PM" else h


def parse_ts(text):
    m = TS_TAG.search(text)
    if m:
        mon, d, y, h, mi, ap, off = m.groups()
        tz = timezone(timedelta(hours=int(off)))
        return datetime(int(y), MONTHS.get(mon, 1), int(d), _h24(h, ap), int(mi), tzinfo=tz)
    m = FIRED.search(text)
    if m:
        mo, d, y, h, mi, s, ap = m.groups()
        return datetime(int(y), int(mo), int(d), _h24(h, ap), int(mi), int(s or 0), tzinfo=LOCAL_TZ)
    return None


def classify_cue(text):
    """Turn kind from the platform cue on the user line. Returns (kind, routine_name)."""
    r = ROUTINE.search(text)
    rname = r.group(1) if r else None
    if "[A background task just completed]" in text:
        return ("routine_relay" if rname else "background_done"), rname
    if rname:
        return "routine", rname
    for cue, kind in (("[first run]", "first_run"), ("][agent]", "agent"), ("[inbound]", "inbound"),
                      ("[event]", "event"), ("[Group chat:", "group_chat"), ("[group chat]", "group_chat"),
                      ("The user reacted", "reaction"), ("securely provided", "form")):
        if cue in text:
            return kind, None
    return "chat", None


def norm_tool(name):
    """SendMessage / send_message / user-Gmail-search_threads -> comparable snake_case."""
    if not name:
        return None
    return re.sub(r"(?<=[a-z0-9])(?=[A-Z])", "_", str(name)).lower()


def _text_of(content_item):
    t = content_item.get("type")
    if t == "text":
        return content_item.get("text", "")
    if t == "tool_use":
        return json.dumps(content_item.get("input"), ensure_ascii=False)
    if t == "tool_result":
        r = content_item.get("result")
        return r if isinstance(r, str) else json.dumps(r, ensure_ascii=False)
    return json.dumps(content_item, ensure_ascii=False)


def parse_transcript(path):
    """Return {path, turns:[...], measured:{...}} for one JSONL transcript."""
    turns, cur = [], None
    file_measured = {}
    last_ts = None
    with open(path, encoding="utf-8", errors="replace") as fh:
        for ln, line in enumerate(fh):
            line = line.strip()
            if not line:
                continue
            try:
                o = json.loads(line)
            except json.JSONDecodeError:
                continue
            role = o.get("role")
            content = (o.get("message") or {}).get("content") or []
            if isinstance(content, str):
                content = [{"type": "text", "text": content}]
            line_measured = scan_measured(o, {})
            for k, v in line_measured.items():
                file_measured[k] = file_measured.get(k, 0) + v
            if role == "user" or cur is None:
                utext = " ".join(c.get("text", "") for c in content if c.get("type") == "text")
                kind, rname = classify_cue(utext)
                ts = parse_ts(utext)
                cur = {"idx": len(turns), "line": ln, "kind": kind, "routine": rname,
                       "ts": ts.isoformat() if ts else None,
                       "ts_inferred": False, "steps": [], "model_calls": 0, "measured": {},
                       "est_replay_turn_tokens": 0, "_running": 0}
                if ts is None and last_ts is not None:
                    cur["ts_after"] = last_ts  # lower bound only; not used for windowing
                last_ts = cur["ts"] or last_ts
                turns.append(cur)
            for k, v in line_measured.items():
                cur["measured"][k] = cur["measured"].get(k, 0) + v
            if role == "assistant":
                cur["model_calls"] += 1
                # each model call re-reads everything earlier in this turn (lower bound:
                # excludes the system prefix and earlier turns, which are often cached)
                cur["est_replay_turn_tokens"] += cur["_running"]
            for c in content:
                t = c.get("type")
                txt = _text_of(c)
                n = est_tokens(txt)
                step = {"kind": {"text": "user_text" if role == "user" else "assistant_text",
                                 "tool_use": "tool_call", "tool_result": "tool_result"}.get(t, t or "other"),
                        "tool": norm_tool(c.get("name")), "chars": len(txt), "est_tokens": n}
                if t == "tool_use":
                    step["sig"] = hashlib.sha1((str(c.get("name")) + txt).encode()).hexdigest()[:12]
                cur["steps"].append(step)
                cur["_running"] += n
    for t in turns:
        s = t["steps"]
        t["est_new_input_tokens"] = sum(x["est_tokens"] for x in s if x["kind"] in ("user_text", "tool_result"))
        t["est_output_tokens"] = sum(x["est_tokens"] for x in s if x["kind"] in ("assistant_text", "tool_call"))
        t["est_tool_result_tokens"] = sum(x["est_tokens"] for x in s if x["kind"] == "tool_result")
        t["tool_calls"] = sum(1 for x in s if x["kind"] == "tool_call")
        t.pop("_running", None)
    return {"path": path, "turns": turns, "measured": file_measured, "est_method": EST_METHOD}


def per_tool(parsed_list):
    out = {}
    for p in parsed_list:
        for t in p["turns"]:
            for s in t["steps"]:
                if s["kind"] not in ("tool_call", "tool_result"):
                    continue
                d = out.setdefault(s["tool"] or "?", {"calls": 0, "est_result_tokens": 0, "est_call_tokens": 0, "max_result_tokens": 0})
                if s["kind"] == "tool_call":
                    d["calls"] += 1
                    d["est_call_tokens"] += s["est_tokens"]
                else:
                    d["results"] = d.get("results", 0) + 1
                    d["est_result_tokens"] += s["est_tokens"]
                    d["max_result_tokens"] = max(d["max_result_tokens"], s["est_tokens"])
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+")
    ap.add_argument("--json", action="store_true", help="print machine-readable JSON")
    ap.add_argument("--by", choices=["turn", "tool"], default="turn")
    a = ap.parse_args(argv)
    parsed = [parse_transcript(f) for f in a.files]
    if a.json:
        slim = [{"path": p["path"], "measured": p["measured"], "est_method": p["est_method"],
                 "turns": [{k: v for k, v in t.items() if k != "steps"} for t in p["turns"]]} for p in parsed]
        json.dump({"files": slim, "per_tool": per_tool(parsed)}, sys.stdout, indent=1)
        print()
        return
    print(f"# token method: {EST_METHOD} (all token numbers below are ESTIMATES unless under 'measured')")
    for p in parsed:
        print(f"\n## {p['path']}  measured usage fields: {p['measured'] or 'none recorded'}")
        if a.by == "turn":
            print("turn kind            routine                  calls tools  est_in  est_out  est_replay")
            for t in p["turns"]:
                print(f"{t['idx']:>4} {t['kind']:<16} {str(t['routine'] or '')[:24]:<24} {t['model_calls']:>5} {t['tool_calls']:>5} "
                      f"{t['est_new_input_tokens']:>7} {t['est_output_tokens']:>8} {t['est_replay_turn_tokens']:>11}")
    if a.by == "tool":
        rows = sorted(per_tool(parsed).items(), key=lambda kv: -kv[1]["est_result_tokens"])
        print("tool                                   calls  est_result_tok  max_result_tok")
        for name, d in rows:
            print(f"{name[:38]:<38} {d['calls']:>5} {d['est_result_tokens']:>15} {d['max_result_tokens']:>15}")


if __name__ == "__main__":
    main()
