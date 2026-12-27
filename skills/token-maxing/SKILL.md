---
name: token-maxing
description: >-
  Use this when you have spare coding-agent subscription quota (a reset, a 2x
  window, or unused limits) and want high-leverage codebase, CI, test, or
  agent-tooling improvements. For measuring where a fleet's tokens go, use
  token-budget instead.
---
# Token maxing

Burn spare coding-agent subscription quota on work that makes the next agent run faster, cheaper, or more reliable. Unused limit at reset is gone. Spend it on ranked, reviewable wins.

Adapted from Theo's Dec 24–26, 2026 prompts: Claude reset thread https://x.com/theo/status/2136193752117252340, video post https://x.com/theo/status/2136186618751193346, Codex reset post https://x.com/theo/status/2136636796620476845.

These playbooks work in Cursor, Codex, Claude Code, Antigravity, or any other coding-agent harness. Use the active harness's own threads, subagents, and worktrees.

## When to use

Use this skill when the user has spare coding-agent subscription quota and wants to spend it on high-leverage work: agent history retention, compute, tool calls, runtime, evals, slop, cost, open PRs/issues, tests, or CI.

Skip it when the user wants a token-spend audit (`token-budget`), a single known refactor (`refactor`), a long architectural cleanup (`codebase-entropy-reduction`), or a read-only correctness audit (`implicit-states`, `retries-and-races`, `half-finished-work`, `deploy-safety`, `silent-failures`, `multiple-sources-of-truth`).

## Guardrails

- Open PRs and report findings. Merge, auto-merge, or close PRs/issues only after the user explicitly approves.
- Playbook 6 is report-only. Change no code during the slop audit.
- Playbook 8: show totals, 20 examples, and 3 sample comments, then wait for approval before closing anything.
- Anything that touches billing, auth, migrations, deleting data, or production config waits for the user.
- Stay inside this machine's RAM and CPU. Cap parallel agents so the machine stays usable.
- Measure before you propose. Rank PRs by size of win and risk (high, medium, low). Put the required label at the top of each PR description: `COMPUTE WINS`, `TOOL CALL WINS`, `10WH (10x Win Hunt)`, or `CI Win`.
- Work in isolated branches or worktrees. One win per PR unless the playbook asks for a single purge PR.
- Redact secrets, emails, and personal transcript content from reports.

## How to run

1. Confirm the repo, the remaining quota window, whether the user already picked playbooks, and what agent history, CI logs, and other machines you can actually reach. If a source is missing, say so and do not invent numbers.
2. If they did not pick, show the menu. Recommend starting with playbooks 1 and 2, then let them choose one or more of the rest.
3. Run the chosen playbooks. Parallelize independent hunts. Keep a running rank of PRs.
4. Stop when the quota window ends, two hunt rounds find nothing worth shipping, or the user says stop.
5. Hand back: PRs opened, ranked by win size and risk; findings that need a decision; anything you could not measure.

## Menu

Recommended order: **1**, then **2**, then pick from the rest. Playbook 1 makes later history audits possible. Playbook 2 frees CPU and RAM so later hunts can run in parallel.

| # | Playbook | Default output | Source |
| --- | --- | --- | --- |
| 1 | Preserve 6+ months of agent history | Config changes on reachable machines; report the rest | https://x.com/theo/status/2136193754206015597 |
| 2 | Fix compute bottlenecks | PRs labeled `COMPUTE WINS` | https://x.com/theo/status/2136193755938222190 |
| 3 | Speed up slow tool calls | PRs labeled `TOOL CALL WINS` | https://x.com/theo/status/2136193757372686745 |
| 4 | 10x Win Hunt | PRs labeled `10WH (10x Win Hunt)` | https://x.com/theo/status/2136193758953976207 |
| 5 | Turn history into evals | Eval harness, then score climb | https://x.com/theo/status/2136193760891724100 |
| 6 | Slop audit | Report only, no code changes | https://x.com/theo/status/2136193762397438207 |
| 7 | Save money and improve app perf | One small PR per surviving win | https://x.com/theo/status/2136193763924226372 |
| 8 | Clean up useless PRs and issues | Close plan, then close after approval | https://x.com/theo/status/2136193765660610755 |
| 9 | Kill useless unit tests | One PR with before/after numbers | https://x.com/theo/status/2136193767246094538 |
| 10 | Make CI faster and cheaper | PRs labeled `CI Win` | https://x.com/theo/status/2136193768747589704 |

## 1. Preserve 6+ months of agent history

Source: https://x.com/theo/status/2136193754206015597

Go through the agent configs on every machine this harness can reach for whatever coding agents are installed (Cursor, Claude Code, Codex, Antigravity, and any others). Make sure they all preserve history for at least 6 months. If a machine is out of reach, list the per-machine config edits for the user to apply.

## 2. Fix compute bottlenecks so agents can do more in parallel

Source: https://x.com/theo/status/2136193755938222190

Label: `COMPUTE WINS`

Audit history from coding agents in this codebase and find places where work was bottlenecked by CPU, RAM, and compute availability. Optimize the codebase and workflows to use less compute. Open PRs for the wins you find, and rank them by size of win and level of risk (high, medium, and low). Label them all `COMPUTE WINS` at the top of the description.

## 3. Improve tooling for your agents

Source: https://x.com/theo/status/2136193757372686745

Label: `TOOL CALL WINS`

