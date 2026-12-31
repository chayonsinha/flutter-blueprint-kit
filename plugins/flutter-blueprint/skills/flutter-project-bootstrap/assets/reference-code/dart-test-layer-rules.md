# Reference file: `test/architecture/layer_rules_test.dart`

Write the fenced block below to `test/architecture/layer_rules_test.dart` in the destination project, exactly as it is: no
reformatting, the same line endings (LF) and one final newline. Before any edit, its SHA-256
must be:

`def95beae0579d631a541e2a2b2c166fbce2fa3a90fbd0c1fd2cb1a7c62ba396`

When to write it and which edits are allowed afterwards: [INDEX.md](INDEX.md).

````dart
// Enforces the dependency direction in docs/FLUTTER_BLUEPRINT.md on every `flutter test` run.
//
// Edit the rule table when the architecture deliberately changes (record an ADR and update
// FLUTTER_BLUEPRINT.md in the same change). Never loosen a rule to make a violation pass; violations an
// adopted app already had go in [_datedExceptions].
import 'dart:io';

import 'package:flutter_test/flutter_test.dart';

/// Files allowed to import every layer: the entry point and the composition root.
const _compositionRoots = ['lib/main.dart', 'lib/logic/providers/'];

/// Violations that existed when an app adopted this test, each accepted by an ADR on a date. New code never
/// goes here, and an entry whose violation is gone fails the test, so the list only shrinks.
///
/// The key is the reported violation without its reason; copy it from the failing test:
/// `'lib/presentation/a_page/a_page.dart imports lib/data/repositories/a.dart': 'ADR-0001, 2026-01-31'`
const _datedExceptions = <String, String>{};

const _importRules = [
  _ImportRule(
    from: 'lib/presentation/',
    forbidden: [
      'lib/data/repositories/',
      'lib/data/services/',
      'lib/data/hive/',
      'lib/logic/repositories/',
      'lib/logic/services/',
      ..._firebasePackages,
    ],
    reason: 'widgets call BLoC/Cubit methods and events, never repositories, services or backend SDKs',
  ),
  _ImportRule(
    from: 'lib/logic/',
    forbidden: ['lib/presentation/', 'lib/router/', ..._firebasePackages],
    reason: 'logic does not depend on UI, navigation or backend SDKs',
  ),
  _ImportRule(
    from: 'lib/data/',
    forbidden: [..._stateFolders, 'lib/logic/services/', 'lib/presentation/', 'lib/router/'],
    reason: 'data implements repository contracts; it never reaches up into state or UI',
  ),
  _ImportRule(
    from: 'lib/data/models/',
    forbidden: ['lib/data/repositories/', 'lib/data/hive/', 'lib/logic/'],
    reason: 'models stay pure values and codecs',
  ),
  _ImportRule(
    from: 'lib/utils/',
    forbidden: ['lib/presentation/', ..._stateFolders, 'lib/data/repositories/'],
    reason: 'utilities are leaf helpers',
  ),
];

/// Adopted apps may keep singular folder names.
const _stateFolders = ['lib/logic/blocs/', 'lib/logic/cubits/', 'lib/logic/bloc/', 'lib/logic/cubit/'];

/// Import prefixes: every FlutterFire package is `firebase_*` except these two.
const _firebasePackages = ['package:firebase_', 'package:cloud_firestore/', 'package:cloud_functions/'];

const _forbiddenPackages = {'get_it': 'use constructor injection through AppProviderSetup, not a service locator'};

final _logicCodePatterns = {
  RegExp(r'\bBuildContext\b'): 'logic must not receive a BuildContext',
  RegExp(r'\bcontext\s*\.\s*(read|watch|select)\b'): 'logic resolves dependencies via its constructor',
};

