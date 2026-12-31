# Reference file: `tests/scripts/build_sh_test.sh`

Write the fenced block below to `tests/scripts/build_sh_test.sh` in the destination project, exactly as it is: no
reformatting, the same line endings (LF) and one final newline. Before any edit, its SHA-256
must be:

`89477a1fc25e7d132675754cbdc794d7ffda14db1bdee7a0187c5cc4a1c9ec96`

When to write it and which edits are allowed afterwards: [INDEX.md](INDEX.md).

````bash
#!/usr/bin/env bash
# Scenario tests for build.sh (docs/RELEASES.md "Script acceptance scenarios").
# Uses disposable Git repos (in a path containing a space) and stubbed flutter/dart/xcodebuild/keytool.
# Never runs real builds, signing or deploys. Bash 3.2+ (macOS /bin/bash) and GNU/BSD userlands.
# Usage: bash scripts/tests/build_sh_test.sh        (kit layout: scripts/build.sh)
#        bash tests/scripts/build_sh_test.sh        (project layout: ./build.sh at the root)
#        BUILD_SH=/path/to/build.sh bash build_sh_test.sh
set -euo pipefail

here="$(cd "$(dirname "$0")" && pwd)"
if [[ -n "${BUILD_SH:-}" ]]; then SCRIPT_SRC="$(cd "$(dirname "$BUILD_SH")" && pwd)/$(basename "$BUILD_SH")"
elif [[ -f "$here/../build.sh" ]]; then SCRIPT_SRC="$(cd "$here/.." && pwd)/build.sh"
else SCRIPT_SRC="$(cd "$here/../.." && pwd)/build.sh"; fi
[[ -f "$SCRIPT_SRC" ]] || { echo "build.sh not found (set BUILD_SH)" >&2; exit 2; }
LOCK="$(sed -n 's/^LOCK_NAME="\([^"]*\)".*/\1/p' "$SCRIPT_SRC")"
PLACEHOLDER="$(sed -n 's/^PLACEHOLDER_APP_ID="\([^"]*\)".*/\1/p' "$SCRIPT_SRC")"
[[ -n "$LOCK" && -n "$PLACEHOLDER" ]] || { echo "build.sh lacks LOCK_NAME/PLACEHOLDER_APP_ID config" >&2; exit 2; }
TEST_APP_ID="com.example.blueprinttest"
WORK="$(mktemp -d "${TMPDIR:-/tmp}/build sh test.XXXXXX")"
trap 'rm -rf "$WORK"' EXIT
GIT_DIR_BIN="$(dirname "$(command -v git)")"
STUBS="$WORK/stubs"
mkdir -p "$STUBS"
pass=0
fail=0

cat >"$STUBS/flutter" <<'STUB'
#!/bin/bash
echo "flutter $*" >>"$STUB_LOG"
case "$1" in
  --version) echo "Flutter 0.0.0-stub" ;;
  clean) rm -rf build .dart_tool; exit 0 ;;
  analyze | test) [ "${STUB_FAIL:-}" = "$1" ] && exit 1; exit 0 ;;
  build)
    if [ -n "${STUB_BUILD_HOOK:-}" ]; then eval "$STUB_BUILD_HOOK"; fi
    if [ "${STUB_FAIL:-}" = build ]; then echo "✓ Built (but actually failed)"; exit 1; fi
    case "$2" in
      appbundle) mkdir -p build/app/outputs/bundle/release && echo "aab $RANDOM" >build/app/outputs/bundle/release/app-release.aab ;;
      apk) mkdir -p build/app/outputs/flutter-apk && echo "apk $RANDOM" >build/app/outputs/flutter-apk/app-release.apk ;;
      ios) [ "${STUB_STALE_IOS:-}" = 1 ] || { mkdir -p build/ios/iphoneos/Runner.app && echo "bin $RANDOM" >build/ios/iphoneos/Runner.app/Runner; } ;;
      ipa) [ "${STUB_NO_IPA:-}" = 1 ] || { mkdir -p build/ios/ipa && echo "ipa $RANDOM" >build/ios/ipa/blueprint_test.ipa; } ;;
    esac
    echo "✓ Built $2" ;;
