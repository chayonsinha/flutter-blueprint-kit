# Blueprint kit verification

Status: documentation/skill validation completed 2026-11-17, with the Python-validator limitation
below. This record concerns documentation and skill behavior, not a running app.

## Scope

Only blueprint-kit is changed. No Flutter code, rules, native project, release script or existing
source-app contributor instruction is modified. Global skills are not installed. No cloud resources
are created/linked/deployed. Destination projects still need their own code, scripts and verification.

## Checks performed

- Both skill entrypoints have valid YAML mappings, required name/description, matching lowercase
  skill names and valid length, checked using Ruby's YAML parser.
- The bundled skill-creator Python validator was attempted for both skills, but its installed Python
  lacks PyYAML (`ModuleNotFoundError: yaml`). No dependency was installed or global environment changed.
- Local Markdown link validation initially caught incorrect shared-memory relative links; corrected.
- Baseline exercise without the kit handled Linux compatibility cautiously, but supplied a different
  folder convention and no concrete shared memory/feature/release contract. This was an observed
  specification gap, not a security failure or a claim that agents always behave that way.
- Two independent scenario evaluators read the kit: Linux/web/Firebase/Google with an unresolved
  environment; existing dirty app/no Firebase/no CI/strict independent-review requirement; standalone
  bootstrap without its companion; and a defective hypothetical router/release/platform patch.
- Evaluators correctly withheld unidentified deployment, flagged profile-gate bypass, bare Git
  commit contamination and unsupported native-platform claims. Review found inconsistencies in
  fallback/adoption/local-only/retry guidance; these were corrected and sent for re-review.

## Final evidence

| Check | Result |
| --- | --- |
| Ruby YAML.safe_load + required fields/name/description validation, both SKILL.md files | PASS |
| Python relative Markdown link scan over all 26 kit Markdown files | PASS, no broken links |
| Temporary-directory copy of project assets and both skills into .claude/skills and .agents/skills | PASS, 26 relative links checked after copying, including space-containing path |
| Copy smoke test: no Firebase directory or preselected Flutter manifest before interview | PASS |
| Source-specific project IDs/domains/admin IDs/local workstation paths scan of skills/assets | No matches |
| git status --short | Only untracked blueprint-kit/; no existing tracked-file edits |
| git diff --check plus direct Markdown whitespace/fence inspection | PASS |
| Independent reviewer Plato: revised docs/skills | APPROVE; no Blocking/Should fix; fresh link scan clean |
| Independent reviewer Confucius: revised docs/skills | APPROVE; all eight reported issues addressed |

Scenario reviews are read-only behavioral evaluations, not full generated-app executions. The
portable install smoke test checks copying/links, not live Claude/Codex discovery. No app builds,
Flutter tests, live Firebase checks or release-script executions were needed/performed because
this delivery adds only Markdown templates. The generated destination scripts and applications
must pass their own acceptance checks before use. No global installation is claimed.

The template's UNRESOLVED fields are intentional interview slots, not claims of completed setup.

## UI-skill and tooling follow-up

User requested frontend-design as a required UI dependency with installation when missing, then
requested checking other used plugins. Added UI_SKILL_SETUP.md and AGENT_TOOLING.md, updated both
skills and contributor/architect/setup/design entrypoints, and recorded safe metadata inventory.
Official sources checked for frontend-design and runtime installation. Existing optional plugin
settings were read without exporting secrets; installed/enabled is distinguished from actual use.
No plugin installation or live connection is claimed by this documentation update.

Follow-up verification completed:

- All 29 Markdown files pass relative-link, code-fence and trailing-whitespace checks.
- Both skill YAML/frontmatter mappings pass the Ruby parser validation.
- Temporary-project copy, including both runtime skill folders and the two new guides, retains
  valid relative links in a space-containing destination path.
- Independent reviewer Confucius: APPROVE; no Blocking/Should fix for missing-install, cross-runtime,
  user-action/authorization, optional Firebase or per-reviewer skill-load scenarios.
- ZIP rebuilt from the current kit, including hidden template memory/agent files, and integrity checked.

Earlier counts/reviews above describe the initial delivery; this section records the follow-up.

## Operational-procedure follow-up

User approved all eight proposed improvements and the change-size rule. Added nine guides and
integrated them into bootstrap, architecture skill, contributor/architect prompt, setup interview,
testing, native tooling, release, design and starter instructions. No new app capabilities, global
tools or cloud settings were enabled.

Fresh checks: 38 Markdown files, 50 relative links, balanced fences, no trailing whitespace, both
skill YAML mappings valid, and copied-template/both-runtime-skill links valid under a temporary
space-containing destination. Python validator limitation documented above remains unchanged.
Independent reviewer Confucius: APPROVE, no Blocking/Should fix. Scenarios covered dirty Riverpod
adoption, small UI fixes, single-locale/no-Firebase offline work, release retry after a version commit,
minimum-OS changes and unavailable device evidence. This is a read-only documentation review, not
execution of generated scripts/apps. Final ZIP was rebuilt and integrity/hidden-file inclusion checked.

## Secure-coding and Firebase cost-design follow-up

Expanded SECURITY_PRIVACY.md to evidence-bearing data-exposure/secure-coding checklists, added
FIREBASE_COST_DESIGN.md, and wired their PLAN/REVIEW requirements into both skills, contributor/
architect instructions, setup, data/Firebase/testing/budget guides and the starter. No source-app
security audit, backend migration or billing change is implied.

Checked current official Firebase billing, best-practices, security-checklist, field-access, realtime
listener and aggregation guidance; relevant source links are in the guides. These inform provider
details, while the workflow/checklist is this kit's engineering policy. No fixed pricing, guessed
usage volume, hard spending limit or guarantee of complete security is asserted.

