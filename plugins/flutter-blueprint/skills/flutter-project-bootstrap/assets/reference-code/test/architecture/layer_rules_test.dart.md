# Reference file: `test/architecture/layer_rules_test.dart`

Write the fenced block below to `test/architecture/layer_rules_test.dart` in the destination project, exactly as it is: no
reformatting, the same line endings (LF) and one final newline. Before any edit, its SHA-256
must be:

`627b7e1cce26fcf06fe164b3ddfe296ad8fa7f313c5cc5fe8ffb2c7770751f39`

When to write it and which edits are allowed afterwards: [INDEX.md](../../INDEX.md).

````dart
// Enforces the dependency direction in docs/FLUTTER_BLUEPRINT.md on every `flutter test` run.
//
// Edit the rule table when the architecture deliberately changes (record an ADR and update
// FLUTTER_BLUEPRINT.md in the same change). Do not add exemptions to make a violation pass.
import 'dart:io';

import 'package:flutter_test/flutter_test.dart';

/// Files allowed to import every layer: the entry point and the composition root.
const _compositionRoots = ['lib/main.dart', 'lib/logic/providers/'];

const _importRules = [
  _ImportRule(
    from: 'lib/presentation/',
    forbidden: ['lib/data/repositories/', 'lib/data/hive/', 'lib/logic/repositories/', 'lib/logic/services/'],
    reason: 'widgets call BLoC/Cubit methods and events, never repositories or services',
  ),
  _ImportRule(
    from: 'lib/logic/',
    forbidden: ['lib/presentation/', 'lib/router/'],
    reason: 'logic does not depend on UI or navigation',
  ),
  _ImportRule(
    from: 'lib/data/',
    forbidden: ['lib/logic/blocs/', 'lib/logic/cubits/', 'lib/logic/services/', 'lib/presentation/', 'lib/router/'],
    reason: 'data implements repository contracts; it never reaches up into state or UI',
  ),
  _ImportRule(
    from: 'lib/data/models/',
    forbidden: ['lib/data/repositories/', 'lib/data/hive/', 'lib/logic/'],
    reason: 'models stay pure values and codecs',
  ),
  _ImportRule(
    from: 'lib/utils/',
    forbidden: ['lib/presentation/', 'lib/logic/blocs/', 'lib/logic/cubits/', 'lib/data/repositories/'],
    reason: 'utilities are leaf helpers',
  ),
];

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

  test('lib/ imports follow the layer dependency direction', () {
    final violations = <String>[];
    for (final file in files) {
      final path = _relative(root, file.uri);
      if (_compositionRoots.any(path.startsWith)) continue;
      for (final target in _imports(file.readAsStringSync())) {
        final resolved = _resolve(target, file.uri, root, packageName);
        if (resolved == null) {
          final package = target.startsWith('package:') ? target.substring(8).split('/').first : null;
          final reason = _forbiddenPackages[package];
          if (reason != null) violations.add('$path imports $target: $reason');
          continue;
        }
        for (final rule in _importRules) {
          if (!path.startsWith(rule.from)) continue;
          for (final banned in rule.forbidden) {
            if (resolved.startsWith(banned)) violations.add('$path imports $resolved: ${rule.reason}');
          }
        }
      }
    }
    expect(violations, isEmpty, reason: violations.join('\n'));
  });

  test('logic classes do not use BuildContext or context lookups', () {
    final violations = <String>[];
    for (final file in files) {
      final path = _relative(root, file.uri);
      if (!path.startsWith('lib/logic/') || _compositionRoots.any(path.startsWith)) continue;
      final code = _withoutComments(file.readAsStringSync());
      for (final MapEntry(key: pattern, value: reason) in _logicCodePatterns.entries) {
        if (pattern.hasMatch(code)) violations.add('$path: $reason');
      }
    }
    expect(violations, isEmpty, reason: violations.join('\n'));
  });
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
