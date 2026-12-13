# Feature flags and staged rollout

Ask during setup whether runtime flags/staged rollout are needed. Record a deliberate no-flags choice;
do not add Firebase, Remote Config, a third-party provider or an admin console automatically. Existing
projects keep their established mechanism unless an approved migration changes it. Distribution/store
rollout and in-app eligibility are distinct controls; document both if used.

## Define before implementation

| Field | Required decision for each actual flag |
| --- | --- |
| Identity | Stable key, feature ID, owner, purpose and expiry/removal condition |
| Source | Provider/environment, trusted writer, client vs server evaluation, schema/type |
| Default | Explicit safe bundled default; behavior for missing, invalid, stale or unreachable config |
| Eligibility | Supported platform/minimum version, account/session rules and cohort assignment |
| Refresh/cache | Fetch timing, freshness, local cache namespace, offline behavior and account switching |
| Entry points | Pages/routes, deep links, push/email links, menus, jobs and API calls requiring gating |
| Disable behavior | New-entry behavior, active workflow handling, queued/local data and recovery |
| Rollout | Stages/cohorts, success/stop criteria, observation window, evidence and authorized operator |
| Cleanup | Retire flag, branches, fixtures and unused config after compatibility/support requirements end |

Use typed immutable flag state, repository failure mapping and an app-scoped Cubit or existing
equivalent. Widgets read state; they do not call a backend during build. Deduplicate/pace refreshes
and preserve last known validated configuration only according to the documented policy. Namespaced
cache and generation guards must prevent a previous account/cohort from leaking into the next.

Flags control product availability, not authorization. Never grant admin/paid/private access solely
from a client flag or locally spoofable cohort. Rules/handlers independently enforce owner/role/
entitlement restrictions. Clients receive no secret strategy/config. Protected config writes remain
restricted and audited. Production overrides must not bypass backend access checks.

Evaluate a feature at a central entry point and every alternate entry path that can bypass it.
Ineligible users get the agreed safe destination/message; links cannot silently open hidden routes.
Gate server work independently where needed; hiding a button does not stop background jobs. Test
cached links, process restart, account changes and supported older clients.

## Stage and observe

Choose stages suited to the product: internal → named pilot → limited cohort → broad release is an
example, not fixed percentages. Use stable assignments if cohorts must remain consistent; avoid
per-render random eligibility. Define privacy-preserving assignment and handling of signed-out users.
Verify code/backend compatibility and acceptance tests before expanding exposure. Record version,
environment, cohort, operator, time and observation evidence separately from merge/deploy status.

Agree success/stop criteria for errors, sync integrity, support issues and relevant cost/performance
before each stage. If telemetry is declined/unavailable, use named manual evidence and a deliberate
observation plan; do not invent metrics. Pause expansion on failed/unknown required gates. Changing
a production flag is an external action requiring identified target and authorization, not implied by
authoring the plan. Don't repeatedly ask after that action/scope is already authorized.

## Kill switch and retirement

A remote switch takes effect only when the evaluator receives/uses it. Document cache/refresh delay
and offline limits; never promise instant disable on disconnected clients. Distinguish soft UI disable
from stopping server jobs. Protect in-progress submissions, unsaved edits and durable queues: finish,
pause/recover or cancel safely per feature contract, never silently erase work. Disabling the UI does
not reverse writes or migrate data back. Use RELEASE_RECOVERY.md for those decisions.

Test default/missing/malformed/stale config, on/off branches, eligibility boundaries, cohort stability,
server restrictions, alternate links, refresh failures and disable during active/offline work. Keep
test overrides isolated from production builds. On retirement, search every use and preserve older
client compatibility before removing server config. Update Feature.md, contracts and shared memory.
