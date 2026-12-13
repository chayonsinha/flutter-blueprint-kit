# Firebase database and operation-cost design

Required whenever selected Firebase-backed data access, schema, listeners, sync or background jobs
change. Design cost with correctness and authorization before coding, not as a post-launch cleanup.
For non-Firebase backends use equivalent access-pattern analysis; no Firebase service is added merely
to use this guide. Cost savings never justify a public/private data leak or loss of pending writes.

## 1. Design from workflows and queries

For each actual screen/action/background task, document who needs what data, freshness, size and
frequency. Choose owner/tenant boundaries, filters, sort order, page size, cursor and indexes before
finalizing collection/document structure. Don't choose a structure solely because a screen can
deserialize it. Prefer bounded access to the needed records over fetching a whole collection and
filtering locally. Shared reference data and private user records need distinct cache/access policies.

Document denormalization as a tradeoff: which reads it avoids, extra writes/storage it creates, the
authoritative source, update fan-out, permissions, staleness and repair. Do not duplicate every field
or place all mutable data in one growing document. Bound histories/arrays, document growth and
contention; use separately paged records for unbounded history. Changing structure needs migration
and old-client compatibility planning under CHANGE_WORKFLOW.md.

### Per-workflow operation record

| Field | Record before implementation |
| --- | --- |
| Workflow / source files | UI action, Cubit/BLoC, repository and function/job owners |
| Data boundary | Paths, permitted reader/writer, public/private split |
| Read shape | Filters/order/indexes, page bound/cursor, projected growth |
| Freshness | Local cache / one-shot / realtime, reason, stale-data tolerance |
| Listener lifetime | Owning scope, number of listeners, start/replace/close/account-switch behavior |
| Read estimate | Initial pages/docs, refreshes, listener updates/reconnects and related lookups |
| Write estimate | Client action, retries, metadata, fan-out, derived/trigger writes and deletes |
| Background work | Schedule volume, retries/leases, scan scope, recursion/dedup controls |
| Other charges | Index scans/storage, rules-dependent reads, files/egress, compute and retention |
| Scale assumptions | Active users/sessions/actions/data sizes, normal and burst/abuse cases |
| Verification | Test cases, measured counts/query plan where supported, production observation plan |
| Decision | Budget/owner, chosen tradeoff, unknowns and next check |

Use estimated operation counts first, then current region/edition/provider rates. No universal
reads-per-user limit or fixed price belongs in the template. Mark assumptions separately from
measurements; don't log personal query values or documents to measure usage.

## 2. Flutter, BLoC/Cubit and repository checks

- [ ] No database calls or fresh stream creation in build/layout/paint paths, per-frame callbacks
  or repeatedly invoked getters. Stable state ownership determines when data work begins.
- [ ] Rebuilds, filter changes and route remounts do not accidentally start duplicate queries or
  listeners. Share an identical authorized stream/cache when useful, scoped by account and query.
- [ ] Cancel replaced/disposed subscriptions and reject stale results on account changes. A global
  listener needs a stated always-on requirement; don't keep every visited page live forever.
- [ ] Use realtime only for a demonstrated freshness requirement. Otherwise choose bounded fetch,
  explicit refresh or local read with a defined reconciliation strategy. Do not automatically read
  once and subscribe again to the same full result without evaluating the duplication.
- [ ] Cache with account/query keys and invalidation/version rules. Persistent SDK cache, local Hive
  data and a server read are different mechanisms; a widget rebuild is not a reason to refetch.
- [ ] Debounce/deduplicate network search and filter input where appropriate; cancel/reject obsolete
  requests. Bound each query and paginate deterministically; avoid per-row N+1 lookups on a long list.
- [ ] Skip semantically unchanged writes. Persist a user edit or dirty-field group deliberately;
  don't write on every rebuild/keystroke/frame unless the feature requires it with explicit pacing.
- [ ] Coalesce safe queued updates, preserve ordering/conflict semantics, reuse operation IDs and
  bound retry/backoff. Don't discard unsynced changes, acknowledgements or server timestamps merely
  to reduce operation counts. A batch is an atomicity/network choice, not a promise of fewer charges.

## 3. Queries, indexes, summaries and backend work

Prefer cursors to offsets: skipped records can still be billed. Listener initial loads, changes
and reconnections can cause reads; reconnect behavior depends on persistence configuration and
disconnection duration. Queries may incur index-entry charges, and rule document lookups can add
reads. Empty results, deletes and aggregation queries are not inherently free. Verify exact behavior
for the chosen edition/query against [Firestore billing](https://firebase.google.com/docs/firestore/pricing).

- [ ] Inspect actual query/index behavior with supported explain/diagnostic tools on safe data where
  available; emulator call counts are useful behavior evidence, not a billing invoice.
- [ ] Review unused indexes and large/monotonic indexed fields for write latency/storage impact;
  keep indexes needed by real queries/TTL policy. Avoid concentrated writes to hot documents or
  sequential IDs at the projected workload. See [Firestore best practices](https://firebase.google.com/docs/firestore/best-practices).
- [ ] For counts/totals compare an aggregation query, maintained summary and bounded local result
  against scale/freshness needs. Summaries add writes, contention and repair requirements; aggregation
  scans also have a cost. See [aggregation guidance](https://firebase.google.com/docs/firestore/query-data/aggregation-queries).
- [ ] Don't rescan all users/records on every event, app start or frequent schedule. Use a bounded
  due-work query, cursor/checkpoint or deliberate eligible-user fan-out with an explicit cost model.
- [ ] Server triggers ignore irrelevant/no-op updates, deduplicate repeated deliveries and never
  write recursively without a termination condition. Transaction callbacks may retry; avoid external
  side effects inside them. Model all trigger/summary/notification writes, not only the initiating one.
- [ ] Bound job attempts, pages, concurrency, instance/runtime settings and retention. Capture failed
  jobs safely and define recovery; don't turn a temporary failure into infinite billable work.
- [ ] Account for Storage downloads/uploads, generated thumbnails/exports, transfer, backups/PITR,
  TTL/deletion, functions/logging and selected third-party services as applicable. No claimed free
  cleanup, free batch, or hard spending cap without current provider evidence.

## 4. Verification and operational controls

Test behavior: rebuilding a screen doesn't add repository requests; repeated start replaces rather
than duplicates subscriptions; typing produces the agreed query cadence; pagination stays bounded;
unchanged saves avoid writes; queues/triggers terminate and deduplicate. Assert user-visible
correctness alongside meaningful integration-call bounds, not implementation-mirroring counters.

Use authorized small safe datasets for query plans/observations. Don't create production-scale
billable load merely to prove an estimate. Compare actual usage/billing with the model after rollout;
record spikes, reasons and corrective action in memory. Do not promise an exact bill from emulator tests.

Configure approved budget/usage alerts, recipient ownership and response actions. Alerts do not
automatically cap spending. Provider spend caps/quota controls, where actually supported, require
separate configuration and outage/availability decisions; no blanket Firebase-wide cap is assumed.
Abuse protection/rate limits and safe feature/job kill switches need tests and must not weaken rules.
Use RELEASE_RECOVERY.md for a runaway job, including queued side effects and safe restoration.

## Architect gate

PLAN includes the operation record or a concise equivalent for the affected workflow. REVIEW checks
the real query/listener/write paths, security boundaries, amplification risks and tests. Missing
analysis for changed Firebase access is a Should fix; no invented dollar estimate is required when
volume/rate evidence is unavailable. Unknown costs stay explicit with a measurement owner/action.
