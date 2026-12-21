# 3D Game Development — Nuance & Craft Levers

Use this file to turn a vague feel/look/perf complaint into the 2–4 real craft levers behind it, then ask one clarifying question. Suggest starting numbers as defaults to tune from, not rules.

## Vague Ask → Concrete Craft Options

### "feels floaty" / "moon gravity" / "jumps hang in the air"
- **Asymmetric fall gravity** — increase gravity only on the way down for a quicker landing. The peak stays the same, but less airtime means less distance at the same horizontal speed.
- **Variable jump height** — releasing jump early cuts upward velocity; short taps vs full holds, so the player controls airtime instead of floating through one fixed arc.
- **Terminal velocity** — cap fall speed; uncapped acceleration on long falls, or a very low cap, both distort how weighty the character feels.
- **Apex hang** — ease gravity near the peak to give players more time to steer. Shorten this window if the jump seems to stall at the top. Tune air control separately.

### "controls miss inputs" / "feel unresponsive" / "I pressed jump and fell"
- **Coyote time** — lets a jump still fire ~80–120 ms after walking off a ledge; fixes "I pressed jump but fell" misses.
- **Input buffering (jump buffering)** — remembers a jump pressed ~100–150 ms before landing and fires it on touchdown; same idea for attacks/dashes.
- **Cancel windows** — when an animation can be interrupted into the next action; tight or missing cancels make attacks and dashes feel stuck.
- **Fixed timestep + render interpolation** — run physics at a fixed rate and interpolate rendering between ticks; inputs sampled on uneven or mismatched ticks feel late or dropped.

### "sluggish" / "slow to respond" (ground movement)
- **Acceleration / deceleration curves** — time to reach top speed and to stop (skid). Fast start + quick stop = tight; long ramps = weighty.
- **Turn rate / turn-in-place** — how fast facing catches up to input; instant flips feel arcade, slow turns feel heavy.
- **Air control** — fraction of ground acceleration available mid-air; more = precise platforming, less = committed jumps.
- **Animation-driven (root motion) movement** — motion comes from the clip; realistic but adds input lag unless blended with code-driven movement.

### "combat feels weak" / "hits have no impact"
- **Hitstop (hit-pause)** — freezes attacker and target for ~2–6 frames on contact (heavy hits longer); the single biggest "weight" lever.
- **Screen shake with trauma decay** — shake amplitude scales with trauma^2 (or ^3) and decays over time, so big hits punch and small ones don't rattle constantly.
- **Impact frames / VFX + hit flash** — 1–3 frames of a bright flash, slash arc, or spark at the contact point; sells contact even at low framerates.
- **Knockback & hit reaction** — target flinch/stagger distance and recovery time; bigger reactions read as stronger hits.
- **Camera impulse / FOV kick** — brief camera punch or FOV change on impact; adds force without changing damage numbers.

### "camera feels janky" / "camera is annoying"
- **Spring-arm damping** — smooth follow using damped springs (critically damped = no overshoot) instead of hard-locking to the player.
- **Look-ahead** — camera leads in the direction of movement/aim so the player sees what's coming.
- **Camera deadzone** — a region around the target where small movements don't move the camera; kills jitter from tiny inputs.
- **Collision handling** — spring arm shortens or fades geometry when walls block the view; fixes sudden camera pops.
- **Framing targets** — keep boss/coop partner in frame via group framing; fixes "I can't see the enemy".
- **Camera-relative vs character-relative input** — stick directions mapped to camera facing vs character facing; the wrong choice makes "forward" drift as the camera orbits and reads as a bad camera.
- **Radial vs axial stick deadzone** — radial measures deadzone on stick magnitude; axial applies it per axis and causes snap-to-axis movement and diagonals that feel wrong.

### "looks flat" / "plastic" / "cheap"
- **PBR roughness/metalness** — roughness variation maps break uniform shine; flat constant roughness reads as plastic.
- **Ambient occlusion (SSAO/HBAO/GTAO)** — contact shadows in crevices and where objects meet the ground; grounds objects in the scene.
- **Rim lighting / Fresnel** — edge light separating silhouettes from the background; fixes characters blending into scenery.
- **Tonemapping (ACES, AgX) + exposure** — maps HDR lighting to display range; wrong/no tonemap clips highlights or washes contrast.
- **Global illumination / baked lightmaps + probes** — indirect bounce light; without it, shadowed areas go dead black.
- **Color grading + fog** — depth fog and a grade give atmosphere and depth separation.

### "animations snap" / "look stiff" / "robotic"
- **Blend trees / blend spaces** — blend idle–walk–run (and directions) by speed/direction instead of switching clips.
- **Inertialization / inertial blending** — transition by decaying the pose difference, cheaper and smoother than long crossfades.
- **Crossfade duration & transition rules** — too short = pop, too long = mushy; interrupt rules matter for combat cancels.
- **IK foot placement** — feet plant on slopes/stairs via raycasts; fixes feet floating or sinking.
- **Look-at / aim offsets** — upper body tracks targets while legs follow movement.
- **Secondary motion** — springs on cloth, hair, weapons; adds life after the main motion stops.

### "runs slow" / "stutters" / "frame drops"
- **Draw-call batching / GPU instancing** — merge or instance repeated meshes; fixes CPU-bound scenes with many objects.
- **LODs (level of detail)** — cheaper meshes/impostors at distance; fixes GPU vertex/triangle cost.
- **Frustum / occlusion culling** — skip what the camera can't see or what's hidden; fixes overdraw and wasted draws.
- **Shader compilation hitching (PSO compilation)** — first-use shader compiles stall frames; fix with precompilation/PSO caching or warm-up, not by lowering quality.
- **Garbage collection / allocation spikes** — per-frame allocations cause periodic hitches; check frame-time spikes, not average FPS.
- **Shadow map resolution / cascade count** — shadows are often the largest GPU cost.
- **Fixed timestep + render interpolation** — mismatched physics and render ticks show up as judder/stutter even at a steady 120 FPS; check tick alignment before lowering quality.

## High-Leverage Vocabulary Quick Reference
- **Game feel / juice** — the combined feedback (animation, sound, particles, shake) that makes actions satisfying.
- **Squash and stretch** — brief deformation on landing/launch; cheap readability boost.
- **Hitbox vs hurtbox** — attack volume vs damageable volume; separate them for fair combat.
- **Active / startup / recovery frames** — attack timing phases; determine combo feel and punish windows.
- **Aim assist / magnetism** — subtle targeting help on controllers.
- **Procedural animation** — runtime-generated motion (IK, springs) layered on clips.
- **Animation events / notifies** — fire gameplay (footsteps, hit windows) from clip time.
- **Texture streaming / mipmaps** — load texture detail by distance; mipmaps prevent shimmer, streaming hitches cause stutters.
- **Frame pacing** — consistency of frame times; uneven pacing feels worse than a lower steady FPS.

## Anti-Patterns to Catch
- Assuming a jump still clears the same gaps after tuning it. Gravity, apex hang and jump release can change the arc. Coyote time can extend reach by letting players take off beyond the ledge. Replay short taps and full holds across the longest required gap at the same approach speed, then test late presses separately.
- Adding constant screen shake or hitstop to every hit — without trauma decay or per-hit scaling it becomes nauseating and masks timing.
- Fixing "stutters" by lowering graphics settings when the cause is shader compilation or GC spikes — profile frame times first and separate average FPS from 1% lows.
- Swapping animation clips with hard cuts or long crossfades instead of blend trees/inertialization, which makes transitions pop or go mushy.
- Making materials "realistic" by only changing lighting, while roughness is uniform and there is no AO or tonemapping.
