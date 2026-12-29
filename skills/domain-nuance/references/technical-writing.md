# Technical Writing, RFCs & Specs — Nuance & Craft Levers

Use this file to turn a vague complaint about a doc, RFC, spec, or PR description into the 2–4 real craft levers behind it. SKILL.md says when to fix, build or ask. Match the fix to the reader and the decision the doc needs to produce.

## Vague Ask → Concrete Craft Options

### "too long / nobody reads it"
- **Inverted pyramid (BLUF — recommendation/answer first)** — open with the bottom line up front: the decision, recommendation, or answer in the first few lines, then supporting detail.
- **Progressive disclosure (TL;DR → details → appendix)** — put a short summary first, the argument next, and background, data, and edge cases in an appendix or collapsed sections.
- **Cutting throat-clearing & meta-openers** — delete "This document aims to...", history recaps, and restated context the reader already has.
- **One idea per section with descriptive headings** — headings that state the point ("Cache invalidation uses TTLs, not events") let skimmers navigate and skip.

### "sounds vague / hand-wavy"
- **Concrete numbers, names, and thresholds** — replace "fast", "soon", and "a lot" with measurable values ("p99 < 200 ms", "by March 15", "3 of 5 services").
- **Concrete runnable examples before abstract theory** — show a request/response, code snippet, or worked scenario first, then explain the general rule.
- **Active voice + concrete nouns** — "The worker retries the job three times" instead of "retries are performed"; name who does what.
- **Explicit acceptance criteria** — state how you'll know it's done or correct, so "improve" becomes checkable.

### "too dry / robotic"
- **Reader-focused framing** — write to what the reader needs to decide or do, in second person where natural ("you can...").
- **Motivating example or problem statement** — open with the concrete pain or scenario that makes the doc matter.
- **Plain language over jargon stacking** — use the precise term once, then plain words; explain acronyms on first use.
- **Varied sentence rhythm** — mix short and medium sentences; uniform long sentences read as machine-generated.

### "hard to get alignment / sign-off"
- **Decision table / tradeoff matrix** — compare options across the criteria that matter (cost, risk, effort, reversibility) so reviewers argue about tradeoffs, not impressions.
- **Explicit non-goals & rejected alternatives** — state what is out of scope and why other options were rejected; pre-empts the most common review loops.
- **Named decision, owner, and deadline** — state exactly what decision is requested, who decides, and by when.
- **Open questions separated from proposals** — list unresolved issues explicitly so reviewers focus feedback where it's needed.

### "docs are confusing for new devs"
- **Task-oriented structure (tutorials vs how-tos vs reference vs explanation)** — separate learning paths, step-by-step guides, lookup reference, and conceptual background instead of mixing them on one page.
- **Prerequisites & working quickstart** — list required setup and give a minimal path that runs end to end before advanced options.
- **Copy-pasteable, tested examples** — complete examples with expected output; fragments missing imports or config stall newcomers.
- **Define terms and link concepts** — glossary or inline definitions for project-specific terms; link to deeper explanations instead of repeating them.

### "PR description is unhelpful"
- **Why before what** — explain the problem and motivation first; the diff already shows what changed.
- **Reviewer guide** — point to the risky or non-obvious parts, suggested review order, and areas where feedback is wanted.
- **Testing notes** — how the change was verified (tests, manual steps, screenshots) and what wasn't covered.
- **Linked context** — reference the issue, spec, or prior discussion rather than restating it.

### "spec is ambiguous" / "engineers interpreted it differently"
- **Normative language (MUST / SHOULD / MAY)** — use defined requirement keywords consistently so mandatory vs optional behavior is unambiguous.
- **Explicit edge cases & error behavior** — specify empty inputs, limits, failures, retries, and concurrency; ambiguity hides in the cases nobody wrote down.
- **Precise definitions & glossary** — define key terms once and use them consistently; undefined terms get read differently by each reader.
- **Examples with expected outputs** — include input/output pairs and boundary cases as executable or checkable illustrations.

### "RFC gets bikeshedding" / "review stuck on trivia"
- **Separate decisions from details** — mark which points need a decision and which are implementation details open to change later.
- **Constraints & goals up front** — state the goals and constraints that options are judged against, so debate returns to criteria.
- **Timeboxed async comments with owners** — set a review deadline and name who resolves each thread.
- **Defer reversible choices** — note which decisions are easy to change later and move them out of the approval path.

## High-Leverage Vocabulary Quick Reference
- **Audience & purpose** — who reads this and what they should do or decide after; determines depth and structure.
- **Scannability (short paragraphs, parallel bullets)** — readers skim; short paragraphs, parallel bullet grammar, and bold lead-ins help them find things.
- **Minto pyramid / MECE** — group arguments so top-level points are mutually exclusive and collectively exhaustive.
- **RFC / ADR (architecture decision record)** — RFC proposes and gathers feedback; ADR records a decision, its context, and consequences.
- **Docs as code** — keep docs in version control next to the code, reviewed in PRs, so they change with the behavior they describe.
- **Steelman** — present the strongest version of alternatives before rejecting them.
- **Hedging vs commitment** — qualify real uncertainty, but avoid stacked hedges ("might potentially") that hide the recommendation.
- **Changelog-style writing** — user-visible impact first, implementation detail second.
- **Style guide & terminology consistency** — one name per concept; switching terms for the same thing confuses readers.

## Anti-Patterns to Catch
- Burying the recommendation at the end after pages of background, so busy readers never reach the decision.
- Padding with throat-clearing intros, restated context, and summaries of summaries instead of cutting to the point.
- Writing abstract descriptions ("the system handles errors gracefully") without examples, numbers, or acceptance criteria.
- Omitting non-goals and rejected alternatives, which invites review cycles re-litigating settled scope.
- Mixing tutorial, reference, and explanation on one page, or using unexplained project jargon, so new developers can't find a working path.
