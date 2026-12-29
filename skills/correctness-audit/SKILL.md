---
name: correctness-audit
description: "Read-only hunt for hidden bugs in how a codebase handles state, retries, crashes, deploys and duplicated data. Use for 'what happens if this webhook fires twice?', 'is this safe to retry?', 'any race conditions?', 'what if we crash after charging?', 'is this migration safe to roll out or roll back?', 'would we notice if signup broke?', 'what fails silently?', 'how can this record end up in an impossible state?', 'which copy of this value wins?', or a full correctness audit. A second agent tries to disprove every finding, and no code changes until the user asks. Not for security reviews (security-audit), cleanup (refactor, codebase-entropy-reduction) or checking that a deploy is up (prove-service-live)."
---

# Correctness audit

Find the bugs that tests and happy paths miss, prove each one can really happen, and hand back a short ranked list. Change nothing until the user picks what to fix.

Adapted from Marko Marinovic's Dec 26, 2026 follow-up to Theo's token-maxing thread: https://x.com/markomarinovic/status/2136861596882231364

## 1. Pick the audit

| The worry | File |
| --- | --- |
| Records in states that should be impossible, rules nobody wrote down | [implicit-states](references/implicit-states.md) |
| Something running twice, or two things at once | [retries-and-races](references/retries-and-races.md) |
| A crash halfway through work that touches more than one system | [half-finished-work](references/half-finished-work.md) |
| Migrations and API changes while old and new code both run, or after a rollback | [deploy-safety](references/deploy-safety.md) |
| Important flows failing without anyone noticing | [silent-failures](references/silent-failures.md) |
| The same fact stored or calculated in more than one place | [multiple-sources-of-truth](references/multiple-sources-of-truth.md) |

- **A specific question:** read the one file that fits and look only at the code in question. Answer the question first.
- **One kind of audit:** read that file and cover the scope the user named, or the whole repo.
- **"Run all of them" or a full audit:** run all six, then check and report the findings together. Merge findings that share a cause. This uses many agents and tokens, so say so before you start.

## 2. Rules for every audit

- Read-only. Change no application code, tests, migrations, config or docs. Never merge, push or start fixing before the user has read the report and asked for it.
- Stay on this machine. Don't touch production systems, data or live providers.
- Cite the file and line, schema or migration for every step of the path that leads to the problem.
- Mark each finding **proven** (you traced the whole path in this repo) or **theoretical** (it depends on data, config, a provider or a caller you couldn't see).
- Leave secrets, emails and personal data out of the report.

## 3. Find

Work through "Before you start" and "What to check" in the audit's file. Split independent hunts between subagents if you can. If a source you need is missing, note it for the report.

## 4. Try to disprove every finding

Give each finding to a fresh agent that hasn't seen your reasoning. Its only job is to prove that the problem cannot happen in the real code, using the audit file's list of guards to look for. If you can't start another agent, do it yourself as a separate pass that starts from the code, not from your notes.

Drop what it disproves. Keep a finding only if the attempt fails, and record why it failed.

## 5. Report

1. What you covered and what you couldn't read.
2. Findings that survived, worst damage first unless the audit file gives another order, with the fields that file lists and the smallest fix for each.
3. Theoretical findings, marked as such, with what would settle them.
4. Dropped findings, one line each.

Then stop and ask which fixes to make.
