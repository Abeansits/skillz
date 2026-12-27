---
name: silent-failures
description: >-
  Use this for a read-only audit of the most important user flows: list ways
  each can fail with no error, alert, or log we would notice. Show how to
  reproduce each failure in local or staging and what currently fires. If
  nothing fires, propose the one alert that would have caught it. Verify every
  finding with a second agent. Change no code until the user asks.
---
# Silent failures

Take the most important user flows. For each, list the ways it can fail without an error, alert, or log we would notice.

Adapted from Marko Marinovic's Dec 26, 2026 follow-up to Theo's token-maxing thread: https://x.com/markomarinovic/status/2136861596882231364

This skill works in Cursor, Codex, Claude Code, Antigravity, OpenCode, Grok, or any other coding-agent harness. Use the active harness's own threads and subagents.

## When to use

Use this when the user wants a correctness audit of observability gaps on critical flows. Typical asks: "what fails quietly?", "would we notice if checkout broke?", "find silent failures".

Skip it when the user wants a live probe that a service is up (`prove-service-live`) or a crash-gap audit (`half-finished-work`). Sibling correctness audits: `implicit-states`, `retries-and-races`, `deploy-safety`, `multiple-sources-of-truth`.

## Guardrails

- Phase 1 is strictly read-only for application code. Change no application code, tests, migrations, config, or docs during the audit.
- Cite concrete files, lines, and the exact failure path. Separate proven issues from theoretical ones.
- Reproduce only in local or staging, and only when that does not touch production data or real users. If you cannot reproduce, say so and keep the finding theoretical.
- Phase 2 hands every finding to a second fresh agent whose only job is to prove the finding cannot happen. Drop disproven findings.
- Never merge PRs, push destructive changes, or edit code until the user reviews the verified report and asks to implement fixes.
- Do not page on-call, do not fire production alerts, and do not load-test live systems.
- Redact secrets, emails, and personal data from reports.

## How to run

1. Confirm the repo, the product, and what logs, metrics, alerts, and staging access you can actually read. If a source is missing, say so.
2. Pick the 10 most important user flows. If the user named flows, use those. Otherwise infer from routes, jobs, docs, and tests, and list the 10 you chose.
3. Run Phase 1. Parallelize independent flows when the harness can spawn subagents.
4. Run Phase 2 on every Phase 1 finding.
5. Hand back the verified report. Stop. Wait for the user to pick fixes.

## Phase 1: Read-only audit

Change no application code. Read the flows, then reproduce only where it is safe.

1. For each of the 10 flows, trace the happy path from the user action to the durable result: request, writes, side effects, and the response the user sees.
2. List the ways that flow can fail with no error the user sees, no alert, and no log an on-call engineer would notice. Look for swallowed exceptions, empty `catch` blocks, jobs that ack on failure, fallbacks that return success, timeouts that look like empty results, and metrics that count attempts instead of completions.
3. For each failure, show how to reproduce it in local or staging: the input, the stub or fault, and the command or click path. Then record what currently fires: HTTP status, log line, metric, alert, user-visible error, or nothing.
4. If nothing fires, propose the one alert or log that would have caught it. Name the signal, the threshold or condition, and where it should be emitted. Outline it. Do not add it.
5. Split the list into **proven** (you reproduced it, or the code path and the missing signal are both in this repo) and **theoretical** (reproduction needs staging, a provider, or traffic you could not use).

## Phase 2: Adversarial verification

Give every Phase 1 finding to a second fresh agent or subagent. If the harness cannot spawn one, start an explicit fresh-context disprover pass: new thread, no prior conclusions, same repo.

The second agent's only job is to prove the finding cannot happen in the real code. It must:

- Re-read the flow, the error handling, and the logging and metrics around it.
- Look for a signal the first pass missed: a log in a wrapper, a framework error handler, a dead-letter queue, a user-visible error, a dashboard alert, or a test that already fails the path.
- Retry the reproduction if local or staging is available. If the failure cannot be triggered, or a signal does fire, the finding is disproven or must be downgraded.

Drop every disproven finding. Keep a finding only when the second pass fails to kill it. Record the evidence that survived: the reproduction, what fired (or that nothing did), and why the attempted disproof failed.

## Report

Write in this order:

1. Scope, the 10 flows, and what you could not read or reproduce.
2. Verified findings, grouped by flow. For each: the failure, reproduction, what currently fires, the one proposed alert if nothing fires, and the Phase 2 evidence.
3. Theoretical findings, same fields, marked theoretical.
4. Findings Phase 2 dropped, with the disproof in one or two lines.
5. Stop. Ask which alerts or fixes to implement. Do not start implementing.
