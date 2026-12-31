---
description: Start, continue or show tracked work - from a request or ticket through intent, plan, build and review to release.
disable-model-invocation: true
argument-hint: "<request, ticket or link> | <item ID> | status | board"
---

# Tracked work

Request: $ARGUMENTS

1. Confirm this is a blueprint project (`docs/PROJECT_SETUP.md` and `docs/FLUTTER_BLUEPRINT.md` exist);
   otherwise suggest the bootstrap skill and stop. If `docs/WORKFLOW.md` or `tool/work.dart` is missing,
   suggest the upgrade workflow, which adds them, and stop.
2. Read `docs/WORKFLOW.md`. It governs every step below. AGENTS.md and the project's docs still apply.
3. Decide what was asked:
   - nothing or `status`: run `dart tool/work.dart status`, say who needs to act on each item, and stop.
   - `board`: run `dart tool/work.dart board --open`, give the file path, and stop.
   - a new logo, color or name for the dashboard: run `dart tool/work.dart customize` with the options in the
     guide, using an image inside the project, then give the file path.
   - an item ID, or a description that matches an open item: run `status` for it, read its files and
     continue from its stage.
   - anything else is a new request, pasted ticket or link: suggest a lane and start an item.
4. Work through the current stage only until it needs the user. Stop for blocking questions, for each
   approval and for the final confirmation. Never record an approval the user did not give.
5. For the plan and the review use the independent architect, as `/flutter-blueprint:plan` and
   `/flutter-blueprint:review` do, at the model level the guide gives.
6. For each build task start the `flutter-blueprint:flutter-blueprint-builder` agent with the model that
   `.project/work/settings.json` maps to the task's level, one task at a time. In Codex use the project's
   `blueprint_builder_low`, `_mid` or `_high` agent when it exists, otherwise an available subagent, otherwise build in order yourself.
7. For Dart MCP use, follow **Discovery and use** in
   `${CLAUDE_PLUGIN_ROOT}/skills/flutter-project-bootstrap/assets/project-template/docs/DART_MCP.md`.
   Run the checks the verify workflow lists. Refresh the board after every stage change.

End each turn with the item's ID, its stage and the one thing needed next. Never push, merge, open a pull
request, change a ticket or release without the user's yes for that action.
