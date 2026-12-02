---
name: codebase-entropy-reduction
description: >-
  Use this when you want a long-running agent (e.g. a /goal run in Codex, Claude
  Code, or a cloud agent) to systematically refactor a whole codebase toward
  single sources of truth, deep modules, and enforced architecture without
  asking each round.
---
# Codebase entropy reduction (/goal prompt)

Source: @Khazix0918 on X, https://x.com/Khazix0918/status/2126324185626734795 (originally in Chinese; English translation below, original kept at the end). Paste the prompt as a `/goal` (or the task brief) for a long-running coding agent pointed at one repo.

## Prompt (English)

/goal Systematically reduce architectural entropy, normalize conventions, decouple modules, and govern complexity across the entire codebase, evolving it step by step into a highly regular engineering system that is very easy to understand, very easy to maintain, and suited to many agents developing in parallel.

**Core idea**

Assume today is the first day of this product, but we already know every current real requirement, business constraint, and product shape. Think about what this codebase should ideally look like, then converge toward that state through safe, incremental, verifiable refactors.

**Pursue these engineering properties**

1. **Single Source of Truth.** Every business rule, data definition, config, state, and design convention has exactly one clear, authoritative source.
2. **Canonical Implementation.** Keep only one standard implementation per meaning and responsibility. Eliminate legacy parallel implementations, duplicated logic, temporary patches, pointless compatibility layers, and multiple coexisting technical approaches. Keep compatibility only where a real caller or explicit contract requires it.
3. **Deep Modules.** Following John Ousterhout's *A Philosophy of Software Design*: hide complexity inside, expose capability through interfaces as simple and stable as possible. Reduce shallow modules, pointless pass-through layers, and abstractions that leak internals.
4. **High Cohesion, Low Coupling.** Every module has a clear responsibility, owner, and dependency direction. High cohesion inside, interaction across modules through stable contracts. Eliminate circular dependencies, implicit coupling, cross-layer access, and shared mutable state.
5. **Locality of Change.** Changing one business concept should touch one logical place whenever possible. Eliminate requirements that force synchronized edits across many unrelated files.
6. **Deletion over Accumulation.** First ask whether unnecessary complexity can be deleted. Every time a new standard implementation is introduced, find and migrate the old callers, then delete the replaced implementation once confirmed safe. Never let old and new systems coexist long-term.
7. **Enforceable Architecture.** Turn established conventions into machine-enforced constraints (type system, lint, AST checks, contract tests, CI) so future development can't reintroduce the mess that was removed.

**Process**

First understand the codebase's real business, architecture, historical decisions, module relationships, tech stack, existing tests, and production constraints.

Build a full architecture map, dependency graph, state-ownership map, duplicate-implementation inventory, technical-approach inventory, and convention-deviation inventory.

Review and govern each area one by one:
- UI components and design system
- Business logic and domain model
- API interfaces and data contracts
- State management and data flow
- Data access and caching
- Config and environment variables
- Error handling and retries
- Logging and observability
- Permissions and authentication
- Naming, directory structure, and module boundaries
- Utility functions and shared infrastructure
- Tests, build, and developer toolchain

Run this loop continuously:

Scan the whole system → find architectural entropy and convention drift → analyze real callers and dependencies → propose several refactor options → pick the one with the lowest total complexity → establish a behavior baseline and tests → complete one whole batch of migration → delete the replaced old implementation → independent review → run verification → add anti-regression constraints → record results and start the next round.

Every round must close the loop. Never just create a new abstraction, directory, or interface without migrating the existing callers.

Apply the **Deletion Test** to every layer of abstraction: if this layer were deleted, would complexity disappear, or spread to the callers? Only abstractions that truly encapsulate complexity are worth keeping.

**Acceptance criteria**
- Every core business concept has a clear authoritative implementation.
- Every core module has a clear responsibility and public interface.
- No undocumented multiple implementations of the same meaning.
- No unapproved circular dependencies between core modules.
- Business logic is reasonably decoupled from UI, storage, frameworks, and external services.
- New features can be built within clear module boundaries.
- Key established architecture conventions have automated anti-regression checks.
- All existing functionality, data compatibility, and external contracts are preserved.

Forbidden: over-abstraction, valueless directory shuffling, sacrificing readability to cut line count, and merging semantically different concepts for the sake of uniformity.

Work in an isolated Git worktree, one commit per batch of real improvement. Continuously maintain a progress file, architecture decision records, and an optimization task pool.

When something needs a product decision, a major architecture change, or a breaking migration, record it as pending confirmation and continue with other independent tasks.

Don't ask whether to continue each round. Keep going until the high-value governance tasks have all converged, the run budget is reached, or no further safe improvement exists.

## How to use
1. Point a long-running coding agent at one repo, on a fresh branch or worktree.
2. Paste the prompt above (as `/goal` where supported). Optionally add a run budget and the repo's test/CI commands.
3. Afterward, review the progress file, ADRs, and the pending-confirmation list before merging.

## Original (Chinese)

/goal 对整个代码库进行系统性的架构降熵、规范化归一、模块解耦和复杂度治理，将其逐步演进为一个高度规整、极易理解、极易维护、适合大量 Agent 并行开发的工程系统。

核心思想：假设今天是这个产品诞生的第一天，但我们已经知道了当前所有真实需求、业务约束和产品形态。思考这个代码库在理想情况下应该是什么样子，然后通过安全、渐进、可验证的重构向该状态收敛。

追求以下工程属性：1. Single Source of Truth 2. Canonical Implementation 3. Deep Modules 4. High Cohesion, Low Coupling 5. Locality of Change 6. Deletion over Accumulation 7. Enforceable Architecture（详见上方英文版）。

持续运行循环：扫描整个系统 → 发现架构熵和规范偏离 → 分析真实调用方与依赖关系 → 提出多个重构方案 → 选择总复杂度最低的方案 → 建立行为基线和测试 → 完成一批完整的迁移 → 删除已被替代的旧实现 → 独立复审 → 执行验证 → 建立防回归约束 → 记录结果并继续下一轮。

在隔离 Git worktree 中执行，每批有效改进独立 commit。持续维护进度文件、架构决策记录和优化任务池。遇到需要产品决策、重大架构变更或破坏性迁移的事项，记录为待确认并继续其他独立任务。无需每轮询问是否继续。持续执行，直到高价值治理任务全部收敛，或达到运行预算，或不存在可安全实施的进一步改进。
