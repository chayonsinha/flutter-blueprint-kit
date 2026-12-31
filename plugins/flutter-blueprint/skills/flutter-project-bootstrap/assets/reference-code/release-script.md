# Reference file: `build.sh`

Write the fenced block below to `build.sh` in the destination project, exactly as it is: no
reformatting, the same line endings (LF) and one final newline. Before any edit, its SHA-256
must be:

`0aa7b9ad066eeaf2d0b55ab63680cf220445db7582a0435a528c2ac46e6db946`

When to write it and which edits are allowed afterwards: [INDEX.md](INDEX.md).

````bash
#!/usr/bin/env bash
# Reference release builder from flutter-blueprint-kit. Contract: docs/RELEASES.md.
# Recovery: docs/RELEASE_RECOVERY.md. Tested by scripts/tests/build_sh_test.sh (stubbed tools).
# Copy to the project root as ./build.sh, edit ONLY the project config block, then run the suite.
# Tested scope: Android (AAB/APK) and iOS (unsigned build or signed IPA) on Bash 3.2+.
# Web, desktop and deploy.sh are contract-only (docs/RELEASES.md); extending the target list
# means extending the test suite in the same change.
set -euo pipefail

# ---- Project config (edit these) -------------------------------------------------------------
APP_ID="com.example.app"            # final applicationId / bundle ID; the placeholder is refused
LOCK_NAME="app-release.lock"        # lock directory created under the Git common dir
DEFAULT_TARGETS="android,ios"       # subset of the supported targets: android, ios
# -----------------------------------------------------------------------------------------------
PLACEHOLDER_APP_ID="com.example.app"

usage() {
  cat <<'USAGE'
Usage: ./build.sh [options]

Builds release artifacts for the selected targets. By default bumps the patch and build number
once (1.2.3+4 -> 1.2.4+5) and commits ONLY pubspec.yaml before building. No uploads or deploys.

Options:
  --targets <list>      Comma-separated subset of: android,ios (default: see DEFAULT_TARGETS)
  --bump                Bump patch+build (default behaviour; explicit form)
  --version X.Y.Z+N     Commit this exact version (build number must increase)
  --reuse-version       No bump/commit: rebuild the committed version (retry after a failed build)
  --apk                 Also build a release APK (Android always builds an AAB)
  --ipa                 Export a signed IPA (requires Xcode signing); default is an unsigned build
  --clean               Run `flutter clean` (project build caches only) before building
  -h, --help            Show this help and exit without side effects

Requirements: a Git checkout with pubspec.yaml committed and unmodified, Flutter on PATH,
android/key.properties for Android release signing, macOS + Xcode for iOS.
Release authority: only the owner's designated checkout allocates release build numbers.
A failed build leaves the version commit in place; retry with --reuse-version.
USAGE
}

die() { printf 'build.sh: error: %s\n' "$*" >&2; exit 1; }
info() { printf 'build.sh: %s\n' "$*"; }
# SHA-256 of stdin or of the given files, using shasum (macOS/Perl) or sha256sum (GNU coreutils).
sha256() { if command -v shasum >/dev/null; then shasum -a 256 "$@"; else sha256sum "$@"; fi; }

# ---- 1. Parse arguments (no side effects) ---------------------------------------------------
targets="$DEFAULT_TARGETS"
mode=""
explicit_version=""
want_apk=0
want_ipa=0
want_clean=0

set_mode() {
  [[ -z "$mode" || "$mode" == "$1" ]] || die "conflicting version options: --$mode and --$1"
  mode="$1"
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    -h | --help) usage; exit 0 ;;
    --targets)
      [[ $# -ge 2 && -n "$2" ]] || die "--targets needs a value"
      targets="$2"; shift 2 ;;
    --targets=*) targets="${1#*=}"; shift ;;
    --bump) set_mode bump; shift ;;
    --reuse-version) set_mode reuse-version; shift ;;
    --version)
      [[ $# -ge 2 ]] || die "--version needs a value"
      set_mode version; explicit_version="$2"; shift 2 ;;
    --version=*) set_mode version; explicit_version="${1#*=}"; shift ;;
    --apk) want_apk=1; shift ;;
    --ipa) want_ipa=1; shift ;;
    --clean) want_clean=1; shift ;;
    *) die "unknown option: $1 (see --help)" ;;
  esac