Fresh verification: 39 Markdown files and 56 local links pass; fences/whitespace and both skill YAML
mappings pass. Temporary template/both-runtime-skill copy retains valid relative links. Independent
reviewer Confucius: APPROVE, no Blocking/Should fix, including amplification/retry and security versus
cost tradeoffs. Final ZIP rebuilt with all guides/hidden files and integrity checked. This validates
instructions/package behavior, not security or actual billing of a generated application.

## Flags, acceptance and repository-hygiene follow-up

User selected these three additions from the proposed improvements. Added FEATURE_FLAGS.md,
ACCEPTANCE_TESTS.md and REPOSITORY_HYGIENE.md and routed them from skills, setup, contributor/
architect instructions, tests/releases, feature tracker, README and starter prompt. No runtime
flag provider, integration-test dependency, CI/hook/scanner or cloud configuration was installed.

Fresh checks: 42 Markdown files and 65 local links pass; code fences/whitespace and both skill YAML
mappings pass. Copied template plus both runtime skill folders retains working relative links in a
space-containing temporary path. Existing tracked files remain unchanged. These are documentation/
portability checks, not execution of flag, E2E or hygiene tooling in a generated app.

Independent reviewer Confucius: APPROVE, no Blocking/Should fix. Covered optional flags, offline
disable, spoofed client eligibility, mocked-test boundaries, isolated non-production test data,
tracked secrets/dirty index and authorized expansion. Final archive refreshed and integrity/hidden
files checked; no generated-application E2E test or actual production rollout is claimed.

## Copyable Claude plugin repository follow-up

Added .claude-plugin/plugin.json and marketplace.json, agents/flutter-blueprint-architect.md,
.gitignore/.gitattributes, CHANGELOG.md and INSTALL_AND_TEST.md. Plugin version 0.1.0; descriptive
maintainer metadata and no license/real repository URL chosen on the user's behalf. Codex remains
supported via the same two complete skill folders, not a claimed native Codex plugin.

Installed Claude Code CLI 2.1.326 validates both JSON manifests under --strict. Component discovery
reports the two namespaced skills and read-only architect adapter. The marketplace metadata warning
was fixed. Passing Markdown paths to this CLI incorrectly invokes JSON-manifest parsing; the guide
uses verified manifest/root-folder commands instead. Parent-app metadata inheritance was observed
during initial validation; copied-repository validation is required to avoid relying on that.

Copied-repository verification completed in an isolated temporary Git repository, with a path
containing spaces. Strict validation of plugin manifest, marketplace manifest and repository root
passes; component discovery lists both namespaced skills and the namespaced architect adapter.
All 49 intended files are eligible for Git under the packaged ignore rules, including hidden template
assets. Both skills and both architect frontmatter mappings parse as YAML; both manifests parse as
JSON; 69 local Markdown links resolve and fences/whitespace checks pass.

The CLI's separate public-directory diagnostics advise LICENSE_MISSING and ICON_MISSING. These are
not private/local-test blockers; owner/license/icon and real repository URL choices remain for a
future public release. No parent-app license was copied into this independent repository.

Independent reviewer Confucius: APPROVE, no Blocking/Should fix for manifests, namespacing, cache/
destination separation, contained resources, read-only delegation or explicit installation scope.
Final repository ZIP rebuilt and inspected, including manifests and hidden source/template files.
No interactive Claude session, actual installation/cache update, Codex discovery, GitHub upload or
generated-app acceptance run was performed. INSTALL_AND_TEST.md provides those next test steps.

## Review fixes and repeatable validation — 2026-11-17

Implemented consistent contract-document review gates, selected Apple package-manager checks,
native Windows toolchain clarification and release concurrency/allocation requirements. Added
`tools/validate_package.py`, six regression tests and `tests/ACCEPTANCE.md`. See
[execution status](IMPLEMENTATION_STATUS.md) for completed versus blocked plan steps.

Fresh evidence:

- `python3 -B -m unittest discover -s tests -v`: six tests PASS. All six were first observed FAIL
  before the validator existed. Cases include a valid space-containing copied path, missing hidden
  asset, broken link, malformed JSON, malformed YAML and OS metadata.
- `python3 -B tools/validate_package.py`: correctly FAILS this live workspace when Finder regenerates
  `.DS_Store` and `skills/.DS_Store`. Removing these once did not keep the workspace clean.
- Clean temporary copy excluding OS metadata/Python caches, validated with `--root <copy> --claude`:
  PASS, zero package errors; all three Claude strict commands exit 0 and identify both skills and
  the architect. [Full CLI output](package-validation-output.txt) retained. Claude 2.1.326 still
  reports public-directory license/icon diagnostics; public submission is not verified.
- `flutter --version`: FAIL before startup; writes to `~/flutter/bin/cache/engine.stamp.tmp`
  and `engine.realm` are denied by the filesystem sandbox. No Flutter build/analyze/test ran.
- Temporary Claude destination with `--plugin-dir`, read-only tools, no persistence and no external
  MCP configuration: exit 1, `Not logged in · Please run /login`. Live discovery NOT VERIFIED.
- Temporary Codex destination with both skills under `.agents/skills/`, `--ignore-user-config`,
  `--ephemeral`, `--skip-git-repo-check`, `--sandbox read-only`: exit 1, in-process app-server client
  initialization denied (`Operation not permitted`). Codex CLI 0.169.0; live discovery NOT VERIFIED.

No generated app or release script exists from this attempt. Firebase/emulator, dirty-project
adoption, missing-prerequisite behavior, release concurrency and signing/deployment scenarios remain
NOT RUN; their acceptance instructions are ready. Passing static checks does not close these gaps.
