---
description: Run this Flutter blueprint project's required checks (format, analyze, tests, layer rules) and record the evidence.
disable-model-invocation: true
argument-hint: "[extra scope, optional]"
---

# Verify the project

Optional extra scope: $ARGUMENTS

After confirming project and task scope, follow **Discovery and use** in
`${CLAUDE_PLUGIN_ROOT}/skills/flutter-project-bootstrap/assets/project-template/docs/DART_MCP.md`.
Respect project settings. Use CLI or source evidence when MCP is unavailable.
Use available `analyze_files` and focused `run_tests` for supplemental diagnostics when useful.
Record these separately. Always run the required CLI checks below even if MCP reports success.

1. Confirm this is a blueprint project (`docs/PROJECT_SETUP.md` and `docs/FLUTTER_BLUEPRINT.md` exist);
   otherwise say so and stop.
   When a guide named below is not a file, use the guide map in `docs/PROJECT_SETUP.md`, if it has one.
2. Run from the project root with the project's pinned toolchain, and capture each exit status:
   - `dart format --output=none --set-exit-if-changed` on the changed Dart files
     (from `git status --porcelain`); do not reformat the whole tree.
   - `flutter analyze`
   - `flutter test` (this includes `test/architecture/layer_rules_test.dart` when it was adopted)
   - `dart tool/work.dart check` when that file exists
   - the checks `docs/TESTING.md` requires for the changed areas or the requested scope, such as the
     release-script suite or emulator rule tests, when their tools are available.
3. Report each check as passed, failed (with the relevant output) or NOT RUN with its reason. A
   missing tool, device or emulator is NOT RUN, never a pass.
4. Add the commands, date, scope and results to the current session note in `.project/memory/`
   (create one from `sessions/TEMPLATE.md` if none exists for today), without copying secrets or
   long logs.

Do not change source to make a check pass in this command. Report failures and let the user decide.