done
mode="${mode:-bump}"

build_android=0
build_ios=0
IFS=',' read -r -a target_list <<<"$targets"
[[ ${#target_list[@]} -gt 0 ]] || die "no targets given"
for t in "${target_list[@]}"; do
  case "$t" in
    android) build_android=1 ;;
    ios) build_ios=1 ;;
    *) die "unknown target: '$t' (allowed: android, ios)" ;;
  esac
done
[[ $want_apk -eq 0 || $build_android -eq 1 ]] || die "--apk requires the android target"
[[ $want_ipa -eq 0 || $build_ios -eq 1 ]] || die "--ipa requires the ios target"

version_re='^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\+(0|[1-9][0-9]*)$'
if [[ "$mode" == "version" ]]; then
  [[ "$explicit_version" =~ $version_re ]] || die "invalid --version '$explicit_version' (expected X.Y.Z+N)"
fi

# ---- 2. Preflight (read-only apart from the lock) --------------------------------------------
[[ "$APP_ID" != "$PLACEHOLDER_APP_ID" ]] || die "APP_ID is still the placeholder $PLACEHOLDER_APP_ID; edit the project config block"
cd "$(dirname "$0")"
command -v git >/dev/null || die "git not found"
git rev-parse --is-inside-work-tree >/dev/null 2>&1 || die "not inside a Git work tree"
git rev-parse --verify -q HEAD >/dev/null || die "repository has no commits yet; make the initial commit first"
# ---- Exclusive release lock (taken before reading any mutable version state) -----------------
lock_dir="$(git rev-parse --git-common-dir)/$LOCK_NAME"
token="$$-$RANDOM$RANDOM-$(date +%s)"
tmp=""
if ! mkdir "$lock_dir" 2>/dev/null; then
  die "another release holds $lock_dir (owner: $(cat "$lock_dir/owner" 2>/dev/null || echo unknown)). If it is certainly inactive, inspect artifacts, then remove the directory manually."
fi
release_lock() {
  [[ -n "$tmp" ]] && rm -f "$tmp"
  if [[ -f "$lock_dir/owner" ]] && grep -qx "token=$token" "$lock_dir/owner"; then
    rm -rf "$lock_dir"
  elif [[ -d "$lock_dir" && ! -e "$lock_dir/owner" ]]; then
    rmdir "$lock_dir" 2>/dev/null || true # we created it but were interrupted before writing owner
  fi
}
finished=0 # set on the last line; exiting earlier with status 0 is a crash, not a success
on_exit() {
  local rc=$?
  release_lock
  # Bash 3.2 (macOS) passes 0 here after an unset variable under `set -u`.
  if [[ $rc -eq 0 && $finished -eq 0 ]]; then
    printf 'build.sh: error: stopped before the release finished\n' >&2
    exit 1
  fi
}
trap on_exit EXIT
printf 'token=%s\nhost=%s\npid=%s\nstarted=%s\n' "$token" "$(hostname)" "$$" "$(date -u +%FT%TZ)" >"$lock_dir/owner"

git ls-files --error-unmatch pubspec.yaml >/dev/null 2>&1 || die "pubspec.yaml is not tracked by Git"
if ! git diff --quiet -- pubspec.yaml || ! git diff --cached --quiet -- pubspec.yaml; then
  die "pubspec.yaml has uncommitted or staged changes; commit or stash them first (nothing was changed)"
fi
if [[ "$mode" != "reuse-version" ]]; then
  git config user.name >/dev/null && git config user.email >/dev/null || die "Git user.name/user.email not configured"
