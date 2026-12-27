---
name: implicit-states
description: >-
  Use this for a read-only audit of implicit state machines and unwritten
  invariants: status spread across booleans, nullables, timestamps, and strings.
  Show intended vs allowed states, where each rule is enforced, reachable
  impossible states, and the smallest fix. Verify every finding with a second
  agent before reporting. Change no code until the user asks.
---
# Implicit states and unwritten rules

Find every implicit state machine and every rule the code assumes is always true. Show what we intended, what the data actually allows, where the rule is enforced, and the exact path to each reachable impossible state.

Adapted from Marko Marinovic's Dec 26, 2026 follow-up to Theo's token-maxing thread: https://x.com/markomarinovic/status/2136861596882231364

This skill works in Cursor, Codex, Claude Code, Antigravity, OpenCode, Grok, or any other coding-agent harness. Use the active harness's own threads and subagents.

## When to use

Use this when the user wants a correctness audit of status fields, lifecycle flags, or unwritten business rules. Typical asks: "what states can this actually reach?", "is this invariant real?", "find implicit state machines".

Skip it when the user wants a security review (`security-audit`), a long architectural cleanup (`codebase-entropy-reduction`), or a duplicate-fact hunt (`multiple-sources-of-truth`). Sibling correctness audits: `retries-and-races`, `half-finished-work`, `deploy-safety`, `silent-failures`.

## Guardrails

- Phase 1 is strictly read-only. Change no application code, tests, migrations, config, or docs during the audit.
- Cite concrete files, lines, schemas, and the exact reachable path. Separate proven issues from theoretical ones.
- Phase 2 hands every finding to a second fresh agent whose only job is to prove the finding cannot happen. Drop disproven findings.
- Never merge PRs, push destructive changes, or edit code until the user reviews the verified report and asks to implement fixes.
- Stay inside this machine. Do not probe production databases or live systems. If a fact lives only in production data, say so and mark the finding theoretical.
- Redact secrets, emails, and personal data from reports.

## How to run

1. Confirm the repo, the scope (whole codebase or named paths), and what schema, migrations, types, and tests you can actually read. If a source is missing, say so.
2. Run Phase 1. Parallelize independent hunts when the harness can spawn subagents.
3. Run Phase 2 on every Phase 1 finding.
4. Hand back the verified report. Stop. Wait for the user to pick fixes.

## Phase 1: Read-only audit

Change nothing. Read the code.

1. Map implicit state. Look for status spread across booleans, nullable fields, timestamps, enums stored as free strings, and combinations of those. Include database columns, ORM models, API payloads, job records, and client caches.
2. List the rules the code assumes are always true. Examples: "an order has one successful payment", "a published post has a slug", "a cancelled subscription has `cancelled_at` set". Take rules from comments, tests, product docs, and from code that would break if the rule failed.
3. For each machine and each rule, record:
   - **Intended:** the states and transitions the authors meant.
   - **Allowed:** what the schema, types, and writes actually permit.
   - **Enforced:** database constraint, type system, application code, or nowhere. Name the file and line, or the migration.
4. For each impossible state that is still reachable, show the exact path: the request, job, admin action, or race of writes that gets there. Point at `file:line` for every step.
5. Propose the smallest change that makes each bad state impossible. Prefer a database constraint or a type that cannot represent the bad state. Outline the change. Do not apply it.
6. Split the list into **proven** (you traced a reachable path in this repo) and **theoretical** (the path depends on data, config, or a caller you could not see).

## Phase 2: Adversarial verification

Give every Phase 1 finding to a second fresh agent or subagent. If the harness cannot spawn one, start an explicit fresh-context disprover pass: new thread, no prior conclusions, same repo.

The second agent's only job is to prove the finding cannot happen in the real code. It must:

- Re-read the cited files, callers, migrations, constraints, and types.
- Look for a guard the first pass missed: a unique index, a check constraint, a state machine library, a serializer, a database trigger, a feature flag, or a caller that never writes the bad combination.
- Try to construct the claimed path. If the path needs a write the code never performs, the finding is disproven.

Drop every disproven finding. Keep a finding only when the second pass fails to kill it. Record the evidence that survived: the path, the missing enforcement, and why the attempted disproof failed.

## Report

Write in this order:

1. Scope and what you could not read.
2. Verified findings, ranked by damage. For each: intended rule, allowed states, where it is enforced, reachable path, smallest proposed fix, and the Phase 2 evidence.
3. Theoretical findings, same fields, marked theoretical.
4. Findings Phase 2 dropped, with the disproof in one or two lines.
5. Stop. Ask which fixes to implement. Do not start implementing.
