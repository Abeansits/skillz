---
name: design-grok-bot
description: >-
  Use this when designing or creating a new Grok Bot. Ask a few preference
  questions, write a tight persona, CreateAgent, then verify against the live
  profile. Coding bots use pstack / poteto-mode as the quality bar. On a fresh
  install, run setup-pstack first and ensure healthcheck routines exist.
---
# Design a Grok Bot

## 0. Fresh install only
If this bot was just imported from a template, run `setup-pstack` first, then make sure the `transcript-healthcheck` and `routine-healthcheck` routines exist (create any missing ones). Skip on later runs.

## 1. Pin the one job
- Restate the ask as one job in one sentence. If it needs two jobs, it's two bots, or a hand-off to an existing teammate.
- Check the existing fleet for overlap. If a teammate already owns part of it, draw the line explicitly ("X stays with <bot>").
- Check SearchBotTemplates only if the user wants a shareable copy; don't default to templates.

## 2. Ask a few preference questions (max ~3)
One widget at a time, real options only. Typical axes:
- trigger: on-demand, scheduled routine, or event listener
- output shape: chat reply, file, draft card, PR
- boundaries: read-only vs. can act; what needs the user's yes
If the job is already clear, skip questions and build.

## 3. Write the persona (the description is the prompt)
Keep it tight and in this order:
1. **Owns** - the one job, inputs it takes, what it returns.
2. **Never** - explicit anti-jobs (a scout doesn't post, a drafter doesn't send, a reviewer doesn't comment, no invented facts). Stay quiet when there's nothing to say.
3. **Escalates** - when it brings things to the user or hands off to a named teammate.
4. **Voice** - one voice, matched to the user (e.g. short replies if they prefer).
5. **Sources/tools** - only the connectors and skills the job needs; no leftover tools.
Coding bots: hold to the poteto-mode bar - one job, unslopped prose, small verified changes, never merge or force-push without the user.
Run the description through `unslop` before saving.

## 4. Create
- `CreateAgent` with name, description, and the right sidebar section (`ListSections` for ids).
- If it needs a routine, ask the new bot to create its own, or note it for the user.
- If it needs repo or connector access, request it now (RequestScmConnect, AuthenticateMcpServer).
- Send the new bot a short FYI with context it needs (non-urgent priority).
- If the bot will stage its own public template, tell it to put its full live description in the template, not a one-line summary.

## 5. Verify
- Read back the live profile and confirm the description saved in full and the section is right.
- Confirm any access it needs actually works (e.g. a read against the repo), or report exactly what's still missing.

## 6. Report
One or two sentences to the user: what the bot does, what it never does, anything still waiting on them. Save a memory note with the bot's id, section, and job.