fi
command -v flutter >/dev/null || die "flutter not found on PATH"
command -v shasum >/dev/null || command -v sha256sum >/dev/null || die "shasum or sha256sum not found"
git check-ignore -q releases/probe && git check-ignore -q build/probe ||
  die "releases/ and build/ must be gitignored (release logs and artifacts must not become source inputs)"

if [[ $build_android -eq 1 ]]; then
  kp="android/key.properties"
  [[ -f "$kp" ]] || die "Android release signing missing: $kp not found (see docs/RELEASES.md)"
  for key in storeFile storePassword keyAlias keyPassword; do
    grep -Eq "^${key}=.+" "$kp" || die "Android release signing incomplete: $kp lacks $key"
  done
  store_file="$(sed -n 's/^storeFile=//p' "$kp")"
  # Gradle resolves a relative storeFile with file() in the app module, i.e. relative to android/app/.
  [[ "$store_file" = /* ]] || store_file="android/app/$store_file"
  [[ -f "$store_file" ]] || die "Android keystore named by $kp does not exist"
fi
if [[ $build_ios -eq 1 ]]; then
  [[ "$(uname -s)" == "Darwin" ]] || die "iOS builds need a macOS host"
  command -v xcodebuild >/dev/null || die "xcodebuild not found (install Xcode)"
fi

current_version="$(sed -n 's/^version:[[:space:]]*["'"'"']\{0,1\}\([^[:space:]#"'"'"']*\).*/\1/p' pubspec.yaml | tr -d '\r')"
[[ "$current_version" =~ $version_re ]] || die "pubspec.yaml version '$current_version' is not X.Y.Z+N"
cur_major="${BASH_REMATCH[1]}"; cur_minor="${BASH_REMATCH[2]}"; cur_patch="${BASH_REMATCH[3]}"; cur_build="${BASH_REMATCH[4]}"

case "$mode" in
  bump) new_version="${cur_major}.${cur_minor}.$((cur_patch + 1))+$((cur_build + 1))" ;;
  version)
    [[ "$explicit_version" =~ $version_re ]]
    (( BASH_REMATCH[4] > cur_build )) || die "build number must increase (current $current_version)"
    [[ "$explicit_version" != "$current_version" ]] || die "version $explicit_version is already committed; use --reuse-version"
    new_version="$explicit_version" ;;
  reuse-version) new_version="$current_version" ;;
esac

baseline_head="$(git rev-parse HEAD)"
baseline_pubspec="$(sha256 pubspec.yaml | cut -d' ' -f1)"
baseline_index="$(git diff --cached --name-only -z | sha256 | cut -d' ' -f1)"
info "releasing $APP_ID $new_version (mode: $mode, targets: $targets) from ${baseline_head:0:12}"

