---
name: routine-healthcheck
description: >-
  use this when auditing fleet routines at the schedule level (too frequent,
  long-chat recurrence, noisy empty runs, dead, duplicate or leftover) — Mondays
  for the standing check, or any fleet routine checkup; for per-step/per-run
  token accounting, ranked token fixes or a before/after token check, use
  token-budget (which reuses this inventory)
---
# Routine healthcheck

Scan every bot's scheduled and event routines for token waste. Stay quiet when nothing is worth proposing. Do not edit another bot's routines unless the user says to. Do not create bots or routines from findings until the user picks.

## Inventory

1. List bots under `/home/box/agent-data/agents/*/profile.json`.
2. Collect local automations: `/home/box/agent-data/agents/<id>/automations/*/automation.json` plus sibling `runs.json` when present.
3. Include this bot's **Current routines** from the live prompt (server-kept; may have no local folder).
4. If local folders look empty for a bot that should have routines, note coverage limits — do not invent routines.

## Flags (only report real ones)

| Flag | What to look for |
|------|------------------|
| too frequent | `@every` / `@hourly` / sub-hourly, or unbounded `*` day/hour when weekday daytime would do |
| long chat | routine fires on a transcript that is large (rough bar: multi-MB or 500+ lines) |
| noisy empty | repeated wakes that always speak or thrash tools when prompt should stay quiet |
| dead | enabled but no recent runs across expected fire windows; or repeated auth/tool failure with no delivery |
| duplicate | two routines same bot (or two bots) doing the same job on overlapping schedules |
| leftover | disabled/paused with no clear intent to resume |

## Output

If any flag is worth acting on, report a short list: **bot · routine · flag · suggested fix**. Ask before changing anything.

If nothing worth proposing: stay fully quiet (no “(no change.)”).

For per-step or per-run token accounting, ranked token fixes, or a before/after token check, use the `token-budget` skill instead.

## Cadence note

This skill is the body of the Monday `routine-healthcheck` routine. Keep proposals advisory.
