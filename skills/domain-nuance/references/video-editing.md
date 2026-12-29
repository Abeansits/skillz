# Video Editing & Motion — Nuance & Craft Levers

Use this file to turn a vague edit request into the 2–4 real craft levers behind it. SKILL.md says when to fix, build or ask. Timings are starting points at typical frame rates (e.g. 12 frames ≈ 0.5 s at 24 fps, 0.4 s at 30 fps).

## Vague Ask → Concrete Craft Options

### "I watched the whole thing and it made no sense" / "why would they do that?"
- **Cause and effect** — Retell the beats using “because” and “so.” Find the first link you had to invent. Restore the action, sound or line that supplies it. For a mechanism, show the part that makes the next part move.
- **Motivation and stakes** — What does the character want right now, and what could they lose? If an easier choice seems obvious, show what rules it out while the decision is still open.
- **Point of view** — Track what the audience knows separately from what each character knows. A cutaway can show us a fire downstairs. Let the alarm reach the upstairs bedroom before the sleeper bolts upright.

### "the ending falls flat" / "the twist feels random"
- **Setup and payoff** — Work backward from the last beat. Which earlier detail gives it meaning? Let us notice that detail once in ordinary use so we can recognize what changed.
- **Reveal timing** — Check picture, sound and captions together. A caption can spoil a joke before the speaker gets there. Split the line so the punchline appears as it’s spoken, then replay through the reaction.
- **Consequence** — Give the outcome a visible or audible beat. If a red light meant “on air,” leaving it lit during a private confession suggests the audience heard everything. Keep the light on if that’s the twist.

**Story check** — Try the rough cut or timed boards before polishing. When a fresh viewer is available, ask “What happened, and why?” before sharing the intended ending. Compare their retelling with the clues in the cut. Preserve deliberate mystery. Fix any missing link the viewer needs to understand the payoff.

### "make the transition smoother"
- **J-cut** — the next clip's audio starts before its picture; the ear leads the eye, so the scene change feels natural.
- **L-cut** — the current clip's audio continues over the next clip's picture; keeps a speaker's voice flowing across a visual change.
- **Cross-dissolve** — the two shots overlap and blend for a set duration; signals passage of time or a softer mood, can look dated if overused.
- **Match cut** — cut between shots that share shape, motion, or composition (e.g. a spinning wheel to a spinning record); feels seamless because the eye tracks continuity.
- **Keyframe easing (ease-in/ease-out, cubic-bezier)** — for animated moves (zooms, pans, text), replace linear motion with acceleration/deceleration; linear moves start and stop abruptly.
- **Speed ramp** — gradually speed up or slow down across a cut to carry motion through it.

### "tighten the pacing" / "too long" / "drags"
- **Enter late, leave early** — cut the throat-clearing setup before the point and the trailing wind-down after it; removes dead time without changing what is said.
- **Jump cut** — remove pauses, "ums", and dead air within a continuous shot; fast and punchy, but visibly jumps unless hidden.
- **Punch-in zoom** — cut to a slightly tighter crop (e.g. 110–130%) of the same shot to hide a jump cut and add emphasis.
- **Trim heads and tails** — cut the start/end handles of each clip where action hasn't begun or has ended.
- **Cut on action** — cut mid-movement so motion masks the edit.

### "feels dead" / "amateur" / "boring"
- **B-roll** — cutaway footage illustrating what's being said; covers edits and adds visual interest over talking-head A-roll.
- **A-roll focus** — the main speaker/story footage; if A-roll delivery is weak, no amount of B-roll fixes it.
- **Pattern interrupt** — a change (angle, zoom, text, sound, graphic) every few seconds to reset attention.
- **Lower thirds / kinetic text** — on-screen labels and animated captions that add structure and keep sound-off viewers engaged.
- **Sound design layer** — whooshes, hits, and ambience under cuts; silence makes edits feel flat.

### "audio feels jarring" / "sound is off"
- **Room tone** — recorded silence of the location, laid under gaps so cuts don't drop to digital silence.
- **Audio crossfades** — short fades (a few frames) at audio edit points to remove clicks and pops.
- **Audio ducking / sidechain compression** — automatically lowers music when speech plays; fixes music fighting the voice.
- **Foley** — recorded everyday sounds (footsteps, cloth, handling objects) added to make visuals feel physical.
- **Loudness normalization (-14 LUFS integrated for most streaming)** — sets consistent perceived loudness; true peak kept around -1 dBTP to avoid clipping.

### "looks washed out" / "dull" / "colors are off"
- **Color correction** — fix exposure, white balance, and contrast so shots look natural and match each other.
- **Color grading** — creative look on top of correction (mood, palette, contrast curve).
- **LUT (look-up table)** — a preset color transform; fast, but needs correct input color space and often reduced intensity.
- **Shot matching** — align exposure and color between angles so cuts don't visibly shift.
- **Saturation / vibrance & contrast curve** — washed-out usually means lifted blacks or low contrast; dull can also be flat lighting, not just grade.

### "needs more energy" / "make it pop"
- **Cold open / hook** — open with the most compelling moment in the first seconds before context.
- **Faster cutting rhythm** — shorter shot durations synced to music beats.
- **Punch-in zooms and whip pans** — quick reframes or motion-blurred pans that inject momentum.
- **Speed ramps** — slow-down on impact, speed-up through filler.
- **Music and SFX hits on cuts** — audio accents make visual cuts feel harder.

### "motion graphics / captions feel cheap"
- **Consistent easing curves with subtle settle** — use the same ease-out family everywhere, with a slight overshoot/settle on entrances; mismatched or linear motion reads as amateur.
- **Platform safe margins** — keep captions and graphics clear of platform UI zones (especially in 9:16 vertical); covered text looks careless.
- **Typographic hierarchy** — one or two fonts, clear size/weight contrast between headline, caption, and label; uniform styling makes everything compete.
- **Matched black levels / subtle grain** — match graphics' blacks to the footage and add light grain so overlays sit in the image instead of looking pasted on.

## High-Leverage Vocabulary Quick Reference
- **Stringout / assembly cut** — all usable selects laid out in story order before trimming; the workflow stage where pacing problems show.
- **Rough cut vs fine cut** — structure locked loosely first, then precise timing and polish.
- **Ripple edit / rolling edit** — ripple trims and shifts everything after; rolling moves the cut point between two clips.
- **Continuity editing** — keeping screen direction, eyelines, and positions consistent across cuts (180-degree rule).
- **Ease-out vs ease-in** — ease-out starts fast and settles (good for entrances); ease-in starts slow (good for exits).
- **Hold frames** — letting a shot rest; too many cuts with no holds feels frantic.
- **Noise reduction / de-reverb** — clean dialogue; overuse makes voices sound watery.
- **Compressor** — evens out loud and quiet speech.
- **Waveform / vectorscope** — scopes for checking exposure and color accurately instead of trusting the monitor.
- **Audio limiter** — prevents peaks from clipping after compression and normalization.

## Anti-Patterns to Catch
- Adding dissolves or flashy transitions to "smooth" a cut when the problem is audio: a J-cut/L-cut or audio crossfade usually fixes it without visible transition effects.
- Using linear keyframes for zooms and moves, which makes motion start and stop abruptly.
- Jump-cutting every pause so speech feels breathless, or leaving no room tone so gaps drop to silence.
- Applying a LUT as a fix for exposure/white-balance problems, or stacking LUTs, instead of correcting first and grading second.
- Normalizing each clip's peak instead of loudness, leaving perceived volume uneven across the edit.