# ---- 4. Checks (default on) -----------------------------------------------------------------
dart_dirs=()
for d in lib test integration_test; do [[ -d "$d" ]] && dart_dirs+=("$d"); done
if [[ ${#dart_dirs[@]} -gt 0 ]]; then
  info "checking formatting"
  dart format --output=none --set-exit-if-changed --line-length 120 "${dart_dirs[@]}" ||
    die "formatting check failed (no version change made)"
fi
info "flutter analyze"; flutter analyze || die "analysis failed (no version change made)"
info "flutter test"; flutter test || die "tests failed (no version change made)"

# ---- 5. Version transaction -----------------------------------------------------------------
if [[ "$mode" != "reuse-version" ]]; then
  [[ "$(git rev-parse HEAD)" == "$baseline_head" ]] || die "HEAD changed during preflight; aborting before any edit"
  [[ "$(sha256 pubspec.yaml | cut -d' ' -f1)" == "$baseline_pubspec" ]] || die "pubspec.yaml changed during preflight; aborting"
  [[ "$(git diff --cached --name-only -z | sha256 | cut -d' ' -f1)" == "$baseline_index" ]] ||
    die "the Git index changed during preflight; aborting without touching it"

  tmp="$(mktemp "pubspec.yaml.XXXXXX")"
  awk -v v="$new_version" 'BEGIN{done=0} /^version:/ && !done {print "version: " v; done=1; next} {print}' pubspec.yaml >"$tmp"
  cat "$tmp" >pubspec.yaml # rewrite in place so pubspec.yaml keeps its permissions
  rm -f "$tmp"; tmp=""

  changed="$(git diff --numstat -- pubspec.yaml)"
  if [[ "$changed" != $'1\t1\tpubspec.yaml' ]] || git diff -U0 -- pubspec.yaml | grep -E '^[-+][^-+]' | grep -vqE '^[-+]version: '; then
    git checkout -- pubspec.yaml
    die "version edit touched more than the version line; restored pubspec.yaml"
  fi
  if ! git commit --only -m "Release $new_version" -- pubspec.yaml >/dev/null; then
    info "commit failed; working tree state:"; git status --short -- pubspec.yaml
    git checkout -- pubspec.yaml && info "restored pubspec.yaml to $current_version"
    die "version commit failed; no build performed"
  fi
  info "committed version $new_version ($(git rev-parse --short HEAD))"
else
  info "reusing committed version $new_version (no bump, no commit)"
fi
build_head="$(git rev-parse HEAD)"

# Deterministic fingerprint of tracked changes plus untracked, non-ignored inputs (no secret contents:
# key.properties and keystores are ignored and therefore excluded).
untracked_inputs() {
  local f
  git ls-files --others --exclude-standard -z | while IFS= read -r -d '' f; do
    if [[ -L "$f" ]]; then printf 'symlink %s -> %s\n' "$f" "$(readlink "$f")"
    elif [[ -f "$f" ]]; then sha256 "$f" || printf 'unreadable %s\n' "$f"
    fi
  done
}
input_fingerprint() {
  { git diff HEAD --binary && untracked_inputs; } | sha256 | cut -d' ' -f1
}
fingerprint_or_die() {
  local fp
  fp="$(input_fingerprint)" && [[ -n "$fp" ]] ||
    die "could not fingerprint build inputs. Version $new_version is committed; fix the cause, then retry with ./build.sh --reuse-version"
  printf '%s' "$fp"
}
baseline_fingerprint="$(fingerprint_or_die)"

# ---- 6. Build -------------------------------------------------------------------------------
build_failed() {
  local what="$1"
  if [[ "$mode" != "reuse-version" ]]; then
    die "$what failed. The version commit $new_version remains; fix the cause and retry with ./build.sh --reuse-version"
  fi
  die "$what failed (version $new_version unchanged)"
}

if [[ $want_clean -eq 1 ]]; then info "flutter clean"; flutter clean || build_failed "flutter clean"; fi
# Logs/provenance live in releases/ (ignored), so `flutter clean` never deletes release evidence.
mkdir -p releases build
run_ts="$(date -u +%Y%m%dT%H%M%SZ)"
log="releases/build-$new_version-$run_ts.log"
: >"$log"
stamp="build/.build-start-$token"
: >"$stamp"
artifacts=()
if [[ $build_android -eq 1 ]]; then
  info "building Android AAB"
  flutter build appbundle --release 2>&1 | tee -a "$log" || build_failed "Android AAB build"
  artifacts+=("build/app/outputs/bundle/release/app-release.aab")
  if [[ $want_apk -eq 1 ]]; then
    info "building Android APK"
    flutter build apk --release 2>&1 | tee -a "$log" || build_failed "Android APK build"
    artifacts+=("build/app/outputs/flutter-apk/app-release.apk")
  fi
fi
if [[ $build_ios -eq 1 ]]; then
  if [[ $want_ipa -eq 1 ]]; then
    info "building signed iOS IPA"
    flutter build ipa --release 2>&1 | tee -a "$log" || build_failed "iOS IPA build"
    ipa_count=0
    while IFS= read -r f; do artifacts+=("$f"); ipa_count=$((ipa_count + 1)); done < <(find build/ios/ipa -name '*.ipa' -newer "$stamp" 2>/dev/null)
    [[ $ipa_count -gt 0 ]] || build_failed "iOS IPA export (no .ipa produced)"
  else
    info "building unsigned iOS release (archive/sign in Xcode)"
    flutter build ios --release --no-codesign 2>&1 | tee -a "$log" || build_failed "iOS build"
    artifacts+=("build/ios/iphoneos/Runner.app")
  fi
fi

# ---- 7. Verify inputs did not change, then write provenance ----------------------------------
[[ "$(git rev-parse HEAD)" == "$build_head" ]] || die "HEAD moved during the build; artifacts do not match a single revision"
fingerprint="$(fingerprint_or_die)"
if [[ "$fingerprint" != "$baseline_fingerprint" ]]; then
  # Capture first: piping git status into head can SIGPIPE under pipefail and exit silently.
  status_now="$(git status --short 2>/dev/null || true)"
  info "working tree status after the build (includes edits that predate it; first 20 lines):"
  printf '%s\n' "$status_now" | sed -n '1,20p'
  unset status_now
  die "source inputs changed during the build; artifacts do not match one set of inputs. If the build itself rewrote generated native files (for example ios/Runner.xcodeproj/project.pbxproj or Package.resolved on a first SPM build), commit those changes and rerun with --reuse-version (docs/RELEASES.md)"
fi

for a in "${artifacts[@]}"; do
  [[ -e "$a" ]] || die "expected artifact missing: $a"
  [[ -n "$(find "$a" -newer "$stamp" -type f -print -quit 2>/dev/null)" ]] || die "artifact is stale (not rebuilt by this run): $a"
done
rm -f "$stamp"

checksum() {
  if [[ -d "$1" ]]; then
    (cd "$1" && find . -type f -print0 | LC_ALL=C sort -z | while IFS= read -r -d '' f; do sha256 "$f"; done) |
      sha256 | cut -d' ' -f1
  else sha256 "$1" | cut -d' ' -f1; fi
}

dirty="false"
[[ -z "$(git status --porcelain --untracked-files=normal)" ]] || dirty="true"
flutter_version="$(flutter --version 2>/dev/null | head -1 | tr -d '"' || echo unknown)"
cert_sha=""
if [[ $build_android -eq 1 ]]; then
  if command -v keytool >/dev/null; then
    cert_sha="$(keytool -printcert -jarfile build/app/outputs/bundle/release/app-release.aab 2>/dev/null | sed -n 's/.*SHA256: *//p' | head -1 || true)"
  fi
  [[ -n "$cert_sha" ]] || info "warning: could not read the AAB signing certificate (keytool missing or failed); provenance field left empty"
fi

prov="releases/provenance-$new_version-$run_ts.json"
{
  printf '{\n  "appId": "%s",\n  "version": "%s",\n  "mode": "%s",\n  "environment": "single",\n' "$APP_ID" "$new_version" "$mode"
  printf '  "commit": "%s",\n  "dirty": %s,\n  "inputFingerprint": "%s",\n' "$build_head" "$dirty" "$fingerprint"
  printf '  "toolchain": "%s",\n  "targets": "%s",\n  "androidSigningCertSha256": "%s",\n' "$flutter_version" "$targets" "$cert_sha"
  printf '  "builtAt": "%s",\n  "artifacts": [\n' "$(date -u +%FT%TZ)"
  for i in "${!artifacts[@]}"; do
    sep=","; [[ $i -eq $((${#artifacts[@]} - 1)) ]] && sep=""
    printf '    {"path": "%s", "sha256": "%s"}%s\n' "${artifacts[$i]}" "$(checksum "${artifacts[$i]}")" "$sep"
  done
  printf '  ]\n}\n'
} >"$prov"

info "done: $new_version. Provenance: $prov"
[[ $build_ios -eq 1 && $want_ipa -eq 0 ]] && info "iOS: unsigned build only — archive, sign and upload in Xcode."
info "Uploads to Play Console / App Store Connect are manual (docs/RELEASES.md)."
finished=1
````