esac
STUB
printf '#!/bin/bash\necho "dart $*" >>"$STUB_LOG"\nexit 0\n' >"$STUBS/dart"
printf '#!/bin/bash\nexit 0\n' >"$STUBS/xcodebuild"
# Report a macOS host (STUB_UNAME overrides) so iOS scenarios run on Linux CI runners too.
printf '#!/bin/bash\nif [ "$1" = -s ]; then echo "${STUB_UNAME:-Darwin}"; else exec %s "$@"; fi\n' "$(command -v uname)" >"$STUBS/uname"
printf '#!/bin/bash\necho "SHA256: AA:BB:CC"\n' >"$STUBS/keytool"
chmod +x "$STUBS"/*

# Portable helpers (no sed -i / stat -f, which differ between BSD and GNU).
replace_line() { # replace_line <file> <sed-expression>
  local t; t="$(mktemp "$WORK/edit.XXXXXX")"; sed "$2" "$1" >"$t" && cat "$t" >"$1" && rm -f "$t"
}
file_mode() { ls -l "$1" | cut -c2-10; }
install_script() { # install_script <dest> [app-id]: copy build.sh with a configured (or given) APP_ID
  cp "$SCRIPT_SRC" "$1"
  replace_line "$1" "s/^APP_ID=\"[^\"]*\"/APP_ID=\"${2:-$TEST_APP_ID}\"/"
  chmod +x "$1"
}

new_repo() {
  REPO="$WORK/repo $1"
  mkdir -p "$REPO/lib" "$REPO/android"
  install_script "$REPO/build.sh"
  cd "$REPO"
  git init -q -b main
  git config user.name "Test"
  git config user.email "test@example.invalid"
  printf 'name: blueprint_test\nversion: 1.0.0+1\n\ndependencies:\n  flutter:\n    sdk: flutter\n' >pubspec.yaml
  echo "void main() {}" >lib/main.dart
  printf 'android/key.properties\nbuild/\nreleases/\n*.jks\n' >.gitignore
  echo fake >"$WORK/upload.jks"
  printf 'storePassword=x\nkeyPassword=x\nkeyAlias=upload\nstoreFile=%s\n' "$WORK/upload.jks" >android/key.properties
  git add -A && git commit -qm init
  export STUB_LOG="$WORK/log-$1"
  : >"$STUB_LOG"
}

run() { # run build.sh with stubs; captures output and status
  set +e
  OUT="$(PATH="$STUBS:$GIT_DIR_BIN:/usr/bin:/bin" ./build.sh "$@" 2>&1)"
  STATUS=$?
  set -e
}
commits() { git rev-list --count HEAD; }
version() { sed -n 's/^version: //p' pubspec.yaml; }

check() { # check <name> <condition...>
  local name="$1"; shift
  if "$@"; then pass=$((pass + 1)); printf 'ok   %s\n' "$name"
  else fail=$((fail + 1)); printf 'FAIL %s\n' "$name"; printf '     output: %s\n' "${OUT:-}" | head -20; fi
}
contains() { [[ "$OUT" == *"$1"* ]]; }

# 1. --help works without SDKs and changes nothing
new_repo help
set +e; OUT="$(PATH="/usr/bin:/bin" ./build.sh --help 2>&1)"; STATUS=$?; set -e
check "--help exits 0 without flutter on PATH" test "$STATUS" -eq 0
check "--help prints usage" contains "Usage: ./build.sh"
check "--help makes no commit and no lock" test "$(commits)" -eq 1 -a ! -d ".git/$LOCK"
check "--help calls no tools" test ! -s "$STUB_LOG"

# 2. Bad / conflicting arguments fail before mutation
new_repo args
for bad in "--nope" "--version 1.2" "--version 1.0.1+1x" "--bump --reuse-version" "--targets web" "--targets android --ipa"; do
  # shellcheck disable=SC2086
  run $bad
  check "rejects '$bad' without mutation" test "$STATUS" -ne 0 -a "$(commits)" -eq 1 -a "$(version)" = "1.0.0+1" -a ! -s "$STUB_LOG"
done

# 3. Normal release bumps once and commits only pubspec.yaml; unrelated work preserved
new_repo normal
echo "staged" >staged.txt && git add staged.txt
echo "// local edit" >>lib/main.dart
run --apk
check "normal release succeeds" test "$STATUS" -eq 0
check "bumps patch and build once" test "$(version)" = "1.0.1+2" -a "$(commits)" -eq 2
check "version commit contains only pubspec.yaml" test "$(git show --name-only --format= HEAD)" = "pubspec.yaml"
check "unrelated staged file stays staged and uncommitted" test "$(git diff --cached --name-only)" = "staged.txt"
check "unrelated unstaged edit preserved" grep -q "local edit" lib/main.dart
check "checks ran before build" grep -q "flutter test" "$STUB_LOG"
check "provenance written with artifacts" grep -q '"version": "1.0.1+2"' releases/provenance-1.0.1+2-*.json
check "provenance records dirty source" grep -q '"dirty": true' releases/provenance-1.0.1+2-*.json
check "provenance contains no passwords" bash -c '! grep -qi password releases/provenance-1.0.1+2-*.json'
check "lock released" test ! -d ".git/$LOCK"

# 4. Explicit version validates and commits once; non-increasing build rejected
new_repo explicit
run --version 2.0.0+10 --targets android
check "explicit version committed once" test "$STATUS" -eq 0 -a "$(version)" = "2.0.0+10" -a "$(commits)" -eq 2
run --version 2.0.1+10 --targets android
check "non-increasing build number rejected" test "$STATUS" -ne 0 -a "$(commits)" -eq 2

# 5. Modified pubspec refuses cleanly
new_repo dirtyspec
echo "# edit" >>pubspec.yaml
run
check "modified pubspec refused" test "$STATUS" -ne 0
check "modified pubspec refused: message" contains "uncommitted or staged changes"
check "modified pubspec left untouched" grep -q "# edit" pubspec.yaml
check "no commit on refusal" test "$(commits)" -eq 1

# 6. Build failure keeps the version commit, cannot be hidden by tee; retry does not bump again
new_repo buildfail
STUB_FAIL=build run --targets android
check "build failure exits non-zero despite '✓ Built' output" test "$STATUS" -ne 0
check "failed build keeps the one version commit" test "$(commits)" -eq 2 -a "$(version)" = "1.0.1+2"
check "failure message points to --reuse-version" contains "--reuse-version"
run --reuse-version --targets android
check "--reuse-version retry succeeds without another commit" test "$STATUS" -eq 0 -a "$(commits)" -eq 2 -a "$(version)" = "1.0.1+2"

# 7. Failing checks stop before any version change
new_repo checksfail
STUB_FAIL=test run
check "test failure stops before bump" test "$STATUS" -ne 0 -a "$(commits)" -eq 1 -a "$(version)" = "1.0.0+1"

# 8. Missing / incomplete signing fails before mutation; iOS-only works without it
new_repo nosign
rm android/key.properties
run --targets android
check "missing key.properties fails before mutation" test "$STATUS" -ne 0 -a "$(commits)" -eq 1
check "missing key.properties fails before mutation: message" contains "signing missing"
run --targets ios
check "iOS-only release does not require Android signing" test "$STATUS" -eq 0 -a "$(commits)" -eq 2
new_repo badsign
printf 'storePassword=x\nkeyAlias=upload\nstoreFile=%s\n' "$WORK/upload.jks" >android/key.properties
run --targets android
check "incomplete key.properties fails" test "$STATUS" -ne 0 -a "$(commits)" -eq 1
check "incomplete key.properties fails: message" contains "lacks keyPassword"

# 9. Lock: a foreign lock blocks without mutation and is never removed by this run
new_repo lock
mkdir ".git/$LOCK" && echo "token=someone-else" >".git/$LOCK"/owner
run
check "held lock blocks the release" test "$STATUS" -ne 0 -a "$(commits)" -eq 1
check "held lock blocks the release: message" contains "another release holds"
check "foreign lock is not removed" grep -qx "token=someone-else" ".git/$LOCK"/owner
rm -rf ".git/$LOCK"

# 10. Concurrent invocation while one is building cannot mutate or build over it
new_repo concurrent
(STUB_BUILD_HOOK='sleep 3' PATH="$STUBS:$GIT_DIR_BIN:/usr/bin:/bin" ./build.sh --targets android >"$WORK/first.out" 2>&1; echo $? >"$WORK/first.status") &
for _ in 1 2 3 4 5 6 7 8 9 10; do [ -d ".git/$LOCK" ] && break; sleep 0.2; done
run --targets android
check "second invocation refused while first holds the lock" test "$STATUS" -ne 0
check "second invocation refused while first holds the lock: message" contains "another release holds"
wait
check "first invocation completed with exactly one bump" test "$(cat "$WORK/first.status")" -eq 0 -a "$(commits)" -eq 2

# 11. HEAD moving during the build is detected
new_repo headmove
STUB_BUILD_HOOK='git commit -q --allow-empty -m sneaky' run --targets android
check "HEAD change during build fails" test "$STATUS" -ne 0
check "HEAD change during build fails: message" contains "HEAD moved"

# 12. Stale artifacts cannot pass
new_repo stale
mkdir -p build/ios/iphoneos/Runner.app && echo old >build/ios/iphoneos/Runner.app/Runner
touch -t 200001010000 build/ios/iphoneos/Runner.app/Runner
STUB_STALE_IOS=1 run --targets ios
check "stale iOS artifact rejected" test "$STATUS" -ne 0
check "stale iOS artifact rejected: message" contains "stale"

# 13. --clean runs flutter clean only
new_repo clean
run --clean --targets android
check "--clean invokes flutter clean" grep -q "^flutter clean" "$STUB_LOG"
check "--clean keeps signing config and sources" test -f android/key.properties -a -f lib/main.dart

# 14. Unborn HEAD / untracked pubspec fail clearly
mkdir -p "$WORK/unborn repo" && cd "$WORK/unborn repo" && git init -q && install_script build.sh && echo "version: 1.0.0+1" >pubspec.yaml
run
check "unborn HEAD refused" test "$STATUS" -ne 0
check "unborn HEAD refused: message" contains "no commits yet"

# 15. After another writer commits a version and releases the lock, the next run bumps from the
#     writer's version (sequential; the timing-free ordering probe below checks lock-before-read).
new_repo race
mkdir ".git/$LOCK" && echo "token=writer" >".git/$LOCK"/owner
run --targets android
check "release blocked while writer holds lock" test "$STATUS" -ne 0 -a "$(commits)" -eq 1
replace_line pubspec.yaml 's/^version: .*/version: 2.0.0+10/' && git commit -qam "writer release" && rm -rf ".git/$LOCK"
run --targets android
check "next release reads the writer's version under the lock" test "$STATUS" -eq 0 -a "$(version)" = "2.0.1+11"
# Ordering (timing-free): with a held lock AND a malformed committed version, a script that takes the
# lock first reports the lock; one that reads the version first reports the version. Mutation-checked.
new_repo lockorder
replace_line pubspec.yaml 's/^version: .*/version: not-a-version/' && git commit -qam "malformed version"
mkdir ".git/$LOCK" && echo "token=holder" >".git/$LOCK/owner"
run --targets android
check "lock is taken before the version is read" contains "another release holds"
check "lock-order probe never reads/reports the version" bash -c '! printf %s "$1" | grep -q "is not X.Y.Z+N"' _ "$OUT"
rm -rf ".git/$LOCK"

