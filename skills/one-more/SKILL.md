---
name: one-more
description: Find the reason a game makes someone want another turn, design a stronger playable moment, or forecast which of two builds a newcomer would replay. Use for game ideas, unclear controls, feedback, fairness, pacing, difficulty, attention, agency, blind playtesting and replay experiments. Works from a pitch, footage, a browser build or an existing game project.
---

# One More

Pick one feeling and find the decision that could produce it. For a racer's "I can take that corner faster", replay the corner. For a cozy builder's "I made that", inspect what survives after the next placement. Keep the game's personality, including deliberate silence, awkwardness or difficulty.

## Start with the smallest useful move

Read the game's rules, existing play notes and `PLAY.md` if present. Identify the audience, device, intended feeling and first interesting choice. Infer ordinary details from the build. Flag consequential assumptions. Only create [PLAY.md](references/PLAY.md) when useful for ongoing work. Honor the requested scope. For critique, return evidence and an edit to try. For implementation, make that edit in the existing engine and replay it.

These are natural-language directions to the skill. They work without a CLI.

- **pitch** — Find a game hiding in a real action. Use [idea drills](references/ideas.md) to produce competing rules, try the cheapest interaction, and throw away a weak idea early.
- **critique** — Experience an uncoached opening. Find the moment most likely to lose a player. Preserve one thing worth keeping.
- **teach** — Let a safe early action teach the rule. Test whether it transfers when the setting changes.
- **feel** — Follow one input through anticipation, contact, consequence and release. A missed input, a late animation and an unreadable outcome need different repairs.
- **rhythm** — [Follow one action to the next choice](references/rhythm.md). When the payoff settles, what might someone want to try on their own?
- **focus** — Check what competes for attention when a choice closes. Test the cue in motion, with sound off.
- **deepen** — Give a second tactic a real cost and a situation where it wins. Compare the same state under both policies.
- **tune** — Change one variable. Compare plausible first attempts, learned attempts and deliberate mistakes. Check for a strategy that makes every other choice pointless.
- **recover** — Trace a failure back to the last action that could change it. Return control and let the player try that idea quickly.
- **audit** — Try to break a gameplay promise. Use the [field guide](references/field-guide.md) for probes and targeted repairs. Report untested areas.
- **duel** — Compare two builds without revealing the author's favorite. Use the [comparison protocol](references/duel.md) before collecting results.

For research claims and transfer limits read [the evidence notes](references/research.md). The skill needs no tools of its own. If the project has a `tools/one-more/` folder, read its README for executable checks.

## Follow the moment

1. **Play before reading the answer.** Start clean and use real controls when available. Preserve the first hesitation, mistake, recovery and voluntary stopping point. Watch at normal speed before stepping frames. For footage only, state what is invisible. With source alone, name an untested hypothesis.
2. **Replay the fork.** At the same seed and state change one action. Try doing nothing, a reasonable novice move and the interesting alternative. Compare what changed in the game with what was readable on screen. Separate automation, code inspection, scripted input and actual player responses.
3. **Explain the surprise.** What might the player believe caused that result? Cite the moment, give a rival explanation and the smallest way to distinguish them. Distinguish a hard choice from an impossible reaction. For open-ended games use discovery, expression, cooperation or undo instead of imposing failure.
4. **Change the cause.** Prefer one reversible edit close to the decision. Keep art, timing and rewards constant unless one is the variable under test. Protect intentional difficulty and player freedom to stop.
5. **Play again.** Repeat the original fork and an unfamiliar one. Include a weaker attempt. Check the adjacent mechanic and supported input types. Keep a counterexample. If you cannot play, say exactly what remains unverified.

## Hand back a useful decision

Lead with the moment and its consequence. Then give one change, how to reproduce it and the result that would make you reverse it. Example from a hypothetical chase:

> The bell rings after the last safe turn. On the same bend, braking before the bell clears the fence. Braking on the bell never does. Move the bell to the crest. Keep it only if an unfamiliar rider can react and a deliberate late turn still misses.

Avoid universal fun ratings, invented reactions, or simulated children. A reviewer pick is a prediction. Only observed choices can test it. Never optimize for compulsion. Keep player data private, minimize collection and ask before involving people or sending material elsewhere.
