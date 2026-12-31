# Kit versioning and releases

The canonical version is `plugins/flutter-blueprint/.claude-plugin/plugin.json` → `version`. The portable `plugins/flutter-blueprint/plugin.json` mirrors its name and version. Both portable skills contain
an adjacent VERSION file with the same value so installed copies remain identifiable without the
plugin manifest. This is one release unit: plugin, skills, agent, templates and tools share a version.
The marketplace points to the local plugin and intentionally does not duplicate the version.
Generated Flutter apps have their own versions; never synchronize app versions with this kit.

## Version policy

Use stable MAJOR.MINOR.PATCH numbers (the helper currently excludes prerelease/build suffixes).

- PATCH: compatible corrections, documentation clarifications, validator fixes.
- MINOR: new compatible capabilities, optional workflows or template additions.
- MAJOR: incompatible defaults, required workflow changes, removals or migration requirements.

While below 1.0, use a MINOR increment for breaking changes and describe migration requirements
explicitly. Patch releases remain compatible. Version 1.0 should represent an established tested
baseline, not just a change of numbering. Version numbers do not certify app/runtime acceptance.

## During development

The changelog is `plugins/flutter-blueprint/CHANGELOG.md`, inside the plugin so the upgrade command
can read it. Keep changes under the top `Unreleased` changelog heading. Record fixes, additions, breaking changes
and migration notes as appropriate. Do not bump on every edit. A version plus commit SHA identifies
a development snapshot; copied skills must be sourced from a tagged release to identify exact content.
The version changes only when a release is deliberately prepared.

Start an entry with `Kit only:` when it changes nothing a project copies or runs: the kit's own tests,
tools, evals, CI, commands or plugin packaging. `/flutter-blueprint:upgrade` classifies those as not
applicable without comparing project files; every other entry is assessed against the project.

## Prepare a release

1. Complete release notes and relevant tests; record any unavailable runtime verification honestly.
   When a skill description changed, run the skill trigger evals (INSTALL_AND_TEST.md) too.
2. From the kit root run, for example:

   ```bash
   python3 -B tools/set_version.py 0.1.1
   python3 -B -m unittest discover -s tests -v
   python3 -B tools/validate_package.py --claude
   ```

   Pick the actual next version according to the policy. The helper rejects malformed/nonincreasing
   numbers and existing marker drift, updates both manifests and both markers, dates the changelog
   entry, and opens an empty Unreleased section. It never commits, tags, pushes or installs.
   Update the pinned release in README.md yourself; a test fails while it differs from the version.
   Run one release-preparation command at a time; review its diff after interruption. For filesystem
   packaging, validate a clean copy excluding OS metadata and caches using `--root /path/to/copy`.

3. Review and commit the complete release in GitHub Desktop, for example `Release v0.1.1`.
4. Create the matching Git tag `v0.1.1` on that exact commit and publish a GitHub Release using that
   changelog section as the description. Confirm the tag points to the release commit before publishing.
   Never move/reuse a published tag; correct mistakes with another patch release.
5. Test installation/reload from that release; a changed source file does not prove cached installs
   updated. Update both Codex skill folders together and verify their VERSION files match. A project
   pinned to a tag moves with `claude plugin marketplace add <git-url>#vX.Y.Z --scope project`, then
   `claude plugin update`; editing the pinned `ref` by hand does not update the install.
6. Update the website when the release changes its content. `docs/index.html`, `docs/images/work-dashboard.png` and
   `docs/images/work-item.png` are the master copies of https://chayonsinha.com/flutter-blueprint/. Edit them here only,
   copy them unchanged into `flutter-blueprint/` in the portfolio repository, push, and run
   `./scripts/ops/publish-system.sh` in its checkout on the web server. Then confirm the three live files match these.

## Existing projects

Bootstrap records the kit version, source revision and adoption date in PROJECT_SETUP.md. Future kit
updates are reviewed migrations (in Claude Code, `/flutter-blueprint:upgrade` plans one): compare
changes and preserve project-specific instructions, memory, configuration and code. Record the new adopted version only after applying and checking the intended
changes; retain deferred migrations in the project handoff.
