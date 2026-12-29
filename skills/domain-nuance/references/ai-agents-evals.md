# AI Agents, Evals & Prompt Systems — Nuance & Craft Levers

Use this file to turn a vague agent-quality/speed/cost request into the 2–4 real craft levers behind it. SKILL.md says when to fix, build or ask. Push toward measuring before changing: most "make it smarter" asks need an eval before a fix.

## Vague Ask → Concrete Craft Options

### "make the agent smarter" / "stop hallucinating"
- **Verification pass (deterministic check or critic step)** — check the output before returning it with a deterministic check (schema, tests, execution, citation lookup) or a critic step that must approve or send it back.
- **Grounding / retrieval** — give the model the source facts (docs, DB rows, search) and require citations; reduces invented answers.
- **Abstention** — explicitly allow "I don't know / need more info" and reward it in evals; discourages confident guesses.
- **Context engineering** — improve what goes into context (relevant, current, well-structured) before switching models; noise and stale context cause many failures.
- **Decomposition** — split a long task into smaller steps with checks between them; reduces compounding errors.
- **Stronger model or more reasoning effort** — sometimes the right lever, but costs latency and money; compare against eval gains.

### "too slow"
- **TTFT vs decode tok/s** — time to first token is driven by prompt processing/queueing; decode speed governs how fast output streams. Long prompts hurt TTFT most.
- **Prompt caching & prefix stability** — keep the prompt prefix identical across calls (static system prompt/tools first, dynamic content last) so cached prefixes skip reprocessing.
- **Smaller/faster model for easy steps** — route classification, extraction, or formatting to a cheaper model.
- **Streaming + progressive UI** — show partial output early to cut perceived latency.
- **Parallel tool calls** — run independent tool calls concurrently instead of sequentially.
- **Cutting agent round-trips** — merge sequential lookup tools into one call and pre-fetch context you already know will be needed; each avoided model→tool→model loop saves a full round trip.

### "too expensive"
- **Prompt caching** — cached input tokens are typically billed at a discount; stable prefixes maximize hits.
- **Context trimming / progressive disclosure** — load only relevant instructions, tools, and documents instead of everything every call.
- **Model routing / cascades** — cheap model first, escalate to a stronger one on low confidence or failure.
- **Batch APIs** — offline jobs at discounted rates when latency doesn't matter.
- **Output length control** — concise output formats; output tokens are usually pricier than input.

### "keeps messing up tool calls"
- **Tool schema strictness** — precise JSON schemas, enums, required fields, and descriptions of when to use each tool; strict/structured modes constrain arguments.
- **Error-as-feedback** — return actionable error messages (what's wrong, what valid input looks like) so the model can self-correct on retry.
- **Fewer, well-named tools** — overlapping or many similar tools increase wrong-tool selection; consolidate or namespace.
- **Structured outputs / constrained decoding** — force outputs to match a schema, eliminating parse failures.
- **Bounded retry loops & escalation budgets** — cap retries (e.g. 2–3) and escalate to a human or fallback instead of looping forever.
- **Tool result shaping** — return concise, relevant results; huge raw dumps degrade later reasoning.

### "how do we know if it's better?"
- **Golden eval set + regression suite** — rerun the same tasks after each change and compare.
- **Deterministic graders** — exact match, schema checks, unit tests, execution results; cheap and reliable where applicable.
- **LLM-as-judge (calibrated)** — use a model to grade open-ended outputs, but check agreement against human labels and control for position/verbosity bias.
- **pass@k vs pass^k** — pass@k: at least one of k attempts succeeds (capability); pass^k: all k attempts succeed (consistency/reliability). Agents in production need pass^k.
- **Trajectory evaluation** — grade the steps/tool calls taken, not just the final answer.
- **Online signals** — user acceptance, edits, retries, and escalations after launch.

### "it loses track" / "forgets" / retrieval is bad
- **Chunking strategy** — chunk by structure (sections, functions) with overlap; too small loses context, too large dilutes relevance.
- **Hybrid search (BM25 + dense)** — keyword matching catches exact terms/IDs; dense embeddings catch meaning; combine scores.
- **Reranking** — a cross-encoder or LLM reorders top candidates for precision.
- **Memory / summarization** — compress long histories into structured notes; watch for lost details.
- **Context rot** — quality can degrade as context grows; keep context focused.

### "works sometimes" / "flaky / inconsistent"
- **Move brittle prompt rules into deterministic code / state machines** — enforce ordering, required steps, and invariants in code rather than hoping the prompt is followed every run.
- **Structured outputs** — constrain responses to a schema so format and field drift stop causing intermittent failures.
- **Bounded retries + error-as-feedback** — cap retries and return actionable errors (what failed, what valid looks like) so the agent can self-correct instead of looping or giving up.
- **Measure `pass^k` over N trials** — run each task several times and count tasks where all k runs succeed; a single lucky pass hides flakiness.

### "agent picks the wrong tool" / "MCP bloat"
- **Trim tool descriptions (≤250 chars) + move manuals to MCP resources/skills** — keep each description to what the tool does and when to use it; long usage guides belong in loadable resources or skills.
- **Scope `tools/list` by role/mode** — expose only the tools relevant to the current role or mode, so the model chooses among fewer candidates.
- **Merge overlapping sibling tools** — combine near-duplicate tools into one with a mode/parameter; siblings with similar names cause misselection.
- **Strict schema rejection** — reject unknown or invalid arguments with a clear error instead of silently stripping unknown keys, so mistakes surface and get corrected.

## High-Leverage Vocabulary Quick Reference
- **Few-shot examples** — demonstrations in prompt; strong for format, can bias content.
- **Chain-of-thought / reasoning budget** — more thinking improves hard tasks at latency/cost.
- **Planner–executor** — separate planning from execution steps.
- **Human-in-the-loop** — approval gates for risky actions.
- **Prompt injection** — untrusted content instructing the model; treat tool/web outputs as data.
- **Least privilege for tools** — give agents only the permissions a task needs.
- **Temperature / sampling** — lower for deterministic tasks; affects eval variance.
- **Recall@k / precision@k / MRR / nDCG** — retrieval quality metrics.
- **Faithfulness / groundedness** — whether answers are supported by retrieved sources.
- **Overfitting to evals** — tuning to the eval set rather than real tasks; keep a held-out set.

## Anti-Patterns to Catch
- Changing prompts or models for "smarter" without a golden eval set first (a fixed set of real tasks with known-good outcomes), then judging by a few anecdotes.
- Using an uncalibrated LLM-as-judge as the only measure, or reporting pass@k when reliability (pass^k) matters.
- Adding more instructions/tools to fix failures when the context is already bloated or contradictory; trim and structure instead.
- Letting agents retry indefinitely on tool errors instead of returning actionable errors with bounded retries and escalation.
- Breaking prompt caching by putting timestamps, request IDs, or shuffled tool lists at the start of the prompt.
