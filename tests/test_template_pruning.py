"""A destination that selects no optional guides must have no broken links after bootstrap pruning."""
from pathlib import Path
import re
import shutil
import tempfile
import unittest
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / 'plugins/flutter-blueprint/skills/flutter-project-bootstrap/assets/project-template'
REFERENCE = ROOT / 'reference/project-template'
# Bootstrap writes these template files under their destination names.
RENAMES = {'AGENTS.template.md': 'AGENTS.md', 'CLAUDE.template.md': 'CLAUDE.md',
           'architect-agent/project-architect.md': '.claude/agents/project-architect.md'}
OPTIONAL = {'firebase': ['docs/FIREBASE.md', 'docs/FIREBASE_COST_DESIGN.md'],
            'auth': ['docs/AUTHENTICATION.md'], 'adopt': ['docs/ADOPTION_AUDIT.md'],
            'ci': ['.github/workflows/ci.yml']}
WRITTEN_FROM_REFERENCE = {'.github/workflows/ci.yml'}
GUARD = re.compile(r'^\s*<!-- if:([a-z]+) -->\s*\n(.*?)^\s*<!-- /if -->\s*\n', re.M | re.S)


def prune(text, selected):
    """Bootstrap phase F: drop blocks for unselected guides, keep content (without markers) otherwise."""
    while GUARD.search(text):
        text = GUARD.sub(lambda m: m.group(2) if m.group(1) in selected else '', text)
    return text


def broken_links(root):
    broken = []
    for path in root.rglob('*.md'):
        prose = re.sub(r'^(`{3,})[^\n]*\n.*?^\1\s*$', '', path.read_text(), flags=re.M | re.S)
        for target in re.findall(r'\]\(([^)]+)\)', prose):
            parsed = urlsplit(target.strip().strip('<>'))
            if parsed.scheme or parsed.netloc or not parsed.path:
                continue
            if not (path.parent / unquote(parsed.path)).exists():
                broken.append(f'{path.relative_to(root)} -> {target}')
    return broken


class TemplatePruningTests(unittest.TestCase):
    def destination(self, selected):
        temp = tempfile.TemporaryDirectory(prefix='pruned dest ')
        self.addCleanup(temp.cleanup)
        dest = Path(temp.name) / 'app'
        shutil.copytree(TEMPLATE, dest)
        for src, target in RENAMES.items():
            (dest / target).parent.mkdir(parents=True, exist_ok=True)
            (dest / src).rename(dest / target)
        (dest / 'architect-agent').rmdir()
        for name, guides in OPTIONAL.items():
            for guide in guides:
                if guide in WRITTEN_FROM_REFERENCE:
                    if name in selected:
                        (dest / guide).parent.mkdir(parents=True, exist_ok=True)
                        shutil.copy(REFERENCE / guide, dest / guide)
                elif name not in selected:
                    (dest / guide).unlink()
        for path in dest.rglob('*.md'):
            path.write_text(prune(path.read_text(), selected))
        return dest

    def test_no_optional_guides_selected(self):
        dest = self.destination(set())
        self.assertEqual(broken_links(dest), [])
        marker = re.compile(r'^\s*<!-- /?if', re.M)
        leftover = [p.name for p in dest.rglob('*.md') if marker.search(p.read_text())]
        self.assertEqual(leftover, [])
        for path in dest.rglob('*.md'):
            text = path.read_text()
            for guides in OPTIONAL.values():
                for guide in guides:
                    name = Path(guide).name
                    self.assertNotIn(name, text, f'{path.name} still mentions omitted {name}')

    def test_destination_names_restored(self):
        dest = self.destination(set())
        for target in RENAMES.values():
            self.assertTrue((dest / target).is_file(), target)
        self.assertEqual(list(dest.rglob('*.template.md')), [])

    def test_all_optional_guides_selected(self):
        self.assertEqual(broken_links(self.destination(set(OPTIONAL))), [])

    def test_ci_only_selection_keeps_workflow_and_its_guide(self):
        dest = self.destination({'ci'})
        self.assertTrue((dest / '.github/workflows/ci.yml').is_file())
        self.assertIn('.github/workflows/ci.yml', (dest / 'docs/TESTING.md').read_text())
        self.assertEqual(broken_links(dest), [])


if __name__ == '__main__':
    unittest.main()
