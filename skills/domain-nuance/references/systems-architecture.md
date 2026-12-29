# Systems & Backend Architecture — Nuance & Craft Levers

Use this file to turn a vague reliability/scale/quality request into the 2–4 real craft levers behind it. SKILL.md says when to fix, build or ask. Name the failure mode each lever addresses; architecture choices are tradeoffs, not upgrades.

## Vague Ask → Concrete Craft Options

### "make it more reliable" / "it keeps failing"
- **Retries with exponential backoff + full jitter** — retry transient failures with growing, randomized delays; without jitter, synchronized retries cause retry storms.
- **Idempotency keys** — client sends a unique key per operation so retries don't double-charge or double-create; required before adding automatic retries to writes.
- **Circuit breaker** — stop calling a failing dependency after a threshold, fail fast, and probe periodically; prevents cascading failures and thread exhaustion.
- **Timeouts & deadlines** — every remote call needs a bounded timeout propagated down the call chain; missing timeouts are a top cause of hangs.
- **Graceful degradation** — serve cached, partial, or default results when a dependency is down instead of failing the whole request.
- **Bulkhead isolation** — separate thread pools/connection pools per dependency so one slow dependency can't starve others.
- **Dead-letter queue + poison-message isolation** — move messages that repeatedly fail processing to a separate queue for inspection instead of retrying forever; the top lever for queue workers that keep failing or stalling on one bad message.

### "handle high traffic" / "scale it"
- **Backpressure / bounded queues** — limit in-flight work and reject or slow producers when full; unbounded queues turn overload into memory exhaustion and latency spikes.
- **Load shedding** — drop low-priority requests early under overload to protect critical paths.
- **Horizontal scaling & statelessness** — move session state out of instances so any replica can serve any request.
- **Caching (with invalidation strategy)** — cache hot reads; decide TTL vs event-based invalidation and accept staleness bounds.
- **Rate limiting / quotas** — token bucket or sliding window per client to protect shared capacity.
- **Async processing / queues** — move slow work off the request path; trades immediacy for throughput and needs idempotent consumers.

### "make it safer" / "cleaner" / "data keeps getting corrupted"
- **Parse, don't validate** — convert raw input into typed, validated structures at the boundary so downstream code can't receive invalid states.
- **Explicit state machine (illegal states unrepresentable)** — model allowed states and transitions explicitly (enums/types, guarded transitions) so impossible combinations can't be constructed or reached.
- **Optimistic vs pessimistic locking** — optimistic checks a version on write and retries on conflict (good for low contention); pessimistic locks rows up front (good for high contention, risks deadlocks).
- **Transactions & isolation levels** — pick the isolation that prevents the anomalies you care about (dirty reads, lost updates, write skew).
- **Outbox pattern** — write the event to an outbox table in the same DB transaction as the state change, then publish reliably; avoids dual-write inconsistency.
- **Database constraints** — unique, foreign key, and check constraints enforce integrity even when application code has bugs.
- **Schema migrations (expand/contract)** — add new shape, migrate readers/writers, then remove old; avoids breaking deploys.

### "hard to debug" / "no idea what's happening"
- **Structured logging** — key-value logs (JSON) instead of free text, so fields can be filtered and aggregated.
- **Correlation / trace IDs** — propagate one ID across services so a single request can be followed end to end.
- **Distributed tracing** — spans per operation showing latency breakdown across services.
- **High-cardinality fields** — user ID, request ID, tenant ID; powerful for debugging but expensive as metric labels.
- **RED metrics (Rate, Errors, Duration)** — per-service request view; **USE metrics (Utilization, Saturation, Errors)** — per-resource view.
- **SLOs & error budgets** — define acceptable reliability and alert on burn rate rather than every blip.

### "too slow" (backend)
- **Measure first: p50 vs p95/p99 latency** — tail latency usually drives user pain; averages hide it.
- **N+1 queries / missing indexes** — common DB causes; check query plans before adding infrastructure.
- **Connection pooling** — reuse DB connections; exhaustion shows up as queueing latency.
- **Batching** — combine many small calls into fewer larger ones.
- **Request coalescing (singleflight) / cutting chatty fan-out** — collapse duplicate concurrent requests for the same key into one, and reduce calls that fan out into many small dependent calls; usually a bigger win than adding read replicas.
- **Read replicas** — scale reads separately from writes; watch replication lag and stale reads.

### "deploys are scary" / "afraid to ship changes"
- **Feature flags + dark launch** — decouple deploy from release; ship code off, exercise it in production without user exposure, and keep a kill switch.
- **Expand/contract migrations** — add the new schema/API shape, migrate readers and writers, then remove the old; every step stays backward compatible and rollback-safe.
- **Canary rollout** — send a small share of traffic to the new version, compare error/latency signals, then ramp up; limits blast radius.
- **Contract tests** — verify producer/consumer API agreements independently so a change that breaks a caller fails before deploy.

## High-Leverage Vocabulary Quick Reference
- **At-least-once vs exactly-once** — delivery guarantees; exactly-once is usually at-least-once + idempotent processing.
- **Saga** — multi-step distributed workflow with compensating actions instead of a global transaction.
- **Read-your-writes consistency** — a client sees its own writes even with replicas; often via sticky routing or session tokens.
- **Linearizability** — operations appear instantaneous and ordered in real time; strongest and costliest.
- **Cancellation propagation** — pass deadlines/cancellation down so abandoned work stops consuming resources.
- **Hedged requests** — send a backup request after a delay to cut tail latency; adds load.
- **Tail latency amplification** — when a request fans out to many services, it waits on the slowest one; p99 of dependencies dominates.
- **Lease / fencing token** — time-limited ownership plus a monotonically increasing token so a stale holder can't write after losing the lease.
- **Graceful shutdown / connection draining** — stop taking new work, finish in-flight requests, then exit; avoids dropped requests on deploys.
- **Backfill / replay** — reprocess historical data or events safely; needs idempotent handlers.

## Anti-Patterns to Catch
- Adding retries without idempotency, timeouts, or jitter — turns a partial outage into a retry storm or duplicate writes.
- Using unbounded queues or "just scale up" to absorb overload instead of backpressure and load shedding.
- Publishing events and writing to the DB as two separate steps (dual write), creating silent inconsistency; use an outbox.
- Logging free-text lines without request/trace IDs, or putting high-cardinality IDs into metric labels and exploding cost.
- Optimizing average latency while p99 is the actual user problem, or adding caches before checking queries and indexes.
