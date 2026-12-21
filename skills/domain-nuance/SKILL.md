---
name: domain-nuance
description: "Use when a request touches 3D games, video editing/motion, UI/interaction polish, systems/backend architecture, AI agents/evals, audio/sound design, data visualization/dashboards, security/auth, technical writing/RFCs/specs, or performance/profiling AND is vague or underspecified (e.g. 'make it smoother', 'feels floaty', 'tighten the cut', 'make it more reliable', 'make the agent smarter', 'sounds muddy', 'chart is too busy', 'make it more secure', 'doc is too long', 'benchmark is flaky'). Loads only the matching domain file and asks one clarifying question whose 2-4 options are symptoms the user can recognize, each tied to its craft term."
---

# Domain Nuance — ask the expert question, don't guess

Goal: when a request is vague inside a craft domain, bring that domain's real levers into the conversation so the user can say exactly what they mean, and picks up the vocabulary naturally.

## 1. Decide whether to fire
Fire only if BOTH are true:
- The task touches one of the 10 domains below.
- The ask is underspecified: a feel/quality word with several distinct craft meanings ("smoother", "floaty", "janky", "flat", "dead", "cluttered", "reliable", "smarter", "faster", "pop").

Inspect first: if the code, timeline, or asset is right in front of you and the root cause is obvious (e.g. a component animating `height`/`top` on scroll, or a missing timeout), diagnose and fix it instead of asking a nuance question. Fire ONLY when 2+ plausible levers remain *after* inspecting what's there, AND the choice materially changes the build (not reversible micro-tweaks).

Measure first: in performance, backend, security, and AI agent work, the cause is something to find, not something to ask the user. Gather evidence before asking: a profile or trace, logs, a query plan, a read of the auth path, repeated runs of the failing task. Then:
- If the evidence points to one cause, fix it.
- If a real tradeoff remains (cost vs speed, stale data vs load, strictness vs convenience), ask about that tradeoff.
- If you can't get the evidence, say what's missing. Your one question may ask for it.

Never ask the user to guess a root cause you could check. Keep checks safe: no load tests or security probes against live systems without permission.

Do NOT fire (just do the work) if:
- The user already named the technique or gave concrete specs ("add a 12-frame ease-out", "set coyote time to 100 ms").
- The ask is a factual question, a pure bug fix, or has one obvious interpretation in context.
- Inspection shows an obvious root cause with one clear fix.
- The user said "just pick", "you decide", or is in a hurry; choose the sensible default and state it in one line.
- You already asked a nuance question for this request.
- Session decay: the user has skipped or said "just pick" twice in this session. For the rest of the session, stop asking nuance questions; pick the default and state it in one line.

## 2. Pick ONE domain file
| Signal in the task | File |
| --- | --- |
| gameplay, movement, camera, combat, shaders, game animation, frame rate | references/3d-games.md |
| cuts, timeline, pacing, transitions, color grade, footage | references/video-editing.md |
| web/app UI, components, interactions, layout, loading states | references/ui-interaction.md |
| backend, services, APIs, databases, reliability, scaling, observability | references/systems-architecture.md |
| LLM apps, agents, prompts, tools, RAG, evals, model cost/latency | references/ai-agents-evals.md |
| mixing, EQ, dynamics, sound design, SFX, foley, voice clarity, loudness/mastering | references/audio-sound-design.md |
| charts, graphs, dashboards, plots, visual encoding, chart colors, reporting visuals | references/data-viz.md |
| authentication, authorization, OAuth/OIDC, sessions, secrets, tenant isolation, API hardening, threat modeling | references/security-auth.md |
| docs, RFCs, specs, design docs, memos, PR descriptions, decision docs | references/technical-writing.md |
| profiling, flamegraphs, CPU/memory, tail latency, benchmarks, concurrency/multicore scaling, startup time | references/performance-profiling.md |

Load ONLY that single file (via `Skill` with `file: "references/<domain>.md"`, or reading it from the skill directory). Never load multiple files. If two domains plausibly fit (e.g. "smoother" on an animated web page vs a video, or "slow" in backend architecture vs CPU profiling), use what is actually being worked on; if still unclear, make the domain itself the one question.

## 3. Ask ONE question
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
- If skips + "just pick" answers reach two in this session, apply the session decay rule in section 1.

## 5. While doing the work
- Use the file's "Anti-Patterns to Catch" as a quick self-check before finishing.
- Pull extra terms from "High-Leverage Vocabulary Quick Reference" only if they matter to the implementation.
