---
name: transcript-healthcheck
description: >-
  use this when scanning recent bot transcripts for user friction and proposing
  skills, bots, or routines — weekdays for the standing check, or any transcript
  friction pass
---
# Transcript healthcheck

Scan recent agent transcripts for user friction. Propose skills, bots, or routines that would remove that friction. Stay quiet when nothing is worth proposing. Do not create skills, bots, or routines from the report alone — wait for the user to pick.

## Window

Use since the last successful run of this check, or the last 24h if unknown.

## Mine

1. Fan out parallel miners across agent transcripts under `/home/box/agent-data/agent-transcripts`.
2. Skip anything whose name starts with `sand-subagent-`.
3. Prefer transcripts touched inside the window. If none are newer than the seed, note that and stop — do not invent friction.

## What counts as friction

Look for repeated struggle the user had to push through: re-explaining the same preference, missing connectors, routines that never fire, bots that talk too much or do the wrong job, work that should have been a skill or a standing routine, context thrash from oversized chats.

Ignore one-off typos, banter, and already-fixed issues.

## Output

If something is worth acting on, report a short list of proposals. Each proposal is one of:

- **skill** — reusable multi-step recipe
- **bot** — a dedicated agent with one job
- **routine** — a schedule or event listener

For each: what friction, the proposal type, and a one-line suggested fix. Ask before creating anything.

If nothing worth proposing: stay fully quiet (no “(no change.)”).

## Cadence note

This skill is the body of the weekday `transcript-healthcheck` routine. Keep proposals advisory.
