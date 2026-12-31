# Changelog

## Unreleased

No changes yet.

## 0.10.1 — 2027-01-01

- Kit only: The plugin has a website with install steps, commands and help, and its homepage link now opens it:
  https://chayonsinha.com/flutter-blueprint/

## 0.10.0 — 2026-12-31

- Tracked work: docs/WORKFLOW.md takes each request or ticket through intent, plan, build, your review and
  release. Each item is saved in `.project/work/` with its questions, approvals, fixes and proof. Small
  changes use a quick lane with one approval.
- Start with `/flutter-blueprint:work` and a request, ticket text or link; `work board` writes the dashboard.
- `tool/work.dart` creates and checks work items and writes a read-only dashboard with documents, approvals,
  branch, commits and file changes, including items on other branches. It needs only Dart and Git.
  Approvals are tied to the exact document text, so later edits need a new approval.
- The dashboard leads with what needs you and carries your brand: the app icon by default, or your own logo, color
  and name through its Customize button or `dart tool/work.dart customize`. Text stays readable on any brand color.
  Click a stage to filter by it. Glass, ambient light and motion can be turned off.
- The log names who acted, for example "Claude Code for Dana"; approvals keep the person's name and words. An
  owner may approve their own work unless a second approver is required.
- Tried by agents in a throwaway app before release; seven findings fixed
  ([record](https://github.com/chayonsinha/flutter-blueprint-kit/blob/main/research/FIELD_TEST_2026-12-31_TRACKED_WORK.md)).
- Low, mid and high model levels per assistant in `.project/work/settings.json`, and an optional second approver.
- The optional GitHub Actions workflow runs `dart tool/work.dart check`. Merge it only together with `tool/`.
- Reference code can be extracted with one command instead of being retyped.
- Migration: optional for existing projects. Add docs/WORKFLOW.md and `tool/`, then merge the tracked-work
  sections of AGENTS.md, CHANGE_WORKFLOW.md, MEMORY.md and PROJECT_SETUP.md. Start with new work; old records
  stay where they are.
- Kit only: Add the `work` command, the `flutter-blueprint-builder` agent and optional Codex builders. Feature
  uses tracked work when the project has it; plan, verify and architect reviews know about it.

## 0.9.0 — 2026-12-31

Field test 3 adopted the kit into a live app
([record](https://github.com/chayonsinha/flutter-blueprint-kit/blob/main/research/FIELD_TEST_2026-12-30_ADOPTION.md)):

- Fix `build.sh` exiting 0 on macOS's Bash 3.2 when the script stopped on an unset variable. It now
  fails unless it reached its last line. Projects using the reference script should merge the
  `finished`/`on_exit` change and the new crash scenario in `tests/scripts/build_sh_test.sh`.
- The layer rule test has a `_datedExceptions` list for violations an app already had at adoption. Each
  entry names one violation, its ADR and date; new violations still fail and fixed ones must be removed.
- The layer rule test also rejects Firebase packages in `lib/presentation/` and `lib/logic/` (except
  `lib/logic/providers/`), `lib/data/services/` in `lib/presentation/`, and covers `lib/logic/bloc/` and
  `lib/logic/cubit/`. Migration: merging it can fail existing code. Fix the reported imports, or list
  them as dated exceptions under an ADR.
- Adopted apps can map kit guides to their own documents with a guide map in docs/PROJECT_SETUP.md
  instead of copying every guide. Optional for existing projects; see docs/ADOPTION_AUDIT.md.
- Kit only: Plan, feature, verify, review, upgrade and the architect use the guide map. Verify identifies
  a project by docs/PROJECT_SETUP.md and docs/FLUTTER_BLUEPRINT.md, no longer docs/TESTING.md.

UI design:

- UI design guidance now lives in one place, docs/DESIGN.md: a design decisions table, twelve core UI
  rules, optional styling, a screen brief, review severity and the audit. The core rules (hierarchy,
  progressive disclosure, consistency, contrast, accessibility, proximity, alignment, screen sizes,
  feedback, familiar patterns, copy and shortcuts) are adapted from Figma's UI design principles guide
  to Flutter, with Android and iOS target sizes.
- Changed requirement: UI plans include a screen brief, and reviews apply the core rules. The former six
  principles were all optional. Hierarchy and type scale are now core; the 8-point grid, full-bleed
  hero, layered glass and ambient light stay optional, joined by the 60-30-10 color balance.
- Migration: merge the new DESIGN.md sections and keep the project's recorded decisions. Also merge the UI
  lines in AGENTS.md, the project architect, UI_SKILL_SETUP.md, ACCESSIBILITY.md, FLUTTER_BLUEPRINT.md
  and TESTING.md. Existing screens need no redesign; the rules apply to new and changed UI.
- Kit only: Plan, feature, review and ui-check use the brief and core rules.

## 0.8.1 — 2026-12-30

- Dart MCP guidance: read-only work keeps `applyFixes` off in `analyze_files`, and an empty
  `get_runtime_errors` result no longer counts as a clean app, because the server can miss errors
  raised before it connected. Projects that adopted docs/DART_MCP.md can merge its read-only rule.
- Kit only: The plan command searches the source for callers, since the MCP `lsp` tool cannot list
  references. The README installs both hosts from GitHub, and kit CI runs the Codex install test.

## 0.8.0 — 2026-12-29

- Optional Dart MCP setup for Claude Code and Codex. Merge the Dart MCP choice in
  PROJECT_SETUP.md and the AGENTS.md and AGENT_TOOLING.md guidance with docs/DART_MCP.md if desired.
  Reuse existing connections. No automatic registration or new app dependencies.
- Kit only: Add doctor, run, inspect, debug and ui-check. Plan, feature, review, verify and
  upgrade can use available Dart tools. CLI checks remain required. Refresh saved command
  guides with help save.

## 0.7.0 — 2026-12-28

- Kit only: Add `help` and `help save` for Claude Code and Codex. The guide covers setup,
  adoption, UI audits, fixes, checks and upgrades. The feature workflow now handles bug fixes
  on existing features explicitly.

- Add six optional design principles for Flutter UI work and a read-only audit of existing
  screens, available through the architecture skill or an explicit UI audit request in review.
  Existing projects can merge the optional principles and audit sections into docs/DESIGN.md
  and the references in AGENTS.md, docs/UI_SKILL_SETUP.md and docs/ADOPTION_AUDIT.md.
  Keep approved theme tokens and project decisions. No app redesign is required.

## 0.6.6 — 2026-12-20

- Add a Codex marketplace catalog and portable plugin manifest. Claude Code keeps its existing
  commands and architect agent. Both runtimes use the same two skills and project templates.
- In Codex, select `$flutter-blueprint:flutter-project-architecture` and request `plan`, `feature`,
  `verify`, `review` or `upgrade`. The full plugin includes the five shared workflow documents.
  Standalone skill copies still support bootstrap and architecture planning and review.
- Offer a project-local Codex architect at `.codex/agents/flutter_blueprint_architect.toml` with
  owner approval. Bootstrap skips duplicate skill copies for runtimes already loading the plugin.
- Restore the Android/iOS `build.sh` and its 82-scenario suite to the bootstrap skill for Claude Code
  and Codex. When release tooling is selected, bootstrap writes both files from bundled Markdown,
  verifies their hashes, configures the script and runs the stubbed tests. No manual copy is needed.

- Kit only: Keep both plugin manifests and both skill versions synchronized. Check the marketplace
  paths, test installation and skill discovery in a temporary Codex profile, and verify that the
  bundled scripts match their tested originals byte for byte.

Migration is optional. Existing scripts are unchanged. Projects that skipped the scripts in 0.6.5
can adopt them through the release guide after reviewing any existing build tooling. Existing
Claude Code installations need no configuration changes. Install the plugin separately in Codex
to use the five workflows there.

## 0.6.5 — 2026-12-14

Plugin directory automated review (v0.6.4 was refused over the release script):

- The tested Android/iOS release script (`build.sh`) and its 82-scenario suite are no longer shipped in
  the plugin. They stay in the kit repository, tested as before; the reference code index links them
  with their SHA-256 hashes, and bootstrap asks the user to copy them in (it never downloads them),
  then checks the hashes before editing. The review flagged the shipped script as able to reach the
  plugin's icon and the suite's stub tools as a download-and-run pattern.
- Changelog wording no longer shows plugin or package-manager commands.

Migration: none for adopted projects; their copies of `build.sh` and the suite are unchanged.

## 0.6.4 — 2026-12-14

Plugin directory policy: the plugin must ask before installing anything and the listing must say what
it changes.

- The bootstrap never installs a plugin, marketplace, MCP server or skill pack, or copies skills into a
  skills folder, without asking the user by name, source and scope first; a selection in the setup
  interview or a permission prompt no longer counts as that yes. A declined tool is recorded with a link
  to its own install instructions. This covers frontend-design (UI_SKILL_SETUP.md, DESIGN.md,
  AGENTS.md), the optional agent tools (AGENT_TOOLING.md, PROJECT_SETUP.md) and the kit's own skill
  copies, which are now offered rather than made by default. The architecture skill asks the user to
  install frontend-design instead of requiring it.
- The plugin README has a "What it changes on your machine" section, and the manifest description says
  the plugin writes into the project folder and asks before installing anything or committing.

Migration: optional. Adopted projects can apply the same wording to their `AGENTS.md` UI rule and
`docs/AGENT_TOOLING.md`; behavior is otherwise unchanged.

## 0.6.3 — 2026-12-14

- The bootstrap skill now loads for plain new-app requests. A test bootstrap asked for "a simple habit
  tracker" and the session built a bare app without the skill; its description now covers creating,
  starting, scaffolding or setting up a Flutter app of any size, and says it interviews first. A new
  eval case (`bootstrap-plain-request`) uses that exact request: 3/3 runs load the skill, and the
  general-Flutter negative still loads none (3/3).
- Kit only: a test bootstrap on the 0.6 layout (prototype tier, Android + iOS, GitHub Actions and
  `build.sh` selected) wrote all 12 reference files from the Markdown, checked their SHA-256 before
  editing, made only the allowed edits (package name, `APP_ID`, CI Flutter version and branch), restored
  `AGENTS.md`/`CLAUDE.md`, and enabled SPM before adding packages; analyze was clean, 72 tests and the 82
  release-script scenarios passed. The run stopped at the account's spend limit before the first slice
  and commit.
- Kit only: `main` requires the Kit CI check and a pull request; eval results are ignored wherever the
  suite lives.

## 0.6.2 — 2026-12-14

- Kit only: no plugin text names the icon's path; the plugin directory refuses text or scripts that
  could point a shell at an image. The validator now enforces this.

## 0.6.1 — 2026-12-14

Second round of plugin directory findings:

- The reference-code copies have neutral names (`release-script.md`, `dart-result.md`,
  `github-actions-workflow.md`, …) in one flat folder, so no plugin file shares a name with a command
  the docs show (such as `./build.sh`).
- The lint settings (`analysis_options.yaml`) now ship as reference code too, merged into the
  generated file as before; the plugin holds only Markdown, JSON, the icon and plain text.
- Install wording: the bootstrap skill says to add `flutter_bloc` and `equatable` as dependencies
  rather than showing the command; TESTING.md describes the Firebase functions/rules-test contract in
  prose with links instead of `npm` commands; the Codex UI-skill fallback follows the publisher's own
  install instructions.

Migration: none.

## 0.6.0 — 2026-12-13

Plugin directory readiness: Anthropic's plugin directory accepts only documents (Markdown, text, JSON,
YAML and images) from publishers it hasn't verified, so the plugin no longer ships code or scripts.

- The plugin moved into `plugins/flutter-blueprint/`; the marketplace points there and that folder is
  what the directory receives. It now has its own README.
- Reference Dart code, `build.sh` with its test suite, and the CI workflow now ship as Markdown in the
  bootstrap skill's `assets/reference-code/`: one fenced block per file with its SHA-256. Bootstrap
  writes each block out exactly and checks the hash before any edit.
- Template files the directory refuses by name now carry stand-in names that bootstrap restores:
  `AGENTS.template.md` → `AGENTS.md`, `CLAUDE.template.md` → `CLAUDE.md`,
  `architect-agent/project-architect.md` → `.claude/agents/project-architect.md`.
- `docs/RELEASES.md` now places the reference suite at `tests/scripts/build_sh_test.sh` directly, as
  projects already did.
- Install commands for other tools (frontend-design, the official marketplace, the Dart MCP server for
  Codex) are replaced by links to those tools' own install instructions.
- Kit only: the real, tested sources live in `reference/project-template/` outside the plugin;
  `tools/build_reference_docs.py` renders the Markdown copies, and tests fail when a copy is stale or
  doesn't reproduce its source byte for byte. The validator enforces the directory's file rules on the
  plugin folder.
- Kit only: the README's project-pinning example pointed at `#v0.5.0`, a tag that only exists in the
  private archive; it now names the current release.

Migration: none for adopted projects; their files keep their usual names. A project that pins the
plugin to a tag moves the pin as usual; installs from GitHub pick up the new plugin path from the
marketplace automatically. Local `--plugin-dir` tests now point at `plugins/flutter-blueprint`.

## 0.5.3 — 2026-12-13

- Kit only: `.gitattributes` pins `eol=lf` on its `* text=auto` rule, as the plugin directory's portal
  requires so installed files match what was validated; the validator now enforces it (the local
  plugin validator does not check this rule).

## 0.5.2 — 2026-12-13

- Kit only: add the plugin icon (1024 px), the last plugin-directory warning.
- Kit only: `/flutter-blueprint:upgrade` tells the agent to run the checks `/flutter-blueprint:verify`
  lists directly; the model cannot invoke user-only commands (found upgrading field test 2 to 0.5.0).

## 0.5.1 — 2026-12-13

Publishing:

- First public release. The public repository starts from a single squashed commit; versions up to
  0.5.0 below were developed in a private repository, so their tags are not in this one.
- MIT license (LICENSE), author, homepage and repository in plugin.json, and a marketplace owner, for
  public installation and the plugin directory. README leads with GitHub installation.
- Kit only: the private source-app study and local plugin inventory are removed from research/, and the
  validator's source-app leak check takes its names from `KIT_SOURCE_LEAKS` instead of the repository.

Upgrades:

- `/flutter-blueprint:upgrade` and VERSIONING explain moving a project's pinned plugin version:
  re-add the marketplace at the new tag, then update the plugin; editing `ref` alone does not
  update the install (found upgrading the field test 2 project to 0.5.0).

## 0.5.0 — 2026-12-13

Apple targets:

- Swift Package Manager is now mandatory for every iOS/macOS target; CocoaPods is no longer an
  approvable option. A plugin without Swift package support is unsupported on Apple targets and needs
  an owner decision (an SPM-capable alternative, dropping the capability or deferring the platform).
  Bootstrap, PLATFORMS, RELEASES, DEPENDENCY_UPGRADES, PROJECT_SETUP and the architecture skill say
  so; a REVIEW treats a change that needs CocoaPods as Blocking.
- ADOPTION_AUDIT: an existing CocoaPods app migrates to SPM as its own planned, reviewed phase, and
  adds no new pods until then.
- Kit only: the validator rejects template text that offers CocoaPods as an option.

Field test 2 ([record](https://github.com/chayonsinha/flutter-blueprint-kit/blob/main/research/FIELD_TEST_2026-12-13_NEW_APP_CI.md)):

- The CI template's release-script job now says its `tests/scripts/` path is the project layout from
  RELEASES.md; a bootstrap read it as a path missing from the template.
- `analysis_options.yaml` excludes `lib/l10n/gen/**`, and LOCALIZATION.md sets `gen-l10n`'s
  `output-dir` there: Flutter 3.50's generated localizations reference delegates deprecated in 3.47,
  so `flutter analyze` (and CI) failed and each project needed its own ADR to exclude them.
- `analysis_options.yaml` lists `build/**` and every platform folder, matching what Flutter 3.50's
  analysis-options migration re-adds when dependencies resolve; a reviewer had asked to remove them, and they came back.
- Bootstrap enables Swift Package Manager right after `flutter create`, before any package is added:
  with SPM off globally, adding packages first generated a CocoaPods integration that had to be removed.
- Bootstrap records the kit's source revision from the install's marketplace ref or release tag; the
  plugin cache has no Git metadata, so field test 2 recorded none.

Migration for existing projects: required for projects that approved CocoaPods or a mixed setup. Plan
the SPM migration per ADOPTION_AUDIT.md; others only need the updated docs.

## 0.4.1 — 2026-12-13

- Kit only: add `.github/workflows/kit-ci.yml`, which runs the kit's unit tests (including the reference
  Dart code and the release-script scenarios on Linux) and package validation on every pull request
  and push to main. With `KIT_CI` set, a missing Flutter, git or bash fails the run instead of skipping.
- Changelog entries that change nothing a project copies or runs now start with `Kit only:`
  (VERSIONING.md); the 0.4.0 entries are relabelled. `/flutter-blueprint:upgrade` treats them as not
  applicable without comparing files, and passes the architect the kit version row's exact location.
- FEATURE.md records the shipped items and the next candidates.

## 0.4.0 — 2026-12-13

Kit upgrades:

- Kit only: add `/flutter-blueprint:upgrade [version]`. It reads the adopted kit version from the project's
  PROJECT_SETUP.md, collects the changelog sections since then, classifies each change (apply,
  optional, not applicable, tooling only) against the project's tailored files and gets an architect
  PLAN. It edits nothing until approved and records the new adopted version only after checks pass.

Optional CI:

- The project template ships `.github/workflows/ci.yml` for projects that select GitHub Actions:
  read-only token, SHA-pinned actions, lockfile restore, format check of a pull request's changed Dart
  files, analyze, test (with layer rules) and the stubbed release-script suite. No secrets or deploys.
  Bootstrap keeps it and the new `if:ci` guide blocks only when selected; otherwise it removes them.
- Kit only: the validator checks the template stays checks-only, SHA-pinned, read-only and unpinned to a Flutter
  version, and that references to it sit inside `<!-- if:ci -->`.
- The release-script suite now runs on Linux runners: it stubs `uname` so iOS scenarios exercise the
  script's logic on any host (a new scenario checks iOS is still refused off macOS), and its
  sha256sum-only scenario no longer trips on duplicate or dangling host links or writes through a
  linked host `sha256sum`. Verified on a GitHub-hosted Ubuntu runner with the template workflow.

Skill trigger evals:

- Kit only: add `evals/` with plugin eval cases: two trigger cases per skill and two negatives (a general
  Flutter question, an unrelated request). `tests/test_evals.py` keeps the suite in step with the skills.

Dependencies:

- Kit only: the kit's reference-code test package now resolves `equatable ^3.0.0` (was ^2.0.7) and `flutter_bloc ^9.1.3`
  (was ^9.1.1); `flutter_lints ^6.0.0` is already current. The template's `Failure` extends `Equatable`
  (not the removed `EquatableMixin`) and overrides `toString`, so equatable 3's breaking changes need no
  code change.

Migration for existing projects: optional. Projects on GitHub Actions can adopt `ci.yml` through a
planned change, merged with any existing workflows; `/flutter-blueprint:upgrade` proposes it.

## 0.3.0 — 2026-11-19

Everyday commands (Claude Code):

- Add `/flutter-blueprint:plan`, `:feature`, `:verify` and `:review`. They sequence the existing skills,
  the architect agent and the project's AGENTS.md; they are user-invoked only and never commit unless
  the project authorizes it. The validator requires them and checks their frontmatter.

Reference code and architecture enforcement:

- The project template ships tested reference Dart code: `Result`, typed `Failure`s with user-safe
  messages, `BaseRepository` (`guard`/`guardStream`, cancellation-safe, Errors rethrown) and the
  `AppProviderSetup` composition root, with tests. Bootstrap copies it instead of regenerating it.
- `analysis_options.yaml` adds strict typing, async/subscription and import lints and formatter width 120.
- `test/architecture/layer_rules_test.dart` fails `flutter test` on imports against the layer direction,
  service locators, or `BuildContext`/context lookups in logic. Loosening it needs an ADR.
- The kit's unit tests analyze, format-check and run the reference code in a disposable package (skipped
  without Flutter) and mutation-check the layer rules.

Migration for existing projects: optional. Compare your Result/Failure/repository base with the
reference; add the layer rule test and analysis options through a planned change (ADOPTION_AUDIT.md).

## 0.2.0 — 2026-11-19

- Align documentation review exemptions and selected Apple package-manager checks.
- Clarify native Windows toolchain requirements independently of shell selection.
- Specify release locking, ownership-safe cleanup, source revalidation and cross-machine number allocation.
- Add a package validator, regression tests and reproducible runtime/application acceptance scenarios.
- Record runtime/SDK blockers separately from passing static checks; no generated-app pass claimed.
- Add synchronized plugin/skill version markers, a release preparation command and version checks.

Field test 1 (new iOS/Android project, see research/FIELD_TEST_2026-11-18_BOOTSTRAP.md):

- Add a tested reference `scripts/build.sh` (Android/iOS, Bash 3.2+) and its stubbed scenario suite to
  the project template, including a timing-free lock-order scenario. The kit's unit tests run the suite.
  RELEASES.md documents adoption and the release invariants. deploy.sh stays contract-only.
- Restructure the bootstrap skill as numbered phases A–H. Add the identifier check after `flutter create`
  and name the plugin's architect agent (or a general-purpose subagent) for the bootstrap PLAN/REVIEW.
- Add project tiers (`docs/PROJECT_TIERS.md`: prototype, product, regulated). They scale documentation
  and evidence depth; core docs and PLAN/REVIEW stay in every tier, and Regulated requires an independent
  reviewer.
- The interview now asks about the tier, Git authorization (including the initial commit), the
  keystore source and platform device backups.
- The health check reads `flutter config --list`. PLATFORMS documents the per-project SPM pubspec
  override, a check that no Podfile appeared, the Flutter 3.50+ `material_ui` template and the last
  field-tested toolchain.
- Add an AGENTS.md "This project" section with a third-party plugin override, a Dart & Flutter plugin
  conflict note, a manual Codex check, contract wording in terms of the actual API, and guidance to
  mutation-check tests.
- References to optional guides sit in single-name guards (`<!-- if:firebase -->`, `if:auth`, `if:adopt`). Bootstrap prunes them
  and checks links; the validator enforces the guards and blocks source-application references.
- The validator ignores gitignored OS files in a Git checkout.
- Reference script hardening from the independent review: `storeFile` resolves from `android/app/`,
  fingerprint failures are reported instead of exiting silently, rewritten native files are listed,
  quoted versions are parsed, build numbers with leading zeros are rejected, and sha256sum is used
  when shasum is missing.

Migration for projects on 0.1.0: optionally replace a hand-written Android/iOS `build.sh` with the
reference script (edit only its config block, then run the suite), add a tier row to PROJECT_SETUP.md,
and add the AGENTS.md plugin override if a conflicting plugin is enabled. Existing project code needs
no changes.

## 0.1.0 — local test package

- Portable Flutter bootstrap and architecture skills with complete project-template assets.
- Claude Code plugin and single-entry marketplace; read-only architect adapter.
- Setup interview, BLoC/Cubit architecture, optional Firebase/platform/CI configuration, UI-skill
  installation, release/version rules, shared memory and feature tracking.
- Security/privacy and Firebase cost-design checks, operational procedures, flags/staged rollout,
  end-to-end acceptance journeys and repository hygiene.
- Local and copied-repository test instructions. No global install, live connection, GitHub upload
  or public-directory submission is performed by this package.

