---
name: token-budget
description: >-
  use this when auditing where an agent fleet's tokens go per step, per run, per
  routine and per bot from real transcripts and logs, ranking fixes by savings,
  effort and quality risk, or running a before/after token check on a fix.
  Overlap: reuses routine-healthcheck's routine inventory, but
  routine-healthcheck owns schedule-level flags (too frequent, noisy empty,
  dead, duplicate, leftover) and this skill owns per-step/per-run token
  accounting and the before/after check
---
# Token budget

Find where tokens actually go, rank the fixes, and prove a fix worked with a repeatable before/after snapshot. Advisory only: never edit a bot, routine or skill from findings without the user's yes.

Scripts live in `scripts/` beside this file (stdlib Python; uses `tiktoken` if installed, else chars/4):
- `count_tokens.py`: per-step and per-turn accounting for one or more transcript JSONL files.
- `audit.py`: heuristic flags over the whole fleet, then a ranked fix table.
- `snapshot_compare.py`: `snapshot` (fixed bots/routines plus a time window, as JSON) and `compare` (diff two snapshots).

## 0. Ground rules
- **Measured vs estimate.** Only real usage fields count as measured (input/output/cache read/cache write tokens, cost). Text-size numbers (chars/4, tiktoken) are **estimates**: label every number. Counts, durations, char sizes and platform usage shares are real, but they are not tokens. Keep them in their own "measured (not tokens)" bucket.
- If no token fields exist, say so plainly in the first line of the report.
- **Redact.** Output only bot, routine and tool names and numbers. No message content, emails, names, case numbers, secrets or file paths that reveal personal matters. Transcripts often hold private personal content.
- Do not hand fixes that belong to other bots to yourself (send them to the bot that already owns that job).

## 1. Inventory (shared with routine-healthcheck)
1. Bots: `/home/box/agent-data/agents/*/profile.json`.
2. Routines: `agents/<id>/automations/*/automation.json` plus `runs.json` (startedAt, finishedAt, status = measured run counts, durations, ok rate). Add server-kept routines from the live prompt; note any that have no local folder.
3. For schedule-level problems (too frequent, dead, duplicate, leftover), hand off to **routine-healthcheck** rather than repeating it.

## 2. Data coverage: check what records tokens
Check these sources every time. Formats change, so look before you trust them.

| Source | Holds | Tokens? |
|---|---|---|
| `agent-transcripts/*/*.jsonl` | Full traces: user/assistant text, tool calls, full tool results. `<timestamp>` tags on some user lines; routine runs carry `[routine] "Name" … fired <date>`. `sand-subagent-*` = background tasks, often routine runs. | text only, so tokens are an estimate |
| `agents/<id>/store.db` `kv` | System-prompt snapshots (`promptPrefixSnapshot`, `promptSectionSnapshots`, …) give the size of the per-call prefix | char size, so tokens are an estimate |
| `agents/<id>/audit.jsonl` | Tool events with `ts`, `turnId`, `type`, MCP `durationMs` | counts and durations are measured |
| `search-index.db` `messages` | User-visible messages for every bot, with timestamps | char size only. No tool traces |
| `automations/*/runs.json` | Routine runs | counts, durations, ok rate are measured |
| Platform usage report (the built-in usage tool) | Shares of usage by bot, routine and day for this week / last 7 / last 30 days | **measured shares**, not token counts. Copy them into a JSON file and pass it as `--usage-shares` |
| Another bot's transcript via the transcript-reading tool | Same JSONL shape with timestamps | tool results are truncated (~3k chars) and reasoning is hidden, so treat it as a lower bound only |

`count_tokens.py` scans every line for usage keys (`input_tokens`, `cache_read*`, `cost_usd`, …). If any turn up, they become the measured bucket automatically.

Name the gaps in the report: bots whose full traces are not on the box, untimed turns, and the age of the traces. Compare against the platform's usage shares. If the top spenders have no local traces, say so first.

## 3. Run
```bash
S=<skill-dir>/scripts
python3 $S/snapshot_compare.py snapshot --include-untimed --usage-shares shares.json --out baseline-<date>.json
python3 $S/audit.py --include-untimed --usage-shares shares.json --out-json audit-<date>.json --out-md fixes-<date>.md
python3 $S/count_tokens.py --by tool <transcript.jsonl>     # drill into one flow
```
Per run (turn), the scripts estimate: new input (user text plus tool results), output (assistant text plus tool-call args), **within-turn re-read** (each model call re-reads the turn so far: an uncached upper bound; mostly cache reads when the prefix is stable), and prefix × model calls when the prefix size is known. Report new tokens and re-reads separately. Never add them into one headline number without saying so.

## 4. Flags, mapped to rules
| Rule | Flag (audit.py) | Signal |
|---|---|---|
| R0 delete unnecessary steps first | `relay_wake`, `empty_routine_run` | A parent chat wakes only to relay a finished background or routine task; a run with no delivery and tiny output |
| R1 web → API/MCP | `web_steps` | browser, computer-use, fetch or scrape results |
| R2 prompt → code | `listy_json` | Large search/list/thread JSON that the model filters by hand |
| R3 route to cheaper or local model | `routine_volume` | Classify, triage or summarize-heavy routines (tokens are moved, not removed; private data can stay local) |
| R4 lean context | `big_result`, `big_result_replay` | A single tool result over 8k est tokens; how many later calls re-read it |
| R5 cache & reuse | `schema_lookup`, `duplicate_call`, prefix size | Full MCP tool schemas re-fetched every run; identical calls; a large per-call prefix (keep it byte-stable and first, and stay inside the cache TTL) |
| R6 skill-ify | `repeated_sequences` | The same tool sequence in 3+ turns |
| R7 measure | `measured_token_fields_found=false` | No usage logging. Make this a fix |

Remember: MCP and API outputs can bloat context as much as web pages. Caching only pays when the prefix is identical and the next call lands inside the TTL.

## 5. Rank and report
- Score = est. savings ÷ effort (S=1, M=2, L=4) × risk weight (low 1, med 0.7, high 0.4). If nothing is measured, keep R7 in the top 5.
- Use **cost per successful task** where possible: estimated tokens per run ÷ ok runs from `runs.json`. Label the result as an estimate, since the numerator is estimated.
- Report table columns: # · fix · rule · savings · measured or estimate · effort · quality risk · where.
- Include: data coverage, 3–5 key numbers each labelled, the top token sinks by bot, routine and tool, and the ranked fixes. Keep it advisory.

## 6. Before/after check
1. Before a fix: `snapshot --bots "<A,B>" [--routines "<R>"] --since <D1> --until <D2> --out before.json`.
2. After the fix has run for the **same window length**: the same command with the new dates writes `after.json`.
3. `compare before.json after.json --out diff.json`. It warns when the selection, the estimation method or the window length differs. Judge fixes on **per-run** numbers (`headline_estimated.*.est_tokens_per_run`, `per_routine.*.est_new_tokens_per_run`) and on ok rate, not on totals.
4. Self-test: `compare X.json X.json` must report 0 changed metrics.
5. If usage logging gets added later (R7), the same snapshot fills `measured_tokens`. Prefer those numbers from then on.
