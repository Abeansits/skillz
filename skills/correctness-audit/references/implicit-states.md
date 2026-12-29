# Implicit states and unwritten rules

Find every implicit state machine and every rule the code assumes is always true. Show what we intended, what the data actually allows, where the rule is enforced, and the exact path to each reachable impossible state.

Typical asks: "what states can this actually reach?", "is this invariant real?", "find implicit state machines".

## Before you start

- Confirm the repo, the scope (whole codebase or named paths), and what schema, migrations, types, and tests you can actually read. If a source is missing, say so.
- Stay inside this machine. Do not probe production databases or live systems. If a fact lives only in production data, say so and mark the finding theoretical.

## What to check

1. Map implicit state. Look for status spread across booleans, nullable fields, timestamps, enums stored as free strings, and combinations of those. Include database columns, ORM models, API payloads, job records, and client caches.
2. List the rules the code assumes are always true. Examples: "an order has one successful payment", "a published post has a slug", "a cancelled subscription has `cancelled_at` set". Take rules from comments, tests, product docs, and from code that would break if the rule failed.
3. For each machine and each rule, record:
   - **Intended:** the states and transitions the authors meant.
   - **Allowed:** what the schema, types, and writes actually permit.
   - **Enforced:** database constraint, type system, application code, or nowhere. Name the file and line, or the migration.
4. For each impossible state that is still reachable, show the exact path: the request, job, admin action, or race of writes that gets there. Point at `file:line` for every step.
5. Propose the smallest change that makes each bad state impossible. Prefer a database constraint or a type that cannot represent the bad state. Outline the change. Do not apply it.
6. Split the list into **proven** (you traced a reachable path in this repo) and **theoretical** (the path depends on data, config, or a caller you could not see).

## How the second agent should try to disprove a finding

- Re-read the cited files, callers, migrations, constraints, and types.
- Look for a guard the first pass missed: a unique index, a check constraint, a state machine library, a serializer, a database trigger, a feature flag, or a caller that never writes the bad combination.
- Try to construct the claimed path. If the path needs a write the code never performs, the finding is disproven.

Evidence to record: the path, the missing enforcement, and why the attempted disproof failed.

## In the report

- Verified findings, ranked by damage. For each: intended rule, allowed states, where it is enforced, reachable path, smallest proposed fix, and the evidence that survived.
