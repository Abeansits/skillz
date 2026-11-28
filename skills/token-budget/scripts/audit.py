#!/usr/bin/env python3
"""Heuristic token-waste audit over real transcripts -> ranked fix list.

  audit.py [--agent-data DIR] [--bots "A,B"] [--routines "R"] [--since D] [--until D]
           [--include-untimed] [--usage-shares shares.json] --out-json audit.json [--out-md fixes.md]

Every savings number is an ESTIMATE (text-size tokens, method in output) unless the transcript
carried real usage fields. Each fix maps to a rule:
  R0 delete unnecessary steps first   R1 web -> API/MCP        R2 prompt -> code
  R3 route to cheaper/local model     R4 lean context          R5 cache & reuse
  R6 skill-ify repeated work          R7 measure every step
Advisory only: reads files, changes nothing. Output holds bot/routine/tool names and numbers,
never message content.
"""
import argparse
import json
import os
import re
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import count_tokens as ct  # noqa: E402
import snapshot_compare as sc  # noqa: E402

BIG_RESULT = 8000          # est tokens; a single tool result above this is a lean-context flag
KEEP_RESULT = 2000         # what a trimmed/paged result could reasonably cost
SCHEMA_TOOLS = re.compile(r"(get_?mcp_?tools|get_?dynamic_?tools|list_?tools|list_?mcp)")
WEB_TOOLS = re.compile(r"(browser|computer|screenshot|navigate|web_?fetch|scrape|firecrawl|playwright|click)")
LISTY_TOOLS = re.compile(r"(search|list|get_message|get_thread|query|threads)")
SEND_TOOLS = re.compile(r"(send_?message|send_?to_?user|send_?to_?agent|communicate|reply)")
EFFORT_W = {"S": 1, "M": 2, "L": 4}
RISK_W = {"low": 1.0, "med": 0.7, "high": 0.4}


def pair_results(steps):
    """Yield (call_step, result_step, calls_after) pairing calls and results in order within a turn."""
    pending, out = [], []
    model_like = [i for i, s in enumerate(steps) if s["kind"] in ("assistant_text", "tool_call")]
    for i, s in enumerate(steps):
        if s["kind"] == "tool_call":
            pending.append(s)
        elif s["kind"] == "tool_result":
            call = pending.pop(0) if pending else None
            later_calls = sum(1 for j in model_like if j > i)
            out.append((call, s, later_calls))
    return out


def run_audit(snap_runs):
    f = defaultdict(lambda: {"tokens": 0, "events": 0, "where": Counter()})

    def add(key, tok, where):
        f[key]["tokens"] += tok
        f[key]["events"] += 1
        f[key]["where"][where] += tok

    seq_counter = defaultdict(Counter)
    session_sigs = defaultdict(Counter)
    for r in snap_runs:
        steps = r.get("_steps") or []
        where = r["routine"] or r["bot"]
        session = r["session"]
        schema_seen = 0
        sends = 0
        for call, res, later in pair_results(steps):
            tool = res["tool"] or (call or {}).get("tool") or "?"
            tok = res["est_tokens"]
            if tok > BIG_RESULT:
                add("big_result", tok - KEEP_RESULT, f"{where} · {tool}")
                add("big_result_replay", (tok - KEEP_RESULT) * later, f"{where} · {tool}")
            if SCHEMA_TOOLS.search(tool):
                schema_seen += 1
                add("schema_lookup", tok, where)
            if WEB_TOOLS.search(tool):
                add("web_steps", tok, f"{where} · {tool}")
            if LISTY_TOOLS.search(tool) and tok > KEEP_RESULT and not SCHEMA_TOOLS.search(tool):
                add("listy_json", tok, f"{where} · {tool}")
            if call and call.get("sig"):
                session_sigs[session][call["sig"]] += 1
                if session_sigs[session][call["sig"]] > 1:
                    add("duplicate_call", tok, f"{where} · {tool}")
        for s in steps:
            if s["kind"] == "tool_call" and SEND_TOOLS.search(s["tool"] or ""):
                sends += 1
        seq = tuple(s["tool"] for s in steps if s["kind"] == "tool_call")[:6]
        if len(seq) >= 3:
            seq_counter[r["bot"]][seq] += 1
        if r["kind"] in ("routine_relay", "background_done"):
            # pure relay (<=3 model calls): the whole wake is avoidable; otherwise only the
            # wake itself (relay message + one prefix read) is, the follow-up work may be real
            if r["model_calls"] <= 3:
                saved = r["est_total_tokens"]
            else:
                msg = sum(s["est_tokens"] for s in steps if s["kind"] == "user_text")
                saved = msg + (r.get("est_prefix_tokens_per_call") or 0)
            add("relay_wake", saved, r["routine"] or r["bot"])
            add("relay_wake_total", r["est_total_tokens"], r["routine"] or r["bot"])
        if r["kind"] == "routine":
            add("routine_volume", r["est_total_tokens"], r["routine"])
            add("routine_replay", r["est_replay_turn_tokens"], r["routine"])
            if sends == 0 and r["est_output_tokens"] < 300:
                add("empty_routine_run", r["est_total_tokens"], r["routine"])
        if r["kind"] == "group_chat":
            add("group_chat", r["est_total_tokens"], r["bot"])
    repeated = []
    for bot, cnt in seq_counter.items():
        for seq, n in cnt.items():
            if n >= 3:
                repeated.append({"bot": bot, "sequence": list(seq), "turns": n})
    return f, sorted(repeated, key=lambda x: -x["turns"])