# 16. Source edits during the build are detected
new_repo inputmove
STUB_BUILD_HOOK='echo "// sneaky" >>lib/main.dart' run --targets android
check "input change during build fails" test "$STATUS" -ne 0
check "input change during build fails: message" contains "source inputs changed"
check "input change message explains generated native files" contains "generated native files"
new_repo gennative
mkdir -p ios/Runner.xcodeproj && echo "// pbx" >ios/Runner.xcodeproj/project.pbxproj && git add -A && git commit -qm ios
STUB_BUILD_HOOK='echo "// spm" >>ios/Runner.xcodeproj/project.pbxproj' run --targets ios
check "build-time rewrite of a tracked native file is detected" test "$STATUS" -ne 0
check "rewritten native file is listed" contains "project.pbxproj"
git commit -qam "commit generated native change"
run --reuse-version --targets ios
check "after committing generated changes, --reuse-version succeeds" test "$STATUS" -eq 0

# 17. --ipa without an exported .ipa fails
new_repo noipa
STUB_NO_IPA=1 run --targets ios --ipa
check "--ipa with no exported .ipa fails" test "$STATUS" -ne 0
check "--ipa with no exported .ipa fails: message" contains "no .ipa produced"

# 18. Version commit preserves pubspec.yaml permissions; provenance survives --clean
new_repo perms
chmod 644 pubspec.yaml
run --targets android
check "pubspec.yaml keeps mode 644" test "$(file_mode pubspec.yaml)" = "rw-r--r--"
run --reuse-version --clean --targets android
check "earlier provenance survives --clean" test "$(ls releases/provenance-1.0.1+2-*.json | wc -l | tr -d ' ')" -ge 1 -a -d releases

