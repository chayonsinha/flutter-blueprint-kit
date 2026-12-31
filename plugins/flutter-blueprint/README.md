# Flutter Blueprint

Bootstrap a new Flutter app, or adopt the blueprint into an existing one, with a setup interview
that scales the docs to the project; then plan, build and review changes against BLoC/Cubit layer
rules with a read-only architect.

## Command guide

Run `/flutter-blueprint:help` in Claude Code or `$flutter-blueprint:flutter-project-architecture help`
in Codex to print the [guide](COMMANDS.md). Append `save` to keep it in
`docs/FLUTTER_BLUEPRINT_COMMANDS.md` in your project.

## What you get

- **`flutter-project-bootstrap` skill:** setup interview, project docs and memory, tested reference
  code (Result, Failure, BaseRepository, provider setup, a layer-rules test), optional GitHub Actions
  CI and an Android/iOS release script, each written out and checked against its SHA-256.
- **`flutter-project-architecture` skill:** architecture plans, diff reviews and current app UI audits.
  UI work follows twelve core UI rules, including hierarchy, consistency, accessibility, screen sizes,
  feedback and copy. Ask “Audit my existing screens against the core UI rules.” The audit never
  edits the app.
- **Tracked work:** `work` turns a request or ticket into a saved intent, an approved plan, built tasks and
  a tested result. A local read-only dashboard shows every item, its approvals and its code changes, with your
  own logo and color ([screenshots](https://github.com/chayonsinha/flutter-blueprint-kit#track-work-from-request-to-release)). The
  rules and the small Dart tool live in your project, so other coding agents can use them too.
- **`flutter-blueprint-architect` agent:** read-only planning and review.
- **`flutter-blueprint-builder` agent:** builds one approved task, on a cheaper model when the plan allows.
- **Codex:** Select `$flutter-blueprint:flutter-project-architecture` and request `plan`, `feature`,
  `verify`, `review` or `upgrade`. With approval bootstrap can add a read-only architect prompt
  at `.codex/agents/flutter_blueprint_architect.toml`.
- **Claude Code commands:** `/flutter-blueprint:help`, `:work`, `:plan`, `:feature`, `:verify`, `:review` and `:upgrade`.

Both hosts also support `doctor`, `run`, `inspect`, `debug` and `ui-check`. See the
[command examples](COMMANDS.md) and [optional Dart MCP setup](skills/flutter-project-bootstrap/assets/project-template/docs/DART_MCP.md).
The plugin bundles no server or hooks. Starting Dart MCP may download the official package.
iOS and macOS targets use Swift Package Manager only.

## What it changes on your machine

Bootstrap asks about these changes during setup:

- **Your project files.** It runs `flutter create` for the platforms you choose and writes `AGENTS.md`,
  `CLAUDE.md`, `.claude/agents/project-architect.md`, `docs/`, `Feature.md`, `.project/memory/`, `.project/work/`, `tool/` and the
  reference code; with your choices also `.github/workflows/ci.yml` and `build.sh`. It turns on Swift
  Package Manager in that project's `pubspec.yaml` and adds `flutter_bloc` and `equatable`. In an
  existing project it shows an adoption plan first and merges rather than overwrites.
- **Git.** It commits only if you allow it in the interview, and never pushes or deploys on its own.
- **Other plugins and skills.** It never installs a plugin, marketplace, MCP server or skill pack
  without asking. Before each one (for example Anthropic's `frontend-design`, which it recommends for UI
  work) it names the tool, its source and the settings it would change, and installs only if you say
  yes; otherwise it links the tool's own install instructions.
- **Nothing else.** It doesn't change your global Flutter settings or anything outside the project
  folder, unless you agree to it when asked (for example installing a tool user-wide).

## Use

In an empty folder, ask in plain words, for example "Start a new Flutter app here: a pantry tracker".
The bootstrap skill loads on its own and interviews you before generating anything.

Source, tests, changelog and field-test records:
[github.com/chayonsinha/flutter-blueprint-kit](https://github.com/chayonsinha/flutter-blueprint-kit).
License: [MIT](LICENSE).