def build_fixes(f, repeated, measured_found, n_runs):
    def top(key, k=3):
        return [w for w, _ in f[key]["where"].most_common(k)] if key in f else []

    def tok(key):
        return f[key]["tokens"] if key in f else 0

    fixes = []
    fixes.append({"id": "lean-big-results", "rule": "R4 lean context",
                  "fix": "Cap tool output: write large results to a file and pass the path; page/grep instead of dumping whole files, logs or threads into the chat.",
                  "est_savings_tokens": tok("big_result"),
                  "note": f"direct new-input excess over {KEEP_RESULT} tok per result; plus up to {tok('big_result_replay')} re-read tokens on later calls in the same turn if not cached",
                  "where": top("big_result"), "effort": "S", "risk": "low"})
    fixes.append({"id": "routine-replay", "rule": "R4 lean context + R5 cache",
                  "fix": "Shorten heavy routine runs: fewer model calls per run (batch tool calls, stop early when nothing is new), keep the stable prompt prefix first so re-reads hit the prompt cache within its TTL.",
                  "est_savings_tokens": int(tok("routine_replay") * 0.5),
                  "note": "assumes halving within-run re-reads; re-reads are mostly cache reads when the prefix is stable, so billed savings are lower than token savings",
                  "where": top("routine_replay"), "effort": "M", "risk": "med"})
    fixes.append({"id": "prompt-to-code-filter", "rule": "R2 prompt -> code",
                  "fix": "Pre-filter list/search results with a script (drop fields, old items, newsletters) before the model sees them; let the model only judge what is left.",
                  "est_savings_tokens": int(tok("listy_json") * 0.6),
                  "note": "assumes a script removes ~60% of list/search JSON; MCP/API output bloats context too",
                  "where": top("listy_json"), "effort": "M", "risk": "low"})
    fixes.append({"id": "schema-lookup-once", "rule": "R5 cache & reuse (R0 delete)",
                  "fix": "Stop re-fetching full MCP tool schemas every run; cache the few schemas a routine needs in its skill and re-fetch only on a schema error.",
                  "est_savings_tokens": tok("schema_lookup"),
                  "where": top("schema_lookup"), "effort": "S", "risk": "low"})
    fixes.append({"id": "drop-relay-wakes", "rule": "R0 delete unnecessary steps",
                  "fix": "Let routine runs deliver directly (or stay quiet) instead of waking the parent chat to relay a finished background task; each wake re-reads the parent's context.",
                  "est_savings_tokens": tok("relay_wake"),
                  "note": f"full avoidable cost for pure relays (<=3 calls), wake cost only otherwise; all relay/background wakes together: {tok('relay_wake_total')} est tokens",
                  "where": top("relay_wake"), "effort": "M", "risk": "low"})
    fixes.append({"id": "dedupe-calls", "rule": "R5 cache & reuse",
                  "fix": "Memoize identical tool calls within a session (same tool + same input).",
                  "est_savings_tokens": tok("duplicate_call"), "where": top("duplicate_call"), "effort": "S", "risk": "low"})
    fixes.append({"id": "route-routines-local", "rule": "R3 route to cheaper/local model",
                  "fix": "Run classify/triage/summarize steps of routines on a cheaper or local model (e.g. via a local OpenAI-compatible server); keep the frontier model for final judgement and drafting.",
                  "est_savings_tokens": int(tok("routine_volume") * 0.3),
                  "note": "tokens moved, not removed: assumes ~30% of routine tokens are classify/extract work; dollar savings depend on price gap; private content staying local is a side benefit",
                  "where": top("routine_volume"), "effort": "L", "risk": "med"})
    if tok("web_steps"):
        fixes.append({"id": "web-to-api", "rule": "R1 web -> API/MCP",
                      "fix": "Replace browser/fetch steps with an API or MCP call that returns compact JSON.",
                      "est_savings_tokens": int(tok("web_steps") * 0.7), "note": "assumes API output ~30% of page/fetch output",
                      "where": top("web_steps"), "effort": "M", "risk": "low"})
    if repeated:
        fixes.append({"id": "skillify-sequences", "rule": "R6 skill-ify",
                      "fix": "Turn tool sequences repeated across 3+ turns into a script/skill step so the model stops re-deriving them.",
                      "est_savings_tokens": 0, "note": f"{len(repeated)} repeated sequences found; savings not estimated (reasoning tokens are not in the logs)",
                      "where": [f"{x['bot']} x{x['turns']}" for x in repeated[:3]], "effort": "M", "risk": "low"})
    if tok("empty_routine_run"):
        fixes.append({"id": "quiet-empty-runs", "rule": "R0 delete unnecessary steps",
                      "fix": "Gate routine runs with a cheap pre-check (script) and skip the model when there is nothing new.",
                      "est_savings_tokens": tok("empty_routine_run"), "where": top("empty_routine_run"), "effort": "S", "risk": "low"})
    fixes.append({"id": "measure", "rule": "R7 measure every step",
                  "fix": ("Token usage fields were found; keep them per step." if measured_found else
                          "No per-step token/usage fields are recorded locally. Log input/output/cache tokens and cost per model call (or export them), then rerun this audit to replace estimates with measurements; track cost per successful task."),
                  "est_savings_tokens": 0, "note": "enabler; makes every other number measured", "where": [], "effort": "M", "risk": "low"})
    for x in fixes:
        x["label"] = "estimate"
        x["score"] = round(x["est_savings_tokens"] / EFFORT_W[x["effort"]] * RISK_W[x["risk"]])
    fixes.sort(key=lambda x: (-x["score"], x["id"] != "measure"))
    # keep the enabler visible near the top when nothing is measured
    if not measured_found:
        m = [x for x in fixes if x["id"] == "measure"][0]
        fixes.remove(m)
        fixes.insert(min(4, len(fixes)), m)
    for i, x in enumerate(fixes, 1):
        x["rank"] = i
    return fixes


