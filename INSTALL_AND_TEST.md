# Copy, install and test

This repository is a shared Claude Code and Codex plugin with two portable skills. It contains
no server, automatic hooks or cloud credentials. These commands are instructions for your test
machine; preparing the package did not run installation, create a GitHub repo or deploy anything.

## 1. Copy into a separate repository

Copy **the contents of blueprint-kit**, including `.agents/plugins/marketplace.json`, `.claude-plugin/`, `.gitignore` and `.gitattributes`,
into your new repository root. Do not copy any source app or its .git/config/.env/native files.
If using Finder, show hidden files before copying; extracting the supplied ZIP retains them.

```text
your-new-repo/
  .claude-plugin/marketplace.json
  plugins/flutter-blueprint/.claude-plugin/plugin.json
  plugins/flutter-blueprint/agents/flutter-blueprint-architect.md
  plugins/flutter-blueprint/skills/flutter-project-bootstrap/SKILL.md
  plugins/flutter-blueprint/skills/flutter-project-bootstrap/assets/...
  plugins/flutter-blueprint/skills/flutter-project-architecture/SKILL.md
  reference/project-template/...
  README.md
  INSTALL_AND_TEST.md
```

Keep skills/agents in `plugins/flutter-blueprint/`, not inside `.claude-plugin/`. The marketplace's
`./plugins/flutter-blueprint` source points to that folder, which is also what the plugin directory
receives; it holds documents only (see the README's repository layout). Changing the GitHub repository name does not require
changing the plugin name `flutter-blueprint` or marketplace name `flutter-blueprint-tools`.

The published kit is MIT licensed ([LICENSE](LICENSE)) with its owner and repository in
`plugins/flutter-blueprint/.claude-plugin/plugin.json`. If you fork it for redistribution, update those and keep the notice.
A private/local test does not require a public directory submission or hosted service.

## 2. Validate without installing

From the copied repository root with a current compatible Claude Code CLI:

```bash
claude plugin validate plugins/flutter-blueprint/.claude-plugin/plugin.json
claude plugin validate .claude-plugin/marketplace.json
claude plugin validate plugins/flutter-blueprint --profile directory --strict
claude plugin validate ./ --strict
```

Inspect each report. Validate plugin and marketplace manifests explicitly so validation is not
ambiguous when both live in the same directory. This checks packaging, not generated-app behavior.
Check the report's provided components for both namespaced skills, the eleven commands (help, plan, review,
verify, feature, upgrade, doctor, run, inspect, debug, ui-check) and the architect agent. Do not
pass individual Markdown files to plugin validate: some CLI versions treat them as JSON manifests.
The validation results for the delivered kit are in [research/VALIDATION.md](research/VALIDATION.md).

## 3. Test Claude Code without permanent installation

Create/open a separate disposable **destination** folder for the test app. Start Claude there,
passing the absolute path to the copied kit (quote paths containing spaces):

```bash
claude --plugin-dir "/absolute/path/to/your-new-repo/plugins/flutter-blueprint"
```

Then invoke:

```text
/flutter-blueprint:flutter-project-bootstrap
```

Example prompt:

> Bootstrap this destination folder using the kit. Interview me first. Use Flutter BLoC/Cubit.
> Do not create/link cloud resources, install user-wide tools, commit or deploy in this test.
> Show the concrete project plan and required UI-skill setup before dependent implementation.

Select an inexpensive first scenario, such as one supported platform, no Firebase, no optional CI,
and a minimal real workflow. Answer the interview and authorize only the setup work you want tested.
Do not run the bootstrap from the plugin repository root; that risks treating the kit as an app.
Use `/flutter-blueprint:flutter-project-architecture` for architecture work; delegate read-only
planning/review to `flutter-blueprint:flutter-blueprint-architect` when available. After bootstrap the destination's
local project-architect prompt contains its authoritative application-specific facts.

## 4. Optional persistent Claude marketplace install

Only when you want to install it, from the destination workspace:

```bash
claude plugin marketplace add "/absolute/path/to/your-new-repo"
claude plugin install flutter-blueprint@flutter-blueprint-tools --scope local
claude plugin list
```

`local` keeps enablement for you in that destination; marketplace registration still changes your
Claude configuration. Choose `project` for shared project enablement or `user` for all projects only
if wanted. Follow the CLI's activation/reload summary and verify skill/agent availability. Do not
simultaneously load the same plugin with --plugin-dir or duplicate its Claude skill folders.

