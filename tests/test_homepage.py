"""The homepage in docs/ quotes the kit's layer rules and commands; keep it true to them."""

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGE = (ROOT / 'docs/index.html').read_text()


class HomepageTests(unittest.TestCase):
    def test_quoted_layer_messages_are_the_real_ones(self):
        rules = ''.join(p.read_text() for p in (ROOT / 'reference/project-template/test/architecture').glob('*.dart'))
        quoted = re.findall(r'The test says: \u201c(.+?)\.\u201d', PAGE)
        self.assertEqual(len(quoted), 3)
        for reason in quoted:
            self.assertIn(f"reason: '{reason}'", rules)

    def test_commands_and_local_images_exist(self):
        commands = re.findall(r"'run', '([\w-]+)", PAGE)
        self.assertGreater(len(commands), 3)
        for name in commands:
            self.assertTrue((ROOT / f'plugins/flutter-blueprint/commands/{name}.md').is_file(), name)
        for name in re.findall(r'data-view="([\w-]+)"', PAGE):
            self.assertTrue((ROOT / f'docs/images/{name}.png').is_file(), name)

    def test_every_homepage_link_names_the_hosted_page(self):
        home = json.loads((ROOT / 'plugins/flutter-blueprint/.claude-plugin/plugin.json').read_text())['homepage']
        self.assertIn(f'<link rel="canonical" href="{home}">', PAGE)
        self.assertIn(f'<meta property="og:url" content="{home}">', PAGE)
        self.assertIn(f'<meta property="og:image" content="{home}images/work-dashboard.png">', PAGE)


if __name__ == '__main__':
    unittest.main()
