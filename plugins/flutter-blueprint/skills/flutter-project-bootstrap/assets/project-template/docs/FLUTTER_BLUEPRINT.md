# Flutter architecture blueprint

This document defines the mandatory engineering conventions. PROJECT_SETUP.md defines the app's
choices; update this document and the architect prompt when actual architecture changes.

## Structure and dependency direction

```text
lib/
  main.dart                       # bootstrap/composition entry point
  config/                         # typed configuration, environment, constants
  data/
    models/                       # immutable Equatable models and wire/local codecs
    repositories/                 # backend/local/plugin integration implementations
    hive/                         # only when Hive is selected: registry, migrations, keys
  logic/
    repositories/                 # BaseRepository and substitutable store interfaces
    providers/app_provider.dart   # AppProviderSetup composition root
    blocs/<feature>_bloc/          # events, state, multi-event domain workflows
    cubits/<feature>_cubit/        # focused forms, lists, preferences, filters
    services/                     # coordination and pure domain algorithms
  presentation/
    <feature>_page/                # page and page-local widgets/
    router_shells/                # public/authenticated chrome when needed
    widgets/                      # genuinely shared UI
    admin/                        # only when selected
  router/app_router.dart
  theme/                          # ColorScheme, ThemeExtensions, metrics, typography
  utils/                          # Result, failure mapping, validators, pure helpers
test/{data,domain,logic,presentation,utils,theme,config}/
docs/
.project/memory/
```

Presentation calls BLoC/Cubit methods/events; logic calls injected repositories/services; repository
implementations call storage/backend/platform SDKs. Composition may import all layers. Models can
own pure derived values; integrations stay out of model getters and widgets. There is no mandatory
DTO/domain/use-case layer. Add interfaces where substitution or a boundary warrants them, rather
than abstracting every class. `test/domain/` may test models without implying `lib/domain/` exists.

Create folders when they have real responsibilities. Preserve this layer convention for new apps;
for adoption, document any deliberate mapping rather than moving the entire repository blindly.

## Bootstrap and DI

Initialize bindings, typed environment, required SDKs, local stores and error handling in a defined
order before app composition. Only initialize selected integrations on supported targets. Separate
required startup failure/retry UI from optional telemetry failure. Attach account-dependent stores
after identity is resolved. Do not blanket-run native SDKs under `!kIsWeb`; desktop support differs.

Register repositories and services in `AppProviderSetup.getRepositoryProviders()`, then domain
BLoCs in `getAppBlocs()`, then global Cubits in `getAppCubits()`. Wrap with MultiRepositoryProvider
and MultiBlocProvider. Dependencies precede consumers. Provider callbacks may resolve constructors
from context; logic classes may not call context.read or look up global service locators.
Own and dispose created services when required. User-specific stores can use injected lazy accessors;
never retain one account's data reference across a switch.

## State management

Use BLoC for multi-event domain workflows, overlapping async work requiring concurrency control,
and upstream BLoC subscriptions. Use Cubit for forms, filters, preferences, simple list/detail
state and guarded submissions. State is immutable and Equatable, including collections.

BLoCs use `part` event/state files and sealed bases with typed events/states. Cubits use typed methods
and a concrete Equatable state with status and copyWith. Stay consistent when adopting an existing
status-based BLoC. Explicit clear flags or a sentinel must distinguish nullable clearing from omission.

Global authentication/session state belongs at app scope. A route/item-specific Cubit belongs in
a local BlocProvider, keyed when route parameters change. Keep transient animations/focus in widgets.
Do not introduce a parallel domain-state mechanism. A small theme ChangeNotifier is allowed when
adopting that established pattern; new focused preference state may be a Cubit.

- Guard submissions synchronously before the first await; use stable operation IDs across retries.
- Choose concurrency deliberately: restartable for replaceable reads, sequential for ordered writes,
  droppable for duplicate in-flight requests where appropriate. A cancelled handler does not prove
  its underlying SDK operation was cancelled; reject stale completions using generation/session IDs.
- Store every subscription, await cancellation before replacement, cancel on close; dispose lifecycle
  listeners. Check isClosed and request/session generation before emitting after async gaps.
- Expose initial/loading/empty/ready/failure and stale/offline states where meaningful. Distinguish
  load failures from action failures. Optimistic changes require rollback or a durable pending state.
- Widgets select/build state and listen for one-off navigation/messages. Navigation, SnackBars and
  dialogs stay in presentation. Use one established feedback mechanism per scope.

## Data and failures

