"""docs/DESIGN.md is the one home for UI design rules, and every UI workflow applies it."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / 'plugins/flutter-blueprint'
TEMPLATE = PLUGIN / 'skills/flutter-project-bootstrap/assets/project-template'
DESIGN = TEMPLATE / 'docs/DESIGN.md'
RULES = ['Hierarchy', 'Progressive disclosure', 'Consistency', 'Contrast and emphasis', 'Accessibility',
         'Proximity', 'Alignment and spacing', 'Every screen size', 'Feedback and states',
         'Familiar patterns', 'Clear copy', 'Shortcuts']
OPTIONAL = ['8-point grid', '60-30-10 color', 'Full-bleed hero', 'Layered glass', 'Ambient light']
READERS = [TEMPLATE / 'AGENTS.template.md', TEMPLATE / 'architect-agent/project-architect.md',
           TEMPLATE / 'docs/UI_SKILL_SETUP.md', TEMPLATE / 'docs/ACCESSIBILITY.md',
           TEMPLATE / 'docs/FLUTTER_BLUEPRINT.md', TEMPLATE / 'docs/TESTING.md',
           PLUGIN / 'skills/flutter-project-architecture/SKILL.md', PLUGIN / 'commands/feature.md',
           PLUGIN / 'commands/ui-check.md', PLUGIN / 'commands/review.md', PLUGIN / 'commands/plan.md']


def section(title):
    text = DESIGN.read_text()
    return text[text.index(f'## {title}\n'):].split('\n## ')[0]


class UiDesignTests(unittest.TestCase):
    def test_core_rules_are_numbered_in_order(self):
        found = re.findall(r'^\| (\d+) \| \*\*(.+?)\*\* \|', section('Core UI rules'), re.M)
        self.assertEqual(found, [(str(i), name) for i, name in enumerate(RULES, 1)])

    def test_styling_options_stay_optional(self):
        self.assertEqual(re.findall(r'^\| \*\*(.+?)\*\* \|', section('Optional styling'), re.M), OPTIONAL)

    def test_every_ui_workflow_applies_the_core_rules(self):
        for path in READERS:
            with self.subTest(path=path.relative_to(PLUGIN).as_posix()):
                self.assertRegex(path.read_text(), r'(?i)core\s+UI\s+rules')

    def test_plan_format_records_the_screen_brief(self):
        self.assertIn('Screen brief:', (TEMPLATE / 'architect-agent/project-architect.md').read_text())
        section('Screen brief')

    def test_no_document_still_calls_every_principle_optional(self):
        docs = [p for p in PLUGIN.rglob('*.md') if p.name != 'CHANGELOG.md']
        for path in [*docs, ROOT / 'README.md', ROOT / 'tests/ACCEPTANCE.md']:
            with self.subTest(path=path.relative_to(ROOT).as_posix()):
                self.assertNotRegex(path.read_text(), r'(?i)\bsix\s+(optional|design|principles|prompts)|all six\b')


if __name__ == '__main__':
    unittest.main()
