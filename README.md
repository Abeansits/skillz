# skillz

My prompts and agent skills, collected from all my machines.

## Layout

```
skills/<skill-name>/SKILL.md   # one folder per skill (kebab-case), plus any helper files
prompts/<prompt-name>.md       # standalone prompts
```

Each `SKILL.md` starts with YAML frontmatter:

```yaml
---
name: skill-name
description: When to use it, in one line.
---
```

## Skills

| Skill | What it does |
| --- | --- |
| [be-delusional](skills/be-delusional/SKILL.md) | Turn a modest ask into an ambitious one: aim for the version people remember, with a guardrail and an honest fallback. |
| [codebase-entropy-reduction](skills/codebase-entropy-reduction/SKILL.md) | Long-running /goal prompt that systematically refactors a codebase toward single sources of truth, deep modules, and enforced architecture. |
| [deploy-safety](skills/deploy-safety/SKILL.md) | Read-only audit of recent migrations and API changes: mixed-version deploys, rollbacks, table locks, old job payloads, and CI checks to add. Adapted from Marko Marinovic. |
| [design-grok-bot](skills/design-grok-bot/SKILL.md) | Design and create a new Grok Bot: pin one job, ask a few preferences, write the persona, then verify the live profile. |
| [domain-nuance](skills/domain-nuance/SKILL.md) | When a craft request is vague, load one matching domain file and ask one clarifying question with 2–4 symptoms to choose from, each tied to its craft term. |
| [half-finished-work](skills/half-finished-work/SKILL.md) | Read-only audit of operations that change more than one system: crash in every gap, leftover state, who notices, and how it recovers. Adapted from Marko Marinovic. |
| [hillclimb](skills/hillclimb/SKILL.md) | Improve one number step by step: freeze the measurement, change one thing, keep it or undo it, stop at a target or a cap. Adapted from pstack (MIT). |
| [implicit-states](skills/implicit-states/SKILL.md) | Read-only audit of implicit state machines and unwritten rules: intended vs allowed states, where each rule is enforced, and reachable impossible states. Adapted from Marko Marinovic. |
| [investigate](skills/investigate/SKILL.md) | Answer a question with evidence: go to the source, try to prove yourself wrong, mark how sure you are. For outside questions and for code. Adapted from pstack (MIT). |
| [mac-cleanup](skills/mac-cleanup/SKILL.md) | Guided macOS maintenance: ask which areas matter, run a read-only audit (disk, startup items, unused packages, upgrades, suspicious software), recommend ranked next steps, act only on approval. |
| [multiple-sources-of-truth](skills/multiple-sources-of-truth/SKILL.md) | Read-only audit of facts stored or calculated in more than one place: owner, copies, sync, and real disagreements first. Adapted from Marko Marinovic. |
| [one-more](skills/one-more/SKILL.md) | Game design: find the moment that makes someone want another turn, change one cause, and replay it to check. Includes a fair two-build comparison protocol. |
| [prove-it-works](skills/prove-it-works/SKILL.md) | Before saying "done", check the real result where the user will use it, and say what you saw. Adapted from pstack (MIT). |
| [prove-service-live](skills/prove-service-live/SKILL.md) | Before claiming a service is live, probe the process that should be serving — a green build is not enough. |
| [refactor](skills/refactor/SKILL.md) | Restructure code without changing what it does: pin the behavior, delete first, move in small steps, compare old and new. Adapted from pstack (MIT). |
| [retries-and-races](skills/retries-and-races/SKILL.md) | Read-only audit that assumes every request, webhook, and job runs twice at once: duplicate, overwrite, or lost writes, failing-test outlines, ranked by damage. Adapted from Marko Marinovic. |
| [routine-healthcheck](skills/routine-healthcheck/SKILL.md) | Audit a fleet's scheduled and event routines for waste (too frequent, dead, duplicate, leftover). |
| [security-audit](skills/security-audit/SKILL.md) | Source-first security review of a codebase, with a full audit workflow when one is explicitly requested. Adapted from Cloudflare's security-audit skill (MIT). |
| [silent-failures](skills/silent-failures/SKILL.md) | Read-only audit of the most important user flows: failures with no error, alert, or log, how to reproduce them, and the one alert that would catch each. Adapted from Marko Marinovic. |
| [token-budget](skills/token-budget/SKILL.md) | Measure where an agent fleet's tokens go, rank fixes, and run a repeatable before/after check. |
| [token-maxing](skills/token-maxing/SKILL.md) | Spend spare coding-agent quota on ranked codebase, CI, test, and agent-tooling wins. Ten playbooks adapted from Theo's Dec 2026 thread. |
| [transcript-healthcheck](skills/transcript-healthcheck/SKILL.md) | Scan recent bot transcripts for user friction and propose skills, bots, or routines that would remove it. |

## Use them in Claude

`refactor`, `hillclimb`, `prove-it-works` and `investigate` also come as one plugin.

- **Everywhere you use Claude:** in claude.ai, open Customize > Plugins, choose Add > Add marketplace, enter `Abeansits/skillz` and add the `skillz` plugin. Turn on "Sync automatically" to get later changes.
- **Claude Code on one machine:** `/plugin install skillz --marketplace Abeansits/skillz`

The list in `.claude-plugin/marketplace.json` picks which skills the plugin has.

## Spotlight: mac-cleanup

Ask your agent to clean up your Mac. It runs a read-only audit, then gives you a map of your disk with everything that could go drawn to scale. Tick what you don't need, copy the request, and paste it back. Nothing is deleted until you do.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/mac-cleanup-report-dark.png">
  <img src="docs/mac-cleanup-report-light.png" alt="The mac-cleanup report: a bar showing the whole disk, and below it a map where yellow plots could be deleted, pale plots are already cleared, and one plot is ticked. A bar at the bottom says 1 ticked, frees up to 38 GB.">
</picture>

It also checks startup items, unused packages, upgrades and anything that looks suspicious. [Read the skill](skills/mac-cleanup/SKILL.md). The screenshot shows example data.

## Note

This repo is public. Strip names, emails, tokens, and other personal details before committing.
