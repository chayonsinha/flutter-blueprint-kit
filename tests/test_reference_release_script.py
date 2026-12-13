"""Run the reference build.sh scenario suite shipped in the project template."""
from pathlib import Path
import os
import shutil
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / 'skills/flutter-project-bootstrap/assets/project-template/scripts'


class ReferenceReleaseScriptTests(unittest.TestCase):
    def test_reference_script_is_unconfigured_and_executable(self):
        script = SCRIPTS / 'build.sh'
        self.assertTrue(os.access(script, os.X_OK), 'build.sh must be executable')
        text = script.read_text()
        self.assertIn('APP_ID="com.example.app"', text, 'shipped script must keep the placeholder APP_ID')
        self.assertNotIn('chayonsinha', text)

    def test_scenario_suite_passes(self):
        bash = '/bin/bash' if Path('/bin/bash').exists() else shutil.which('bash')
        if not bash or not shutil.which('git'):
            if os.environ.get('KIT_CI'):
                self.fail('KIT_CI is set but bash or git is missing')
            self.skipTest('bash and git are required for the release-script scenarios')
        result = subprocess.run([bash, str(SCRIPTS / 'tests/build_sh_test.sh')],
                                capture_output=True, text=True, timeout=300)
        self.assertEqual(result.returncode, 0, result.stdout[-4000:] + result.stderr[-2000:])
        self.assertIn(' 0 failed', result.stdout)


if __name__ == '__main__':
    unittest.main()
