# Performance and service-cost budgets

Set budgets during setup for the first real workflow and refine after measurement. Ask target user
devices, network conditions, data volume/concurrency and available service spending. Do not invent
universal millisecond, memory or currency limits; record unknowns and propose measured targets.
<!-- if:firebase -->
For Firebase-backed workflows, complete [FIREBASE_COST_DESIGN.md](FIREBASE_COST_DESIGN.md) during
data/logic design and every affected architecture review. It defines database shape, per-workflow
operations, query/listener/write checks and verification; this guide owns overall performance budgets.
<!-- /if -->

| Metric | Workflow/target/device/environment | Baseline | Agreed budget | Measurement/date | Action if exceeded |
| --- | --- | --- | --- | --- | --- |

Consider only applicable metrics: cold/warm startup, first useful content, frame responsiveness,
memory, bundle/download size, image/file size, sync latency/backlog, per-user query reads/writes,
Functions runtime/instances, bandwidth/storage retention, external API calls and notification fan-out.

## Measurement and design

Use profile/release evidence on representative selected targets; debug timings are diagnostic, not
release budgets. Record dataset, cache state, network and hardware so comparisons are meaningful.
Prefer platform/Flutter profiling tools already available; don't install paid monitoring by default.

Bound queries and paginate; cancel obsolete listeners; avoid unnecessary resubscriptions/rebuilds;
size/compress media; cache with explicit invalidation; cap background retries/concurrency and set
queue retention. Offline sync must stay correct under these optimizations. Do not weaken ownership,
drop unsynced writes or stop showing failure states to improve a metric.

For selected cloud services, use current official pricing/quotas and measured usage for estimates;
show assumptions rather than treating an estimate as a bill. Budget alerts are notifications unless
the provider explicitly enforces a limit; don't promise they stop spending. Any kill switch, quota,
instance cap or scheduled-job change must preserve the approved operational/security behavior.

Compare against baseline after material UI/data/plugin changes and before release where relevant.
Automate agreed regression thresholds only if reliable for the selected runner. Record regressions,
tradeoffs and accepted exceptions in memory/ADRs. Link recovery for runaway jobs to RELEASE_RECOVERY.md.
