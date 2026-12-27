---
name: half-finished-work
description: >-
  Use this for a read-only audit of operations that change more than one
  system: database, queue, payment provider, email, cache. Assume the process
  dies in every gap between steps. Show leftover state, who notices, and how
  it recovers. Flag every case where the answer is nobody or manually. Verify
  every finding with a second agent. Change no code until the user asks.
---
# Half-finished work

Find every operation that changes more than one system. For each gap between steps, assume the process dies there. Say what state we are left in, who notices, and how it recovers.

Adapted from Marko Marinovic's Dec 26, 2026 follow-up to Theo's token-maxing thread: https://x.com/markomarinovic/status/2136861596882231364

This skill works in Cursor, Codex, Claude Code, Antigravity, OpenCode, Grok, or any other coding-agent harness. Use the active harness's own threads and subagents.

## When to use

Use this when the user wants a correctness audit of multi-step writes, outbox patterns, payments, emails, cache invalidation, or crash recovery. Typical asks: "what if we die after charging?", "find partial commits", "who notices a stuck job?".

Skip it when the user wants a retry/idempotency audit (`retries-and-races`) or a silent-failure hunt on user flows (`silent-failures`). Sibling correctness audits: `implicit-states`, `deploy-safety`, `multiple-sources-of-truth`.

## Guardrails

- Phase 1 is strictly read-only. Change no application code, tests, migrations, config, or docs during the audit.
- Cite concrete files, lines, schemas, and the exact reachable path. Separate proven issues from theoretical ones.
- Flag every case where the answer to "who notices?" or "how does it recover?" is nobody or manually.
- Phase 2 hands every finding to a second fresh agent whose only job is to prove the finding cannot happen. Drop disproven findings.
- Never merge PRs, push destructive changes, or edit code until the user reviews the verified report and asks to implement fixes.
- Stay inside this machine. Do not kill production processes or call live payment providers. If recovery lives only in an operator runbook you cannot read, say so.
- Redact secrets, emails, and personal data from reports.

## How to run

1. Confirm the repo, the scope, and what databases, queues, providers, mailers, and caches you can actually read. If a source is missing, say so.
2. Run Phase 1. Parallelize independent hunts when the harness can spawn subagents.
3. Run Phase 2 on every Phase 1 finding.
4. Hand back the verified report. Stop. Wait for the user to pick fixes.

## Phase 1: Read-only audit

Change nothing. Read the code.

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

## Phase 2: Adversarial verification

Give every Phase 1 finding to a second fresh agent or subagent. If the harness cannot spawn one, start an explicit fresh-context disprover pass: new thread, no prior conclusions, same repo.

The second agent's only job is to prove the finding cannot happen in the real code. It must:

- Re-read the operation, the transaction boundaries, and every side effect.
- Look for a guard the first pass missed: a single database transaction, an outbox, a provider idempotency key, a webhook that completes the second step, a reconciler job, or a timeout that rolls the first step back.
- Check whether a crash in that gap is actually reachable: process model, request timeout, and whether the second step runs in the same commit or the same worker ack.

Drop every disproven finding. Keep a finding only when the second pass fails to kill it. Record the evidence that survived: the gap, the leftover state, who notices, and why the attempted disproof failed.

## Report

Write in this order:

1. Scope and what you could not read.
2. Verified findings. Put nobody-notices and manually-recovers first. For each: the steps, the gap, leftover state, who notices, recovery, smallest proposed fix, and the Phase 2 evidence.
3. Theoretical findings, same fields, marked theoretical.
4. Findings Phase 2 dropped, with the disproof in one or two lines.
5. Stop. Ask which fixes to implement. Do not start implementing.
