#!/usr/bin/env python3
"""Repeatable before/after token snapshot for a Grok Bot fleet on the box.

  snapshot_compare.py snapshot [--bots "A,B"] [--routines "R1,R2"] [--since 2026-11-01] [--until 2026-11-22]
                               [--usage-shares shares.json] [--include-untimed] --out snap.json
  snapshot_compare.py compare BEFORE.json AFTER.json [--out diff.json]

Run `snapshot` with the SAME --bots/--routines and a same-length window before and after a fix,
then `compare`. Output keeps three buckets apart:
  measured_tokens   real usage fields found in logs (often none on the box)
  measured_other    counts, durations, char sizes, platform usage shares (real, but not tokens)
  estimated         token numbers derived from text size (method recorded)

Reads only the standard layout under --agent-data (default /home/box/agent-data):
  agents/<id>/profile.json, agents/<id>/automations/*/{automation,runs}.json, agents/<id>/audit.jsonl,
  agents/<id>/store.db (kv prompt snapshots), agent-transcripts/*/*.jsonl, search-index.db.
Read-only. Stdlib only.
"""
import argparse
import glob
import json
import os
import sqlite3
import sys
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import count_tokens as ct  # noqa: E402

SCHEMA = "token-budget-snapshot/1"


def _parse_day(s, end=False):
    if not s:
        return None
    if len(s) == 10:
        d = datetime.fromisoformat(s).replace(tzinfo=ct.LOCAL_TZ)
        return d
    d = datetime.fromisoformat(s)
    return d if d.tzinfo else d.replace(tzinfo=ct.LOCAL_TZ)


def _in(ts, since, until):
    if ts is None:
        return None
    if isinstance(ts, (int, float)):
        ts = datetime.fromtimestamp(ts / 1000, tz=timezone.utc)
    elif isinstance(ts, str):
        ts = datetime.fromisoformat(ts.replace("Z", "+00:00"))
    return (since is None or ts >= since) and (until is None or ts < until)


def _ro(path):
    return sqlite3.connect(f"file:{path}?mode=ro", uri=True)


def load_bots(ad):
    bots = {}
    for p in glob.glob(os.path.join(ad, "agents", "*", "profile.json")):
        aid = p.split(os.sep)[-2]
        try:
            n = json.load(open(p)).get("name") or aid[:8]
            # group chats are named after their members; don't leak member names
            bots[aid] = "(group chat)" if os.path.exists(os.path.join(os.path.dirname(p), "group.json")) else n
        except Exception:
            bots[aid] = aid[:8]
    return bots


def prefix_chars(ad, aid):
    """Chars of the stored system-prompt snapshots for a bot (None if not kept locally)."""
    p = os.path.join(ad, "agents", aid, "store.db")
    if not os.path.exists(p):
        return None
    try:
        c = _ro(p)
        rows = c.execute("select key, length(value) from kv where key in "
                         "('promptPrefixSnapshot','promptSectionSnapshots','agentProfilePromptSnapshot','memoryPromptSnapshot')").fetchall()
        return sum(r[1] for r in rows) or None
    except Exception:
        return None


