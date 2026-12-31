---
description: Get an architect PLAN for a change in this Flutter blueprint project, without editing anything.
disable-model-invocation: true
argument-hint: <change to plan>
---

# Plan a change

Change to plan: $ARGUMENTS

If no change was given, ask what to plan and stop.

After confirming project and task scope, follow **Discovery and use** in
`${CLAUDE_PLUGIN_ROOT}/skills/flutter-project-bootstrap/assets/project-template/docs/DART_MCP.md`.
Respect project settings. Use CLI or source evidence when MCP is unavailable.
Use read-only `lsp` symbol lookups to locate declarations. The tool cannot list references, so
search the source for affected callers and layer boundaries.

1. Confirm the current directory is a project that adopted the blueprint: AGENTS.md,
   `docs/PROJECT_SETUP.md` and `docs/FLUTTER_BLUEPRINT.md` exist. If not, say so and suggest the
   `flutter-project-bootstrap` skill; do not plan against templates as if they were project facts.
   When a guide named below is not a file, use the guide map in `docs/PROJECT_SETUP.md`, if it has one.
2. Read Feature.md and `.project/memory/CONTEXT.md`. If the change already exists or is in progress,
   report that before planning.
3. Get the PLAN from an independent architect with the change and the project root. Use the project's
   `project-architect` agent when it is registered, otherwise `flutter-blueprint:flutter-blueprint-architect`.
   Follow the `flutter-project-architecture` skill's PLAN section and agent-portability rules: if no
   independent agent is available, use self-review only where AGENTS.md and the tier permit it, and
   label it `reviewMode: self`.
   For UI scope the plan includes the screen brief from `docs/DESIGN.md` and covers its core UI rules.
4. Present the plan: change class with reason, files and layers, state/DI, tests, risks, and the open
   product or security questions that block dependent work.

If the project has `docs/WORKFLOW.md`, offer to save the result as a tracked work item, and create it only
after the user agrees. Otherwise do not edit, create or delete files, and do not commit. Implementation starts only after the user
approves the plan (or use `/flutter-blueprint:feature` for the full loop).
