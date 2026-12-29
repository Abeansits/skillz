# Frontend UI & Interaction Polish — Nuance & Craft Levers

Use this file to turn a vague UI complaint into the 2–4 real craft levers behind it. SKILL.md says when to fix, build or ask. Durations are starting points: small UI transitions often land around 120–250 ms; large surfaces (modals, drawers) around 250–400 ms.

## Vague Ask → Concrete Craft Options

### "make it smoother" (animation / motion)
- **Easing curve (ease-out vs linear)** — ease-out starts fast and settles gently, which reads as responsive; linear looks mechanical.
- **Spring physics (stiffness/damping)** — motion driven by a spring instead of a fixed duration; interruptible and natural for drags, sheets, toggles. Higher stiffness = snappier, lower damping = more bounce.
- **Duration & distance** — longer moves need slightly longer durations; too long feels sluggish, too short feels like a jump.
- **Transform/opacity-only animation** — animate transform and opacity (GPU-composited) rather than width/height/top/left, which trigger layout and cause jank.
- **Shared-element / layout animation** — the same element morphs between positions/sizes across states, preserving continuity.

### "feels slow" / "laggy"
- **Optimistic UI** — show the result immediately and reconcile with the server later; removes the wait, needs rollback on failure.
- **Perceived latency thresholds** — under ~100 ms feels instant; ~1 s keeps flow; beyond that, show progress. Tune feedback to the actual delay.
- **Skeleton vs shimmer vs spinner** — skeletons preview layout for content loads; shimmer signals activity; spinners suit short, unknown waits. Skeletons reduce the sense of waiting for page/list loads.
- **Debounce / throttle tuning** — search-as-you-type delays; too long feels laggy, too short spams requests.
- **Prefetching** — load the likely next view on hover/focus/viewport so navigation is instant.

### "looks cluttered" / "too much going on"
- **Progressive disclosure** — show essentials first, reveal advanced options on demand; reduces first-glance load.
- **Visual hierarchy (size/weight/contrast)** — make the primary action and key info clearly dominant; clutter often means everything competes equally.
- **Spacing rhythm** — consistent spacing scale (e.g. 4/8 px multiples) and grouping related items; uneven gaps read as messy.
- **Alignment & grid** — align to a shared grid; stray offsets create visual noise.
- **Information scent** — labels and links that clearly signal what's behind them, so users don't scan everything.

### "feels clunky" / "unresponsive"
- **Immediate press feedback** — visual/haptic response on pointer-down, not only after the action completes.
- **Micro-interactions** — small state animations (toggle, checkbox, copy confirmation) that confirm an action happened.
- **Hit-target sizing** — touch targets around 44x44 px (iOS HIG) or 48x48 dp (Material); small targets cause misses that feel clunky.
- **Empty / loading / error states** — every async view needs all three; missing ones cause blank screens or silent failures.
- **Focus management** — move focus sensibly after actions (e.g. into an opened dialog, back on close).
- **Undo instead of confirm modals** — do the reversible action immediately and offer undo; confirm dialogs interrupt flow and make routine actions feel clunky. Keep confirmations for destructive ones.

### "looks generic" / "off" / "cheap"
- **Typography scale & pairing** — consistent type scale, line height, and measure (line length); mismatched sizes look unpolished.
- **Color system & contrast** — restrained palette with semantic colors; check WCAG contrast (4.5:1 for normal text).
- **Elevation & depth** — subtle shadows/borders to separate layers; heavy shadows look dated.
- **Icon consistency** — one icon family, stroke weight, and size grid.
- **Density** — compact vs comfortable spacing matched to the product's use (dashboards vs marketing).
- **Optical alignment & `tabular-nums`** — align icons, labels, and shapes by eye rather than strict boxes; use tabular (fixed-width) figures so numbers in tables and counters don't jitter.
- **Complete interactive states** — every control needs hover, active/pressed, focus, and disabled states; missing states make a UI feel unfinished.

### "things jump around" / "layout shifts"
- **Layout shift (CLS)** — reserve space for images, ads, and async content with fixed dimensions/aspect-ratio.
- **Font loading** — use font-display and fallback metric matching to avoid text reflow.
- **Stable scrollbars / overlay positioning** — avoid content reflow when scrollbars or banners appear.

## High-Leverage Vocabulary Quick Reference
- **Focus ring / focus-visible** — visible keyboard focus indicator; never remove without a replacement.
- **Reduced motion (prefers-reduced-motion)** — respect users who disable animation; provide fades instead of large movement.
- **Stagger** — offset start times of list items entering; small delays add polish, long ones feel slow.
- **Exit animations** — elements leaving should animate too; abrupt removals feel broken.
- **Interruptible animations** — new input retargets motion mid-flight instead of waiting.
- **Hover intent** — delay before hover menus open to avoid accidental triggers.
- **Scroll anchoring** — keeps content stable when items load above the viewport.
- **Virtualization** — render only visible rows in long lists.
- **Inline validation** — validate fields at the right moment (on blur, not every keystroke) with specific error text.
- **Touch vs hover affordances** — hover-only cues disappear on touch devices; provide visible or tap-based alternatives.

## Anti-Patterns to Catch
- Adding longer or bouncier animations to "make it smoother" when the real issue is latency or layout shift; animation can make a slow UI feel slower.
- Using spinners for content loads where a skeleton would preserve layout and reduce perceived wait.
- Animating layout properties (width, height, top) causing jank, or ignoring prefers-reduced-motion.
- Removing focus outlines for aesthetics, breaking keyboard accessibility.
- Fixing "cluttered" by shrinking everything instead of establishing hierarchy and progressive disclosure.
