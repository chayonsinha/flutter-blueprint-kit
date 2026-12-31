---
description: Plan a reviewed migration of this Flutter blueprint project to the installed kit version, without editing anything until approved.
disable-model-invocation: true
argument-hint: "[target kit version, optional]"
---

# Upgrade to a newer kit version

Optional target version: $ARGUMENTS (default: the installed kit version).

Kit updates are reviewed migrations (the kit's VERSIONING.md, "Existing projects"). This command plans
one; it never copies kit files over tailored project files.

After confirming project and task scope, follow **Discovery and use** in
`${CLAUDE_PLUGIN_ROOT}/skills/flutter-project-bootstrap/assets/project-template/docs/DART_MCP.md`.
Respect project settings. Use CLI or source evidence when MCP is unavailable.
For applicable SDK or dependency changes use read-only `read_package_uris` or `lsp` to
compare installed APIs with migration requirements. Preserve existing MCP choices.

1. Confirm the current directory is a project that adopted the blueprint: AGENTS.md,
   `docs/PROJECT_SETUP.md` and `docs/FLUTTER_BLUEPRINT.md` exist. If not, say so and suggest the
   `flutter-project-bootstrap` skill instead.
   When a guide named below is not a file, use the guide map in `docs/PROJECT_SETUP.md`, if it has one.
   A change to a mapped guide is merged into the document the map names; a deferred guide stays deferred
   unless the user asks for it.
2. Read the adopted kit version, source revision and date from the "Blueprint kit version" row of
   `docs/PROJECT_SETUP.md`. If it is UNRESOLVED or not a MAJOR.MINOR.PATCH version, report that and ask
   the user for it (from Git history, the handoff or the installed skill copies' VERSION files); do not
   guess from file contents.
3. Read the installed kit version from `${CLAUDE_PLUGIN_ROOT}/.claude-plugin/plugin.json` and the
   kit's `${CLAUDE_PLUGIN_ROOT}/CHANGELOG.md`. A given target must exist in the changelog and not be
   newer than the installed kit. If the adopted version equals the target, report "already current"
   and stop. If it is newer, report the mismatch and stop.
4. Collect every changelog section above the adopted version up to and including the target, oldest
   first, plus `Unreleased` only if the user asked for it. Also note retained deferred migrations from
   `.project/memory/CONTEXT.md` or the last handoff.
5. For each change, decide what it means for this project and classify it. An entry starting with
   `Kit only:` is **not applicable** without further comparison; assess every other entry:
   - **apply**: the project uses the affected guide, code, script or workflow. Compare the installed
     template file (`${CLAUDE_PLUGIN_ROOT}/skills/flutter-project-bootstrap/assets/project-template/`,
     where `AGENTS.template.md`, `CLAUDE.template.md` and `architect-agent/` stand for `AGENTS.md`,
     `CLAUDE.md` and `.claude/agents/`; code and scripts are the fenced blocks under `assets/reference-code/`)
     with the project's copy and describe the merge, keeping project-specific instructions, invariants,
     configuration, memory and code. Respect the changelog's migration notes.
   - **optional**: an improvement the changelog marks optional, or a newly offered optional guide or
     template the setup interview did not select. Name the interview choice it depends on.
   - **not applicable**: the project did not adopt what changed (for example an unselected platform,
     Firebase or CI), or it only affects kit tooling, commands or the plugin itself.
   - **tooling only**: installed skill copies in `.claude/skills/` and `.agents/skills/` must be
     updated together and their VERSION files must match; plugin-loaded copies need a reload only.
     A project that pins the plugin to a tag in `.claude/settings.json` moves the pin by re-adding the
     kit's marketplace at the new tag, at project scope, and then updating `flutter-blueprint` at
     project scope, per the kit README's install section; editing the `ref` in the file alone does not
     update the installed plugin. Commit the settings change with the
     upgrade.
6. Get the PLAN from an independent architect, as `/flutter-blueprint:plan` does, with the classified
   list as the change. Give it the adopted and target versions and the exact location of the
   "Blueprint kit version" row (file and line) so it does not have to search for the marker. Classify it with `docs/CHANGE_WORKFLOW.md`: reference-code, architecture-rule,
   release-script and analysis changes are at least feature scope, and loosening a layer rule needs an ADR.
7. Present the migration plan: versions (adopted → target), each item with its class, reason, files and
   checks, the order to apply them, what is deferred and why, and open questions.

Do not edit, create or delete files, and do not commit, until the user approves the plan. After approval,
apply the approved items through the normal feature loop (`/flutter-blueprint:feature` steps 4–7: tests,
the checks `/flutter-blueprint:verify` lists, run directly since you cannot invoke user-only commands,
then the architect REVIEW). Update the "Blueprint kit version" row with the new
version, source revision and date only after the applied items pass their checks. Record deferred items
in `.project/memory/CONTEXT.md` so the next upgrade picks them up.
