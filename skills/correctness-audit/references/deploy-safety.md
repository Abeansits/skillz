# Deploy safety

For the last 20 migrations and API changes, assume old and new code run side by side for an hour, then we roll back. Say what breaks.

Typical asks: "is this migration safe to roll out?", "what breaks if we roll back?", "find expand/contract mistakes".

## Before you start

- Confirm the repo, the default branch, and how migrations and API changes are recorded. If history is shorter than 20, use what exists and say so.
- Stay inside this machine. Do not run migrations against production. If table size or lock behavior lives only in production, say so and mark the finding theoretical.

## What to check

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

## How the second agent should try to disprove a finding

- Re-read the migration, the current schema, the readers and writers, and the deploy or rollback docs.
- Look for a guard the first pass missed: a later migration that already finished the contract, a compatibility shim, a feature flag, a versioned API, a job that ignores unknown fields, or a deploy process that never runs mixed versions.
- Check whether rollback actually leaves the new schema in place. If deploys always migrate down, or old code is never live with the new schema, say so.

Evidence to record: the mixed-version path, the missing compatibility, and why the attempted disproof failed.

## In the report

- In the scope, list the changes reviewed.
- Verified findings. For each: the change, the mixed-version or rollback path, what breaks, smallest safe sequence, and the evidence that survived.
- Patterns to turn into a CI check, each tied to a finding or a near miss.
