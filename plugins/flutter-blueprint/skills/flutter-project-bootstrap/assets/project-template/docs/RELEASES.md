# Release tooling contract

Create scripts after PROJECT_SETUP.md defines platforms, environments, distribution and version
policy. This document specifies behavior. For Android/iOS `build.sh`, start from the tested reference
implementation below instead of writing a new script; `deploy.sh`, web and desktop remain contract-only.
Use current tool flags for the chosen SDKs. Document exact commands in the completed project README.
Prepare [RELEASE_RECOVERY.md](RELEASE_RECOVERY.md) before the first release and use it for build,
partial-deploy, store-rejection or live-regression incidents. Health checks and compatible upgrade
procedures are separate from invoking a release.
Use [FEATURE_FLAGS.md](FEATURE_FLAGS.md) for selected in-app exposure; store distribution and flag
cohorts are separate. Run relevant [acceptance journeys](ACCEPTANCE_TESTS.md) before release/stage
expansion and review [repository hygiene](REPOSITORY_HYGIENE.md) before version/source commits.

## Reference implementation (build.sh)

The kit's repository holds a tested `build.sh` and its stubbed scenario suite
`tests/scripts/build_sh_test.sh` (disposable Git repos in a path containing a space; no real builds,
signing or uploads). They are not shipped in the plugin; the bootstrap skill's reference code index
links them with their SHA-256 hashes. It covers
Android AAB/APK and iOS unsigned build or signed IPA on Bash 3.2+. To adopt it:

1. The owner copies `build.sh` to the project root as `./build.sh` and the suite to
   `tests/scripts/build_sh_test.sh`, from the kit release matching the installed plugin's version.
   Check both SHA-256 hashes before editing, then make both executable.
2. Edit only the `Project config` block: `APP_ID` (the verified final application/bundle ID),
   `LOCK_NAME` and `DEFAULT_TARGETS`. The unedited placeholder ID is refused.
3. Ensure `build/` and `releases/` are gitignored and `android/key.properties` names a keystore outside
   Git (absolute path preferred; a relative `storeFile` resolves from `android/app/`, as in Gradle).
   Before the first release, run one ordinary build per selected target and commit any tracked native
   files that build rewrites (for example `project.pbxproj` or `Package.resolved` on a first SPM build).
   Otherwise the post-build fingerprint check fails by design and lists the changed files. Run `bash tests/scripts/build_sh_test.sh` and record the command, date and result.
4. Any behavior change beyond the config block (new targets, flags, deploy steps) is a code change:
   architect PLAN/REVIEW and matching new scenarios in the suite, mutation-checked (reintroduce the
   defect and confirm a scenario fails).

Invariants the reference script demonstrates and any replacement must keep:

- Take the release lock, then read the version, then bump. Reading the version before the lock lets
  two releases allocate the same build number (a field-test blocking defect).
- Keep logs and provenance outside `build/` (the script uses gitignored `releases/`); `flutter clean`
  and `--clean` delete `build/`.
- Rewrite the manifest in place (`cat tmp > pubspec.yaml`), not mktemp plus mv, so its file mode survives.
- Run stub-tool tests in a path containing a space to expose quoting defects.
- Fail with a message (never a silent `set -e` exit) when inputs can't be fingerprinted, and after the
  version commit always point to `--reuse-version`.
- Report `--ipa` success only when a new `.ipa` exists; re-check HEAD and the input fingerprint after
  the build before writing provenance.

## Automatic version and commit behavior

Release builds automatically bump semantic patch and build number, or apply a validated explicit
`major.minor.patch+build` version, and commit that manifest change. Store releases can reuse the
already-committed web version when the selected policy shares one version across platforms.
Test/debug invocations and --help never bump, commit, clean caches or contact cloud services.

Expected command contract (adapt targets to selected platforms):

