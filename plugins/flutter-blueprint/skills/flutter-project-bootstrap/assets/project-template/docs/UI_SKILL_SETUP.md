# Required frontend-design skill

Use Anthropic's frontend-design skill before planning, implementing or reviewing widgets, screens,
dialogs, layout, styling, copy placement or motion. Both the implementer and architect must load it
in their own context; a parent's invocation does not prove a subagent read it. Backend-only work
and non-UI preparation may proceed without it. If unavailable, complete installation before dependent
UI work; do not silently substitute a generic design checklist. An explicit user waiver may change
this requirement for a named task; record it and do not claim the skill was used.

[DESIGN.md](DESIGN.md) holds the design decisions, core UI rules, screen brief and audit instructions.
Apply the skill together with them: the core UI rules are required, the optional styling is the user's choice.

## Check first

Inspect the current runtime's available skills/plugins and local project installation. A settings
entry or cached file alone does not prove the skill is active. Prefer an existing genuine installation;
do not overwrite or reinstall it unnecessarily. Record provider/source, scope, version or revision,
path/invocation name and load status in PROJECT_SETUP.md. Read the skill when beginning UI work.

Official sources (verified 2026-11-17; recheck before future installs):

- [Anthropic frontend-design plugin](https://github.com/anthropics/claude-plugins-official/tree/main/plugins/frontend-design)
- [Skill source](https://github.com/anthropics/claude-plugins-official/blob/main/plugins/frontend-design/skills/frontend-design/SKILL.md)
- [Claude plugin installation documentation](https://code.claude.com/docs/en/discover-plugins)

## Claude Code

From the destination project, inspect `claude plugin list` or the Installed tab in `/plugin`.
If absent, install `frontend-design` from Anthropic's official marketplace
(`claude-plugins-official`), following [Claude Code's plugin instructions](https://code.claude.com/docs/en/discover-plugins); add that
marketplace first if it is not registered. Prefer project scope for a shared project; use
local/user scope only when selected or required by the user's environment.

The `/plugin` panel offers the same installation interactively; the user selects scope and completes it. Follow the actual installation summary
for activation/reload instructions. Verify the enabled plugin and skill availability, normally
`frontend-design:frontend-design` (slash command `/frontend-design:frontend-design`). Do not claim
success from opening the panel. A committed project settings entry does not download the plugin
for collaborators; each machine must install it. Remote/cloud sessions may require their own setup.

## Codex

Claude plugin installation does not install a Codex skill. If frontend-design is already available
in Codex, load that verified skill. Otherwise use the runtime's skill installer to install the complete
skill directory from the official repository into project-local `.agents/skills/frontend-design/`
or a user-selected supported user-wide directory. The source path is
`anthropics/claude-plugins-official`, `plugins/frontend-design/skills/frontend-design`.
Use the installer actually available; do not assume another machine's helper-script path exists.
Preserve license notices and any referenced resources; inspect their resolution before use. If a
license/resource lives outside the skill directory, retain it from the same revision as required.
Do not bundle a rewritten imitation or copy the whole Claude plugin as though Codex executes it.

If no installer exists, follow the skill publisher's own installation instructions, record the
revision/source and keep the skill intact in the selected location. Verify SKILL.md and its
references, then follow the runtime's current discovery/reload guidance. If automatic discovery is
pending, explicitly read the installed SKILL.md before UI work and disclose the discovery state.

## Installation authorization and failures

Installing frontend-design changes the user's plugin settings, so ask first: name the plugin, its
source (Anthropic's official marketplace) and the scope (project by default), and install only after
the user says yes. A request to set up this kit is not that yes. Respect sandbox,
network, plugin trust, organization policy and write approvals; never bypass them. Do not choose a
global install or change unrelated plugin settings without scope authorization. If installation
needs a user-only panel, blocked network or an approval, provide the exact verified command/action,
explain the blocker and keep UI work pending. Continue independent non-UI work. Do not ask again
in the same session once the user has answered, and do not treat pending installation as installed.

## Apply to Flutter

Use the skill's visual-direction, typography, layout, interaction and craftsmanship guidance inside
the project's approved docs/DESIGN.md, ThemeData/ColorScheme/ThemeExtensions and metric tokens.
Implement Flutter widgets with BLoC/Cubit architecture; web/React/CSS examples do not authorize a
framework change, HTML wrappers or new state libraries. Keep approved branding, accessibility,
responsive behavior and reduced motion. New design choices require the normal project decisions.

PLAN records skill loaded/source and design tokens used. REVIEW checks the same requirement and
actual UI behavior. Missing required skill load without an explicit waiver is a Should fix item;
do not issue APPROVE for dependent UI work until resolved.
