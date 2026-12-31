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
ANALYSIS = ROOT / 'reference/project-template/analysis_options.yaml'
PACKAGE = 'blueprint_app'
EXTERNAL = ('flutter', 'flutter_bloc', 'equatable')
NO_EXCEPTIONS = 'const _datedExceptions = <String, String>{};'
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
        for name in ('lib', 'test', 'tool'):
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
        result = run(['dart', 'format', '--output=none', '--set-exit-if-changed', 'lib', 'test', 'tool'], self.app)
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

    def layer_test(self, files, exceptions=None):
        """Run the layer rules in a copy of the package with extra files and dated exceptions."""
        temp = tempfile.TemporaryDirectory(prefix='blueprint layers ')
        self.addCleanup(temp.cleanup)
        app = Path(temp.name) / 'app'
        shutil.copytree(self.app, app, symlinks=True)
        for name, text in files.items():
            (app / name).parent.mkdir(parents=True, exist_ok=True)
            (app / name).write_text(text)
        if exceptions:
            rules = app / 'test/architecture/layer_rules_test.dart'
            source = rules.read_text()
            self.assertEqual(source.count(NO_EXCEPTIONS), 1, 'the shipped exception list must exist and be empty')
            entries = ''.join(f"  '{key}':\n      '{value}',\n" for key, value in exceptions.items())
            rules.write_text(source.replace(NO_EXCEPTIONS, NO_EXCEPTIONS[:-2] + '\n' + entries + '};'))
        # The violating imports need not resolve: the layer test reads source text only.
        return run([self.flutter, 'test', '--no-pub', 'test/architecture'], app)

    def test_layer_rules_reject_firebase_outside_data(self):
        result = self.layer_test({
            'lib/presentation/a_page/a_page.dart': "import 'package:cloud_firestore/cloud_firestore.dart';\n",
            'lib/logic/cubits/a_cubit/a_cubit.dart': "import 'package:firebase_auth/firebase_auth.dart';\n",
            'lib/data/repositories/a_repository.dart': "import 'package:firebase_storage/firebase_storage.dart';\n"})
        self.assertNotEqual(result.returncode, 0, 'Firebase imports outside data passed')
        self.assertIn('a_page.dart imports package:cloud_firestore/cloud_firestore.dart', result.stdout)
        self.assertIn('a_cubit.dart imports package:firebase_auth/firebase_auth.dart', result.stdout)
        self.assertNotIn('a_repository.dart imports', result.stdout)

    def test_layer_rules_reject_data_services_in_presentation(self):
        result = self.layer_test({
            'lib/presentation/a_page/a_page.dart': f"import 'package:{PACKAGE}/data/services/upload.dart';\n"})
        self.assertNotEqual(result.returncode, 0, 'presentation importing data/services passed')
        self.assertIn('a_page.dart imports lib/data/services/upload.dart', result.stdout)

    def test_layer_rules_cover_singular_state_folders(self):
        result = self.layer_test({
            'lib/data/repositories/a_repository.dart': f"import 'package:{PACKAGE}/logic/bloc/a_bloc/a_bloc.dart';\n",
            'lib/utils/a_helper.dart': f"import 'package:{PACKAGE}/logic/cubit/a_cubit/a_cubit.dart';\n"})
        self.assertNotEqual(result.returncode, 0, 'imports of logic/bloc and logic/cubit passed')
        self.assertIn('a_repository.dart imports lib/logic/bloc/a_bloc/a_bloc.dart', result.stdout)
        self.assertIn('a_helper.dart imports lib/logic/cubit/a_cubit/a_cubit.dart', result.stdout)

    def test_dated_exception_allows_only_the_listed_violation(self):
        page = 'lib/presentation/a_page/a_page.dart'
        cubit = 'lib/logic/cubits/a_cubit/a_cubit.dart'
        files = {page: f"import 'package:{PACKAGE}/data/repositories/a.dart';\n",
                 cubit: "import 'package:flutter/widgets.dart';\n\nvoid load(BuildContext context) {}\n"}
        listed = {f'{page} imports lib/data/repositories/a.dart': 'ADR-0001, 2026-12-30',
                  f'{cubit}: logic must not receive a BuildContext': 'ADR-0001, 2026-12-30'}
        result = self.layer_test(files, listed)
        self.assertEqual(result.returncode, 0, result.stdout[-4000:] + result.stderr[-2000:])
        files[page] += f"import 'package:{PACKAGE}/data/repositories/b.dart';\n"
        result = self.layer_test(files, listed)
        self.assertNotEqual(result.returncode, 0, 'a new violation in an excepted file passed')
        self.assertIn('a_page.dart imports lib/data/repositories/b.dart', result.stdout)
        self.assertNotIn('a_page.dart imports lib/data/repositories/a.dart', result.stdout)

    def test_fixed_violation_must_leave_the_exception_list(self):
        key = 'lib/presentation/a_page/a_page.dart imports lib/data/repositories/a.dart'
        result = self.layer_test({'lib/presentation/a_page/a_page.dart': '\n'}, {key: 'ADR-0001, 2026-12-30'})
        self.assertNotEqual(result.returncode, 0, 'a stale exception passed')
        self.assertIn('no longer needed', result.stdout)
        self.assertIn(key, result.stdout)

    def test_exception_needs_an_adr_and_a_date(self):
        key = 'lib/presentation/a_page/a_page.dart imports lib/data/repositories/a.dart'
        result = self.layer_test(
            {'lib/presentation/a_page/a_page.dart': f"import 'package:{PACKAGE}/data/repositories/a.dart';\n"},
            {key: 'legacy'})
        self.assertNotEqual(result.returncode, 0, 'an undated exception passed')
        self.assertIn('ADR-0001, 2026-01-31', result.stdout)


if __name__ == '__main__':
    unittest.main()
