# Field test 1 — new-project bootstrap (2026-11-18)

Kit 0.1.0 at `cbcdb17`, run by Claude Code (Opus 5.5) on a new iOS/Android app with no backend, auth,
flags or CI, local persistence, a single environment and `build.sh` only. The test app's initial
commit is `7f5a773`. Toolchain: Flutter 3.50.0, Dart 3.14.0, Xcode 27.2, AGP 9.3.1, Gradle 9.5.0,
Kotlin 2.4.20, JDK 21, macOS. Not exercised: adopting an existing app, Firebase, auth, flavors, CI,
deploy.sh, flags, web/desktop and deep links.

## What worked (kept unchanged)

- The independent architect REVIEW caught a blocking release race the implementer missed.
- Interviewing before decisions, with answers tagged as owner choice, agent proposal or verified fact.
- Explicit authorization limits: cloud, global config, commits and secrets.
- "Report checks actually run" led to a mutation check that exposed a test that could not fail.
- The fixed architecture, required frontend-design, shared memory plus Feature.md, and release
  signing without a debug fallback.

## Findings and resolution in 0.2.0

| # | Finding (impact) | Resolution |
| --- | --- | --- |
| 3.1 | No reference `build.sh`; the blocking defect came from a hand-written script (high) | Fixed: `scripts/build.sh` plus a stubbed suite ships in the template, run by the kit's unit tests. A new timing-free lock-order scenario was mutation-checked against a lock-after-read mutant |
| 3.2 | Ceremony doesn't scale with project size (high) | Fixed: `docs/PROJECT_TIERS.md` adds prototype/product/regulated tiers. PLAN and REVIEW stay mandatory in every tier |
| 3.3 | Health check missed global `flutter config`; SPM off created CocoaPods silently (medium) | Fixed: PROJECT_HEALTH reads `flutter config --list`; PLATFORMS documents the pubspec SPM override and a no-Podfile check |
| 3.4 | Inconsistent IDs after `flutter create` (medium) | Fixed: bootstrap phase D compares the IDs |
| 3.5 | Dart & Flutter plugin conflicts with the architecture (medium) | Fixed: AGENT_TOOLING warning plus an AGENTS.md "This project" override paragraph |
| 3.6 | Interview missed backups, initial-commit permission and keystore source (medium) | Fixed: added to PROJECT_SETUP |
| 3.7 | Template docs link to omitted guides (low) | Fixed: `<!-- if:... -->` blocks, a pruning plus link-check step, and a validator rule. Correction: most mentions were already plain-text conditional prose; only a few real links broke |
| 3.8 | Project architect agent unavailable during bootstrap (low) | Fixed: the bootstrap names the plugin's `flutter-blueprint-architect`, else a general-purpose or forked subagent given the bundled prompt. Correction: the plugin agent existed but the kit was read by path, not installed |
| 3.9 | Flutter 3.50 template uses `material_ui` (low) | Confirmed against the local SDK template; noted in PLATFORMS, with the tested toolchain recorded |
| 3.10 | DATA_CONTRACTS "setString returns true" (low) | Misattributed: that text came from the agent's draft, not the kit. Added general wording on acknowledgement in terms of the actual API |
| 3.11 | Codex parity can't be checked from Claude (low) | Fixed: a manual Codex check in AGENT_TOOLING |

Added by the kit review: the bootstrap SKILL.md is now a numbered phase checklist; the validator ignores
gitignored OS files; source-app references were removed from the template, and a validator rule keeps
them out.

## Next

Field test 2: adopt an existing app. That run must exercise ADOPTION_AUDIT, the rule against inheriting
the source app's identity, and preserving existing work. The test app's own `build_sh_test.sh` predates the new
lock-order scenario and should take it from the reference suite.
