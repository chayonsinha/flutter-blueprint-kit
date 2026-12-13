"""The plugin's Markdown copies of the reference code must reproduce the tested originals exactly."""
import hashlib
from pathlib import Path
import re
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'reference/project-template'
OUTPUT = ROOT / 'plugins/flutter-blueprint/skills/flutter-project-bootstrap/assets/reference-code'
BLOCK = re.compile(r'^(`{4,})[a-z]*\n(.*)^\1\n\Z', re.M | re.S)


def extract(doc):
    """What an agent following the instructions writes: the fenced block's content, verbatim."""
    match = BLOCK.search(doc.read_text())
    if not match:
        raise AssertionError(f'{doc}: no closing fenced block at the end')
    return match.group(2).encode()


class ReferenceDocsTests(unittest.TestCase):
    def test_copies_are_current(self):
        result = subprocess.run([sys.executable, '-B', str(ROOT / 'tools/build_reference_docs.py'), '--check'],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_every_source_round_trips_with_its_hash(self):
        sources = sorted(p for p in SOURCE.rglob('*') if p.is_file())
        self.assertTrue(sources)
        for src in sources:
            rel = src.relative_to(SOURCE).as_posix()
            doc = OUTPUT / ('/'.join(part.lstrip('.') for part in rel.split('/')) + '.md')
            with self.subTest(rel):
                written = extract(doc)
                self.assertEqual(written, src.read_bytes())
                digest = hashlib.sha256(written).hexdigest()
                self.assertIn(f'`{digest}`', doc.read_text())

    def test_index_lists_every_copy(self):
        index = (OUTPUT / 'INDEX.md').read_text()
        for doc in OUTPUT.rglob('*.md'):
            if doc.name != 'INDEX.md':
                self.assertIn(f']({doc.relative_to(OUTPUT).as_posix()})', index)


if __name__ == '__main__':
    unittest.main()
