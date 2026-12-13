# Project health check

Run at bootstrap/adoption, on a new machine, before release, and when tooling changes. This is a
diagnostic procedure, not an installer or permission to change cloud resources. Start with read-only
checks; report findings and perform authorized repairs separately. Do not run a release script as a
health check: it may bump versions, commit, build or deploy.

## Inspect

- Read setup, platform/toolchain record, Git status and existing instructions. Identify new/adopt mode.
- Capture installed Flutter/Dart, doctor diagnostics and selected native tool versions. Distinguish
  missing tooling for a selected target from an irrelevant host warning for an unselected target.
- Read global Flutter settings with `flutter config --list` (read-only). Flag any setting that changes
  generated or built output for a selected target, especially `enable-swift-package-manager: false`
  when iOS or macOS is selected: the first Apple build would then create a CocoaPods integration
  silently. Fix it per project (PLATFORMS.md) and do not change global config without authorization.
- Compare manifests, lockfiles and native package resolution with the recorded compatibility matrix.
  Do not resolve/update packages merely to inspect them; resolution can change lockfiles.
- Check required skills and selected tools per AGENT_TOOLING.md. For UI verify frontend-design in
  the current runtime; a Claude installation alone does not prove Codex availability.
- Check selected platform folders, minimum OS, permissions/capabilities, build hosts and signing
  prerequisites by presence/metadata only. Never print passwords, keystores or private keys.
- For a selected backend, inspect exact environment/app/project/region mappings and public config.
  Live account/project/link/enforcement checks need authorized read-only access. Mark unavailable
  checks unknown. No Firebase selection means no Firebase login/config requirement.
- Confirm emulator opt-in and explicit connections, isolated test project IDs, test commands and
  selected CI configuration. Never silently fall through to production when local setup fails.
- Check ignored sensitive paths are actually untracked without printing their contents. Confirm
  memory/features/contracts are linked and report stale facts instead of trusting old test counts.

Run non-mutating command forms supported by the installed tools. Commands such as flutter doctor
may initialize caches; disclose required permissions and avoid automatically installing components.

## Report

| Area | Status: ready / blocked / unknown / not selected | Evidence/date | Required action |
| --- | --- | --- | --- |

Store a safe report or session link in shared memory. Distinguish environment readiness, compile
readiness, test results and live-service verification; no one result proves all four. Prioritize
blockers for the requested workflow and continue independent work. After repairs, rerun only the
affected checks plus required project gates. Unavailable required checks remain unverified.
