---
name: deploy-safety
description: >-
  Use this for a read-only audit of recent migrations and API changes: assume
  old and new code run side by side for an hour, then we roll back. Check table
  locks, dropped or renamed columns, queued jobs with the old payload, and old
  clients. List patterns that should become a CI check. Verify every finding
  with a second agent. Change no code until the user asks.
---
# Deploy safety

For the last 20 migrations and API changes, assume old and new code run side by side for an hour, then we roll back. Say what breaks.

Adapted from Marko Marinovic's Dec 26, 2026 follow-up to Theo's token-maxing thread: https://x.com/markomarinovic/status/2136861596882231364

This skill works in Cursor, Codex, Claude Code, Antigravity, OpenCode, Grok, or any other coding-agent harness. Use the active harness's own threads and subagents.

## When to use

Use this when the user wants a correctness audit of migrations, rolling deploys, rollbacks, API compatibility, or mixed-version workers. Typical asks: "is this migration safe to roll out?", "what breaks if we roll back?", "find expand/contract mistakes".

Skip it when the user wants a live-process check after a deploy (`prove-service-live`) or a security review (`security-audit`). Sibling correctness audits: `implicit-states`, `retries-and-races`, `half-finished-work`, `silent-failures`, `multiple-sources-of-truth`.

## Guardrails

- Phase 1 is strictly read-only. Change no application code, tests, migrations, config, or docs during the audit.
- Cite concrete files, lines, schemas, and the exact mixed-version path. Separate proven issues from theoretical ones.
- Phase 2 hands every finding to a second fresh agent whose only job is to prove the finding cannot happen. Drop disproven findings.
- Never merge PRs, push destructive changes, or edit code until the user reviews the verified report and asks to implement fixes.
- Stay inside this machine. Do not run migrations against production. If table size or lock behavior lives only in production, say so and mark the finding theoretical.
- Redact secrets, emails, and personal data from reports.

## How to run

1. Confirm the repo, the default branch, and how migrations and API changes are recorded. If history is shorter than 20, use what exists and say so.
2. Run Phase 1. Parallelize independent hunts when the harness can spawn subagents.
3. Run Phase 2 on every Phase 1 finding.
4. Hand back the verified report, including CI-check candidates. Stop. Wait for the user to pick fixes.

## Phase 1: Read-only audit

Change nothing. Read the code and recent history.

1. Collect the last 20 migrations and the last 20 API or job-payload changes. Use git history, migration files, OpenAPI or route diffs, and queue payload types.
2. For each change, assume old code and new code run side by side for an hour. Then assume we roll back to the old code, with the new schema or the new jobs still in place where a rollback would leave them.
3. Check at least:
   - Locks on big tables: adding a column with a default, rewriting a table, creating an index without a concurrent option, changing a type in place.
   - Dropped or renamed columns, tables, enum values, or JSON fields that old code still reads or writes.
   - Queued jobs, webhooks, or outbox rows that still carry the old payload after the new consumer is live, and the reverse after rollback.
   - Old clients: mobile apps, cached frontends, partner APIs, and generated SDKs that still send or expect the previous shape.
   - Expand/contract order: new code that requires a column the old migration has not added yet, or a contract step that landed in the same deploy as the expand.
4. For each break, show the mixed-version path: which process is old, which is new, which row or message they share, and the error or silent corruption that follows. Point at `file:line` and the migration name.
5. Propose the smallest safe sequence: expand, dual-write or dual-read, contract, then drop. Outline it. Do not apply it.
6. List the patterns that should become a CI check. Examples: fail a migration that drops a column still referenced in code; fail an API change that removes a field without a version bump; fail a job payload change with no compatibility reader.
7. Split the list into **proven** (the mixed-version path is in this repo and history) and **theoretical** (the break depends on table size, client versions, or deploy order you could not confirm).

## Phase 2: Adversarial verification

Give every Phase 1 finding to a second fresh agent or subagent. If the harness cannot spawn one, start an explicit fresh-context disprover pass: new thread, no prior conclusions, same repo.

The second agent's only job is to prove the finding cannot happen in the real code. It must:

- Re-read the migration, the current schema, the readers and writers, and the deploy or rollback docs.
- Look for a guard the first pass missed: a later migration that already finished the contract, a compatibility shim, a feature flag, a versioned API, a job that ignores unknown fields, or a deploy process that never runs mixed versions.
- Check whether rollback actually leaves the new schema in place. If deploys always migrate down, or old code is never live with the new schema, say so.

Drop every disproven finding. Keep a finding only when the second pass fails to kill it. Record the evidence that survived: the mixed-version path, the missing compatibility, and why the attempted disproof failed.

## Report

Write in this order:

1. Scope, the changes reviewed, and what you could not read.
2. Verified findings. For each: the change, the mixed-version or rollback path, what breaks, smallest safe sequence, and the Phase 2 evidence.
3. Theoretical findings, same fields, marked theoretical.
4. Patterns to turn into a CI check, each tied to a finding or a near miss.
5. Findings Phase 2 dropped, with the disproof in one or two lines.
6. Stop. Ask which fixes or CI checks to implement. Do not start implementing.
