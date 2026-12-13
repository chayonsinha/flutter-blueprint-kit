# Localization and regional behavior

Interview choice: selected locales, first-release languages, future expansion, RTL, locale selection
policy, translation owner and regional formatting. Record a deliberate single-locale choice too;
do not add translation packages or promise translations without a requirement.

If localization is selected, use the chosen Flutter SDK's supported localization tooling and generated
resources, checking current official guidance before setup. Keep localization source files versioned;
don't hand-edit generated strings. Plan migration for existing inline text during adoption.
With `flutter gen-l10n`, set `output-dir: lib/l10n/gen` in `l10n.yaml`: `analysis_options.yaml` already
excludes that folder, because the generator in Flutter 3.50 still references delegates deprecated in
3.47 and `flutter analyze` would fail on them. Recheck on Flutter upgrades and drop the exclusion once
the generated code is clean; any other analyzer exclusion still needs an ADR.

- Externalize visible text, validation errors, semantics labels, notification/email copy and permission
  explanations where applicable. Backend message keys and versions need a documented client fallback.
- Use placeholders and plural/select messages rather than sentence fragments or string concatenation.
  Keep stable identifiers and translator context; never translate stored enum wire values or record IDs.
- Format numbers, dates, times and money by selected locale. Locale, time zone, currency and unit
  system are distinct choices; do not infer one automatically from another or change stored values.
- Use directional layout/padding/alignment and deliberate icon mirroring. Test RTL, long strings,
  fallback/missing translations, text scaling and small widths. Do not fix overflow by disabling scaling.
- Define device/app locale fallback and persistence scope. Honor user preference on supported targets.
  Do not automatically translate private user content or send it to a provider without an actual feature.

Add focused widget/unit tests for interpolation/plurals/formatting and RTL constraints. Native app
names/store metadata/backend templates may need separate localization; record that scope explicitly.
Update DESIGN.md, TESTING.md, Feature.md and memory with supported locales and unverified coverage.
