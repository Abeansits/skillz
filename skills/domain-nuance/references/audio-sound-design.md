# Audio & Sound Design — Nuance & Craft Levers

Use this file to turn a vague mix/clarity/impact complaint into the 2–4 real craft levers behind it. SKILL.md says when to fix, build or ask. Frequencies and levels are starting points to tune by ear and meter, not rules.

## Vague Ask → Concrete Craft Options

### "sounds muddy / boxy"
- **High-pass filter / mud cut (200–400 Hz)** — roll off low end on sources that don't need it (voice, guitars, SFX) and cut buildup around 200–400 Hz; too aggressive thins the mix.
- **Subtractive EQ on competing tracks** — carve space in the masking tracks instead of boosting the one you want to hear; boosting everything just raises the mud.
- **Reverb return EQ (high-pass the send/return)** — reverb tails carrying low-mids smear the mix; filter the return rather than shortening the reverb blindly.
- **Low-mid buildup from layering** — several sources with energy in the same 150–500 Hz band stack into mud; thin or high-pass the supporting layers.

### "voice gets buried / hard to hear"
- **Sidechain ducking** — music/ambience automatically drops (often ~3–8 dB) while speech plays; fixes music fighting the voice without permanently lowering the bed.
- **Presence boost (2–5 kHz) + mud cut on the voice** — lift the consonant range that carries intelligibility and clear low-mids so the voice cuts through without getting louder.
- **Dynamic EQ on the music bed** — dip only the 1–4 kHz range of the music when the voice is present; preserves music energy while freeing the voice band.
- **De-essing** — tame harsh 5–9 kHz sibilance first, so presence boosts and compression don't make "s" sounds stab.

### "feels flat / lifeless"
- **Layering (sub / body / air)** — build impacts and textures from a low sub layer, a mid body, and a high air/transient layer; single-layer sounds read as thin and synthetic.
- **Transient shaping** — raise attack for punch and snap, or raise sustain for weight and room; controls perceived impact without changing overall level.
- **Stereo width / Haas effect** — widen pads, ambience, and effects (Haas: a ~10–30 ms delay on one side); keep low end and lead elements centered, and check mono compatibility.
- **Parallel compression** — blend a heavily compressed copy under the dry signal to add density and energy while keeping transients.

### "too harsh / piercing"
- **Dynamic EQ vs multiband compression** — dynamic EQ dips a narrow harsh band (often 2–6 kHz) only when it spikes; multiband compresses a wider band whenever it crosses threshold. Dynamic EQ is more transparent for occasional harshness.
- **Resonance hunting** — sweep a narrow boost to find the offending peak, then cut it narrowly instead of dulling the whole top end.
- **De-essing** — for sibilant vocals and bright cymbals/hi-hats; set the range so it catches esses without lisping.
- **Saturation vs hard clipping** — gentle saturation rounds harsh peaks with harmonics; clipping adds more harshness.

### "sfx feel disconnected / fake"
- **Early reflections vs tail reverb** — early reflections place a sound in the same room as the picture; a long tail alone pushes it back and blurs it. Match reflections to the space shown.
- **Spatial panning & distance attenuation** — pan to on-screen position and roll off highs and level with distance (air absorption); centered, full-bright SFX sound pasted on.
- **Foley sync & perspective** — footsteps, cloth, and handling recorded or matched to the action's timing and mic distance; late or close-miked foley in a wide shot breaks believability.
- **Layering (sub / body / air)** — real impacts have weight, midrange body, and high detail; one dry sample often sounds like a beep.

### "volume jumps around"
- **Loudness normalization (-14 LUFS vs -16 LUFS) + true-peak limiting** — match integrated loudness to the platform target (about -14 LUFS for most music/video streaming, about -16 LUFS for stereo podcasts) and cap true peak around -1 dBTP to survive lossy encoding.
- **Compression on dialogue** — even out loud and quiet phrases with moderate ratio and makeup gain; over-compression pumps and flattens delivery.
- **Clip gain / level automation** — ride uneven lines or sections by hand before compression so the compressor isn't doing all the work.
- **Loudness matching across clips** — match segments by integrated loudness, not peak; peak-matched clips can still sound uneven.

### "sounds thin / weak" / "no weight"
- **Low-shelf / sub layer (60–120 Hz)** — add or restore low-end weight with a gentle shelf or a dedicated sub layer; too much low end turns muddy on small speakers.
- **Body layer (150–400 Hz)** — the mid-low body makes impacts feel solid; a sound with only highs and sub reads as hollow. Balance against mud cuts.
- **Sustain & decay length** — short decays make hits feel small; lengthen the tail or add room tone/reverb body for weight.
- **Parallel saturation** — blend in a saturated copy to add harmonics, so the low end is still perceived on phones and laptops.

### "sounds boxy in the room" / "echoey" / "sounds like a bathroom"
- **De-reverb / spectral cleanup** — reduce room reflections in the recording; heavy settings leave watery, phasey artifacts, so use modest amounts.
- **Close-mic technique / source distance** — most room problems come from recording too far from the source; re-recording close often beats processing.
- **Gate / expander between phrases** — lower room tone and reverb tails in gaps; aggressive settings chop word endings.
- **Absorption vs processing** — soft furnishings or acoustic panels cut reflections at the source; processing is a partial fix for a bad room.

## High-Leverage Vocabulary Quick Reference
- **Gain staging** — keep levels healthy at each stage; clipping or noise introduced early carries through the chain.
- **Masking** — one sound hides another in the same frequency range; the root of many "can't hear it" complaints.
- **Attack / release** — compressor timing; fast attack tames peaks, slow attack lets transients punch through.
- **Pre-delay** — gap between dry sound and reverb onset; keeps sources clear and upfront.
- **Mid/side processing** — process center and sides separately; widen sides or clean the center without touching the other.
- **Mono compatibility** — check the mix summed to mono; phase-heavy widening can cancel elements.
- **Headroom** — level margin below clipping before mastering; crowded mixes with no headroom force harsh limiting.
- **Bus / group processing** — process related tracks together (dialogue bus, SFX bus) for cohesion and faster balance changes.
- **Noise floor** — background hiss/hum level; aggressive expansion or gain boosts expose it.

## Anti-Patterns to Catch
- Fixing "muddy" by boosting highs or turning things up, which adds harshness or loudness without clearing the low-mid buildup.
- Making a buried voice louder instead of ducking or carving the competing music bed.
- Widening everything with Haas or stereo effects, including bass and lead elements, so the mix collapses or sounds hollow in mono.
- Normalizing by peak instead of integrated loudness, leaving perceived volume uneven across clips or episodes.
- Adding a long reverb tail to "place" a sound when early reflections and distance filtering are what tie it to the scene.
