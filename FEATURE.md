# Kit feature list

## Next

1. Run the Dart MCP commands end to end
   doctor, run, inspect, debug, ui-check and the MCP steps in the other commands have only been checked
   by probing the server (tests/ACCEPTANCE.md, "Optional Dart MCP"). Use a throwaway app with a known
   overflow. A prototype-tier app would also recheck the ceremony-vs-size observation from field test 2.

   Run the tracked-work scenarios in tests/ACCEPTANCE.md in Codex and with a second person (Claude Code: field test 4), including
   a new screen that uses the core UI rules. Jira subtasks need a connected test project.

2. A tested deploy.sh reference
   build.sh ships with a stubbed scenario suite; deploy.sh and the web/desktop targets exist only as the
   contract in docs/RELEASES.md, so each project's agent writes its own. The first field test showed that
   hand-written release scripts are where blocking defects come from.

3. Adoption phases that change code
   Field test 3 was docs only. Still unproven: adding the layer rule test with dated exceptions to a real
   app, and the planned CocoaPods to SPM migration.

## Shipped

| #   | Item                                                                            | Release     | Notes                                                                                                                                                       |
| --- | ------------------------------------------------------------------------------- | ----------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1   | Reference Dart code (Result, Failures, BaseRepository, AppProviderSetup, tests) | 0.3.0       | Copied by bootstrap instead of regenerated                                                                                                                  |
| 2   | Architecture enforcement (analysis_options.yaml, layer rules test)              | 0.3.0       | Mutation-checked in the kit tests                                                                                                                           |
| 3   | Everyday commands: plan, feature, verify, review                                | 0.3.0       | User-invoked only                                                                                                                                           |
| 4   | Kit upgrades                                                                    | 0.4.0       | Shipped as `/flutter-blueprint:upgrade`, a command rather than a skill; tested against a real 0.3.0 project                                                 |
| 5   | Optional GitHub Actions CI template                                             | 0.4.0       | Verified on a GitHub-hosted Ubuntu runner, which found and fixed the release suite's Linux bugs                                                             |
| 6   | Skill trigger evals (`evals/`)                                                  | 0.4.0       | Manual, paid; 6/6 cases passed on one run                                                                                                                   |
| —   | Kit CI for this repository; `Kit only:` changelog labels                        | 0.4.1       | Follow-ups from the 0.4.0 probes                                                                                                                            |
| —   | Field test 2: new app with GitHub Actions CI                                    | 0.5.0       | [Record](research/FIELD_TEST_2026-12-13_NEW_APP_CI.md); five findings fixed; SPM made mandatory                                                             |
| —   | Public release and plugin directory readiness                                   | 0.5.1–0.6.2 | MIT, icon; plugin in `plugins/flutter-blueprint/` holding documents only, reference code as hash-checked Markdown (`reference/` holds the tested originals) |
| —   | Release script and Codex support restored to the plugin                         | 0.6.6       | Codex marketplace catalog, portable manifest and optional Codex architect                                                                                    |
| —   | Optional UI design principles, current app UI audit, `help` and `help save`     | 0.7.0       | For Claude Code and Codex                                                                                                                                   |
| —   | Optional Dart MCP workflows: doctor, run, inspect, debug, ui-check              | 0.8.0–0.8.1 | Server probed live; commands not yet run end to end                                                                                                         |
| —   | Field test 3: docs-only adoption into a live app                                | 0.9.0       | [Record](research/FIELD_TEST_2026-12-30_ADOPTION.md); crash exit code, dated layer exceptions, wider layer rules, guide map                                  |
| —   | UI design guide: twelve core rules, screen brief, design decisions              | 0.9.0       | All in docs/DESIGN.md; used on one new screen in field test 4                                                                                            |
| —   | Tracked work: intent, plan, approvals, quick lane, model levels, branded dashboard | 0.10.0      | Field test 4 passed in Claude Code; Codex, Jira, two people, pull requests and screen readers untested                                                               |

## Original notes (0.3.0 planning)

1. Ship reference Dart code
   The template has 1,800+ lines of guidance but no .dart files. FLUTTER_BLUEPRINT.md only describes Result, the Failure types, BaseRepository, the AppProviderSetup registration order and the Cubit/BLoC patterns in prose, so each project's agent writes its own version. The field test showed this risk: the blocking defect came from a hand-written build.sh, and shipping a tested reference fixed it. Doing the same for the core files would mean result.dart, failures.dart, base_repository.dart, an app_provider.dart skeleton and their tests. These are infrastructure, not demo features, so they don't conflict with the "no demo domains" rule.

2. Enforce the architecture automatically

- Add an analysis_options.yaml template, since the template currently just runs flutter analyze with default lints.
- Add a small test that scans lib/ imports and fails when a layer imports the wrong way (e.g. presentation/ importing data/repositories) or when logic/ uses context.read. Today only the architect REVIEW catches these; a test catches them on every run.

3. Shortcuts for everyday use
   The plugin has only two long skills and an agent. Short commands like /flutter-blueprint:plan <change>, /flutter-blueprint:review and /flutter-blueprint:feature <name> would cover the plan → slice → tests → review → update Feature.md and memory loop without pasting START_HERE.md.

4. An upgrade skill for kit updates
   VERSIONING.md says kit updates are reviewed migrations, but nothing helps you do one. A small skill could read the adopted version in PROJECT_SETUP.md, compare it with the installed kit's changelog and propose a migration plan. The 0.2.0 changelog's migration note (adopt the new build.sh, add the tier row) would be its first real use.

5. A CI template
   The interview asks which CI provider to use, but nothing is provided. An opt-in GitHub Actions workflow could run format, analyze, test and the build_sh_test.sh suite, removed during bootstrap like the other optional guides.

6. Skill trigger tests
   Claude Code's claude plugin eval can check that each skill loads for the right prompts and not for unrelated Flutter questions. It's a cheap safety net for a published plugin.
