# Multiple sources of truth

Find every fact we store or calculate in more than one place. For each, name the owner, the copies, how they sync, and what happens when they disagree.

Typical asks: "where is this stored twice?", "which copy wins?", "find sources of truth".

## Before you start

- Confirm the repo, the scope, and what schemas, caches, clients, and jobs you can actually read. If a source is missing, say so.
- Show real disagreements first, theoretical ones last.
- Stay inside this machine. Do not query production to hunt for live mismatches unless the user grants read-only access. If you cannot see real data, mark disagreements theoretical.

## What to check

1. Find every fact stored or calculated in more than one place. Look at database columns that copy other columns, caches, search indexes, client stores, config duplicated in env and code, totals computed in SQL and again in application code, and the same enum defined in two packages.
2. For each fact, name:
   - **Owner:** the write that is supposed to be authoritative.
   - **Copies:** every other store or calculation, with `file:line`.
   - **Sync:** the job, trigger, request path, or cache TTL that updates the copies. If nothing syncs them, say so.
   - **Disagreement:** what a reader sees when the copies differ, and which copy each reader uses.
3. Look for real disagreements already present in fixtures, seeds, tests, comments, bug reports, or TODOs. A failing test or a seed that writes two values is a real disagreement. A possible future drift with no evidence yet is theoretical.
4. Propose the smallest change that leaves one owner: delete the copy, derive it on read, or make the sync transactional with the owner write. Outline the change. Do not apply it.
5. Order the list: real disagreements first, theoretical ones last.

## How the second agent should try to disprove a finding

- Re-read the owner write, every copy, and every reader.
- Look for a guard the first pass missed: the "copy" is a pure function of the owner, a generated column, a cache that is never read as authority, a sync that runs in the same transaction, or two fields that only look like the same fact.
- For a claimed real disagreement, check the fixture, seed, or data path. If the values cannot actually diverge, the finding is disproven or must move to theoretical.

Evidence to record: owner, copies, sync, disagreement, and why the attempted disproof failed.

## In the report

- Verified real disagreements. For each: owner, copies, sync, what happens when they disagree, smallest proposed fix, and the evidence that survived.
- Verified theoretical disagreements, same fields.