# 19. Unignored releases/ directory is refused before mutation
new_repo noignore
printf 'android/key.properties\nbuild/\n*.jks\n' >.gitignore && git commit -qam "drop ignore"
run --targets android
check "unignored releases/ refused" test "$STATUS" -ne 0 -a "$(commits)" -eq 2

# 21. Untracked dangling symlink / unreadable files cannot silently abort fingerprinting
new_repo oddfiles
ln -s "$WORK/does-not-exist" dangling.link
echo secret >unreadable.txt && chmod 000 unreadable.txt
run --targets android
chmod 644 unreadable.txt
check "dangling symlink and unreadable untracked file do not abort the release" test "$STATUS" -eq 0
check "release with odd files writes provenance" bash -c 'ls releases/provenance-*.json >/dev/null 2>&1'

# 22. Relative storeFile resolves from android/app/ (Gradle file() in the app module)
new_repo relstore
mkdir -p android/app && echo fake >android/app/upload.jks
printf 'storePassword=x\nkeyPassword=x\nkeyAlias=upload\nstoreFile=upload.jks\n' >android/key.properties
run --targets android
check "relative storeFile under android/app is accepted" test "$STATUS" -eq 0
mv android/app/upload.jks android/upload.jks
run --reuse-version --targets android
check "relative storeFile is not resolved from android/" test "$STATUS" -ne 0
check "relative storeFile wrong location: message" contains "does not exist"

