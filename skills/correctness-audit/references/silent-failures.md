# Silent failures

Take the most important user flows. For each, list the ways it can fail without an error, alert, or log we would notice.

Typical asks: "what fails quietly?", "would we notice if checkout broke?", "find silent failures".

## Before you start

- Confirm the repo, the product, and what logs, metrics, alerts, and staging access you can actually read. If a source is missing, say so.
- Pick the 10 most important user flows. If the user named flows, use those. Otherwise infer from routes, jobs, docs, and tests, and list the 10 you chose.
- Reproduce only in local or staging, and only when that does not touch production data or real users. If you cannot reproduce, say so and keep the finding theoretical.
- Do not page on-call, do not fire production alerts, and do not load-test live systems.

## What to check

1. For each of the 10 flows, trace the happy path from the user action to the durable result: request, writes, side effects, and the response the user sees.
2. List the ways that flow can fail with no error the user sees, no alert, and no log an on-call engineer would notice. Look for swallowed exceptions, empty `catch` blocks, jobs that ack on failure, fallbacks that return success, timeouts that look like empty results, and metrics that count attempts instead of completions.
3. For each failure, show how to reproduce it in local or staging: the input, the stub or fault, and the command or click path. Then record what currently fires: HTTP status, log line, metric, alert, user-visible error, or nothing.
4. If nothing fires, propose the one alert or log that would have caught it. Name the signal, the threshold or condition, and where it should be emitted. Outline it. Do not add it.
5. Split the list into **proven** (you reproduced it, or the code path and the missing signal are both in this repo) and **theoretical** (reproduction needs staging, a provider, or traffic you could not use).

## How the second agent should try to disprove a finding

- Re-read the flow, the error handling, and the logging and metrics around it.
- Look for a signal the first pass missed: a log in a wrapper, a framework error handler, a dead-letter queue, a user-visible error, a dashboard alert, or a test that already fails the path.
- Retry the reproduction if local or staging is available. If the failure cannot be triggered, or a signal does fire, the finding is disproven or must be downgraded.

Evidence to record: the reproduction, what fired (or that nothing did), and why the attempted disproof failed.

## In the report

- In the scope, list the 10 flows and anything you could not reproduce.
- Verified findings, grouped by flow. For each: the failure, reproduction, what currently fires, the one proposed alert if nothing fires, and the evidence that survived.
