# Data Visualization & Dashboards — Nuance & Craft Levers

Use this file to turn a vague chart/dashboard complaint into the 2–4 real craft levers behind it. SKILL.md says when to fix, build or ask. Treat chart choices as tradeoffs about the comparison the reader needs to make.

## Vague Ask → Concrete Craft Options

### "too busy / cluttered"
- **Removing chartjunk (gridlines, borders, 3D)** — drop chart borders, heavy gridlines, backgrounds, 3D effects, and redundant legends; ink that doesn't carry data competes with the data.
- **Direct labeling vs legend** — label lines/bars at their ends in the series color instead of a separate legend; removes back-and-forth eye travel.
- **Muted context + highlight** — render most series in gray and keep one or two in an accent color; shows the full picture without visual noise.
- **Group minor categories into "Other"** — collapse tiny slices/series so the main comparisons stay visible.
- **Fewer dashboard tiles** — keep the top row to the few KPIs that drive decisions; move the rest below or to detail views.

### "hard to read the takeaway"
- **Editorial annotation & takeaway title** — make the title the conclusion ("Churn doubled after the price change") instead of a label ("Churn by month"), and annotate the key point on the chart.
- **Visual hierarchy (muted context + 1 accent series)** — gray out comparison series and highlight the one that matters so the eye lands on the point.
- **Sort by value, not alphabet** — order bars/categories by magnitude unless there is a natural order (time, size buckets); alphabetical order hides rank.
- **Reference lines** — add a target, average, or prior-period line so values have context instead of floating.

### "looks like a default spreadsheet chart"
- **Deliberate chart type** — replace default clustered columns with the form that fits the comparison (line for trend, bar for ranking, dot/slope for change between two points).
- **Typography & number formatting** — consistent type scale, abbreviated units (1.2M), and `tabular-nums` so figures align.
- **Restrained palette** — one accent plus neutrals instead of the default rainbow of saturated series colors.
- **Aspect ratio & banking to 45°** — choose proportions so average line slopes sit near 45°; overly flat or tall charts exaggerate or hide change.

### "colors feel off / unreadable"
- **Diverging vs sequential vs categorical palettes** — sequential (light→dark) for magnitude, diverging (two hues around a neutral midpoint) for above/below a baseline, categorical (distinct hues) for groups; mixing them up misleads.
- **Colorblind-safe palettes** — avoid red/green-only distinctions; use colorblind-safe sets and add labels, shapes, or patterns as backup.
- **Limit categorical colors (~6–8)** — more categories than distinguishable hues turns a legend into a lookup puzzle; group small categories into "Other".
- **Contrast & background** — check text/mark contrast against the background, and avoid saturated colors on large areas.

### "hard to compare across groups"
- **Small multiples vs spaghetti lines** — repeat the same chart per group on shared scales instead of many overlapping lines; readable once there are more than ~4–5 series.
- **Shared scales & aligned baselines** — use identical axis ranges across panels; independent scales make groups look comparable when they aren't.
- **Slopegraph / dot plot** — for comparing two time points or groups, connected dots show change and rank more clearly than grouped bars.
- **Index to a common base** — normalize series to 100 at a start date to compare growth rates across different magnitudes.

### "hard to see the trend" / "too noisy"
- **Rolling average / smoothing** — overlay a 7- or 28-day moving average on noisy daily data; state the window so smoothing isn't mistaken for raw values.
- **Aggregate to the right grain** — show weekly or monthly totals when daily jitter hides the pattern; keep daily only if day-level swings matter.
- **Index or percent change** — plot change vs a baseline when absolute levels dwarf the movement of interest.
- **Event annotations** — mark launches, outages, or policy changes on the timeline so jumps get explained instead of looking like noise.

### "misleading" / "people read it wrong"
- **Zero-baseline honesty** — bar charts encode length, so bars must start at zero; truncated bar axes exaggerate differences (lines may use non-zero ranges if labeled).
- **Log scale vs linear with clear callout** — log scale shows multiplicative change and wide ranges; label it explicitly, since readers assume linear.
- **Area encoding (bubble size)** — scale bubble area, not radius, to the value; radius scaling squares the perceived difference.
- **Rate vs raw count** — show per-capita or per-user rates when group sizes differ; raw counts mostly show population size.

### "hard to see composition" / "where does it go"
- **Sorted horizontal bars vs pie/donut** — bars let readers compare slice sizes accurately; pies work only for a few slices and rough shares.
- **Stacked bar vs stacked area** — stacked bars compare totals and parts per category; stacked areas show composition over time, but only the bottom series has a flat baseline.
- **100% stacked** — normalize stacks to 100% to compare composition across groups of different sizes; pair with totals so magnitude isn't lost.
- **Waterfall chart** — show how a starting value becomes an ending value through additive and subtractive steps.

## High-Leverage Vocabulary Quick Reference
- **Lie factor** — ratio of the visual change shown to the actual data change; far from 1 means the chart distorts.
- **Encoding hierarchy** — choose encodings by accuracy: position > length > angle/slope > area > color/volume.
- **Aligned decimals & consistent precision** — fixed-width figures and consistent decimal places so columns of numbers line up.
- **Sparklines** — tiny inline trend charts in tables or KPI tiles; add trend without axes or labels.
- **Pre-attentive attributes** — position, length, color, and size are perceived before conscious reading; position/length are judged most accurately.
- **Data-ink ratio** — share of ink devoted to data; a prompt to remove decoration.
- **Choropleth normalization** — color maps by rates per capita, not raw counts, or large regions dominate.
- **Faceting** — splitting data into panels by a variable; the mechanism behind small multiples.
- **Uncertainty display** — error bars, confidence bands, or ranges so point estimates aren't read as exact.

## Anti-Patterns to Catch
- Truncating a bar chart's axis to "show the difference", exaggerating small gaps; lines can zoom, bars can't.
- Using a legend for many series or a rainbow categorical palette when direct labels and a muted-plus-accent scheme would read faster.
- Plotting 8+ overlapping lines as a spaghetti chart instead of small multiples or highlighting one series.
- Labeling charts with topic titles ("Revenue by Region") instead of the takeaway, leaving the reader to find the point.
- Using a sequential palette for above/below-target data, or red/green alone, instead of a diverging, colorblind-safe palette.
