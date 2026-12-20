import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]

class VersioningTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='blueprint version ')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / 'kit'
        shutil.copytree(ROOT, self.root, ignore=shutil.ignore_patterns('.git', '.DS_Store', '__pycache__'))
        self.current = json.loads((self.root / 'plugins/flutter-blueprint/.claude-plugin/plugin.json').read_text())['version']
        major, minor, patch = map(int, self.current.split('.'))
        self.next = f'{major}.{minor}.{patch + 1}'
        changelog = self.root / 'plugins/flutter-blueprint/CHANGELOG.md'
        changelog.write_text(changelog.read_text().replace('## Unreleased\n', '## Unreleased\n\n- Test fixture release note.\n', 1))

    def run_version(self, version):
        tool = self.root / 'tools/set_version.py'
        self.assertTrue(tool.exists(), 'version command not implemented')
        return subprocess.run(['python3', '-B', str(tool), version], text=True, capture_output=True)

    def test_release_updates_all_markers_and_changelog(self):
        result = self.run_version(self.next)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads((self.root / 'plugins/flutter-blueprint/.claude-plugin/plugin.json').read_text())['version'], self.next)
        self.assertEqual(json.loads((self.root / 'plugins/flutter-blueprint/plugin.json').read_text())['version'], self.next)
        for name in ('flutter-project-bootstrap', 'flutter-project-architecture'):
            self.assertEqual((self.root / 'plugins/flutter-blueprint/skills' / name / 'VERSION').read_text().strip(), self.next)
        changelog = (self.root / 'plugins/flutter-blueprint/CHANGELOG.md').read_text()
        self.assertIn('## Unreleased', changelog)
        self.assertIn(f'## {self.next} —', changelog)
        self.assertIn('## 0.1.0 —', changelog)

    def test_invalid_or_nonincreasing_version_changes_nothing(self):
        before = {p.relative_to(self.root): p.read_bytes() for p in self.root.rglob('*') if p.is_file()}
        for value in ('v0.2.0', '01.2.3', '1.2', self.current, '0.0.0'):
            self.assertNotEqual(self.run_version(value).returncode, 0)
        after = {p.relative_to(self.root): p.read_bytes() for p in self.root.rglob('*') if p.is_file()}
        self.assertEqual(before, after)

if __name__ == '__main__':
    unittest.main()