Fallible repository operations return `Future<Result<T>>` or `Stream<Result<T>>`. Pure synchronous
accessors and lifecycle primitives may have documented non-Result contracts. BaseRepository maps
exceptions to a typed Failure hierarchy; user messages exclude raw SDK details and sensitive data.
Use cancellation-safe stream transformation and test cancellation—do not blindly copy an async*
guard wrapper. Auth, network, permission, validation, conflict, cache and unknown failures stay distinct.

Use handwritten immutable Equatable models unless a later ADR selects code generation. Keep codecs
explicit: local-safe JSON uses supported primitive/date values; Firestore codecs use Timestamp and
server timestamp semantics. Never pass a Firestore Timestamp into an incompatible local store.
Validate malformed/missing/unknown fields and preserve compatibility intentionally. Group fields
that represent one semantic value in merges. Test nullable clearing, equality, codecs and migrations.

Idempotency requires proof of prior success: read/compare the existing operation or a server receipt.
A permission-denied error following a timeout is not, by itself, proof the original write succeeded.

## Offline contract — conditional on setup

For local-only durable editing, persist the entity before reporting success, expose local changes
immediately, and define transactional/recovery and migration guarantees. No remote queue is needed.

For durable offline editing with a remote backend: write locally and persist a durable operation
before reporting accepted local success; use atomic local transactions or a tested recovery journal
when storage cannot transact across records. Expose local changes immediately, attempt remote sync,
and keep pending work on failure.
Pull and reconcile must preserve unsynced local edits and tombstones. A cached/incomplete remote
snapshot or transient error cannot imply deletion. Flush at startup/resume/connectivity recovery and
after writes, with bounded backoff, session guards and observable failed/conflict states.

Define revision checks, base values, field merges, delete/edit conflict behavior, tombstone retention,
photo/file retry and size policy per entity. Test restart between local write/enqueue/ack, account
switches, repeated delivery, remote absence, migration failures and queue recovery. Reading cache
and offline editing are different guarantees. Online-only apps should not scaffold these engines.

## Routing and UI

Use GoRouter from presentation. Centralize public/protected/admin routes and validated internal
deep-link destinations. Wait for session resolution; enforce the selected profile/verification/block
policy as well as sign-in. Restore only allowed internal destinations after login. Route guards are
UX; backend rules/handlers enforce authorization independently.

Read DESIGN.md before UI work and apply its core UI rules; it owns design guidance, and this section
covers code structure only. Use LayoutBuilder constraints and centralized responsive helpers;
do not confuse a device label with available width. Theme tokens own colors, type, spacing, radii,
durations and motion. Split large widgets into focused classes; local widgets stay with the feature.
Support keyboard, text scaling, semantics, reduced motion and selected input models. Use mounted
checks after async gaps, package imports and focused formatting. Never hardcode another app's brand.

## Reference implementation and enforcement

The kit ships tested reference code for the shared infrastructure above (written out from the bootstrap
skill's `assets/reference-code/`, each file checked against its SHA-256). Adopt it instead of
writing new versions, then extend it; do not keep a second Result, Failure or composition-root type.

| File | Provides |
| --- | --- |
| `lib/utils/result.dart` | sealed `Result<T>` (`Success`/`Err`), `fold`, `map`, `valueOrNull` |
| `lib/utils/failures.dart` | sealed `Failure` kinds with user-safe default messages; `cause` is log-only |
| `lib/logic/repositories/base_repository.dart` | `guard`/`guardStream` (cancellation-safe) and an overridable `mapException` |
| `lib/logic/providers/app_provider.dart` | `AppProviderSetup` with the three ordered registration groups and `wrap` |
| `test/utils/`, `test/logic/` | behavior tests for the files above |
| `test/architecture/layer_rules_test.dart` | fails `flutter test` when an import breaks the dependency direction or logic uses `BuildContext`/context lookups |
| `analysis_options.yaml` | `flutter_lints` plus strict typing, async/subscription and import rules; formatter width 120 |

`guard` maps only `Exception`s; `Error`s are defects and are rethrown. Repositories override
`mapException` for their SDK's exception types (for example Firebase error codes) and fall back to
`super.mapException`. Dependencies: `flutter_bloc`, `equatable`, and `flutter_lints` as a dev dependency.

The layer rule table and analysis options are architecture contracts. Loosening a rule, adding an
exemption or suppressing a lint for a whole file needs an ADR and a matching update to this document.
The test's `_datedExceptions` list is only for violations an app already had when it adopted the test.

## Changes and completion

Before code: architect PLAN. After code: diff REVIEW until APPROVE. For new layers/state frameworks,
storage/sync changes, auth/role changes, backend changes or platform/dependency migrations, write an
ADR with alternatives, compatibility, migration/rollback and verification. Follow TESTING.md and
record actual evidence. Update contracts, Feature.md, memory and architect invariants in the same change.
