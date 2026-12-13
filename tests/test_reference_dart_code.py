"""Analyze and test the reference Dart code shipped in the project template, in a disposable package."""
from pathlib import Path
import os
import re
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / 'reference/project-template'
ANALYSIS = ROOT / 'plugins/flutter-blueprint/skills/flutter-project-bootstrap/assets/project-template/analysis_options.yaml'
PACKAGE = 'blueprint_app'
EXTERNAL = ('flutter', 'flutter_bloc', 'equatable')
PUBSPEC = """name: {package}
publish_to: none
environment:
  sdk: ^{sdk}
dependencies:
  flutter:
    sdk: flutter
  equatable: ^3.0.0
  flutter_bloc: ^9.1.3
dev_dependencies:
  flutter_test:
    sdk: flutter
  flutter_lints: ^6.0.0
"""


def run(args, cwd, timeout=600):
    return subprocess.run(args, cwd=cwd, capture_output=True, text=True, timeout=timeout)


class ReferenceDartCodeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.flutter = shutil.which('flutter')
        if not cls.flutter:
            if os.environ.get('KIT_CI'):
                raise AssertionError('KIT_CI is set but flutter is not on PATH')
            raise unittest.SkipTest('NOT RUN: flutter is not on PATH')
        cls._temp = tempfile.TemporaryDirectory(prefix='blueprint ref ')
        cls.app = Path(cls._temp.name) / 'app'
        cls.app.mkdir()
        for name in ('lib', 'test'):
            shutil.copytree(TEMPLATE / name, cls.app / name)
        shutil.copy(ANALYSIS, cls.app)
        # The formatter's style follows the package language version, so pin it to the running SDK.
        version = run(['dart', '--version'], cls.app).stdout
        sdk = re.search(r'(\d+\.\d+)\.\d+', version).group(1) + '.0'
        (cls.app / 'pubspec.yaml').write_text(PUBSPEC.format(package=PACKAGE, sdk=sdk))
        got = run([cls.flutter, 'pub', 'get', '--offline'], cls.app)
        if got.returncode:
            got = run([cls.flutter, 'pub', 'get'], cls.app)
        if got.returncode:
            cls._temp.cleanup()
            if os.environ.get('KIT_CI'):
                raise AssertionError('KIT_CI is set but flutter pub get failed\n' + got.stderr[-1500:])
            raise unittest.SkipTest('NOT RUN: flutter pub get failed (offline cache and network)\n' + got.stderr[-1500:])

    @classmethod
    def tearDownClass(cls):
        cls._temp.cleanup()

    def test_template_uses_placeholder_package(self):
        for path in (TEMPLATE / 'lib').rglob('*.dart'):
            for line in path.read_text().splitlines():
                if line.startswith("import 'package:"):
                    package = line.split("'package:")[1].split('/')[0]
                    self.assertIn(package, (PACKAGE, *EXTERNAL), f'{path.name}: bootstrap renames only {PACKAGE}')

    def test_formatted(self):
        result = run(['dart', 'format', '--output=none', '--set-exit-if-changed', 'lib', 'test'], self.app)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_analyze_clean(self):
        result = run([self.flutter, 'analyze', '--no-pub'], self.app)
        self.assertEqual(result.returncode, 0, result.stdout[-4000:] + result.stderr[-2000:])

    def test_reference_tests_pass(self):
        result = run([self.flutter, 'test', '--no-pub'], self.app)
        self.assertEqual(result.returncode, 0, result.stdout[-4000:] + result.stderr[-2000:])

    def test_layer_rules_catch_violations(self):
        """Mutation check: the architecture test must fail on a forbidden import and a logic BuildContext."""
        temp = tempfile.TemporaryDirectory(prefix='blueprint mutant ')
        self.addCleanup(temp.cleanup)
        mutant = Path(temp.name) / 'app'
        shutil.copytree(self.app, mutant, symlinks=True)
        (mutant / 'lib/data/repositories').mkdir(parents=True)
        (mutant / 'lib/data/repositories/notes_repository.dart').write_text('class NotesRepository {}\n')
        (mutant / 'lib/presentation/notes_page').mkdir(parents=True)
        (mutant / 'lib/presentation/notes_page/notes_page.dart').write_text(
            f"import 'package:{PACKAGE}/data/repositories/notes_repository.dart';\n\nNotesRepository? repository;\n")
        (mutant / 'lib/logic/cubits/notes_cubit').mkdir(parents=True)
        (mutant / 'lib/logic/cubits/notes_cubit/notes_cubit.dart').write_text(
            "import 'package:flutter/widgets.dart';\n\nvoid load(BuildContext context) {}\n")
        result = run([self.flutter, 'test', '--no-pub', 'test/architecture'], mutant)
        self.assertNotEqual(result.returncode, 0, 'layer rules passed a known violation')
        self.assertIn('notes_page.dart imports lib/data/repositories/notes_repository.dart', result.stdout)
        self.assertIn('notes_cubit.dart: logic must not receive a BuildContext', result.stdout)


if __name__ == '__main__':
    unittest.main()
