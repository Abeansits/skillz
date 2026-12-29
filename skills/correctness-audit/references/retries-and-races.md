# Retries and races

Assume every request, webhook, and job runs twice, and that two copies run at the same moment. Find every write that would duplicate, overwrite, or lose data.

Typical asks: "what happens if this webhook fires twice?", "is this handler idempotent?", "find race conditions on writes".

## Before you start

- Confirm the repo, the scope, and what handlers, jobs, queues, and schema you can actually read. If a source is missing, say so.
- Outline the failing test for each finding before proposing a fix. Prefer database constraints over checks in application code.
- Rank by damage, not by likelihood.
- Stay inside this machine. Do not fire real webhooks or replay production traffic. If a fact lives only in a provider's retry policy you cannot read, say so.

## What to check

1. Inventory every entry that can run more than once: HTTP handlers, webhook receivers, queue consumers, cron jobs, client retries, and "at least once" brokers.
2. For each entry, assume two copies run at the same moment, and that a later retry runs after a partial success.
3. Find every write those copies share: inserts, updates, deletes, counters, ledger rows, file writes, cache sets, outbound charges, emails, and messages.
4. For each write, say what a double run does: duplicate row, lost update, double charge, double email, skipped work, or a unique-constraint crash that leaves a worse state.
5. Record where idempotency is enforced today: unique index, idempotency key, compare-and-swap, lock, application check, or nowhere. Name `file:line` or the migration.
6. Outline the failing test for each finding before proposing a fix. The outline names the two concurrent or repeated calls, the assertion that fails today, and the fixture it needs. Do not add the test to the repo.
7. Propose the smallest fix. Prefer a database constraint, a unique idempotency key, or a single atomic write. An application `if` check is a last resort; say why a constraint cannot do the job.
8. Rank findings by damage: money, irreversible user data, then recoverable duplicates. Likelihood is a note, not the sort key.
9. Split the list into **proven** (you traced the double-run path in this repo) and **theoretical** (the path depends on a broker, provider, or isolation level you could not confirm).

## How the second agent should try to disprove a finding

- Re-read the handler, the callers, the schema, and any lock or idempotency key.
- Look for a guard the first pass missed: a unique index, an upsert, a processed-event table, a queue visibility timeout with a lease, a provider that already deduplicates, or a transaction isolation level that serializes the write.
- Check whether the outlined test can actually fail. If a constraint or a single-threaded worker makes the double run impossible, the finding is disproven.

Evidence to record: the two-run path, the missing constraint, and why the attempted disproof failed.

## In the report

- Verified findings, ranked by damage. For each: the double-run path, the write that breaks, current enforcement, failing-test outline, smallest proposed fix, and the evidence that survived.
