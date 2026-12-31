---
description: Review uncommitted changes or audit the current app UI on request, even with a clean working tree.
disable-model-invocation: true
argument-hint: "[focus or base revision, optional]"
---

# Review the current changes

Optional focus or base revision: $ARGUMENTS

After confirming project and task scope, follow **Discovery and use** in
`${CLAUDE_PLUGIN_ROOT}/skills/flutter-project-bootstrap/assets/project-template/docs/DART_MCP.md`.
Respect project settings. Use CLI or source evidence when MCP is unavailable.
Use read-only `analyze_files` diagnostics on changed Dart files and relevant runtime errors
from an already running target. Pass findings to the reviewer. For UI audits include available
widget evidence. Never treat missing live evidence as a pass.

1. Confirm this is a blueprint project (AGENTS.md and `docs/FLUTTER_BLUEPRINT.md` exist); otherwise
   say so and stop.
   When a guide named below is not a file, use the guide map in `docs/PROJECT_SETUP.md`, if it has one.
   If the user explicitly requests a current app UI audit, follow the architecture skill's
   Current app UI audit section and return its findings even when there are no changes.
   Continue to the diff review only if also requested.
2. Collect the scope with `git status --porcelain` and `git diff HEAD` (or the diff against the given
   base revision). Include untracked files by reading them. If there are no changes, say so and stop.
3. Find the approved plan for this work in the conversation, Feature.md or `.project/memory/`. If none
   exists, review anyway and report the missing PLAN under Missing verification.
4. Get the REVIEW from an independent architect: the project's `project-architect` agent when it is
   registered, otherwise `flutter-blueprint:flutter-blueprint-architect`. Give it the project root,
   the full change list, the approved plan and any focus. Follow the `flutter-project-architecture`
   skill's REVIEW section; record `reviewMode: self` honestly if no independent agent is available
   and AGENTS.md permits it. UI changes are reviewed against the core UI rules in `docs/DESIGN.md`.
5. Report the verdict exactly as returned: Blocking, Should fix, Nits, Missing verification, Drift,
   with file:line references.

This command is read-only. Do not fix findings here; the implementer fixes them and runs the review
again until APPROVE.
