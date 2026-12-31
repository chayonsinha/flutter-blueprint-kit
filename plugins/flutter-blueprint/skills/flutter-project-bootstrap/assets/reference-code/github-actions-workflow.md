# Reference file: `.github/workflows/ci.yml`

Write the fenced block below to `.github/workflows/ci.yml` in the destination project, exactly as it is: no
reformatting, the same line endings (LF) and one final newline. Before any edit, its SHA-256
must be:

`0f5eb6e70e159b9f55f0679b8dad5ef318425e58779ec42bedb57c5c30e7adc8`

When to write it and which edits are allowed afterwards: [INDEX.md](INDEX.md).

````yaml
# Optional CI (GitHub Actions). Bootstrap copies this only when the interview selects GitHub Actions;
# see docs/TESTING.md "Optional CI". It runs checks only: no secrets, signing, builds or deploys.
# Before committing: set FLUTTER_VERSION to the exact version in docs/PLATFORMS.md, set the push branch
# to the default branch, and delete the release-script job if ./build.sh was not adopted
# (docs/RELEASES.md). Keep action versions pinned to full commit SHAs.
name: CI

on:
  pull_request:
  push:
    branches: [main]

permissions:
  contents: read

concurrency:
  group: ci-${{ github.ref }}
  cancel-in-progress: true

env:
  FLUTTER_VERSION: REPLACE_WITH_PINNED_FLUTTER_VERSION

jobs:
  checks:
    runs-on: ubuntu-latest
    timeout-minutes: 30
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
        with:
          fetch-depth: 0
          persist-credentials: false
      - uses: subosito/flutter-action@1a449444c387b1966244ae4d4f8c696479add0b2 # v2.23.0
        with:
          channel: stable
          flutter-version: ${{ env.FLUTTER_VERSION }}
          cache: true
      - name: Resolve dependencies from the committed lockfile
        run: flutter pub get --enforce-lockfile
      # Check only the Dart files this pull request changes; adopted trees are never reformatted wholesale.
      - name: Format check (changed Dart files)
        if: github.event_name == 'pull_request'
        env:
          BASE_REF: ${{ github.base_ref }}
        run: |
          git diff -z --name-only --diff-filter=ACMR "origin/$BASE_REF...HEAD" -- '*.dart' >"$RUNNER_TEMP/changed.txt"
          if [ -s "$RUNNER_TEMP/changed.txt" ]; then xargs -0 dart format --output=none --set-exit-if-changed <"$RUNNER_TEMP/changed.txt"; fi
      - name: Analyze
        run: flutter analyze
      - name: Tracked work approvals (docs/WORKFLOW.md)
        run: dart tool/work.dart check
      - name: Test (includes the architecture layer rules)
        run: flutter test

  release-script:
    runs-on: ubuntu-latest
    timeout-minutes: 15
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
        with:
          persist-credentials: false
      # Project layout from docs/RELEASES.md: ./build.sh at the root and its suite at
      # tests/scripts/build_sh_test.sh (the template keeps both under scripts/ until bootstrap copies them).
      - name: Release script scenarios (stubbed tools, disposable repositories)
        run: bash tests/scripts/build_sh_test.sh
````
