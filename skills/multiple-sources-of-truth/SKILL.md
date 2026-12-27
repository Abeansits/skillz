---
name: multiple-sources-of-truth
description: >-
  Use this for a read-only audit of facts stored or calculated in more than
  one place. For each, name the owner, the copies, how they sync, and what
  happens when they disagree. Show real disagreements first, theoretical ones
  last. Verify every finding with a second agent. Change no code until the
  user asks.
---
# Multiple sources of truth

Find every fact we store or calculate in more than one place. For each, name the owner, the copies, how they sync, and what happens when they disagree.

Adapted from Marko Marinovic's Dec 26, 2026 follow-up to Theo's token-maxing thread: https://x.com/markomarinovic/status/2136861596882231364

This skill works in Cursor, Codex, Claude Code, Antigravity, OpenCode, Grok, or any other coding-agent harness. Use the active harness's own threads and subagents.

## When to use

Use this when the user wants a correctness audit of duplicated data, caches, denormalized columns, client state, or derived totals. Typical asks: "where is this stored twice?", "which copy wins?", "find sources of truth".

Skip it when the user wants a long cleanup that actually merges those copies (`codebase-entropy-reduction`) or an implicit-state audit (`implicit-states`). Sibling correctness audits: `retries-and-races`, `half-finished-work`, `deploy-safety`, `silent-failures`.

## Guardrails

- Phase 1 is strictly read-only. Change no application code, tests, migrations, config, or docs during the audit.
- Cite concrete files, lines, schemas, and the exact disagreement path. Separate proven issues from theoretical ones.
- Show real disagreements first, theoretical ones last.
- Phase 2 hands every finding to a second fresh agent whose only job is to prove the finding cannot happen. Drop disproven findings.
- Never merge PRs, push destructive changes, or edit code until the user reviews the verified report and asks to implement fixes.
- Stay inside this machine. Do not query production to hunt for live mismatches unless the user grants read-only access. If you cannot see real data, mark disagreements theoretical.
- Redact secrets, emails, and personal data from reports.

## How to run

1. Confirm the repo, the scope, and what schemas, caches, clients, and jobs you can actually read. If a source is missing, say so.
2. Run Phase 1. Parallelize independent hunts when the harness can spawn subagents.
3. Run Phase 2 on every Phase 1 finding.
4. Hand back the verified report. Stop. Wait for the user to pick fixes.

## Phase 1: Read-only audit

Change nothing. Read the code.

1. Find every fact stored or calculated in more than one place. Look at database columns that copy other columns, caches, search indexes, client stores, config duplicated in env and code, totals computed in SQL and again in application code, and the same enum defined in two packages.
2. For each fact, name:
   - **Owner:** the write that is supposed to be authoritative.
   - **Copies:** every other store or calculation, with `file:line`.
   - **Sync:** the job, trigger, request path, or cache TTL that updates the copies. If nothing syncs them, say so.
   - **Disagreement:** what a reader sees when the copies differ, and which copy each reader uses.
3. Look for real disagreements already present in fixtures, seeds, tests, comments, bug reports, or TODOs. A failing test or a seed that writes two values is a real disagreement. A possible future drift with no evidence yet is theoretical.
4. Propose the smallest change that leaves one owner: delete the copy, derive it on read, or make the sync transactional with the owner write. Outline the change. Do not apply it.
5. Order the list: real disagreements first, theoretical ones last.

## Phase 2: Adversarial verification

Give every Phase 1 finding to a second fresh agent or subagent. If the harness cannot spawn one, start an explicit fresh-context disprover pass: new thread, no prior conclusions, same repo.

The second agent's only job is to prove the finding cannot happen in the real code. It must:

- Re-read the owner write, every copy, and every reader.
- Look for a guard the first pass missed: the "copy" is a pure function of the owner, a generated column, a cache that is never read as authority, a sync that runs in the same transaction, or two fields that only look like the same fact.
- For a claimed real disagreement, check the fixture, seed, or data path. If the values cannot actually diverge, the finding is disproven or must move to theoretical.

Drop every disproven finding. Keep a finding only when the second pass fails to kill it. Record the evidence that survived: owner, copies, sync, disagreement, and why the attempted disproof failed.

## Report

Write in this order:

1. Scope and what you could not read.
2. Verified real disagreements. For each: owner, copies, sync, what happens when they disagree, smallest proposed fix, and the Phase 2 evidence.
3. Verified theoretical disagreements, same fields.
4. Findings Phase 2 dropped, with the disproof in one or two lines.
5. Stop. Ask which fixes to implement. Do not start implementing.
