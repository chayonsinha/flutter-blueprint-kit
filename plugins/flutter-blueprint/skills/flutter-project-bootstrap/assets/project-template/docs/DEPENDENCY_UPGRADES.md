# Dependency and toolchain upgrades

Use for Flutter/Dart, pub packages, Firebase SDKs, Functions runtime, Gradle/AGP/Kotlin/JDK, Apple
SPM packages, native plugins and agent tooling updates. A version bump is not automatically routine:
classify it using CHANGE_WORKFLOW.md based on behavior, platforms and data risk.

## Before changing versions

1. Read the requested scope, current locks/toolchain, health report and affected integration contracts.
   Preserve existing work. Record the baseline revision and existing analysis/test/build failures.
2. Read current official release notes/migration/compatibility documentation for the exact upgrade
   range. Record URLs/date and constraints across all selected targets. Do not independently set
   every component to latest; choose a compatible set, including minimum OS and Node/Java requirements.
3. Obtain architect PLAN. State dependency changes, transitive effects, generated-file ownership,
   SPM/Gradle constraints, source migrations, tests and rollback. Ask about product/platform/security
   changes such as raising minimum OS, dropping support or changing permissions before implementation.
4. Upgrade the smallest coherent group. Keep unrelated dependency refreshes separate; a security
   exception still needs the appropriate compatibility checks and clear remaining evidence gaps.

## Implement and verify

Use supported package/tool commands and commit intended locks. Review native/manifest/lock diffs;
don't hand-patch generated plugin registrants or discard resolution conflicts. Swift Package Manager is
the only Apple strategy: a dependency or upgrade that needs CocoaPods is unsupported on Apple targets
and needs an owner decision (SPM-capable alternative, drop the capability, defer the platform).

Run formatting/analysis/full Flutter tests and affected backend/rules/script suites. Build affected
selected targets on compatible hosts and exercise native capabilities (auth, push, pickers, maps,
storage, exports) where relevant. A successful Dart compile does not prove native initialization or
OAuth behavior. If plugin/Firebase caches require cleaning, use targeted RELEASES.md cleanup.
Check previously persisted data and old-client/backend compatibility after serialization changes.

Re-review the actual diff until APPROVE. Update PLATFORMS.md, setup/contracts, architect invariants,
memory and feature/release notes as needed. Record tests actually run and unsupported/not-run targets.

## Recovery

Keep known-good source/locks and build provenance. Rebuild from a known-good revision in an isolated
workspace instead of resetting a dirty working tree. Restoring locks does not undo schema changes,
server state or data migrations; use the approved migration/roll-forward plan for those. Never disable
authorization or App Check as a dependency compatibility fix. Follow RELEASE_RECOVERY.md for releases.
