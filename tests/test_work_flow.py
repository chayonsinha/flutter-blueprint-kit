"""The tracked-work rules are project files any agent can follow, and every entry point uses them."""
import hashlib
from pathlib import Path
import re
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / 'plugins/flutter-blueprint'
BOOTSTRAP = PLUGIN / 'skills/flutter-project-bootstrap'
TEMPLATE = BOOTSTRAP / 'assets/project-template'
CODE = BOOTSTRAP / 'assets/reference-code'
TOOL = (ROOT / 'reference/project-template/tool/work.dart').read_text()


class WorkFlowTests(unittest.TestCase):
    def test_entry_points_follow_the_workflow_guide(self):
        for path in (PLUGIN / 'commands/work.md', PLUGIN / 'commands/feature.md', PLUGIN / 'commands/plan.md',
                     PLUGIN / 'agents/flutter-blueprint-builder.md', BOOTSTRAP / 'SKILL.md',
                     PLUGIN / 'skills/flutter-project-architecture/SKILL.md', TEMPLATE / 'AGENTS.template.md',
                     TEMPLATE / 'docs/CHANGE_WORKFLOW.md', TEMPLATE / 'docs/MEMORY.md', BOOTSTRAP / 'assets/codex-builders.md'):
            with self.subTest(path=path.name):
                self.assertIn('WORKFLOW.md', path.read_text().replace('CHANGE_WORKFLOW.md', ''))

    def test_guide_uses_only_commands_and_types_the_tool_has(self):
        guide = (TEMPLATE / 'docs/WORKFLOW.md').read_text()
        usage = TOOL[TOOL.index("const _usage"):TOOL.index("const _stages")]
        used = set(re.findall(r'dart tool/work\.dart (\w+)', guide))
        self.assertTrue({'new', 'status', 'approve', 'move', 'log', 'set', 'check', 'board'} <= used, used)
        for command in used:
            self.assertRegex(usage, rf'(?m)^  {command} ')
        types = set(re.search(r'log ID ([\w|]+)', usage).group(1).split('|'))
        self.assertTrue(set(re.findall(r'work\.dart log \S+ (\w+)', guide)) <= types)

    def test_guide_needs_no_particular_assistant(self):
        guide = (TEMPLATE / 'docs/WORKFLOW.md').read_text()
        self.assertNotIn('/flutter-blueprint:', guide)
        self.assertNotIn('CLAUDE_PLUGIN_ROOT', guide)

    def test_index_extraction_command_reproduces_every_file(self):
        index = (CODE / 'INDEX.md').read_text()
        program = re.search(r"awk '([^']+)'", index).group(1)
        for doc in sorted(CODE.glob('*.md')):
            if doc.name == 'INDEX.md':
                continue
            with self.subTest(doc=doc.name):
                out = subprocess.run(['awk', program, str(doc)], capture_output=True, check=True).stdout
                self.assertIn(hashlib.sha256(out).hexdigest(), doc.read_text())


if __name__ == '__main__':
    unittest.main()
