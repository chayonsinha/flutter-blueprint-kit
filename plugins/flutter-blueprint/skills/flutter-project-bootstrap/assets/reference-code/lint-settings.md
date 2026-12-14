# Reference file: `analysis_options.yaml`

Write the fenced block below to `analysis_options.yaml` in the destination project, exactly as it is: no
reformatting, the same line endings (LF) and one final newline. Before any edit, its SHA-256
must be:

`90c332fda98fd7b8560ead47d34683c0260281b126a403f3a343ad4d26f02b5a`

When to write it and which edits are allowed afterwards: [INDEX.md](INDEX.md).

````yaml
# Static analysis for the blueprint conventions. Layer direction is enforced separately by
# test/architecture/layer_rules_test.dart. Merge with an adopted project's existing file rather than
# replacing it, and fix or explicitly baseline new findings instead of disabling rules wholesale.
include: package:flutter_lints/flutter.yaml

formatter:
  page_width: 120

analyzer:
  language:
    strict-casts: true
    strict-inference: true
    strict-raw-types: true
  errors:
    # Unawaited futures and leaked subscriptions are the usual source of stale emits after close.
    unawaited_futures: error
    cancel_subscriptions: error
    close_sinks: warning
  exclude:
    - "**/*.g.dart"
    - "**/*.freezed.dart"
    - "lib/firebase_options*.dart"
    # gen-l10n output (docs/LOCALIZATION.md). Flutter 3.50's generator references delegates deprecated
    # in 3.47, which flutter analyze reports even with type=lint ignored. Kit-approved: no ADR needed.
    - "lib/l10n/gen/**"
    # Flutter 3.50+ re-adds build/ and one exclude per existing platform folder on pub get/build
    # (analysis_options_migration); listing them all here keeps that migration a no-op.
    - "build/**"
    - "android/**"
    - "ios/**"
    - "web/**"
    - "windows/**"
    - "macos/**"
    - "linux/**"

linter:
  rules:
    always_use_package_imports: true
    avoid_print: true
    avoid_dynamic_calls: true
    avoid_type_to_string: true
    cancel_subscriptions: true
    close_sinks: true
    prefer_final_locals: true
    prefer_const_constructors: true
    prefer_const_declarations: true
    prefer_single_quotes: true
    sort_child_properties_last: true
    test_types_in_equals: true
    throw_in_finally: true
    unawaited_futures: true
    use_build_context_synchronously: true
    use_super_parameters: true
````
