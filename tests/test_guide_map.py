"""Adopted projects may map a kit guide to an existing document; every reader must honor that map."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / 'plugins/flutter-blueprint'
TEMPLATE = PLUGIN / 'skills/flutter-project-bootstrap/assets/project-template'
READERS = [*(PLUGIN / f'commands/{name}.md' for name in ('plan', 'feature', 'verify', 'review', 'upgrade')),
           PLUGIN / 'skills/flutter-project-architecture/SKILL.md',
           PLUGIN / 'skills/flutter-project-bootstrap/SKILL.md',
           PLUGIN / 'agents/flutter-blueprint-architect.md',
           TEMPLATE / 'AGENTS.template.md', TEMPLATE / 'architect-agent/project-architect.md',
           TEMPLATE / 'docs/ADOPTION_AUDIT.md', TEMPLATE / 'docs/PROJECT_TIERS.md']


class GuideMapTests(unittest.TestCase):
    def test_every_reader_honors_the_map(self):
        for path in READERS:
            with self.subTest(path=path.relative_to(PLUGIN).as_posix()):
                self.assertRegex(path.read_text(), r'(?i)guide\s+map')

    def test_setup_record_offers_the_map_only_for_adoption(self):
        text = (TEMPLATE / 'docs/PROJECT_SETUP.md').read_text()
        blocks = re.findall(r'<!-- if:adopt -->\n(.*?)<!-- /if -->', text, re.S)
        self.assertEqual(sum('## Guide map' in block for block in blocks), 1)
        self.assertEqual(text.count('## Guide map'), 1)

    def test_files_the_commands_require_cannot_be_mapped(self):
        audit = (TEMPLATE / 'docs/ADOPTION_AUDIT.md').read_text()
        rule = audit[audit.index('## Guide map'):].split('\n## ')[0]
        for name in ('AGENTS.md', 'PROJECT_SETUP.md', 'FLUTTER_BLUEPRINT.md'):
            self.assertIn(name, rule)
        verify = (PLUGIN / 'commands/verify.md').read_text()
        self.assertNotIn('`docs/TESTING.md` exists', verify, 'TESTING.md may be mapped, so it cannot identify a project')


if __name__ == '__main__':
    unittest.main()