def to_md(fixes, snap, f):
    lines = [f"Token method: {snap['est_method']}. All savings are ESTIMATES unless marked measured.", "",
             "| # | Fix | Rule | Est. savings (tokens) | Measured/estimate | Effort | Quality risk | Where |",
             "|---|-----|------|----------------------:|-------------------|--------|--------------|-------|"]
    for x in fixes:
        lines.append(f"| {x['rank']} | {x['fix']} | {x['rule']} | {x['est_savings_tokens']:,} | {x['label']} | {x['effort']} | {x['risk']} | {'; '.join(x['where'][:3])} |")
    return "\n".join(lines) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--agent-data", default="/home/box/agent-data")
    ap.add_argument("--bots")
    ap.add_argument("--routines")
    ap.add_argument("--since")
    ap.add_argument("--until")
    ap.add_argument("--include-untimed", action="store_true")
    ap.add_argument("--usage-shares")
    ap.add_argument("--out-json", required=True)
    ap.add_argument("--out-md")
    a = ap.parse_args(argv)
    snap = sc.collect(a.agent_data, a.bots.split(",") if a.bots else None, a.routines.split(",") if a.routines else None,
                      sc._parse_day(a.since), sc._parse_day(a.until), a.usage_shares, a.include_untimed, keep_steps=True)
    runs = snap["estimated"]["per_run"]
    f, repeated = run_audit(runs)
    fixes = build_fixes(f, repeated, snap["measured_tokens"]["fields_found"], len(runs))
    for r in runs:
        r.pop("_steps", None)
        r.pop("_owner", None)
    flags = {k: {"est_tokens": v["tokens"], "events": v["events"], "top": v["where"].most_common(5)} for k, v in f.items()}
    out = {"est_method": snap["est_method"], "window": snap["window"], "coverage": snap["coverage"],
           "measured_token_fields_found": snap["measured_tokens"]["fields_found"],
           "flags": flags, "repeated_sequences": repeated[:15], "fixes": fixes}
    json.dump(out, open(a.out_json, "w"), indent=1, default=str)
    if a.out_md:
        open(a.out_md, "w").write(to_md(fixes, snap, f))
    print(to_md(fixes, snap, f))


if __name__ == "__main__":
    main()