Audit history from coding agents in this codebase and find places where tool calls were slow. Measure how much time is spent waiting. Find what can be sped up by 10x. Open PRs for the wins you find, and rank them by size of win and level of risk (high, medium, and low). Label them all `TOOL CALL WINS` at the top of the description.

## 4. Make your codebase faster — 10x Win Hunt

Inspired by @tobi. Source: https://x.com/theo/status/2136193758953976207

Label: `10WH (10x Win Hunt)`

Launch a fresh top-tier reasoning agent thread or session in the active harness and have it hunt as if a hidden 10x win is in the codebase.

Give that session this brief:

```
My friend looked at this app and said there's a 10x+ performance win hiding in the runtime. Find it.

Use lots of subagents to hunt everywhere it could be: startup, rendering, network, database, memory, background work. Measure what happens today before you propose anything. No number, no theory.

When you're confident in one, give it its own agent and worktree to build the fix and measure before and after. Test the bad conditions too: huge accounts, slow networks, old devices, a dropped connection.

File PRs for the wins you find. Label all of them "10WH (10x Win Hunt)" at the top of the description.

When the PRs are made, keep a running rank of them by size of win and level of risk (high, medium and low for each).
```

Check in every 1–2 hours. If the hunt has stalled, send:

```
these are all impressive wins, but my friend said none of them are the one they found. Keep hunting. If any PRs aren't already at "low risk", tell the agent that owns them to fix the risks where possible. I want as many low risk, high win PRs as possible
```

## 5. Turn your history into evals

Source: https://x.com/theo/status/2136193760891724100

Go through the reachable agent history across the fleet. Take the failure cases that keep showing up and turn them into an eval that can improve this project's tooling. Recreate the specific failure points with the skills, tools, system prompt, and agent instructions/configs (`AGENTS.md`, `CLAUDE.md`, rules, and similar files) in a simple test environment that is easy to edit.

Confirm the eval still fails the way real usage did. Then iterate on the system prompts, skills, and tools until the score is as high as you can get it.

Run the eval directly through the user's active subscription harness so the work spends that quota. Use whatever reset window remains, and parallelize heavily.

## 6. Kill slop in your codebase — Slop Audit

Source: https://x.com/theo/status/2136193762397438207

Run a slop audit with many subagents.

1. Search the web for real examples of junk that coding agents add to codebases and turn them into a catalog: tests that can't fail, wrappers that do nothing, comments that repeat the code, "legacy" support nobody needs, handling for cases that can't happen, the same logic written three times.
2. Read every source and test file in full against that catalog. No sampling.
3. Give every finding to a second agent whose job is to prove the code is needed. Imports aren't the only callers. Check config, entry points, build scripts, dynamic loading, and anything other people install or fork.
4. Merge duplicates so each line is counted once.

Change no code. Come back with the types of slop, where they are, how many lines can go, how risky each group is, and any real bugs found along the way.

## 7. Save money and improve app perf

Source: https://x.com/theo/status/2136193763924226372

Dig through this codebase for everything that costs money or makes users wait: repeated database trips, queries that fetch more than they use, missing caches, huge payloads, noisy logs, jobs that run when nobody needs them. Check providers and bills where you can. Ask the user immediately if that information is missing.

Before any work starts, have a separate agent try to prove each idea wrong. Build only the ones that survive.

Make one small PR per win. Each gets its own subagent, before and after numbers, and someone watching it until CI is green and review comments are handled.

When ideas run out, ask a fresh subagent "how else can we trim database trips?" and go again. Stop when two rounds in a row find nothing worth shipping.

## 8. Clean up useless PRs and issues

Source: https://x.com/theo/status/2136193765660610755

Review every open issue and PR in this repo. Use workflows, with a parallel batch small enough that the machine stays up. Watch RAM and CPU.

Each reviewer reads the whole PR or issue and checks it against the current code, recent commits, and past closed items. Propose closing it if it is fixed, a duplicate, stale, out of scope, or too small to matter. Lean toward closing. Closed items can be reopened.

Leave alone anything a maintainer touched in the last 7 days.

After the user approves, recheck each item for new activity right before closing it. Leave a short reason, and say it was an automated pass that will be reopened if wrong. Stay inside GitHub rate limits. Finish with the open items the user should look at first.

## 9. Kill useless unit tests

Source: https://x.com/theo/status/2136193767246094538

Get a baseline first: total test time, CI wall time, and how often CI fails for no good reason. Run the full suite 10 times to catch flakes.

Then hunt through CI failures on real PRs and local agent use over the last 30 days. Find tests that actually caught mistakes or prevented regressions. Flag those as good tests.

Use a swarm of small, cheap agents to mark the remaining tests keep, trim, or delete. Delete tests that can't fail, repeat what the types already prove, test the framework instead of this code, or check that a removed feature is still gone.

Come back with one PR and before/after numbers. If CI wall time did not drop, find what is holding it up and fix that too.

## 10. Make your CI way faster and cheaper

Source: https://x.com/theo/status/2136193768747589704

Label: `CI Win`

Aim to make CI at least 2x faster, and try for 4x.

Find places to split work and parallelize. Study public repos that already ship multi-platform releases quickly.

If CI is still on a stock hosted runner, evaluate faster CI platforms as well.

Open PRs for the wins you find. Label each one `CI Win` at the top of the description, and state near the top:

1. The immediate improvement, for example `2m31s -> 1m54s (x% reduction)`
2. Estimated time and cost savings over 30 days
3. Risk of merging (high, medium, or low)

Rank the PRs by size of win and risk, with high win and low risk first.