After pushing the repository to a Git host, you can register its real `OWNER/REPO` instead of a local
path. Private repositories require appropriate Git access. No GitHub account or URL is assumed here.
Updating source files does not prove an installed cached version refreshed; follow the installed
runtime's update/reload flow and verify the loaded version.

## 5. Codex plugin and standalone skills

Use the [Codex installation steps](README.md#install-codex) or run
`python3 -B -m unittest discover -s tests -p test_codex_plugin.py -v` from this checkout.
With the Codex CLI available this registers the local catalog in a temporary CODEX_HOME,
installs the plugin and queries the app server for both enabled skills. No model call is made.
For a manual check, use the plan example in a disposable adopted project and confirm no
files change. Check that the optional architect is available before claiming independent review.

### Standalone installation

Copy the complete `plugins/flutter-blueprint/skills/flutter-project-bootstrap/` and
`plugins/flutter-blueprint/skills/flutter-project-architecture/`
folders into the destination's `.agents/skills/` directory, preserving existing entries. Keep all
bootstrap assets. Alternatively ask the available skill installer to install those paths from your
real repository URL/revision. Do not copy the whole repository into a single skill directory.

Follow the runtime's discovery/reload guidance, verify both skill names, then request
`$flutter-project-bootstrap` in the destination project. Use an available independent
subagent with the project prompt or the explicitly permitted self-review fallback.
Standalone copies omit the twelve plugin workflow documents.

## 6. Acceptance checklist

- [ ] Both skills discoverable and bootstrap assets readable from the installed/cached location.
- [ ] Destination path unambiguous; interview doesn't silently choose Firebase, platforms or CI.
- [ ] Missing frontend-design is detected for UI; authorized install or exact user action is reported.
- [ ] Optional providers aren't installed just because they're on the source machine.
- [ ] Destination instructions, memory and Feature.md link correctly; kit/cache remains unchanged.
- [ ] Architect PLAN/REVIEW reads destination facts; UI reviewer loads frontend-design itself.
- [ ] Codex skill-only installation works separately; no Claude config portability is assumed.
- [ ] No source credentials, global setup, production write, release commit or deploy occurs outside
      the test's explicit authorization. Required checks/limitations are reported honestly.

Run a second adoption test in a disposable dirty project to verify preservation of existing
instructions/files. Never test destructive cleanup on your actual app. Record actual runtime results
and tool versions; a successful package validator is not a completed interactive acceptance test.

Official references: [plugin manifests](https://code.claude.com/docs/en/plugins-reference),
[marketplaces](https://code.claude.com/docs/en/plugin-marketplaces).

## 7. Repeatable checks and acceptance scenarios

From the kit root, using Python 3 and Ruby with its standard-library YAML parser:

```bash
python3 -B -m unittest discover -s tests -v
python3 -B tools/validate_package.py
python3 -B tools/validate_package.py --claude
```

The first command tests the validator using temporary copies and deliberately damaged packages.
The second checks JSON, entrypoint YAML, local inline Markdown links, required hidden assets and
OS metadata. It does not fully validate arbitrary Markdown or replace runtime manifest schemas.
The third also requires all three Claude strict packaging commands to succeed. Without --claude,
runtime validation is explicitly NOT RUN. Public-directory acceptance is a different profile;
missing license/icon decisions are not resolved by a successful local package check.

Run against a clean unpacked delivery (`--root /path/to/copy`) to catch files accidentally shipped
in an archive. Exclude .DS_Store, Thumbs.db and Python cache files when packaging; ignore rules do
not remove them from filesystem ZIPs. Follow [the acceptance scenarios](tests/ACCEPTANCE.md) for
live discovery, generated apps, adoption, missing prerequisites and generated release scripts.

### Skill trigger evals

`plugins/flutter-blueprint/evals/` holds `claude plugin eval` cases (Claude Code 2.1.269+) that check each skill loads for
the prompts it is meant for and that neither loads for general Flutter or unrelated requests. Each run
is a paid model call on your account, so they are a manual pre-release step, not part of the unit tests
(`tests/test_evals.py` only checks the suite's structure):

```bash
claude plugin eval plugins/flutter-blueprint --runs 3 --no-publish --max-cost-usd 5
```

Every case should score 1.00 with the plugin. Positive cases are expected to score 0.00 in the
without-plugin arm. Results go to the ignored `evals/results/`. After a skill description changes, run
them before release and record the scores; a single run is a smoke check, not a reliability figure.