| Command/flag | Behavior |
| --- | --- |
| `./deploy.sh [--env name]` | Validate, bump+commit, check/build web, deploy chosen targets |
| `./deploy.sh --build-only` | Bump+commit and build; no cloud write |
| `./deploy.sh --deploy-only` | No bump/build; verify and deploy existing matching artifact |
| `./deploy.sh --reuse-version` | Retry: check/build/deploy the committed version without a new bump |
| `./deploy.sh --targets <list>` | Only configured/authorized targets; reject unknown values |
| `./build.sh [platform]` | Build selected distributables; bump unless reusing committed release |
| `./build.sh --reuse-version` | No bump; verify current committed version and build artifacts |
| `./build.sh --bump` | Explicitly request one patch/build bump; reject conflicting version flags |
| Either release command with explicit version | Validate and commit that version once |
| `--clean` | Targeted generated-cache cleanup; no credentials/source removal |
| `--help` | Print complete usage before configuration/tool validation; no side effects |

Complete selected policy: UNRESOLVED. If web leads, deploy.sh bumps and build.sh defaults to reuse
that committed version. Without a web-leading release, build.sh defaults to bump.
A release may build several selected targets but must bump only once. Backend-only deploys do not
invent an app version bump; track the code revision and backend targets separately. If web/Firebase
Hosting is not selected, omit that branch or generate deploy.sh for the selected deployment provider.

## Version transaction and Git isolation

1. Parse/validate flags and explicit version with an anchored parser; reject malformed input,
   mutually exclusive modes and ambiguous environment/target choices before mutation.
2. Preflight required tools/config/signing and Git repository/identity. Refuse an already modified or
   staged pubspec.yaml rather than absorbing its unrelated dependency edits. Do not reject unrelated
   work unnecessarily, but report the exact source revision plus dirty status included in artifacts.
3. Compute one monotonic release version; verify applicable store build-number constraints. Update
   only the manifest's version entry with a portable method and stage only that path. Commit only
   that path (for example `git commit --only -- pubspec.yaml` after verifying the diff is version-only).
   Never use a bare git commit that would absorb unrelated staged files; never git add . or reset them.
4. If commit fails, abort before build/deploy and report the exact remaining working-tree/index state.
   Restore only the script's version edit when demonstrably safe; never reset unrelated changes.
5. Build once, record a provenance manifest, then deploy/distribute within the authorized scope.
   A failed build leaves the version commit in place: report it and retry via --reuse-version instead
   of automatically creating another bump. Never rewrite Git history to hide a failed release.

Use `set -euo pipefail` for Bash; preserve the build process's actual exit status through logging
pipelines rather than grepping for a success glyph. Test shell portability for the supported hosts.
Refuse mismatched --deploy-only source/version/environment/artifacts. Do not silently deploy an old
build directory. Provenance includes app ID, version/build, environment, project, commit/dirty state,
toolchain, selected targets and artifact checksums, excluding secrets. For dirty-source builds,
record a deterministic build-input fingerprint covering tracked changes and relevant untracked
source/config/assets (excluding generated output/secrets); a commit plus dirty boolean is insufficient.
Verify the fingerprint before --deploy-only. If inputs cannot be safely fingerprinted, require a clean
source tree for that mode or rebuild from explicitly identified inputs. Do not hash secret contents
into public provenance; use safe configuration identifiers instead.

## Concurrent releases and build-number allocation

Acquire an exclusive release lock before reading a mutable version, changing Git state or building
into shared output directories. Use a portable atomic operation appropriate to the host, such as
creating a lock directory under the Git common directory. Record a random ownership token, host,
process and start time. All release modes that build or deploy share this lock; --help takes no lock.
A second invocation must fail clearly or wait with a documented bound, without mutation or deploy.
Hold the lock through provenance generation and deployment so an artifact cannot change mid-use.
Cleanup may remove only the lock still bearing this invocation's ownership token. Do not steal a
lock merely because a timeout elapsed or a PID is absent on another host. After interruption,
report recovery steps; reclaim only after establishing the owner is inactive and checking artifacts.

A filesystem lock does not coordinate separate clones or machines. Record one release authority
per app/environment: a serialized CI release queue with a durable monotonic counter, or a designated
release checkout/operator when CI is declined. Other checkouts may build debug/test artifacts but
must not allocate release numbers independently. Store/platform constraints still apply. Never use
local patch arithmetic or timestamps as proof of globally unique build numbers. Reserve each number
once; failed reservations may leave gaps and must not be recycled. Multi-platform reuse is allowed
only for the same identified release under the selected store policy.