# 23. Version parsing: quoted values accepted, leading zeros rejected (no octal arithmetic)
new_repo quoted
replace_line pubspec.yaml 's/^version: .*/version: "1.0.0+1"/' && git commit -qam quoted
run --targets android
check "quoted pubspec version is parsed and bumped" test "$STATUS" -eq 0 -a "$(version)" = "1.0.1+2"
new_repo zeros
run --version 1.0.1+08 --targets android
check "build number with a leading zero rejected before mutation" test "$STATUS" -ne 0 -a "$(commits)" -eq 1
check "leading zero rejected by validation, not an arithmetic error" contains "invalid --version"

# 24. A large post-build status listing cannot SIGPIPE the script into a silent exit
new_repo bigstatus
STUB_BUILD_HOOK='mkdir -p gen && i=0; while [ $i -lt 3000 ]; do echo $i >gen/f$i.txt; i=$((i+1)); done' run --targets android
check "large change listing still reaches the explanatory error" contains "source inputs changed"

# 25. Hosts without shasum use sha256sum
new_repo nosha
NOSHA="$WORK/nosha-bin"; mkdir -p "$NOSHA"
for tool in "$STUBS"/* $(command -v git) /usr/bin/* /bin/*; do
  # Skip shasum and any host sha256sum (replaced below); -L also catches dangling links, and /bin may alias /usr/bin.
  name="$(basename "$tool")"; case "$name" in shasum | sha256sum) continue ;; esac
  [ -e "$NOSHA/$name" ] || [ -L "$NOSHA/$name" ] || ln -s "$tool" "$NOSHA/$name"
done
REAL_SHASUM="$(command -v shasum)"
printf '#!/bin/bash\necho sha256sum >>"$STUB_LOG"\nexec "%s" -a 256 "$@"\n' "$REAL_SHASUM" >"$NOSHA/sha256sum"; chmod +x "$NOSHA/sha256sum"
set +e; OUT="$(PATH="$NOSHA" ./build.sh --targets android 2>&1)"; STATUS=$?; set -e
check "release succeeds with only sha256sum available" test "$STATUS" -eq 0
check "sha256sum fallback was used" grep -q "^sha256sum" "$STUB_LOG"

# 20. The unedited placeholder APP_ID is refused before any mutation
new_repo placeholder
install_script build.sh "$PLACEHOLDER" && git commit -qam "placeholder script"
run --targets android
check "placeholder APP_ID refused" test "$STATUS" -ne 0 -a "$(commits)" -eq 2 -a "$(version)" = "1.0.0+1"
check "placeholder APP_ID refused: message" contains "placeholder"
check "placeholder refusal calls no tools" test ! -s "$STUB_LOG"
check "placeholder refusal takes no lock" test ! -d ".git/$LOCK"

# 26. iOS is refused on a non-macOS host before any mutation
new_repo linuxhost
STUB_UNAME=Linux run --targets ios
check "iOS on a non-macOS host refused" test "$STATUS" -ne 0 -a "$(commits)" -eq 1 -a "$(version)" = "1.0.0+1"
check "iOS on a non-macOS host refused: message" contains "iOS builds need a macOS host"

# 27. A crash can never exit 0. Bash 3.2 passes status 0 to the EXIT trap after an unset variable under
#     set -u, so probe with one inserted after the lock is taken.
new_repo crash
awk '{print} /^baseline_head=/ {print ": \"$UNSET_PROBE_VARIABLE\""}' build.sh >"$WORK/crash.sh"
cat "$WORK/crash.sh" >build.sh && git commit -qam "crash probe"
run --targets android
check "crash probe reached the unset variable" contains "UNSET_PROBE_VARIABLE"
check "a crash on an unset variable exits non-zero" test "$STATUS" -ne 0
check "a crash releases the lock and changes no version" test ! -d ".git/$LOCK" -a "$(version)" = "1.0.0+1"

printf '\n%d passed, %d failed\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
````
