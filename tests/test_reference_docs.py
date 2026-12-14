"""The plugin's Markdown copies of the reference code must reproduce the tested originals exactly."""
import hashlib
import importlib.util
from pathlib import Path
import re
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'reference/project-template'
OUTPUT = ROOT / 'plugins/flutter-blueprint/skills/flutter-project-bootstrap/assets/reference-code'
SPEC = importlib.util.spec_from_file_location('builder', ROOT / 'tools/build_reference_docs.py')
BUILDER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(BUILDER)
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
        names = {rel: f'{n}.md' for rel, n in BUILDER.DOC_NAMES.items()}
        self.assertTrue(sources)
        for src in sources:
            rel = src.relative_to(SOURCE).as_posix()
            if rel in BUILDER.NOT_SHIPPED:
                digest = hashlib.sha256(src.read_bytes()).hexdigest()
                self.assertIn(f'`{digest}`', (OUTPUT / 'INDEX.md').read_text(), rel)
                continue
            doc = OUTPUT / names[rel]
            with self.subTest(rel):
                written = extract(doc)
                self.assertEqual(written, src.read_bytes())
                digest = hashlib.sha256(written).hexdigest()
                self.assertIn(f'`{digest}`', doc.read_text())

    def test_no_copy_carries_a_source_file_name(self):
        for src in SOURCE.rglob('*'):
            if src.is_file():
                for doc in OUTPUT.iterdir():
                    self.assertNotIn(src.name, doc.name, f'{doc.name} carries {src.name}')

    def test_index_lists_every_copy(self):
        index = (OUTPUT / 'INDEX.md').read_text()
        for doc in OUTPUT.rglob('*.md'):
            if doc.name != 'INDEX.md':
                self.assertIn(f']({doc.relative_to(OUTPUT).as_posix()})', index)


if __name__ == '__main__':
    unittest.main()