After acquiring the lock, record HEAD, manifest contents/index state and source-input fingerprint.
Immediately before the version commit, revalidate those values allowing only this invocation's
expected version-entry edit/staging; abort on any other concurrent source/index changes without
reverting the other writer's work. After committing, capture the build baseline including the new
version and HEAD. Revalidate against that baseline after building and before deploying. A changed input requires a rebuild or a clear failure, not provenance for different code.

## Build and backend checks

Checks default on. Run formatting check on touched files, flutter analyze and flutter test; add
Functions lint/build/tests, Firestore/Storage emulator tests and script tests when selected scope
requires them. CI reuses the same checks if chosen. A bypass must be explicit and visible in release
evidence; it does not turn unverified work into verified work. Preview/build-only is not deployment.

Web: release build with required public configuration, direct-route and cache verification, no
mandatory keys for unselected services. Configuration must come from the selected environment.
Deploy hosting/rules/indexes/functions/storage independently as scoped; running web deployment does
not imply Functions or Storage rules deployed. Optional CDN purge reports failures and cannot clear
browser caches. Do not use immutable caching for stable mutable asset names.

Android: produce selected AAB/APK with real release signing; fail if credentials are absent. Verify
app ID/version/certificate and artifact freshness. Never fall back to a debug key in release mode.

iOS: supported macOS/Xcode host, version and deployment-target checks. Resolve dependencies with
Swift Package Manager only (PLATFORMS.md). Verify `Package.resolved` and that no Podfile or Pods/
exists. Default may
prepare an unsigned release for Xcode Archive; --ipa may export the selected signed distribution
artifact. Verify archive/export metadata and state clearly whether compilation, signing, upload and
device smoke test occurred. Opening Xcode is optional and host permission-dependent.

Desktop: produce only selected platform artifacts on compatible hosts; respect selected signing,
notarization/installer/update policy. Windows tooling must follow the chosen shell approach and invoke the supported Windows Flutter
SDK/compiler toolchain. WSL alone is not evidence of a native Windows build.
After plugin/Firebase upgrades, --clean removes target build/package caches and regenerates them;
never purge arbitrary global caches or run CocoaPods.

## Cloud and store release

Pass exact environment/project/targets to deployment commands. Never derive production from an
unresolved answer or current CLI default. Resource creation, billing, data migrations and publishing
need authorization for those actions; an explicit release request can supply it. Do not repeatedly
ask once the scope is authorized. If new mandatory permissions arise, explain the source/necessity.

Record store release notes, manual upload/review/device steps, backend compatibility and rollback.
Release notes limits must be verified against current store requirements at generation time.
Do not mark every platform live when one is deployed. Feature.md separates implemented/merged from
released and links per-platform evidence. Do not add an in-app release-notes ("What's New") system unless selected.

## Script acceptance scenarios

Use disposable Git repos with stubbed Flutter/Firebase/signing tools; no real deploys. Verify:

- --help works without .env/SDKs and changes nothing; bad/conflicting arguments fail before mutation.
- Normal release bumps once, explicit versions validate, reuse never bumps, deploy-only never rebuilds;
  a failed deploy/build retried via deploy.sh --reuse-version makes no second version commit.
- Unrelated staged/unstaged files remain unchanged and excluded from version commits.
- Modified manifest refuses cleanly; commit/build/deploy failures stop dependent actions truthfully.
- Build pipeline failure cannot be hidden by tee/grep; stale artifacts cannot pass provenance checks.
- Missing signing fails; unknown environment/project/target never reaches a deploy command.
- Firebase-free and non-web configurations do not demand absent Firebase/web credentials.
- Path names with spaces and selected host shells work; targeted clean preserves source and credentials.

Additional acceptance cases:

- Hold one release at the build step; a second invocation cannot mutate, build over it or deploy.
- Interrupt the owner; cleanup cannot remove a replacement lock with a different token.
- Edit HEAD, manifest/index or a build input between preflight and commit/build; fail without
  discarding that edit or deploying a mismatched artifact.
- Two distinct checkouts cannot independently allocate numbers; exercise the chosen release
  authority and show unique reservations, including a failed reservation and retry.
