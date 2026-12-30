"""Check both hosts share one package, using an isolated local Codex profile."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from threading import Timer

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / 'plugins/flutter-blueprint'


class CodexPluginTests(unittest.TestCase):
    def test_shared_workflows(self):
        manifest = json.loads((PLUGIN / 'plugin.json').read_text())
        claude = json.loads((PLUGIN / '.claude-plugin/plugin.json').read_text())
        for field in ('name', 'version'):
            self.assertEqual(manifest[field], claude[field])
        catalog = json.loads((ROOT / '.agents/plugins/marketplace.json').read_text())
        self.assertEqual(catalog['plugins'][0]['source']['path'], './plugins/flutter-blueprint')
        skill = (PLUGIN / 'skills/flutter-project-architecture/SKILL.md').read_text()
        for command in (PLUGIN / 'commands').glob('*.md'):
            self.assertIn('commands/' + command.name, skill)

    def test_readme_pins_current_release(self):
        version = json.loads((PLUGIN / 'plugin.json').read_text())['version']
        readme = (ROOT / 'README.md').read_text()
        self.assertIn(f'flutter-blueprint-kit.git#v{version}"', readme)
        self.assertIn(f'--ref v{version}`', readme)

    def test_command_guide_covers_both_hosts(self):
        guide = (PLUGIN / 'COMMANDS.md').read_text()
        expected = {path.stem for path in (PLUGIN / 'commands').glob('*.md')}
        for prefix in ('/flutter-blueprint:', '$flutter-blueprint:flutter-project-architecture '):
            examples = [part.removeprefix(prefix) for part in guide.split('`')[1::2]
                        if part.startswith(prefix)]
            commands = {example.split()[0] for example in examples}
            self.assertEqual(commands - {'flutter-project-bootstrap'}, expected)
            self.assertIn('help', examples)
            self.assertIn('help save', examples)
        for prefix in ('/', '$'):
            self.assertIn(prefix + 'flutter-blueprint:flutter-project-bootstrap ', guide)
        workflow = (PLUGIN / 'commands/help.md').read_text()
        for doc in (guide, workflow):
            self.assertIn('docs/FLUTTER_BLUEPRINT_COMMANDS.md', doc)

    def test_local_install(self):
        if not shutil.which('codex'):
            if os.environ.get('KIT_CI'):
                self.fail('KIT_CI is set but codex is not on PATH')
            self.skipTest('Codex CLI unavailable')
        with tempfile.TemporaryDirectory(prefix='codex kit ') as home:
            def plugin(*args):
                result = subprocess.run(['codex', 'plugin', *args, '--json'], cwd=home,
                                        env=dict(os.environ, CODEX_HOME=home), timeout=45,
                                        capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stderr)
                return json.loads(result.stdout)

            plugin('marketplace', 'add', str(ROOT))
            identity = 'flutter-blueprint@flutter-blueprint-tools'
            installed = plugin('add', identity)
            cached = Path(installed['installedPath'])
            self.assertTrue(any(p['pluginId'] == identity and p['enabled']
                                for p in plugin('list')['installed']))
            for name in ('flutter-project-architecture', 'flutter-project-bootstrap'):
                skill = cached / 'skills' / name
                self.assertEqual((skill / 'VERSION').read_text().strip(), installed['version'])
                self.assertTrue((skill / 'SKILL.md').is_file())
            self.assertEqual((cached / 'COMMANDS.md').read_bytes(),
                             (PLUGIN / 'COMMANDS.md').read_bytes())
            guide = 'skills/flutter-project-bootstrap/assets/project-template/docs/DART_MCP.md'
            self.assertEqual((cached / guide).read_bytes(), (PLUGIN / guide).read_bytes())
            for command in (PLUGIN / 'commands').glob('*.md'):
                self.assertEqual((cached / 'commands' / command.name).read_bytes(), command.read_bytes())
            self.assertTrue((cached / 'skills/flutter-project-bootstrap/assets/codex-architect.md').is_file())

            # Query the same skill inventory Codex exposes to clients, without a model call.
            messages = [
                {'id': 1, 'method': 'initialize', 'params': {
                    'clientInfo': {'name': 'kit_test', 'version': '1'}}},
                {'method': 'initialized'},
                {'id': 2, 'method': 'skills/list', 'params': {'cwds': [home], 'forceReload': True}},
            ]
            with subprocess.Popen(['codex', 'app-server'], cwd=home,
                                  env=dict(os.environ, CODEX_HOME=home),
                                  stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True) as server:
                timeout = Timer(30, server.kill)
                timeout.start()
                try:
                    for msg in messages:
                        print(json.dumps(msg), file=server.stdin, flush=True)
                        if 'id' in msg:
                            for line in server.stdout:
                                reply = json.loads(line)
                                if reply.get('id') == msg['id']:
                                    self.assertIn('result', reply)
                                    break
                            else:
                                self.fail('Codex closed before replying to ' + msg['method'])
                    discovery = reply
                finally:
                    timeout.cancel()
                    server.terminate()
            enabled = {s['name'] for row in discovery['result']['data']
                       for s in row['skills'] if s['enabled']}
            for role in ('architecture', 'bootstrap'):
                self.assertIn('flutter-blueprint:flutter-project-' + role, enabled)
