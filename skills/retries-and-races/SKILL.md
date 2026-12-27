---
name: retries-and-races
description: >-
  Use this for a read-only audit of duplicate delivery and concurrent writes:
  assume every request, webhook, and job runs twice at the same moment. Find
  writes that duplicate, overwrite, or lose data. Outline the failing test
  before any fix. Prefer database constraints. Rank by damage. Verify every
  finding with a second agent. Change no code until the user asks.
---
# Retries and races

Assume every request, webhook, and job runs twice, and that two copies run at the same moment. Find every write that would duplicate, overwrite, or lose data.

Adapted from Marko Marinovic's Dec 26, 2026 follow-up to Theo's token-maxing thread: https://x.com/markomarinovic/status/2136861596882231364

This skill works in Cursor, Codex, Claude Code, Antigravity, OpenCode, Grok, or any other coding-agent harness. Use the active harness's own threads and subagents.

## When to use

Use this when the user wants a correctness audit of retries, idempotency, webhooks, jobs, or concurrent writes. Typical asks: "what happens if this webhook fires twice?", "is this handler idempotent?", "find race conditions on writes".

Skip it when the user wants a security review (`security-audit`) or a crash-between-systems audit (`half-finished-work`). Sibling correctness audits: `implicit-states`, `deploy-safety`, `silent-failures`, `multiple-sources-of-truth`.

## Guardrails

- Phase 1 is strictly read-only. Change no application code, tests, migrations, config, or docs during the audit.
- Cite concrete files, lines, schemas, and the exact reachable path. Separate proven issues from theoretical ones.
- Outline the failing test for each finding before proposing a fix. Prefer database constraints over checks in application code.
- Rank by damage, not by likelihood.
- Phase 2 hands every finding to a second fresh agent whose only job is to prove the finding cannot happen. Drop disproven findings.
- Never merge PRs, push destructive changes, or edit code until the user reviews the verified report and asks to implement fixes.
- Stay inside this machine. Do not fire real webhooks or replay production traffic. If a fact lives only in a provider's retry policy you cannot read, say so.
- Redact secrets, emails, and personal data from reports.

## How to run

1. Confirm the repo, the scope, and what handlers, jobs, queues, and schema you can actually read. If a source is missing, say so.
2. Run Phase 1. Parallelize independent hunts when the harness can spawn subagents.
3. Run Phase 2 on every Phase 1 finding.
4. Hand back the verified report. Stop. Wait for the user to pick fixes.

## Phase 1: Read-only audit

Change nothing. Read the code.

1. Inventory every entry that can run more than once: HTTP handlers, webhook receivers, queue consumers, cron jobs, client retries, and "at least once" brokers.
2. For each entry, assume two copies run at the same moment, and that a later retry runs after a partial success.
3. Find every write those copies share: inserts, updates, deletes, counters, ledger rows, file writes, cache sets, outbound charges, emails, and messages.
4. For each write, say what a double run does: duplicate row, lost update, double charge, double email, skipped work, or a unique-constraint crash that leaves a worse state.
5. Record where idempotency is enforced today: unique index, idempotency key, compare-and-swap, lock, application check, or nowhere. Name `file:line` or the migration.
6. Outline the failing test for each finding before proposing a fix. The outline names the two concurrent or repeated calls, the assertion that fails today, and the fixture it needs. Do not add the test to the repo.
7. Propose the smallest fix. Prefer a database constraint, a unique idempotency key, or a single atomic write. An application `if` check is a last resort; say why a constraint cannot do the job.
8. Rank findings by damage: money, irreversible user data, then recoverable duplicates. Likelihood is a note, not the sort key.
9. Split the list into **proven** (you traced the double-run path in this repo) and **theoretical** (the path depends on a broker, provider, or isolation level you could not confirm).

## Phase 2: Adversarial verification

Give every Phase 1 finding to a second fresh agent or subagent. If the harness cannot spawn one, start an explicit fresh-context disprover pass: new thread, no prior conclusions, same repo.

The second agent's only job is to prove the finding cannot happen in the real code. It must:

- Re-read the handler, the callers, the schema, and any lock or idempotency key.
- Look for a guard the first pass missed: a unique index, an upsert, a processed-event table, a queue visibility timeout with a lease, a provider that already deduplicates, or a transaction isolation level that serializes the write.
- Check whether the outlined test can actually fail. If a constraint or a single-threaded worker makes the double run impossible, the finding is disproven.

Drop every disproven finding. Keep a finding only when the second pass fails to kill it. Record the evidence that survived: the two-run path, the missing constraint, and why the attempted disproof failed.

## Report

Write in this order:

1. Scope and what you could not read.
2. Verified findings, ranked by damage. For each: the double-run path, the write that breaks, current enforcement, failing-test outline, smallest proposed fix, and the Phase 2 evidence.
3. Theoretical findings, same fields, marked theoretical.
4. Findings Phase 2 dropped, with the disproof in one or two lines.
5. Stop. Ask which fixes to implement. Do not start implementing.
