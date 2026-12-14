# Reference code

Tested source the bootstrap writes into a new project, kept as Markdown so the plugin ships only
documents. The kit's own tests analyze and run the originals; each file below carries its SHA-256.

| Reference file | Destination | Written when | SHA-256 (prefix) |
| --- | --- | --- | --- |
| [github-actions-workflow.md](github-actions-workflow.md) | `.github/workflows/ci.yml` | GitHub Actions selected (docs/TESTING.md) | `6b9f30f5c39fb692…` |
| [lint-settings.md](lint-settings.md) | `analysis_options.yaml` | always: merged into the generated file (docs/FLUTTER_BLUEPRINT.md) | `90c332fda98fd7b8…` |
| [dart-app-provider-setup.md](dart-app-provider-setup.md) | `lib/logic/providers/app_provider.dart` | always: reference code (docs/FLUTTER_BLUEPRINT.md) | `55c5adf87a4d76d6…` |
| [dart-base-repository.md](dart-base-repository.md) | `lib/logic/repositories/base_repository.dart` | always: reference code (docs/FLUTTER_BLUEPRINT.md) | `852253e9ee80d2ef…` |
| [dart-failures.md](dart-failures.md) | `lib/utils/failures.dart` | always: reference code (docs/FLUTTER_BLUEPRINT.md) | `7f73fb20280b5be9…` |
| [dart-result.md](dart-result.md) | `lib/utils/result.dart` | always: reference code (docs/FLUTTER_BLUEPRINT.md) | `b74e2fe3a2af65da…` |
| [dart-test-layer-rules.md](dart-test-layer-rules.md) | `test/architecture/layer_rules_test.dart` | always: reference code (docs/FLUTTER_BLUEPRINT.md) | `627b7e1cce26fcf0…` |
| [dart-test-app-provider-setup.md](dart-test-app-provider-setup.md) | `test/logic/app_provider_test.dart` | always: reference code (docs/FLUTTER_BLUEPRINT.md) | `2dd5a858c41df604…` |
| [dart-test-base-repository.md](dart-test-base-repository.md) | `test/logic/base_repository_test.dart` | always: reference code (docs/FLUTTER_BLUEPRINT.md) | `65b0ce71065bbe7b…` |
| [dart-test-result.md](dart-test-result.md) | `test/utils/result_test.dart` | always: reference code (docs/FLUTTER_BLUEPRINT.md) | `4a173cf690c74ee1…` |

## Writing a reference file

1. Read the reference file and write its fenced block to the destination path exactly: same bytes,
   LF line endings, one final newline. Do not reformat, reflow or "fix" anything while copying.
2. Compute the written file's SHA-256 with the host's tool (`shasum -a 256 <path>` on macOS,
   `sha256sum <path>` on Linux, `Get-FileHash -Algorithm SHA256 <path>` in PowerShell) and compare it
   with the reference file's full hash. On a mismatch, write the file again from the block and recheck;
   never edit a file toward a hash. Record the check in the session note.
3. Only after the hash matches, make the documented edits: replace `package:blueprint_app/` with the
   app's package name in Dart files, merge the lint settings into the generated `analysis_options.yaml`
   (keep its `include:` line), set `APP_ID` and the other config-block values in `build.sh`, set
   the pinned Flutter version and default branch in `ci.yml`. Make `build.sh` and its suite executable.
4. Run the checks the owning guide names (analyze and test for Dart; the suite for `build.sh`).

## Release script (copied by the user, not shipped)

The tested Android/iOS release script and its 82-scenario suite are not part of the plugin. They live in
the kit repository. When release tooling is selected, give the user these links and ask them to copy
both files into the project at the destinations shown, from the release matching this plugin's version
(its `VERSION` file). Do not download them yourself. Once the user has copied them, check each file's
SHA-256 against the table before any edit, then follow steps 3 and 4 above.

| File in the kit repository | Destination | Used when | SHA-256 |
| --- | --- | --- | --- |
| [scripts/build.sh](https://github.com/chayonsinha/flutter-blueprint-kit/blob/main/reference/project-template/scripts/build.sh) | `build.sh` | Android/iOS release tooling selected (docs/RELEASES.md) | `fe18db1c719395b6bcce8977e4be4082cd5357dddf567c4d7ae7fd293ba87aca` |
| [scripts/tests/build_sh_test.sh](https://github.com/chayonsinha/flutter-blueprint-kit/blob/main/reference/project-template/scripts/tests/build_sh_test.sh) | `tests/scripts/build_sh_test.sh` | Android/iOS release tooling selected (docs/RELEASES.md) | `a8914afe8e7f81482bdf27cfe85df70a7fc46ff16baffb946d96a80d25c94f1d` |

If the user would rather not copy them, follow the release contract in docs/RELEASES.md and record that
the reference script was not adopted.
