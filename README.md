# Flutter project blueprint kit

A portable starting kit for Flutter projects using BLoC/Cubit, constructor injection, optional
Firebase, and version-committing release scripts. Built from a study of a production Flutter app, with
product details removed and known implementation gaps turned into explicit engineering requirements.

Website: [chayonsinha.com/flutter-blueprint](https://chayonsinha.com/flutter-blueprint/)

**New in 0.10.0:** [tracked work with a dashboard](#track-work-from-request-to-release). Describe a feature or paste a
ticket; the agent asks what it doesn't know, waits for your approval, builds, and records everything.

![The work dashboard: three items need attention, with a count of items at each stage](docs/images/work-dashboard.png)

## Install (Claude Code)

The kit is a Claude Code plugin (`flutter-blueprint`) in its own marketplace (`flutter-blueprint-tools`),
with a shared [Codex plugin](#install-codex) and portable skills. Install the latest version from GitHub:

```text
/plugin marketplace add chayonsinha/flutter-blueprint-kit
/plugin install flutter-blueprint@flutter-blueprint-tools
```

For a shared project, pin it at project scope so collaborators get the same version:

```bash
claude plugin marketplace add "https://github.com/chayonsinha/flutter-blueprint-kit.git#v0.10.1" --scope project
claude plugin install flutter-blueprint@flutter-blueprint-tools --scope project
```

Then ask for a new Flutter app in plain words; the bootstrap skill loads on its own. It includes two
skills, twelve commands, the read-only `flutter-blueprint-architect` agent and the
`flutter-blueprint-builder` agent, with no servers, hooks or automatic third-party installs. Upgrading an existing project: `/flutter-blueprint:upgrade`.
For session-only testing, use `claude --plugin-dir /path/to/a/checkout/plugins/flutter-blueprint`; validation and Codex setup are
in [INSTALL_AND_TEST.md](INSTALL_AND_TEST.md). The version is in
[.claude-plugin/plugin.json](plugins/flutter-blueprint/.claude-plugin/plugin.json). Last field-tested with Flutter 3.50.0 /
Dart 3.14.0 on a new iOS/Android app with GitHub Actions CI, 2026-12-13
([record](research/FIELD_TEST_2026-12-13_NEW_APP_CI.md)). License: [MIT](LICENSE).

## Repository layout

| Path                              | Holds                                                                                                     |
| --------------------------------- | --------------------------------------------------------------------------------------------------------- |
| `plugins/flutter-blueprint/`      | The plugin as installed and submitted: skills, commands, agent, evals, changelog. Documents only.         |
| `reference/project-template/`     | The real, tested reference code and scripts (Dart, `build.sh`, `ci.yml`)                                  |
| `tools/`, `tests/`                | Kit tooling: validator, release prep, the generator for the plugin's reference-code copies, and the tests |
| `.claude-plugin/marketplace.json` | The `flutter-blueprint-tools` marketplace, pointing at the plugin folder                                  |

The plugin directory accepts only documents from publishers it hasn't verified, so the plugin carries
the reference code as Markdown, each file in a fenced block with its SHA-256. After editing anything
under `reference/`, run `python3 -B tools/build_reference_docs.py`; a test fails while the copies are
stale, and another proves each block reproduces its original byte for byte. Bootstrap writes each
block out and checks its hash before editing it.

## Start a new project

1. Install the plugin, or give the agent the path of a kit checkout.
2. Paste [START_HERE.md](START_HERE.md) into Claude Code or Codex.
3. Answer the setup interview. The agent records answers, presents a project plan, and generates
   only the chosen platforms and integrations. No Firebase connection is assumed.
4. Keep the generated AGENTS.md, CLAUDE.md, docs, Feature.md, and `.project/memory/` with the project.

The reusable project files live inside
[the bootstrap skill's assets](plugins/flutter-blueprint/skills/flutter-project-bootstrap/assets/project-template/AGENTS.template.md).
They are templates: unresolved fields are intentional, and must be resolved before dependent work.
The kit ships a tested reference `build.sh` for Android/iOS and reference Dart code;
`deploy.sh` and other targets are specified in the release guide. There is no preconfigured Firebase
application.

## Install (Codex)

Install from GitHub with the Codex CLI. Add `--ref v0.10.1` to the first command to pin a release.

```bash
codex plugin marketplace add chayonsinha/flutter-blueprint-kit
codex plugin add flutter-blueprint@flutter-blueprint-tools
codex plugin list
```

To test a checkout instead, run `codex plugin marketplace add "$PWD"` from its root and keep the
folder available, because the marketplace points to it.

Start a new Codex session in the destination app. Choose the installed skill from the
`$` picker. For example, start with
`$flutter-blueprint:flutter-project-bootstrap Set up this Flutter app`.
In an adopted app, use the architecture skill with one of these requests.

| Codex request                                                                | Purpose                                          |
| ---------------------------------------------------------------------------- | ------------------------------------------------ |
| `$flutter-blueprint:flutter-project-architecture plan add offline search`    | Read-only plan                                   |
| `$flutter-blueprint:flutter-project-architecture feature add offline search` | Plan, get approval, implement, verify and review |
| `$flutter-blueprint:flutter-project-architecture work add offline search`    | Track a change from request to release           |
| `$flutter-blueprint:flutter-project-architecture verify`                     | Check the project and record results             |
| `$flutter-blueprint:flutter-project-architecture review`                     | Read-only diff review                            |
| `$flutter-blueprint:flutter-project-architecture upgrade`                    | Propose a kit migration and wait for approval    |

Both hosts read the same workflow files. Codex can also use an optional project-local
`flutter_blueprint_architect` agent. Bootstrap asks before writing its TOML file.
See [installation checks](INSTALL_AND_TEST.md) for how to test discovery.

## Track work from request to release

Since 0.10.0, `/flutter-blueprint:work <request, ticket text or link>` takes each piece of work through these steps:

1. **Intent:** the agent writes down what you want and asks about anything unclear instead of guessing.
2. **Plan:** you read it, change it and approve it. Small fixes use a quick lane with one approval.
3. **Build:** agents build the approved tasks, on cheaper models where the plan allows.
4. **Your review:** you test. Fixes and new requests are logged until you accept the result.
5. **Done and released:** you choose whether to commit, merge or start the next branch.

Everything is saved in the project under `.project/work/`. `/flutter-blueprint:work board` writes a read-only
dashboard you open in a browser, with each item's intent, plan, approvals, proof, branch, commits and file changes.

![A work item: its stages, approvals, requirements and proof](docs/images/work-item.png)

The dashboard uses your app icon. Its Customize button, or `dart tool/work.dart customize`, sets your own logo, color
and name, and turns glass, ambient light and motion on or off. The screenshots show sample data.

The tool needs only Dart and Git. It records who approved and their words, but can't prove who typed them. It has been
[tried in Claude Code](research/FIELD_TEST_2026-12-31_TRACKED_WORK.md). Codex, Jira, two people working together and
merging through the workflow are untested. Existing projects add it with `/flutter-blueprint:upgrade`. See the
[tracked-work guide](plugins/flutter-blueprint/skills/flutter-project-bootstrap/assets/project-template/docs/WORKFLOW.md).

## Optional Dart MCP

Run `/flutter-blueprint:doctor` in Claude Code or
`$flutter-blueprint:flutter-project-architecture doctor` in Codex to check SDKs, devices
and available tools. Use `run` to launch a debug app, `inspect` to examine widgets,
`debug` to diagnose errors and `ui-check` to check a screen against acceptance criteria.
See the [command examples](plugins/flutter-blueprint/COMMANDS.md).

Bootstrap offers [the official Dart MCP server](plugins/flutter-blueprint/skills/flutter-project-bootstrap/assets/project-template/docs/DART_MCP.md)
separately from the full Flutter plugin. Registration requires approval. The plugin ships
no server and uses CLI or source evidence when tools are unavailable. Existing projects can
use the commands before merging the optional setup guide.

## Command guide

Print the [full command guide](plugins/flutter-blueprint/COMMANDS.md) before setup or from an
existing app. Append `save` to also write `docs/FLUTTER_BLUEPRINT_COMMANDS.md` in the project.
A differing copy requires confirmation before replacement.

| Claude Code                    | Codex                                                       |
| ------------------------------ | ----------------------------------------------------------- |
| `/flutter-blueprint:help`      | `$flutter-blueprint:flutter-project-architecture help`      |
| `/flutter-blueprint:help save` | `$flutter-blueprint:flutter-project-architecture help save` |

## Day-to-day use (Claude Code)

With the plugin loaded, run these from a project that adopted the blueprint:

| Command                                    | Does                                                                                                                   |
| ------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------- |
| `/flutter-blueprint:work <request>`        | Track a change from request to release; `work board` writes the dashboard                                              |
| `/flutter-blueprint:plan <change>`         | Architect PLAN only; edits nothing                                                                                     |
| `/flutter-blueprint:feature <description>` | Plan, wait for your approval, implement with tests, verify, review until APPROVE, update Feature.md and memory         |
| `/flutter-blueprint:verify`                | Format check, analyze, tests (including layer rules) and scope-specific checks; records evidence                       |
| `/flutter-blueprint:review`                | Architect REVIEW of uncommitted changes; read-only                                                                     |
| `/flutter-blueprint:upgrade [version]`     | Plan a reviewed migration from the project's adopted kit version to the installed one; edits nothing until you approve |

They only sequence the project's own AGENTS.md rules and the two skills, and never commit unless the
project authorizes it.

## Install the skills

Skip manual copies for any runtime already loading the plugin. Standalone copies support
bootstrap and architecture planning/review. The twelve workflow documents require the full plugin.

Both skill folders are self-contained; keep the complete bootstrap folder, including `assets/`.
Install both `flutter-project-bootstrap` and `flutter-project-architecture`.

| Agent       | Project-local location         | Optional user-wide location      |
| ----------- | ------------------------------ | -------------------------------- |
| Claude Code | `.claude/skills/<skill-name>/` | `~/.claude/skills/<skill-name>/` |
| Codex       | `.agents/skills/<skill-name>/` | `~/.agents/skills/<skill-name>/` |

For example, copy `plugins/flutter-blueprint/skills/flutter-project-bootstrap/` into
`.claude/skills/flutter-project-bootstrap/` and `.agents/skills/flutter-project-bootstrap/`,
then repeat for the architecture skill. Do not overwrite existing skills without comparing them.
Follow the runtime's current reload/discovery guidance if a newly installed skill is not listed.
The agent can always read the explicit `SKILL.md` path if automatic discovery is unavailable.
If only bootstrap is installed, its bundled architect prompt supports direct planning/review;
missing companion installation is recorded as pending. Independent review is preferred. Self-review
is permitted only where destination instructions allow it; stricter existing gates remain blocking.

To share across projects, install the folders user-wide yourself or ask the agent to install them;
this delivery does not write outside this repository. If you maintain copies for both runtimes,
update both from the same kit version. Project-local instructions remain the source of project facts.

## What is included

- [Required UI skill setup](plugins/flutter-blueprint/skills/flutter-project-bootstrap/assets/project-template/docs/UI_SKILL_SETUP.md):
  check/install frontend-design for Claude Code and Codex before UI work.
- [Tracked work](plugins/flutter-blueprint/skills/flutter-project-bootstrap/assets/project-template/docs/WORKFLOW.md):
  saved intents and plans, approvals, a quick lane, model levels and a local dashboard.
- [UI design guide](plugins/flutter-blueprint/skills/flutter-project-bootstrap/assets/project-template/docs/DESIGN.md):
  design decisions, twelve core UI rules, optional styling, a screen brief and a read-only audit. Try
  “Audit my current app UI against the core UI rules.”
- [Agent plugin selection](plugins/flutter-blueprint/skills/flutter-project-bootstrap/assets/project-template/docs/AGENT_TOOLING.md):
  optional Superpowers, Flutter/Dart, Firebase, browser, security and research tools.
- [Bootstrap skill](plugins/flutter-blueprint/skills/flutter-project-bootstrap/SKILL.md): interview, adaptation, setup, handoff.
- [Architecture skill](plugins/flutter-blueprint/skills/flutter-project-architecture/SKILL.md): change plans and diff reviews.
- Reference Dart code (Result, Failure, BaseRepository, AppProviderSetup), lint configuration and an
  architecture test that enforces the layer direction; see
  [the architecture blueprint](plugins/flutter-blueprint/skills/flutter-project-bootstrap/assets/project-template/docs/FLUTTER_BLUEPRINT.md).
- [Project template](plugins/flutter-blueprint/skills/flutter-project-bootstrap/assets/project-template/docs/PROJECT_SETUP.md):
  project questions, Flutter architecture, Firebase, platforms, releases, testing and memory.
- Field test records ([1](research/FIELD_TEST_2026-11-18_BOOTSTRAP.md), [2](research/FIELD_TEST_2026-12-13_NEW_APP_CI.md), [3](research/FIELD_TEST_2026-12-30_ADOPTION.md), [4](research/FIELD_TEST_2026-12-31_TRACKED_WORK.md)):
  real runs and what they changed in the kit.
- [Verification record](research/VALIDATION.md): checks actually performed on this delivery.

No source-app IDs, Firebase IDs, signing configuration, credentials, fonts, brand colors, catalog
data or release version numbers belong in a new project generated from this kit.

## Maintain it

The template also includes these operational guides:

| Guide                                                                                                                                   | Purpose                                                                             |
| --------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------- |
| [Project health](plugins/flutter-blueprint/skills/flutter-project-bootstrap/assets/project-template/docs/PROJECT_HEALTH.md)             | Toolchain, configuration and selected-platform readiness                            |
| [Dependency upgrades](plugins/flutter-blueprint/skills/flutter-project-bootstrap/assets/project-template/docs/DEPENDENCY_UPGRADES.md)   | Compatible upgrades, tests and recovery                                             |
| [Release recovery](plugins/flutter-blueprint/skills/flutter-project-bootstrap/assets/project-template/docs/RELEASE_RECOVERY.md)         | Failed builds, partial deploys, store rejection and rollback                        |
| [Security/privacy](plugins/flutter-blueprint/skills/flutter-project-bootstrap/assets/project-template/docs/SECURITY_PRIVACY.md)         | Real data, authorization, permissions and lifecycle checks                          |
| [Firebase cost design](plugins/flutter-blueprint/skills/flutter-project-bootstrap/assets/project-template/docs/FIREBASE_COST_DESIGN.md) | Schema/query planning, listener/read/write budgets and backend amplification checks |
| [Localization](plugins/flutter-blueprint/skills/flutter-project-bootstrap/assets/project-template/docs/LOCALIZATION.md)                 | Interview-selected locales, RTL and regional formatting                             |
| [Accessibility](plugins/flutter-blueprint/skills/flutter-project-bootstrap/assets/project-template/docs/ACCESSIBILITY.md)               | UI acceptance and assistive-technology verification                                 |
| [Performance/cost](plugins/flutter-blueprint/skills/flutter-project-bootstrap/assets/project-template/docs/PERFORMANCE_COST.md)         | Measured baselines and project-specific budgets                                     |
| [Adoption audit](plugins/flutter-blueprint/skills/flutter-project-bootstrap/assets/project-template/docs/ADOPTION_AUDIT.md)             | Safe phased adoption into an existing project                                       |
| [Change workflow](plugins/flutter-blueprint/skills/flutter-project-bootstrap/assets/project-template/docs/CHANGE_WORKFLOW.md)           | Short routine plans and fuller major-change plans                                   |
| [Feature flags](plugins/flutter-blueprint/skills/flutter-project-bootstrap/assets/project-template/docs/FEATURE_FLAGS.md)               | Optional flags, cohorts, staged exposure, safe disable and retirement               |
| [Acceptance testing](plugins/flutter-blueprint/skills/flutter-project-bootstrap/assets/project-template/docs/ACCEPTANCE_TESTS.md)       | Critical real user journeys, safe environments and honest coverage                  |
| [Repository hygiene](plugins/flutter-blueprint/skills/flutter-project-bootstrap/assets/project-template/docs/REPOSITORY_HYGIENE.md)     | Secrets, generated files, locks, artifacts and preserved Git state                  |

After bootstrapping, update the destination project's own docs and architect prompt when its
architecture changes. Promote a lesson back into this kit only if it applies to other Flutter apps.
Do not overwrite working projects with later template versions; compare and apply relevant changes.

## Validate changes

Run `python3 -B tools/build_reference_docs.py` after editing `reference/`, then
`python3 -B -m unittest discover -s tests -v` and
`python3 -B tools/validate_package.py --claude` (Python 3, Ruby YAML and Claude CLI required).
Validate a clean copied package with `--root /path/to/copy` if Finder regenerates OS metadata.
See [runtime acceptance scenarios](tests/ACCEPTANCE.md) and
[current execution status](research/IMPLEMENTATION_STATUS.md). Local package validity does not
establish generated-app, release-script or public-directory readiness.

See [versioning and releases](VERSIONING.md) for the shared package/skill version, changelog policy,
release preparation command and GitHub tags. Generated app versions remain independent.