def collect(ad, bots_sel=None, routines_sel=None, since=None, until=None, usage_shares=None,
            include_untimed=False, keep_steps=False):
    names = load_bots(ad)
    sel = set(b.strip().lower() for b in bots_sel) if bots_sel else None
    rsel = set(r.strip().lower() for r in routines_sel) if routines_sel else None

    def bot_ok(name):
        """Bot-level data: everything when no filter, else only selected bots."""
        if sel is None:
            return rsel is None
        return name.lower() in sel

    def routine_ok(name):
        return rsel is None or (name or "").lower() in rsel

    snap = {"schema": SCHEMA, "generated_at": datetime.now(ct.LOCAL_TZ).isoformat(timespec="seconds"),
            "window": {"since": since.isoformat() if since else None, "until": until.isoformat() if until else None},
            "selection": {"bots": sorted(sel) if sel else "all", "routines": sorted(rsel) if rsel else "all",
                          "include_untimed": include_untimed},
            "est_method": ct.EST_METHOD,
            "measured_tokens": {"fields_found": False, "per_bot": {}},
            "measured_other": {"routine_runs": {}, "audit_tool_calls": {}, "visible_messages": {},
                               "usage_shares": None},
            "estimated": {"per_bot": {}, "per_routine": {}, "per_tool": {}, "per_run": []},
            "coverage": {}}
    mo, es = snap["measured_other"], snap["estimated"]

    # --- routines (inventory, as in routine-healthcheck) + runs.json
    inventory = []
    for a in glob.glob(os.path.join(ad, "agents", "*", "automations", "*", "automation.json")):
        aid = a.split(os.sep)[-4]
        bot = names.get(aid, aid[:8])
        try:
            meta = json.load(open(a))
        except Exception:
            continue
        rname = meta.get("name") or a.split(os.sep)[-2]
        inventory.append({"bot": bot, "routine": rname, "schedule": meta.get("schedule"), "enabled": meta.get("enabled"),
                          "prompt_chars": len(meta.get("prompt") or "")})
        if not (bot_ok(bot) or (rsel is not None and routine_ok(rname))):
            continue
        rp = os.path.join(os.path.dirname(a), "runs.json")
        runs = json.load(open(rp)) if os.path.exists(rp) else []
        runs = [r for r in runs if _in(r.get("startedAt"), since, until)]
        durs = [(r["finishedAt"] - r["startedAt"]) / 1000 for r in runs if r.get("finishedAt") and r.get("startedAt")]
        ok = sum(1 for r in runs if r.get("status") == "ok")
        mo["routine_runs"][f"{bot} / {rname}"] = {
            "runs": len(runs), "ok": ok, "error": len(runs) - ok,
            "ok_rate": round(ok / len(runs), 3) if runs else None,
            "mean_duration_s": round(sum(durs) / len(durs), 1) if durs else None,
            "prompt_chars": len(meta.get("prompt") or "")}
    snap["coverage"]["routine_inventory"] = inventory

    # --- audit.jsonl (tool calls with timestamps; MCP durations)
    for p in glob.glob(os.path.join(ad, "agents", "*", "audit.jsonl")):
        aid = p.split(os.sep)[-2]
        bot = names.get(aid, aid[:8])
        if not bot_ok(bot):
            continue
        d = {"events": 0, "by_type": {}, "mcp_duration_ms": 0, "turns": set()}
        for line in open(p, errors="replace"):
            try:
                e = json.loads(line)
            except Exception:
                continue
            if not _in(e.get("ts"), since, until):
                continue
            d["events"] += 1
            d["by_type"][e.get("type")] = d["by_type"].get(e.get("type"), 0) + 1
            d["mcp_duration_ms"] += e.get("durationMs") or 0
            d["turns"].add(e.get("turnId"))
        d["turns"] = len(d["turns"])
        if d["events"]:
            mo["audit_tool_calls"][bot] = d

    # --- search-index.db (user-visible messages only: no tool traces)
    si = os.path.join(ad, "search-index.db")
    if os.path.exists(si):
        try:
            c = _ro(si)
            for aid, ts, ln, role in c.execute("select agent_id, timestamp_ms, length(body), role from messages"):
                bot = names.get(aid, "(deleted or unknown bot)")
                if not bot_ok(bot) or not _in(ts, since, until):
                    continue
                d = mo["visible_messages"].setdefault(bot, {"messages": 0, "chars": 0, "assistant_chars": 0})
                d["messages"] += 1
                d["chars"] += ln or 0
                if role == "assistant":
                    d["assistant_chars"] += ln or 0
        except Exception as ex:
            snap["coverage"]["search_index_error"] = str(ex)
    for bot, d in mo["visible_messages"].items():
        es["per_bot"].setdefault(bot, {})["est_visible_message_tokens"] = ct.est_tokens(d["chars"])

    # --- full transcripts (tool traces) -> per run estimates
    parsed_all = []
    cov = {"transcripts": 0, "turns_total": 0, "turns_timed": 0, "turns_in_window": 0, "turns_untimed_skipped": 0,
           "turns_untimed_included": 0}
    prefix_cache = {}
    for f in sorted(glob.glob(os.path.join(ad, "agent-transcripts", "*", "*.jsonl"))):
        sid = os.path.basename(f)[:-6]
        is_sub = sid.startswith("sand-subagent-")
        p = ct.parse_transcript(f)
        cov["transcripts"] += 1
        if p["measured"]:
            snap["measured_tokens"]["fields_found"] = True
        if sid in names:
            owner = names[sid]
        elif is_sub:
            owner = "(subagent)"
        else:
            owner = "(session " + sid[:8] + ")"
        if sid not in prefix_cache:
            pc = prefix_chars(ad, sid) if sid in names else None
            prefix_cache[sid] = ct.est_tokens(pc) if pc else None
        pref = prefix_cache[sid]
        for t in p["turns"]:
            cov["turns_total"] += 1
            rname = t["routine"]
            bot = owner
            if t["ts"]:
                cov["turns_timed"] += 1
                inwin = _in(t["ts"], since, until)
            else:
                inwin = include_untimed
                cov["turns_untimed_included" if include_untimed else "turns_untimed_skipped"] += 1
            if not inwin:
                continue
            if not (bot_ok(bot) or (rsel is not None and rname and routine_ok(rname))):
                continue
            cov["turns_in_window"] += 1
            run = {"bot": bot, "session": sid[:22] if is_sub else sid[:8], "turn": t["idx"], "ts": t["ts"],
                   "kind": t["kind"], "routine": rname, "model_calls": t["model_calls"], "tool_calls": t["tool_calls"],
                   "est_new_input_tokens": t["est_new_input_tokens"], "est_output_tokens": t["est_output_tokens"],
                   "est_tool_result_tokens": t["est_tool_result_tokens"],
                   "est_replay_turn_tokens": t["est_replay_turn_tokens"],
                   "est_prefix_tokens_per_call": pref,
                   "measured": t["measured"] or None}
            run["est_total_tokens"] = (run["est_new_input_tokens"] + run["est_output_tokens"]
                                       + run["est_replay_turn_tokens"] + (pref or 0) * t["model_calls"])
            es["per_run"].append(run)
            if t["measured"]:
                mb = snap["measured_tokens"]["per_bot"].setdefault(bot, {})
                for k, v in t["measured"].items():
                    mb[k] = mb.get(k, 0) + v
            b = es["per_bot"].setdefault(bot, {})
            for k in ("est_new_input_tokens", "est_output_tokens", "est_tool_result_tokens", "est_replay_turn_tokens", "est_total_tokens"):
                b[k] = b.get(k, 0) + run[k]
            b["turns"] = b.get("turns", 0) + 1
            b["model_calls"] = b.get("model_calls", 0) + t["model_calls"]
            if rname:
                key = rname + (" (relay wake)" if t["kind"] == "routine_relay" else "")
                r = es["per_routine"].setdefault(key, {"runs": 0, "est_total_tokens": 0, "est_new_tokens": 0, "model_calls": 0})
                r["runs"] += 1
                r["est_new_tokens"] += run["est_new_input_tokens"] + run["est_output_tokens"]
                r["est_total_tokens"] += run["est_total_tokens"]
                r["model_calls"] += t["model_calls"]
            if keep_steps:
                run["_steps"] = t["steps"]
                run["_owner"] = owner
            for s in t["steps"]:
                if s["kind"] in ("tool_call", "tool_result"):
                    d = es["per_tool"].setdefault(s["tool"] or "?", {"calls": 0, "results": 0, "est_result_tokens": 0, "max_result_tokens": 0})
                    if s["kind"] == "tool_call":
                        d["calls"] += 1
                    else:
                        d["results"] += 1
                        d["est_result_tokens"] += s["est_tokens"]
                        d["max_result_tokens"] = max(d["max_result_tokens"], s["est_tokens"])
        parsed_all.append(p)
    for r in es["per_routine"].values():
        r["est_tokens_per_run"] = round(r["est_total_tokens"] / r["runs"]) if r["runs"] else None
        r["est_new_tokens_per_run"] = round(r["est_new_tokens"] / r["runs"]) if r["runs"] else None
    # cost per successful run: numerator estimated, denominator measured
    for key, rr in mo["routine_runs"].items():
        rname = key.split(" / ", 1)[1]
        er = es["per_routine"].get(rname)
        if er and rr["ok"]:
            es.setdefault("cost_per_ok_run", {})[key] = {"value": round(er["est_total_tokens"] / rr["ok"]),
                                           "new_tokens_value": round(er["est_new_tokens"] / rr["ok"]),
                                           "label": "estimate (tokens estimated from traces / ok runs measured from runs.json; trace coverage may differ). value = incl. uncached within-run re-reads; new_tokens_value = new input+output only"}
    snap["coverage"].update(cov)
    if usage_shares:
        mo["usage_shares"] = json.load(open(usage_shares))
    return snap


