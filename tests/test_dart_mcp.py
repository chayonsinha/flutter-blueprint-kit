"""Contracts for the shared Dart MCP instructions shipped to both hosts."""
from pathlib import Path
import shlex
import unittest

PLUGIN = Path(__file__).resolve().parents[1] / 'plugins/flutter-blueprint'
GUIDE = Path('skills/flutter-project-bootstrap/assets/project-template/docs/DART_MCP.md')


class DartMcpTests(unittest.TestCase):
    def test_opt_in_registration(self):
        self.assertFalse(list(PLUGIN.rglob('.mcp.json')))
        guide = (PLUGIN / GUIDE).read_text()
        commands = [shlex.split(line) for line in guide.splitlines() if ' mcp add ' in line]
        tools = 'roots,analyze_files,lsp,read_package_uris,dtd,get_runtime_errors,widget_inspector'
        launch = ['--', 'dart', 'mcp-server', '--disable', 'all', '--enable', tools]
        self.assertCountEqual(commands, [
            ['claude', 'mcp', 'add', '--scope', 'local', '--transport', 'stdio', 'dart'] + launch,
            ['codex', 'mcp', 'add', 'dart'] + launch,
        ])
        for doc in ['PROJECT_SETUP.md', 'AGENT_TOOLING.md']:
            self.assertIn('](DART_MCP.md)', (PLUGIN / GUIDE.parent / doc).read_text())

    def test_read_only_limits(self):
        guide = ' '.join((PLUGIN / GUIDE).read_text().split())
        self.assertIn('Set `applyFixes` to false for `analyze_files`', guide)
        self.assertIn('`clearRuntimeErrors` to false', guide)
        self.assertIn('an empty result is never proof of a clean app', guide)

    def test_workflows_share_discovery_and_keep_cli_checks(self):
        for name in ('doctor', 'run', 'debug', 'inspect', 'ui-check', 'plan', 'feature',
                     'verify', 'review', 'upgrade'):
            with self.subTest(name=name):
                body = (PLUGIN / 'commands' / (name + '.md')).read_text()
                self.assertIn('${CLAUDE_PLUGIN_ROOT}/' + GUIDE.as_posix(), body)
                self.assertIn('disable-model-invocation: true', body)
                self.assertNotIn('mcp add', body)
                if name in ('doctor', 'debug', 'inspect', 'ui-check'):
                    self.assertIn('read-only', body.lower())
        verify = (PLUGIN / 'commands/verify.md').read_text()
        for check in ('--set-exit-if-changed', 'flutter analyze', 'flutter test', 'NOT RUN'):
            self.assertIn(check, verify)
