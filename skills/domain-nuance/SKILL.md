---
name: domain-nuance
description: "Load before acting on feedback about how something feels, looks, sounds, reads or holds up, in games, web/app UI, video, audio, charts, backend, AI agents, security, docs or performance. Covers casual reactions and open-ended asks: 'feels floaty', 'camera is laggy', 'too hard', 'make it more fun', 'looks cheap', 'do a design pass', 'make it epic', 'sounds muddy', 'tighten the cut', 'the ending makes no sense', 'chart is too busy', 'make it more reliable', 'make the agent smarter', 'doc is too long'. Gives the domain's craft terms, causes to check and mistakes to avoid, and says when to just fix it, pick good defaults or ask one question. Use it together with design, art or build skills; they don't replace it. Skip exact instructions (a named technique or value), factual questions and routine chores."
---

# Domain Nuance — bring the expert's levers, ask only when it matters

Goal: when someone reacts to how a thing feels, looks, sounds or holds up, bring that domain's real levers into the work. Fix what you can find, choose well where they left it open, and ask one good question when only they can answer. They pick up the vocabulary naturally along the way.

## 1. Choose how to respond
Load the domain file first (section 2), then look at what's there: the code, timeline, asset, page or running game. Then pick one:

- **Fix.** One cause explains the complaint, such as a component animating `height`/`top` on scroll, or a missing timeout. Fix it and name the lever in one line. No question.
- **Build.** The ask is open-ended and leaves the choices to you ("make it more fun", "do a design pass", "make it epic"). Pick the 2–4 levers that would change this thing most, say which in a line or two, and do them. If they asked for ideas, give the ideas and stop there.
- **Ask.** Two or more plausible levers remain after looking, they lead to clearly different results, and a wrong guess would waste real work. Ask one question (section 3).

Measure first in performance, backend, security and AI agent work: the cause is something to find, not something to ask the user. Gather a profile or trace, logs, a query plan, a read of the auth path, or repeated runs of the failing task. Then:
- If the evidence points to one cause, fix it.
- If a real tradeoff remains (cost vs speed, stale data vs load, strictness vs convenience), ask about that tradeoff.
- If you can't get the evidence, say what's missing. Your one question may ask for it.

Never ask the user to guess a root cause you could check. Keep checks safe: no load tests or security probes against live systems without permission.

Don't ask if:
- The user named the technique or gave specs ("add a 12-frame ease-out", "set coyote time to 100 ms"). Do that.
- The user said "just pick", "you decide", or is in a hurry. Choose the sensible default and state it in one line.
- You already asked a nuance question for this request.
- The user has skipped or said "just pick" twice this session. For the rest of the session, pick the default and state it in one line.

## 2. Pick ONE domain file
| Signal in the task | File |
| --- | --- |
| gameplay, movement, camera, combat, difficulty, fun and pacing, shaders, game animation, frame rate, multiplayer lag (2D or 3D) | references/3d-games.md |
| video storytelling, character motivation, setup and payoff, cuts, timeline, pacing, transitions, color grade, footage | references/video-editing.md |
| web/app UI, visual design, color, components, interactions, layout, loading states | references/ui-interaction.md |
| backend, services, APIs, databases, reliability, scaling, observability | references/systems-architecture.md |
| LLM apps, agents, prompts, tools, RAG, evals, model cost/latency | references/ai-agents-evals.md |
| mixing, EQ, dynamics, sound design, SFX, foley, voice clarity, loudness/mastering | references/audio-sound-design.md |
| charts, graphs, dashboards, plots, visual encoding, chart colors, reporting visuals | references/data-viz.md |
| authentication, authorization, OAuth/OIDC, sessions, secrets, tenant isolation, API hardening, threat modeling | references/security-auth.md |
| docs, RFCs, specs, design docs, memos, PR descriptions, decision docs | references/technical-writing.md |
| profiling, flamegraphs, CPU/memory, tail latency, benchmarks, concurrency/multicore scaling, startup time | references/performance-profiling.md |

Load ONLY that single file (via `Skill` with `file: "references/<domain>.md"`, or reading it from the skill directory). Never load multiple files. If two domains plausibly fit (e.g. "smoother" on an animated web page vs a video, or "slow" in backend architecture vs CPU profiling), use what is actually being worked on; if still unclear, make the domain itself the one question.

## 3. If you ask, ask ONE question
- Find the closest vague ask in the file's "Vague Ask → Concrete Craft Options".
- Turn its levers into symptoms. The files list fixes, but the user knows what they noticed, not which fix they need.
- Ask one short question with 2–4 options, each: what the user would see, hear, or feel → **term** for the fix. Someone who has never heard the term should still be able to choose. Add concrete numbers only when useful.
- If two levers fix the same symptom, offer the symptom once and choose the lever yourself.
- When the choice is a goal or tradeoff rather than a symptom, lead each option with the outcome the user would get → **term**.
- Mark the option you'd pick as the default.
- If the interface has a question card (it already offers Skip and a primary/default choice), put the options there as choices. Don't add "or say 'you pick'" prose or an extra "you pick" option.
- Only in a plain-text fallback, mark the default with "(default)" and add "or say 'you pick'".
- Don't explain the whole file, define every term, or ask follow-up questions.

Example (plain-text fallback):
> What feels rough about it?
> - The sound changes abruptly at the cut (default) → **J-cut / L-cut**: let the audio cross the cut
> - The picture change itself feels too sudden → **cross-dissolve**: blend the shots over a few frames
> - The zoom or pan starts and stops too hard → **keyframe easing**: ease the move in and out
> Or say "you pick".

## 4. After the answer
- Apply the chosen lever(s). If the user says "you pick", skips, or doesn't answer, use the default and say which one you used.
- If the user answers with their own words, map the symptom they describe to the nearest lever and proceed; don't re-ask.
- Hard cap: one nuance question per request. Never chain clarifications.
- If skips + "just pick" answers reach two in this session, apply the "don't ask" rule in section 1.

## 5. While doing the work
- If another skill also fits (frontend design, game art), use both: it shapes the look, this one supplies the levers and checks.
- Use the file's "Anti-Patterns to Catch", and its "Check Before You Call It Done" if it has one, before finishing.
- Pull extra terms from "High-Leverage Vocabulary Quick Reference" only if they matter to the implementation.
