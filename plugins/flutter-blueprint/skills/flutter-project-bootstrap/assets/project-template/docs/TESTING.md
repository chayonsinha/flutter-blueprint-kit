# Verification contract

Generate meaningful tests alongside behavior. Record exact commands, date, scope, exit status and
results in shared memory. Do not copy historical test counts. An unavailable host/tool/emulator is a
not-run result with a reason, not a pass. Distinguish automated, manual, and live-service evidence.

## Required checks

Run from the destination root with its selected pinned tools:

```bash
dart format <touched-dart-files>
flutter analyze
flutter test
```

The formatter's width of 120 comes from the project's analysis options.

For CI use the formatter's check-only mode on the intended files. Do not reformat the whole adopted
tree. Resolve new analysis/test failures; report unrelated existing failures separately. A green
focused test does not imply the full suite is green. Docs-only changes require link/content checks,
not unnecessary Flutter builds.

Mutation-check new tests for subtle UI, focus, async or ordering fixes: put the defect back
temporarily and confirm the test fails, then restore the fix and confirm it passes. Widget tests whose
mocks complete immediately can pass without exercising the defect. Record that the check was done.

| Change | Evidence required |
| --- | --- |
| Architecture | `test/architecture/layer_rules_test.dart` stays green; rule changes need an ADR |
| Models/repositories | codecs, nullable clearing, malformed data, failure mapping, selected offline behavior |
| BLoC/Cubit | success/failure, duplicate submit, stale result/account switch, subscription disposal |
| UI | user-visible behavior, loading/empty/error states, smallest supported size and large text without overflow, relevant accessibility/widget tests, and the core UI rules review in DESIGN.md |
| Offline engine | durable restart/queue recovery, pending edits under remote sync, tombstones/conflicts |
| Auth/roles | provider errors/cancel/timeout, routing/session policy, backend authorization |
| Functions | lint/build, pure-logic tests, idempotency/retry/claim recovery as relevant |
| Rules/indexes/write shapes | emulator allowed/denied cases for actual paths and queries |
| Storage contract | Storage emulator permissions, MIME/size/action/path checks |
| Release scripts | disposable-repo/stubbed-tool scenarios from RELEASES.md |
| Native/plugin/platform | selected-platform compile plus device/manual capability checks where relevant |
| Accessibility | ACCESSIBILITY.md automated semantics/widget checks plus selected assistive-technology evidence |
| Localization, if selected | LOCALIZATION.md plural/format/long-text/RTL/fallback cases |
| Performance/cost | PERFORMANCE_COST.md representative baselines and agreed regression checks |
| Security/privacy | SECURITY_PRIVACY.md exposure/ownership/input/file/log/export checks and relevant denied-access cases |
| Critical user workflow | ACCEPTANCE_TESTS.md real composition/persistence journey, safe fixtures, selected device/backend scope |
| Flags/rollout, if selected | FEATURE_FLAGS.md defaults/on-off/cohort/link/disable/offline tests and stage evidence |
| Repository/config artifacts | REPOSITORY_HYGIENE.md tracked-secret, generated/large-file, lock and staged-diff review |

<!-- if:firebase -->
Firebase logic/access changes also need FIREBASE_COST_DESIGN.md evidence: bounded queries, stable
listener lifecycle, no-op saves and dedup/retry termination. Emulator counts are not billing proof.
<!-- /if -->

Health/readiness checks use PROJECT_HEALTH.md; they do not replace tests. Upgrade gates use
DEPENDENCY_UPGRADES.md, and failed-release verification follows RELEASE_RECOVERY.md. Scale planning
using CHANGE_WORKFLOW.md while retaining required checks.

## Conditional Firebase commands

Use the exact CLI version recorded in PLATFORMS.md, installed locally or explicitly versioned.
Set up package scripts and tests before claiming these commands exist. Suggested contract:

- `firebase/functions`: a clean install from its lockfile (see npm's documentation for `ci`), then its
  `lint` and `test` scripts.
- `firebase/rules-tests`: a clean install from its lockfile, then its `test` script run inside the
  Firebase emulators for the selected services (Firestore, Storage) against a `demo-` test project, as
  [the Emulator Suite documentation](https://firebase.google.com/docs/emulator-suite) describes.

The rules-tests package's test command must discover both Firestore and Storage suites when both
are selected. Omit unused services/functions commands; do not run tests against production. Add
Functions/Auth emulators and explicit SDK connections for integration cases that need them.
Use a test-project ID consistently in the runner and tests. Verify emulator startup, do not assume
declared ports mean services are running. Backend-only tests do not test native provider flows.

## Optional CI — interview choice

If chosen, record provider/runners, exact Flutter/Node/CLI/Java/native tool versions, lockfile restore,
analysis/tests, selected backend/rules checks and platform build jobs. Credentials must be CI secrets
or workload identity. Pull requests run checks without gaining production deployment rights. Deploy
jobs use the selected environment's authorization/protection policy. If CI is declined, keep the same
local verification commands and record that no automated runner exists.
<!-- if:ci -->

GitHub Actions starts from the reference `.github/workflows/ci.yml` (written out and hash-checked): read-only token, pinned action SHAs, lockfile
restore, a format check of the pull request's changed Dart files, analyze, test (with the layer rules)
and the stubbed release-script suite. Set its Flutter version to the pinned one, remove the
release-script job if `./build.sh` was not adopted, and add backend/rules or build jobs only as selected.
It holds no secrets and cannot deploy; adding either is a planned change with its own review.
<!-- /if -->

## Completion record

Follow [ACCEPTANCE_TESTS.md](ACCEPTANCE_TESTS.md) for journey definitions, isolated environments,
real versus substituted services and flaky/manual/not-run evidence. Before expanding a selected
rollout use [FEATURE_FLAGS.md](FEATURE_FLAGS.md); before commits use
[REPOSITORY_HYGIENE.md](REPOSITORY_HYGIENE.md). None implies installing new providers or services.

Architect verdict and review mode; commands actually run and outcomes; skipped checks with reasons;
manual device/browser cases; source/artifact revision; backend targets deployed and separately verified;
known limitations and dated follow-ups. Completion cannot claim a required check passed without output.
If a required gate remains unavailable, keep the work unverified until resolved or explicitly waived.
