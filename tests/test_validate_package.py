import importlib.util
from pathlib import Path
import os
import shutil
import subprocess
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = 'plugins/flutter-blueprint/skills/flutter-project-bootstrap/assets/project-template'
REFERENCE = 'reference/project-template'
PLUGIN = 'plugins/flutter-blueprint'

class PackageValidationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='blueprint tests ')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / 'copied kit'
        shutil.copytree(ROOT, self.root, ignore=shutil.ignore_patterns('.DS_Store', '__pycache__', '.git'))

    def validate(self):
        tool = ROOT / 'tools/validate_package.py'
        self.assertTrue(tool.exists(), 'package validator has not been implemented')
        spec = importlib.util.spec_from_file_location('validator', tool)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module.validate(self.root)

    def test_valid_copy_with_spaces(self):
        self.assertEqual(self.validate(), [])

    def test_missing_hidden_asset(self):
        (self.root / 'plugins/flutter-blueprint/skills/flutter-project-bootstrap/assets/project-template/.project/memory/CONTEXT.md').unlink()
        self.assertTrue(any('CONTEXT.md' in e for e in self.validate()))

    def test_broken_link(self):
        (self.root / 'README.md').write_text('[broken](missing.md)\n')
        self.assertTrue(any('missing.md' in e for e in self.validate()))

    def test_invalid_manifest(self):
        (self.root / 'plugins/flutter-blueprint/.claude-plugin/plugin.json').write_text('{')
        self.assertTrue(any('plugin.json' in e for e in self.validate()))

    def test_invalid_frontmatter(self):
        (self.root / 'plugins/flutter-blueprint/skills/flutter-project-architecture/SKILL.md').write_text('---\nname: [\n---\n')
        self.assertTrue(any('frontmatter' in e for e in self.validate()))

    def test_version_drift(self):
        (self.root / 'plugins/flutter-blueprint/skills/flutter-project-bootstrap/VERSION').write_text('99.0.0\n')
        self.assertTrue(any('version' in e for e in self.validate()))

    def test_invalid_version(self):
        import json
        path = self.root / 'plugins/flutter-blueprint/.claude-plugin/plugin.json'
        data = json.loads(path.read_text())
        data['version'] = 'v01.2'
        path.write_text(json.dumps(data))
        self.assertTrue(any('version' in e for e in self.validate()))

    def test_machine_artifact(self):
        (self.root / '.DS_Store').write_bytes(b'test')
        self.assertTrue(any('.DS_Store' in e for e in self.validate()))

    def _git_init(self):
        if not shutil.which('git'):
            if os.environ.get('KIT_CI'):
                self.fail('KIT_CI is set but git is missing')
            self.skipTest('git required')
        run = lambda *a: subprocess.run(['git', *a], cwd=self.root, check=True, capture_output=True)
        run('init', '-q')
        run('add', '-A')
        return run

    def test_ignored_machine_artifact_in_git_copy_passes(self):
        self._git_init()
        (self.root / 'plugins/flutter-blueprint/skills/.DS_Store').write_bytes(b'test')  # ignored by the kit's .gitignore
        self.assertEqual(self.validate(), [])

    def test_tracked_machine_artifact_in_git_copy_fails(self):
        run = self._git_init()
        (self.root / 'plugins/flutter-blueprint/skills/.DS_Store').write_bytes(b'test')
        run('add', '-f', 'plugins/flutter-blueprint/skills/.DS_Store')
        self.assertTrue(any('.DS_Store' in e for e in self.validate()))

    def test_deleted_tracked_file_reports_instead_of_crashing(self):
        self._git_init()
        (self.root / TEMPLATE / 'AGENTS.template.md').unlink()  # tracked, required, deleted from the tree
        errors = self.validate()  # must not raise FileNotFoundError
        self.assertTrue(any('AGENTS.template.md' in e for e in errors), errors)

    @mock.patch.dict(os.environ, {'KIT_SOURCE_LEAKS': 'SourceApp'})
    def test_source_app_leak_any_case(self):
        doc = self.root / TEMPLATE / 'docs/DESIGN.md'
        doc.write_text(doc.read_text() + '\nLike SourceApp.\n')
        self.assertTrue(any('SOURCEAPP' in e for e in self.validate()))

    @mock.patch.dict(os.environ, {'KIT_SOURCE_LEAKS': 'SourceApp'})
    def test_source_app_leak(self):
        doc = self.root / TEMPLATE / 'docs/DESIGN.md'
        doc.write_text(doc.read_text() + '\nFollow the SOURCEAPP pattern.\n')
        self.assertTrue(any('SOURCEAPP' in e for e in self.validate()))

    def test_unguarded_conditional_reference(self):
        doc = self.root / TEMPLATE / 'docs/TESTING.md'
        doc.write_text(doc.read_text() + '\nSee [costs](FIREBASE_COST_DESIGN.md).\n')
        self.assertTrue(any('if:firebase' in e for e in self.validate()))

    def test_wrong_guard_for_conditional_reference(self):
        doc = self.root / TEMPLATE / 'docs/TESTING.md'
        doc.write_text(doc.read_text() + '\n<!-- if:auth -->\nSee FIREBASE.md.\n<!-- /if -->\n')
        self.assertTrue(any('if:firebase' in e for e in self.validate()))

    def test_unbalanced_guard(self):
        doc = self.root / TEMPLATE / 'docs/TESTING.md'
        doc.write_text(doc.read_text() + '\n<!-- if:firebase -->\nSee FIREBASE.md.\n')
        self.assertTrue(any('unclosed' in e for e in self.validate()))

    def test_unguarded_ci_workflow_reference(self):
        doc = self.root / TEMPLATE / 'docs/RELEASES.md'
        doc.write_text(doc.read_text() + '\nCI runs .github/workflows/ci.yml.\n')
        self.assertTrue(any('if:ci' in e for e in self.validate()))

    def edit_ci(self, old, new):
        path = self.root / REFERENCE / '.github/workflows/ci.yml'
        text = path.read_text()
        self.assertIn(old, text)
        path.write_text(text.replace(old, new, 1))

    def test_ci_action_must_be_sha_pinned(self):
        self.edit_ci('actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1', 'actions/checkout@v7')
        self.assertTrue(any('not pinned' in e for e in self.validate()))

    def test_ci_permissions_must_be_read_only(self):
        self.edit_ci('contents: read', 'contents: write')
        self.assertTrue(any('permissions' in e for e in self.validate()))

    def test_ci_flutter_version_stays_placeholder(self):
        self.edit_ci('REPLACE_WITH_PINNED_FLUTTER_VERSION', '3.50.0')
        self.assertTrue(any('placeholder' in e for e in self.validate()))

    def test_ci_must_not_use_secrets(self):
        self.edit_ci('run: flutter analyze', 'run: flutter analyze ${{ secrets.TOKEN }}')
        self.assertTrue(any('secrets' in e for e in self.validate()))

    def test_cocoapods_allowance_rejected(self):
        doc = self.root / TEMPLATE / 'docs/PLATFORMS.md'
        doc.write_text(doc.read_text() + '\nUse SPM, or CocoaPods when a plugin needs it.\n')
        self.assertTrue(any('Swift Package Manager only' in e for e in self.validate()))

    def test_gitattributes_rule_needs_eol_lf(self):
        (self.root / '.gitattributes').write_text('* text=auto\n*.bat -text\n')
        errors = self.validate()
        self.assertTrue(any('.gitattributes:1' in e and 'eol=lf' in e for e in errors), errors)
        self.assertFalse(any('.gitattributes:2' in e for e in errors), errors)

    def test_directory_refuses_code_in_plugin(self):
        (self.root / PLUGIN / 'skills/helper.py').write_text('print(1)\n')
        (self.root / PLUGIN / 'skills/run.md').write_text('#!/bin/sh\n')
        (self.root / PLUGIN / 'skills/CLAUDE.md').write_text('x\n')
        errors = self.validate()
        self.assertTrue(any('helper.py' in e and 'refuses' in e for e in errors), errors)
        self.assertTrue(any('run.md' in e and '#!' in e for e in errors), errors)
        self.assertTrue(any('CLAUDE.md' in e and 'file name' in e for e in errors), errors)

    def test_plugin_text_naming_the_icon_is_refused(self):
        doc = self.root / PLUGIN / 'README.md'
        doc.write_text(doc.read_text() + '\nSee .claude-plugin/icon.png.\n')
        self.assertTrue(any('README.md' in e and 'icon.png' in e for e in self.validate()))

    def test_code_outside_plugin_is_allowed(self):
        (self.root / 'tools/extra.py').write_text('#!/usr/bin/env python3\n')
        self.assertFalse(any('extra.py' in e for e in self.validate()))

    def test_reference_script_missing(self):
        (self.root / REFERENCE / 'scripts/build.sh').unlink()
        self.assertTrue(any('scripts/build.sh' in e for e in self.validate()))

    def test_reference_script_not_executable(self):
        (self.root / REFERENCE / 'scripts/tests/build_sh_test.sh').chmod(0o644)
        self.assertTrue(any('build_sh_test.sh' in e for e in self.validate()))

if __name__ == '__main__':
    unittest.main()