void main() {
  final root = Directory.current;
  final packageName = RegExp(
    r'^name:\s*(\S+)',
    multiLine: true,
  ).firstMatch(File('${root.path}/pubspec.yaml').readAsStringSync())!.group(1)!;
  final files = Directory('${root.path}/lib').existsSync()
      ? Directory('${root.path}/lib').listSync(recursive: true).whereType<File>().where((f) => f.path.endsWith('.dart'))
      : const <File>[];

  final imports = _importViolations(files, root, packageName);
  final lookups = _contextViolations(files, root);

  test('lib/ imports follow the layer dependency direction', () => _expectNone(imports));

  test('logic classes do not use BuildContext or context lookups', () => _expectNone(lookups));

  test('dated exceptions name an ADR and still match a violation', () {
    final problems = [
      for (final MapEntry(:key, :value) in _datedExceptions.entries) ...[
        if (!RegExp(r'^ADR-\d{4}, \d{4}-\d{2}-\d{2}$').hasMatch(value))
          '$key: write the exception as "ADR-0001, 2026-01-31", not "$value"',
        if (!imports.containsKey(key) && !lookups.containsKey(key)) '$key: no longer needed, remove it',
      ],
    ];
    expect(problems, isEmpty, reason: problems.join('\n'));
  });
}

/// Violations keyed as [_datedExceptions] lists them; the value is the full message.
Map<String, String> _importViolations(Iterable<File> files, Directory root, String packageName) {
  final violations = <String, String>{};
  for (final file in files) {
    final path = _relative(root, file.uri);
    if (_compositionRoots.any(path.startsWith)) continue;
    for (final target in _imports(file.readAsStringSync())) {
      final imported = _resolve(target, file.uri, root, packageName) ?? target;
      final key = '$path imports $imported';
      final package = imported.startsWith('package:') ? imported.substring(8).split('/').first : null;
      final packageReason = _forbiddenPackages[package];
      if (packageReason != null) violations[key] = '$key: $packageReason';
      for (final rule in _importRules) {
        if (path.startsWith(rule.from) && rule.forbidden.any(imported.startsWith)) {
          violations[key] = '$key: ${rule.reason}';
        }
      }
    }
  }
  return violations;
}

Map<String, String> _contextViolations(Iterable<File> files, Directory root) {
  final violations = <String, String>{};
  for (final file in files) {
    final path = _relative(root, file.uri);
    if (!path.startsWith('lib/logic/') || _compositionRoots.any(path.startsWith)) continue;
    final code = _withoutComments(file.readAsStringSync());
    for (final MapEntry(key: pattern, value: reason) in _logicCodePatterns.entries) {
      if (pattern.hasMatch(code)) violations['$path: $reason'] = '$path: $reason';
    }
  }
  return violations;
}

void _expectNone(Map<String, String> violations) {
  final open = [
    for (final MapEntry(:key, value: message) in violations.entries)
      if (!_datedExceptions.containsKey(key)) message,
  ];
  expect(open, isEmpty, reason: open.join('\n'));
}

class _ImportRule {
  const _ImportRule({required this.from, required this.forbidden, required this.reason});

  final String from;
  final List<String> forbidden;
  final String reason;
}

final _directive = RegExp(r'''^\s*(?:import|export)\s+['"]([^'"]+)['"]''', multiLine: true);

Iterable<String> _imports(String source) => _directive.allMatches(source).map((m) => m.group(1)!);

/// Returns the project-relative path (`lib/...`) for imports of this package, else null.
String? _resolve(String target, Uri from, Directory root, String packageName) {
  if (target.startsWith('package:$packageName/')) return 'lib/${target.substring(packageName.length + 9)}';
  if (target.contains(':')) return null;
  return _relative(root, from.resolve(target));
}

String _relative(Directory root, Uri uri) {
  final rootPath = root.uri.path.endsWith('/') ? root.uri.path : '${root.uri.path}/';
  return uri.path.startsWith(rootPath) ? uri.path.substring(rootPath.length) : uri.path;
}

String _withoutComments(String source) =>
    source.replaceAll(RegExp(r'/\*.*?\*/', dotAll: true), '').replaceAll(RegExp(r'//.*$', multiLine: true), '');
````