def _flat(d, pre=""):
    out = {}
    if isinstance(d, dict):
        for k, v in d.items():
            if k.startswith("_") or k in ("per_run", "routine_inventory"):
                continue
            out.update(_flat(v, f"{pre}{k}."))
    elif isinstance(d, (int, float)) and not isinstance(d, bool):
        out[pre[:-1]] = d
    return out


def compare(a, b):
    fa = _flat({k: a.get(k) for k in ("measured_tokens", "measured_other", "estimated")})
    fb = _flat({k: b.get(k) for k in ("measured_tokens", "measured_other", "estimated")})
    rows = []
    for k in sorted(set(fa) | set(fb)):
        va, vb = fa.get(k, 0), fb.get(k, 0)
        if va == vb:
            continue
        pct = round((vb - va) / va * 100, 1) if va else None
        bucket = k.split(".", 1)[0]
        rows.append({"metric": k, "bucket": bucket, "before": va, "after": vb, "delta": round(vb - va, 3), "pct": pct})
    warn = []
    if a.get("selection") != b.get("selection"):
        warn.append("selection differs between snapshots; diff is not like-for-like")
    if a.get("est_method") != b.get("est_method"):
        warn.append("estimation method differs (chars/4 vs tiktoken); estimated deltas are not comparable")
    def span(s):
        w = s.get("window", {})
        if w.get("since") and w.get("until"):
            return (datetime.fromisoformat(w["until"]) - datetime.fromisoformat(w["since"])).days
    if span(a) != span(b):
        warn.append(f"window lengths differ ({span(a)} vs {span(b)} days); normalize per run, not totals")
    totals = {}
    for s, name in ((a, "before"), (b, "after")):
        runs = s["estimated"]["per_run"]
        tot = sum(r["est_total_tokens"] for r in runs)
        totals[name] = {"runs": len(runs), "est_total_tokens": tot,
                        "est_tokens_per_run": round(tot / len(runs)) if runs else None}
    return {"schema": "token-budget-compare/1", "before": {"window": a["window"], "generated_at": a["generated_at"]},
            "after": {"window": b["window"], "generated_at": b["generated_at"]}, "warnings": warn,
            "headline_estimated": totals, "changed_metrics": len(rows), "diff": rows}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("snapshot")
    s.add_argument("--agent-data", default="/home/box/agent-data")
    s.add_argument("--bots", help="comma-separated bot names (default all)")
    s.add_argument("--routines", help="comma-separated routine names (default all)")
    s.add_argument("--since", help="YYYY-MM-DD or ISO time (box local tz if naive)")
    s.add_argument("--until", help="exclusive end")
    s.add_argument("--usage-shares", help="JSON file with platform usage shares you copied from the usage report (measured)")
    s.add_argument("--include-untimed", action="store_true", help="also count transcript turns with no timestamp")
    s.add_argument("--out", required=True)
    c = sub.add_parser("compare")
    c.add_argument("before")
    c.add_argument("after")
    c.add_argument("--out")
    a = ap.parse_args(argv)
    if a.cmd == "snapshot":
        snap = collect(a.agent_data, a.bots.split(",") if a.bots else None,
                       a.routines.split(",") if a.routines else None,
                       _parse_day(a.since), _parse_day(a.until), a.usage_shares, a.include_untimed)
        json.dump(snap, open(a.out, "w"), indent=1, default=str)
        tot = sum(r["est_total_tokens"] for r in snap["estimated"]["per_run"])
        print(f"wrote {a.out}: {len(snap['estimated']['per_run'])} runs in window, est_total_tokens={tot} "
              f"({snap['est_method']}), measured token fields found: {snap['measured_tokens']['fields_found']}")
    else:
        res = compare(json.load(open(a.before)), json.load(open(a.after)))
        out = json.dumps(res, indent=1)
        if a.out:
            open(a.out, "w").write(out)
        print(json.dumps({k: res[k] for k in ("warnings", "headline_estimated", "changed_metrics")}, indent=1))


if __name__ == "__main__":
    main()
