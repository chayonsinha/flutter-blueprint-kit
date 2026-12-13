# Reference code

Tested source the bootstrap writes into a new project, kept as Markdown so the plugin ships only
documents. The kit's own tests analyze and run the originals; each file below carries its SHA-256.

| Reference file | Destination | Written when | SHA-256 (prefix) |
| --- | --- | --- | --- |
| [github/workflows/ci.yml.md](github/workflows/ci.yml.md) | `.github/workflows/ci.yml` | GitHub Actions selected (docs/TESTING.md) | `6b9f30f5c39fb692…` |
| [lib/logic/providers/app_provider.dart.md](lib/logic/providers/app_provider.dart.md) | `lib/logic/providers/app_provider.dart` | always: reference code (docs/FLUTTER_BLUEPRINT.md) | `55c5adf87a4d76d6…` |
| [lib/logic/repositories/base_repository.dart.md](lib/logic/repositories/base_repository.dart.md) | `lib/logic/repositories/base_repository.dart` | always: reference code (docs/FLUTTER_BLUEPRINT.md) | `852253e9ee80d2ef…` |
| [lib/utils/failures.dart.md](lib/utils/failures.dart.md) | `lib/utils/failures.dart` | always: reference code (docs/FLUTTER_BLUEPRINT.md) | `7f73fb20280b5be9…` |
| [lib/utils/result.dart.md](lib/utils/result.dart.md) | `lib/utils/result.dart` | always: reference code (docs/FLUTTER_BLUEPRINT.md) | `b74e2fe3a2af65da…` |
| [scripts/build.sh.md](scripts/build.sh.md) | `build.sh` | Android/iOS release tooling selected (docs/RELEASES.md) | `fe18db1c719395b6…` |
| [scripts/tests/build_sh_test.sh.md](scripts/tests/build_sh_test.sh.md) | `tests/scripts/build_sh_test.sh` | Android/iOS release tooling selected (docs/RELEASES.md) | `a8914afe8e7f8148…` |
| [test/architecture/layer_rules_test.dart.md](test/architecture/layer_rules_test.dart.md) | `test/architecture/layer_rules_test.dart` | always: reference code (docs/FLUTTER_BLUEPRINT.md) | `627b7e1cce26fcf0…` |
| [test/logic/app_provider_test.dart.md](test/logic/app_provider_test.dart.md) | `test/logic/app_provider_test.dart` | always: reference code (docs/FLUTTER_BLUEPRINT.md) | `2dd5a858c41df604…` |
| [test/logic/base_repository_test.dart.md](test/logic/base_repository_test.dart.md) | `test/logic/base_repository_test.dart` | always: reference code (docs/FLUTTER_BLUEPRINT.md) | `65b0ce71065bbe7b…` |
| [test/utils/result_test.dart.md](test/utils/result_test.dart.md) | `test/utils/result_test.dart` | always: reference code (docs/FLUTTER_BLUEPRINT.md) | `4a173cf690c74ee1…` |

## Writing a reference file

1. Read the reference file and write its fenced block to the destination path exactly: same bytes,
   LF line endings, one final newline. Do not reformat, reflow or "fix" anything while copying.
2. Compute the written file's SHA-256 with the host's tool (`shasum -a 256 <path>` on macOS,
   `sha256sum <path>` on Linux, `Get-FileHash -Algorithm SHA256 <path>` in PowerShell) and compare it
   with the reference file's full hash. On a mismatch, write the file again from the block and recheck;
   never edit a file toward a hash. Record the check in the session note.
3. Only after the hash matches, make the documented edits: replace `package:blueprint_app/` with the
   app's package name in Dart files, set `APP_ID` and the other config-block values in `build.sh`, set
   the pinned Flutter version and default branch in `ci.yml`. Make `build.sh` and its suite executable.
4. Run the checks the owning guide names (analyze and test for Dart; the suite for `build.sh`).
