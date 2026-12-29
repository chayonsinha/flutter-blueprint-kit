# Agent plugins, skills and MCP setup

Interview the owner about optional tooling. Before installing any missing tool (plugin, marketplace,
MCP server or skill pack), ask the user, naming it, its source and the scope it changes, and install
only after they say yes; a selection in the interview is not that yes. If they decline or an install
needs user action, link the tool's own install instructions and record it pending.
This is developer tooling, not Flutter pubspec dependencies. Never copy a workstation's entire
plugin list, OAuth grants, settings, hooks, MCP configuration or credentials into the new project.

## Tool selection

| Tool | Policy | Purpose / boundary |
| --- | --- | --- |
| Kit bootstrap and architecture skills | Required | Shared conventions and architect plan/review |
| Anthropic frontend-design | Required for UI | Follow [UI_SKILL_SETUP.md](UI_SKILL_SETUP.md); implementer and architect load it |
| Superpowers | Recommended; interview choice | Planning, debugging, testing, review, optional agent workflows |
| Official Flutter/Dart agent tools | Recommended; interview choice | SDK diagnostics, runtime inspection, widget/test workflows |
| Firebase MCP/plugin | Optional when Firebase is selected | Authorized backend work; does not replace CLI, rules tests or deploy scope |
| Chrome DevTools MCP or existing browser tool | Optional for web | Interaction, screenshots, console/network/performance |
| Claude Security | Optional; explicit scan scope | Security review; separate from architect approval and rules tests |
| GitHub integration | Optional | Repository/PR work when requested; git/gh may suffice |
| Context7 or Firecrawl | Optional | Current documentation/research; existing browsing may suffice |
| Swift/clang language servers | Optional for native work | Useful for Swift/C/C++; unnecessary for ordinary Dart work |

Ask which optional tools to enable, including whether the owner wants Superpowers' additional
workflow. Do not install security scanners, external research services or browser servers by default.
Do not make paid tools or unrelated integrations prerequisites. Installed/disabled does not mean
selected, and enabled settings do not prove a live MCP connection.

## Discover, install and verify

1. Inspect available runtime skills/tools and safe metadata (names, status, scope, version); do not
   print secret-bearing MCP settings. Check project and user configuration.
2. Record required/selected/declined tools in PROJECT_SETUP.md. Reuse working installations.
   Validate publisher/source and current runtime installation instructions before executing commands.
3. Claude Code: use `/plugin` discovery or `claude plugin list`. Resolve the current marketplace
   entry, then install it at project scope from the destination if that scope is chosen/permitted,
   following [Claude Code's plugin instructions](https://code.claude.com/docs/en/discover-plugins). Add a missing verified marketplace only as
   needed. Do not invent repository paths from plugin names; entries can point externally.
4. Codex: use the supported connected-plugin flow for tool integrations, or its skill installer for
   portable skill directories. Claude plugin settings are not a Codex install format. Follow provider
   instructions for MCP configuration/authentication and retain license/resources for skills.
5. Preserve settings. Obtain required runtime approvals/sign-in; never copy tokens. Reuse a sufficient
   browser/SDK integration instead of duplicating it. Do not choose global scope without authorization.
6. Verify installed/enabled/loaded/connected separately. Confirm skill visibility/load and a safe
   read-only tool operation for MCP where applicable. Report unsupported runtimes truthfully and
   record source/version/scope plus remaining user action. Configuration alone proves no connection.

Frontend-design absence blocks dependent UI work unless explicitly waived. Optional unselected
tools do not block implementation. If a selected tool is unavailable, a sufficient built-in alternative
may be used with disclosure unless the owner requires that provider; ask if it changes agreed scope.
Continue independent work during user-only setup.

## Tool-specific sources and constraints

- Superpowers: resolve its marketplace entry or follow the
  [publisher repository](https://github.com/obra/superpowers) for the active agent. Project rules
  and user choices prevail. Do not install a Claude session hook into Codex as if it were portable.
- For Dart MCP alone, follow [direct SDK setup and discovery](DART_MCP.md). Prefer this
  when only SDK tools are needed. Reuse an existing server from the official plugin.
- For the optional full Flutter/Dart plugin, follow the [Flutter team's setup](https://docs.flutter.dev/ai/get-started). Generic
  architecture/state skills must not replace BLoC/Cubit, repositories or the approved folder convention.
  Dart MCP is development tooling, not a production dependency.
- Firebase: follow [Firebase MCP documentation](https://firebase.google.com/docs/ai-assistance/mcp-server).
  Keep Firebase CLI deployment authoritative; verify deployed behavior rather than cached MCP output.
- Browser: [Chrome DevTools MCP](https://github.com/ChromeDevTools/chrome-devtools-mcp) is one option;
  an available built-in browser may suffice. Scope browser profile/auth/data access appropriately.
- Security: verify the current official Claude Security listing before installation; source-machine
  settings and registry can name different marketplaces. Do not guess the identifier or trigger a
  whole-repository scan merely because the plugin is enabled.

The official Dart & Flutter plugin bundles an architecture skill that recommends MVVM with
ChangeNotifier, plus guidance on code-generated serialization. Its individual skills can't be
disabled. If the plugin is selected, keep it and record the conflict in the AGENTS.md "This project"
override paragraph, which states that the kit's architecture and handwritten codecs take precedence.
Its MCP server and testing/analysis help remain useful.

Some community Flutter packs prescribe Riverpod, Drift, different layers or code generation. Do not
enable their state/architecture skills wholesale. Use compatible testing/accessibility/performance
guidance selectively. Altering this kit's fixed architecture requires a user decision.

## Manual Codex check (owner)

Claude can't verify Codex discovery. After bootstrap, the owner runs this from the project root:

1. If the Dart MCP server was selected for Codex, follow [discovery](DART_MCP.md) in Codex.
   Register only if missing and separately approved.
2. Start Codex in the project and send: "List the skills you can load from the installed plugin or .agents/skills, then print
   the contents of each blueprint skill's VERSION file and say whether frontend-design is available."
3. Expected: `flutter-project-bootstrap` and `flutter-project-architecture` listed with the same version
   as the kit record in docs/PROJECT_SETUP.md, and frontend-design available. A missing skill, a
   version mismatch or an unavailable MCP server is recorded below with its next action. Codex's
   claim is evidence of discovery, not of correct use.

## Recorded tools

| Tool | Required/selected/declined | Runtime | Source/version/scope | Installed/enabled/loaded/connected | Next action |
| --- | --- | --- | --- | --- | --- |

No optional tools are selected until the interview records the owner's choices.
