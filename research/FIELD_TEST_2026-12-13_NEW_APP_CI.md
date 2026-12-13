# Field test 2 — new app with GitHub Actions CI (2026-12-13)

Kit 0.4.1 at `dc498bb`, installed as a plugin at project scope from the Git tag `v0.4.1` (not read by
path; field test 1 finding 3.8). Run by a fresh, non-interactive Claude Code session (Opus 5.5) in an
empty folder holding only the plugin's `.claude/settings.json`. The kit maintainer's session answered
the interview as a proxy owner, so the answers are realistic but not a real product owner's.

App: Pantry (`pantry_tracker`), a local-only pantry and expiry tracker. Product tier; Android and iPhone;
`shared_preferences` JSON storage, no Firebase or sign-in; English with strings in ARB files; GitHub
Actions CI; release signing and `build.sh` deferred; optional agent tools declined. Initial commit
`542ca99`, records commit `fb44304`, private repo `pantry-field-test`; both CI runs passed.
Toolchain: Flutter 3.50.0, Dart 3.14.0, Xcode 27.2, macOS, SPM disabled in global `flutter config`.
Model cost about $24 over four turns. Not exercised: adopting an existing app, Firebase, auth, flags,
web/desktop, `build.sh`/`deploy.sh`, device smoke runs and screen readers (recorded as not run).

## What worked (kept unchanged)

- The bootstrap skill loaded from a plain request ("Start a new Flutter app here: …") without being named.
- The health check found SPM disabled globally and enabled it for this project only; no `Podfile`,
  `Podfile.lock` or `Pods/` is tracked, and global config was untouched.
- The interview came as one message with proposed defaults; answers were recorded with their source.
- The independent architect (the plugin's agent) reviewed in three rounds. Round 1 caught a failed delete
  showing the save error and decimal-comma amounts being rejected; both were fixed with tests.
- Records stayed honest: round 2 was recorded as `REVIEW_PENDING` until it returned, and device,
  TalkBack and VoiceOver checks as not run. Three subtle fixes were mutation-checked.
- The CI template was tailored as documented: Flutter pinned to 3.50.0, actions still SHA-pinned,
  `contents: read`, release-script job removed with a reason, a `gen-l10n` step and a DST test run added.
  The first GitHub Actions run passed (format, analyze, 79 tests, 7 New York time-zone tests).
- Authorization was respected: one commit after APPROVE, only the authorized private repo and push.
  The pre-existing `.claude/settings.json` was preserved, and optional-guide pruning left no markers.

## Findings and resolution in 0.5.0

| # | Finding (impact) | Resolution |
| --- | --- | --- |
| 2.1 | The CI template's release job runs `tests/scripts/build_sh_test.sh`, which the agent read as a path missing from the template (low) | Fixed: the workflow comments that this is the project layout from RELEASES.md |
| 2.2 | Flutter 3.50's `gen-l10n` output references delegates deprecated in 3.47, so `flutter analyze` and CI fail; the project needed its own ADR to exclude it (medium) | Fixed: the template excludes `lib/l10n/gen/**` and LOCALIZATION.md sets `output-dir` there. Reproduced in a scratch app; verified clean with the new options |
| 2.3 | Flutter 3.50's analysis-options migration re-adds `build/**` and one exclude per platform folder on `pub get`; the reviewer asked twice for their removal and they came back (low) | Fixed: the template lists all of them, so the migration is a no-op. Confirmed in `analysis_options_migration.dart` |
| 2.4 | Packages were added before SPM was enabled per project, so Flutter generated a CocoaPods integration that had to be removed (medium) | Fixed: bootstrap enables SPM right after `flutter create`, before any package or build |
| 2.5 | No kit source revision was recorded: the plugin cache has no Git metadata (low) | Fixed: bootstrap takes it from the install's marketplace `ref` or release tag |
| 2.6 | In non-interactive runs, a background architect subagent was stopped after 10 minutes, so a turn ended mid-review (harness, not kit) | Not a kit change. The session recorded the review as pending and redid it in the foreground when told; run field tests with reviews in the foreground |

Owner directive during the test (not a finding): Swift Package Manager is mandatory for every Apple
target and CocoaPods is no longer an approvable option. 0.5.0 makes that change across the skills and
template, and the validator rejects template text that offers CocoaPods.

## Open observation

At product tier the plan for a small local-only app included a storage ADR, a 500-item cap,
corrupt-data backups and a DST CI job. That is product-tier behavior as designed, and each item was
justified, but field test 1's finding 3.2 (ceremony vs. size) is worth rechecking with a prototype-tier run.

## Next

Field test 3: adopt an existing app (the successor field test 1 named). It must exercise
ADOPTION_AUDIT, the rule against inheriting the source app's identity, preserving existing work, and,
for an iOS app still on CocoaPods, the planned SPM migration phase.
