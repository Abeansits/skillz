# Performance, Profiling & Benchmarking — Nuance & Craft Levers

Use this file to turn a vague speed/memory/scale complaint into the 2–4 real craft levers behind it. SKILL.md says when to fix, build or ask. Push toward measuring before changing: most "it's slow" asks need a profile before a fix.

## Vague Ask → Concrete Craft Options

### "it's slow"
- **Flamegraph / sampling profiler first (never guess hot paths)** — capture where CPU time actually goes (on-CPU and off-CPU) and optimize the widest frames; intuition about hot spots is often wrong.
- **Algorithmic complexity vs constant factors** — check whether the work grows badly with input size (e.g. O(n²) scans, repeated lookups) before micro-optimizing; a better data structure beats tuning constants.
- **I/O vs compute split** — separate time spent waiting on disk, network, or DB from time spent computing; each needs different fixes (batching/caching vs algorithmic work).
- **Caching / memoization** — avoid recomputing or refetching repeated results; decide invalidation and memory cost.
- **Batching & vectorization** — process many items per call or use SIMD/vectorized operations to amortize per-item overhead.

### "uses too much memory"
- **Heap profiler / allocation profile** — find which allocations dominate retained memory vs which churn; leaks and bloat look different.
- **Allocation & GC pressure (object pooling, arena/zero-copy)** — reduce short-lived allocations that trigger frequent GC; reuse buffers via pools or arenas, and pass slices/views instead of copying.
- **Streaming vs loading everything** — process data in chunks or streams instead of materializing whole files/results in memory.
- **Compact data representations** — smaller types, packed structs, interned strings, or columnar layouts reduce footprint and improve cache use.
- **Unbounded caches / collections** — caches, queues, or listener lists without size limits or eviction grow until memory runs out.

### "spiky / inconsistent latency"
- **p50 vs p95/p99 tail latency** — report percentiles, not averages; spikes live in the tail and averages hide them.
- **GC pauses** — stop-the-world or concurrent GC cycles cause periodic spikes; check GC logs/traces against spike timing.
- **Lock contention & queueing** — requests waiting on locks, thread pools, or connection pools queue up; saturation shows as tail latency before throughput drops.
- **Cold starts / cache warm-up** — first requests after deploy or idle pay JIT, lazy loading, or cold cache costs.
- **Noisy neighbors / CPU throttling** — shared hosts, container CPU limits, or throttling cause jitter unrelated to your code.

### "make the benchmark legit"
- **Benchmark hygiene (warmup, fixed seed/dataset, isolating I/O vs compute, reporting variance/p95 not just mean)** — warm up JIT/caches, use the same inputs and seeds, separate setup and I/O from measured work, and report spread (stddev, p95) across repeated runs.
- **Prevent dead-code elimination** — ensure the benchmark consumes results (black-box/sink) so the compiler doesn't remove the work.
- **Realistic workload & size** — benchmark representative data sizes, distributions, and concurrency; toy inputs mislead.
- **Controlled environment** — pin CPU/frequency where possible, disable background load, and compare on the same machine and build flags.
- **Statistical comparison** — run enough iterations and compare distributions or confidence intervals before claiming a speedup.

### "doesn't scale across cores"
- **Lock contention / lock-free or sharded state** — profile contended locks; reduce critical sections, or shard shared state (per-core/striped locks) or use lock-free structures where justified.
- **Amdahl's law / serial fraction** — the serial part caps speedup; find and shrink sequential phases, global barriers, and single-threaded I/O.
- **False sharing** — threads writing adjacent cache lines bounce data between cores; pad or separate per-thread data.
- **Work granularity & load balance** — too-small tasks pay scheduling overhead; uneven tasks leave cores idle. Use work stealing or chunking.
- **Oversubscription** — more threads than cores adds context-switch overhead; size pools to available cores and workload type.

### "slow to start" / "cold start" / "takes forever to load"
- **Lazy initialization / deferred loading** — load modules, configs, and data only when first needed instead of all at startup.
- **Startup profile / trace** — trace initialization to find serial setup steps, eager connections, and heavy imports.
- **Precomputation / warm caches** — move expensive setup to build time or pre-warm caches before serving traffic.
- **Bundle size / dependency trimming** — for apps and serverless functions, remove unused code and heavy dependencies that slow load and init.

### "gets slower over time" / "degrades after running a while"
- **Memory leak / retention growth** — compare heap snapshots over time to find objects retained by caches, listeners, or closures.
- **Fragmentation** — allocator or storage fragmentation raises memory use and slows allocations even without leaks.
- **Unbounded queues / backlog growth** — producers outpacing consumers builds latency; check queue depth trends.
- **Data growth & index bloat** — tables, indexes, or files growing without maintenance (vacuum, compaction) slow queries gradually.
- **Resource exhaustion (file descriptors, connections)** — leaked handles or connections degrade performance until failures appear.

## High-Leverage Vocabulary Quick Reference
- **On-CPU vs off-CPU profiling** — on-CPU shows computation; off-CPU shows time blocked on locks, I/O, or scheduling.
- **Cache locality / data-oriented layout (SoA vs AoS)** — struct-of-arrays keeps the fields a loop uses contiguous, improving cache hits; array-of-structs suits per-object access.
- **Branch prediction / branchless code** — unpredictable branches stall pipelines; sorting data or branchless logic can help in hot loops.
- **Memory bandwidth vs compute bound** — roofline view: if limited by memory traffic, reduce data movement rather than arithmetic.
- **Coordinated omission** — load tests that wait for slow responses undercount latency during stalls; measure against intended request schedule.
- **Little's law** — concurrency = throughput × latency; helps size pools and predict queueing.
- **Throughput vs latency tradeoff** — batching raises throughput but can add waiting latency.
- **Profile-guided optimization (PGO)** — compiler uses runtime profiles to optimize hot paths.
- **Regression benchmarks in CI** — track performance over commits with thresholds to catch slowdowns early.

## Anti-Patterns to Catch
- Optimizing guessed hot spots without a profiler or flamegraph, spending effort where time isn't actually spent.
- Reporting average latency or a single benchmark run, hiding tail spikes and run-to-run variance.
- Comparing benchmarks without warmup, with different inputs, or including setup/I/O in one side only.
- Adding threads to "scale across cores" while a contended global lock or serial phase caps speedup.
- Micro-optimizing constants or allocations when the algorithm's complexity or an N+1 I/O pattern dominates.
