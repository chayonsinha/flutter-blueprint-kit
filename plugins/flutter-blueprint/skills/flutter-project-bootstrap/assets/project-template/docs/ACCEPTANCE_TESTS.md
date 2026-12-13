# End-to-end acceptance testing

Define acceptance journeys during feature planning, not after implementation. Keep a small useful
set for the app's critical workflows; do not create a UI journey for every helper or force an entire
suite rerun for a docs-only edit. Follow TESTING.md for required gates and proportional coverage.

## Journey record

| Field | Required content |
| --- | --- |
| Identity | Stable journey/test ID and linked feature/acceptance criterion |
| Scope | Selected platform/device/build, environment, backend mode and flag/cohort state |
| Preconditions | User role/state, safe seed data, permissions, connectivity and app/cache state |
| Actions | Actual user operations through UI and relevant native/system interactions |
| Outcomes | Visible result, persisted data/ownership, meaningful external side effects and recovery |
| Isolation | Unique test identities/data namespace, deterministic fixtures and bounded cleanup |
| Evidence | Runner/command, revision, result, sanitized logs/screenshots and not-run limitations |

Choose journeys from actual features: first launch/auth restoration, sign-in/out or guest session,
primary create/edit/read workflow, validation/error recovery, selected offline restart/sync, upload/
export and ownership isolation when applicable. If flags are selected cover disabled/default and
eligible states plus alternate links. App setup may decline auth/cloud/files; omit those branches.

## Test boundaries and environment

Use the chosen Flutter release's supported integration testing tooling and compatible device/browser
runner; verify current official setup before adding packages or commands. Put application integration
tests in the established integration-test location, distinct from ordinary widget tests. Define the
project's exact commands, fixture/seed setup and supported host matrix in TESTING.md/PLATFORMS.md.
Do not silently add a paid test service or CI provider. CI is still an interview choice.

At least one critical journey exercises the real app composition: UI → BLoC/Cubit → repository →
selected persistence/backend adapter. An entirely mocked repository verifies UI behavior, not real
persistence or end-to-end backend integration. Label substituted services accurately. Emulator-backed
integration is not proof of production OAuth/IAM/index/enforcement/native push behavior; record
separate authorized sandbox/device smoke tests for external capabilities that emulators cannot prove.

Never point destructive acceptance tests at production or real user data. Use emulators or an
explicit isolated test environment even when the app has only one production environment. Ensure
unavailable emulator/test configuration fails closed. Prevent real email/push/payment delivery;
assert safe adapter/queue boundaries and verify external delivery only in its authorized test mode.
Fixtures and tokens stay out of Git/logs; least-privilege test identities have bounded cleanup access.

## Reliability and recovery

- Assert user-visible behavior and persisted outcomes, not private widget structure or arbitrary
  timing. Use stable semantic/test locators and bounded waits for observable conditions.
- Seed deterministic dates/data where appropriate and isolate concurrent runs. Record timezone,
  permissions and network state when relevant. Avoid blanket sleeps and repeated full reruns.
- Exercise meaningful failure paths, not only happy path. For offline support, include app restart
  with pending work and reconnect without duplicate/lost records. Test sign-out/account switching.
- Keep native permission/provider sheets as explicit supported automation or manual cases; never
  claim they passed because a fake adapter returned success. Missing hardware remains not run.
- A flaky failure stays visible. Diagnose/isolate it with an owner/follow-up; don't silently increase
  retries until green or remove an acceptance assertion to pass the build. Cleanup must not hide failure.

Run relevant journeys before a feature's release and exposure expansion, with the chosen device/
platform coverage. A routine change can cite unaffected coverage with rationale, but required project
gates remain. Record actual command/result and remaining manual checks in memory and Feature.md.
No passing journey proves all platforms, all users, or the absence of security vulnerabilities.
