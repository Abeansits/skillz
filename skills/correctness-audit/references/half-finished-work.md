# Half-finished work

Find every operation that changes more than one system. For each gap between steps, assume the process dies there. Say what state we are left in, who notices, and how it recovers.

Typical asks: "what if we die after charging?", "find partial commits", "who notices a stuck job?".

## Before you start

- Confirm the repo, the scope, and what databases, queues, providers, mailers, and caches you can actually read. If a source is missing, say so.
- Flag every case where the answer to "who notices?" or "how does it recover?" is nobody or manually.
- Stay inside this machine. Do not kill production processes or call live payment providers. If recovery lives only in an operator runbook you cannot read, say so.

## What to check

1. Find every operation that changes more than one system. Systems include the database, a queue, a payment provider, email or SMS, object storage, a search index, and a cache.
2. Write the steps in order, with `file:line` for each side effect.
3. For each gap between steps, assume the process dies there: crash, timeout, deploy kill, or lost network after the first side effect succeeded.
4. For each gap, answer three questions:
   - **Leftover state:** what each system now holds.
   - **Who notices:** a user, an alert, a reconciler, a retry, or nobody.
   - **Recovery:** automatic retry, compensating action, operator playbook, or manually.
5. Flag every case where who notices is nobody, or recovery is manually. Those are the findings that matter most.
6. Note any existing outbox, saga, idempotency key, or reconciler, and whether it actually covers this gap.
7. Propose the smallest change that makes the gap safe: one transaction, an outbox row written in the same commit, a reconciler that can finish or undo the work, or a durable "in progress" state a later run can resume. Outline the change. Do not apply it.
8. Split the list into **proven** (you traced the crash gap in this repo) and **theoretical** (recovery depends on a provider, cron, or operator process you could not see).

## How the second agent should try to disprove a finding

- Re-read the operation, the transaction boundaries, and every side effect.
- Look for a guard the first pass missed: a single database transaction, an outbox, a provider idempotency key, a webhook that completes the second step, a reconciler job, or a timeout that rolls the first step back.
- Check whether a crash in that gap is actually reachable: process model, request timeout, and whether the second step runs in the same commit or the same worker ack.

Evidence to record: the gap, the leftover state, who notices, and why the attempted disproof failed.

## In the report

- Verified findings. Put nobody-notices and manually-recovers first. For each: the steps, the gap, leftover state, who notices, recovery, smallest proposed fix, and the evidence that survived.
