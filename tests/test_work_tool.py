"""Behavior of tool/work.dart: approval gates, checks, and the generated dashboard, in disposable Git repos."""
import json
import os
import zlib
import struct
import base64
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / 'reference/project-template/tool'
INTENT = """# Intent: Task search

## Requirements

- R1: Search finds tasks by title.
  Proof: widget test
- R2: No match shows an empty state.
  Proof: widget test

## Open questions

- Q1 [blocking]: Should archived tasks appear?
  Answer:
- Q2 [default]: Where does the search box go?
  Default: In the app bar.
  Answer:
"""
PLAN = """# Plan: Task search

## Tasks

### T1: Search state

- Requirements: R1
- Files: lib/logic/cubits/search_cubit/search_cubit.dart
- Tests: test/logic/search_cubit_test.dart
- Level: mid
- After: none

### T2: Search screen

- Requirements: R1, R2
- Files: lib/presentation/search_page/search_page.dart
- Tests: test/presentation/search_page_test.dart
- Level: low
- After: T1
"""
QUICK = """# Quick change: Clipped title

## Requirements

- R1: Long titles wrap.
  Proof: widget test

## Tasks

### T1: Wrap the title

- Requirements: R1
- Files: lib/presentation/a.dart
- Tests: test/a_test.dart
- Level: low
- After: none
"""



def png(color, size=192):
    """A square, single-color PNG."""
    def chunk(kind, body):
        return struct.pack('>I', len(body)) + kind + body + struct.pack('>I', zlib.crc32(kind + body))
    rows = (b'\0' + bytes(color) * size) * size
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', size, size, 8, 2, 0, 0, 0))
            + chunk(b'IDAT', zlib.compress(rows)) + chunk(b'IEND', b''))


class WorkToolTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        dart = shutil.which('dart')
        if not dart or not shutil.which('git'):
            if os.environ.get('KIT_CI'):
                raise AssertionError('KIT_CI is set but dart or git is missing')
            raise unittest.SkipTest('NOT RUN: dart and git are required')
        cls._temp = tempfile.TemporaryDirectory(prefix='work tool ')
        cls.exe = Path(cls._temp.name) / 'work.exe'
        built = subprocess.run([dart, 'compile', 'exe', str(TOOL / 'work.dart'), '-o', str(cls.exe)],
                               capture_output=True, text=True)
        if built.returncode:
            cls._temp.cleanup()
            raise AssertionError(built.stdout + built.stderr)

    @classmethod
    def tearDownClass(cls):
        cls._temp.cleanup()

    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix='work repo ')
        self.addCleanup(temp.cleanup)
        self.repo = Path(temp.name) / 'app'
        self.repo.mkdir()
        self.git('init', '-q', '-b', 'main')
        self.git('config', 'user.name', 'Dana')
        self.git('config', 'user.email', 'dana@example.invalid')
        (self.repo / 'pubspec.yaml').write_text('name: app\n')
        self.commit('init')

    def git(self, *args):
        return subprocess.run(['git', *args], cwd=self.repo, check=True, capture_output=True, text=True).stdout.strip()

    def commit(self, message):
        self.git('add', '-A')
        self.git('commit', '-qm', message)

    def work(self, *args, ok=True, actor=None):
        env = {k: v for k, v in os.environ.items() if k not in ('CLAUDECODE', 'WORK_ACTOR')} | (actor or {})
        result = subprocess.run([str(self.exe), *args], cwd=self.repo, capture_output=True, text=True, env=env)
        out = result.stdout + result.stderr
        self.assertEqual(result.returncode == 0, ok, f'{args}: {out}')
        return out

    def new(self, *args, title='Task search'):
        out = self.work('new', title, '--by', 'Dana', *args)
        return re.search(r'\.project/work/([\w.-]+)', out).group(1)

    def path(self, item, name):
        return self.repo / '.project/work' / item / name

    def approve(self, item, what, ok=True, by='Dana'):
        return self.work('approve', item, what, '--by', by, '--quote', 'yes, go ahead', ok=ok)

    def answered(self):
        return INTENT.replace('appear?\n  Answer:', 'appear?\n  Answer: No, active tasks only.')

    def planned(self):
        """A full-lane item whose intent is approved and whose plan is written."""
        item = self.new()
        self.path(item, 'intent.md').write_text(self.answered())
        self.approve(item, 'intent')
        self.work('move', item, 'plan')
        self.path(item, 'plan.md').write_text(PLAN)
        return item

    def building(self):
        item = self.planned()
        self.approve(item, 'plan')
        self.git('switch', '-qc', 'feature/task-search')
        self.work('move', item, 'build')
        return item

    def reviewed(self):
        item = self.building()
        (self.repo / 'lib').mkdir()
        (self.repo / 'lib/search.dart').write_text('// <script>alert(1)</script>\nvoid search() {}\n')
        self.commit('Add search')
        for task in ('T1', 'T2'):
            self.work('log', item, 'task', f'{task} done; level=mid; model=sonnet')
        self.work('log', item, 'review', 'APPROVE; reviewMode: independent')
        self.work('move', item, 'review')
        return item

    def test_new_item_uses_ticket_or_date_and_never_overwrites(self):
        self.assertRegex(self.new(), r'^\d{4}-\d{2}-\d{2}-task-search$')
        self.work('new', 'Task search', '--by', 'Dana', ok=False)
        self.assertEqual(self.new('--ticket', 'APP-12'), 'APP-12-task-search')
        self.work('new', 'Escape', '--ticket', '../../x', '--by', 'Dana', ok=False)

    def test_blocking_question_stops_approval_until_answered(self):
        item = self.new()
        self.path(item, 'intent.md').write_text(INTENT)
        self.assertIn('Q1', self.approve(item, 'intent', ok=False))
        self.path(item, 'intent.md').write_text(self.answered())
        self.approve(item, 'intent')
        self.assertIn('plan', self.work('move', item, 'plan'))

    def test_unedited_template_cannot_be_approved(self):
        self.approve(self.new(), 'intent', ok=False)

    def test_stage_needs_its_approval(self):
        item = self.new()
        self.path(item, 'intent.md').write_text(self.answered())
        self.assertIn('intent is not approved', self.work('move', item, 'plan', ok=False))

    def test_editing_an_approved_file_reopens_approval(self):
        item = self.planned()
        self.approve(item, 'plan')
        with self.path(item, 'plan.md').open('a') as plan:
            plan.write('\nAlso delete old searches.\n')
        self.git('switch', '-qc', 'feature/x')
        self.assertIn('changed after approval', self.work('move', item, 'build', ok=False))

    def test_line_endings_do_not_reopen_approval(self):
        item = self.planned()
        self.approve(item, 'plan')
        plan = self.path(item, 'plan.md')
        plan.write_bytes(plan.read_bytes().replace(b'\n', b'\r\n'))
        self.git('switch', '-qc', 'feature/x')
        self.work('move', item, 'build')

    def test_hand_edited_stage_fails_the_check(self):
        item = self.planned()
        log = self.path(item, 'log.md')
        log.write_text(log.read_text().replace('stage: plan', 'stage: build'))
        self.assertIn('plan is not approved', self.work('check', ok=False))

    def test_build_refuses_the_main_branch(self):
        item = self.planned()
        self.approve(item, 'plan')
        self.assertIn('branch', self.work('move', item, 'build', ok=False))

    def test_plan_must_cover_requirements_and_use_known_levels(self):
        item = self.planned()
        plan = self.path(item, 'plan.md')
        plan.write_text(PLAN.replace('R1, R2', 'R1').replace('Level: low', 'Level: huge').replace('After: T1', 'After: T9'))
        out = self.approve(item, 'plan', ok=False)
        for text in ('R2', 'huge', 'T9'):
            self.assertIn(text, out)

    def test_plan_rejects_a_dependency_cycle(self):
        item = self.planned()
        self.path(item, 'plan.md').write_text(PLAN.replace('After: none', 'After: T2'))
        self.assertIn('cycle', self.approve(item, 'plan', ok=False))

    def test_review_needs_every_task_and_an_architect_approval_after_the_last_fix(self):
        item = self.building()
        self.work('log', item, 'task', 'T1 done')
        self.assertIn('T2', self.work('move', item, 'review', ok=False))
        self.work('log', item, 'task', 'T2 done')
        self.work('log', item, 'review', 'APPROVE')
        self.work('log', item, 'fix', 'Double tap opened two pages')
        self.assertIn('review', self.work('move', item, 'review', ok=False))
        self.work('log', item, 'review', 'APPROVE')
        self.work('move', item, 'review')

    def test_done_needs_proof_and_the_users_result_approval(self):
        item = self.reviewed()
        self.work('log', item, 'proof', 'R1 pass: search_page_test.dart')
        self.assertIn('R2', self.approve(item, 'result', ok=False))
        self.work('log', item, 'proof', 'R2 pass: search_page_test.dart')
        self.assertIn('result is not approved', self.work('move', item, 'done', ok=False))
        self.approve(item, 'result')
        self.work('move', item, 'done')
        self.assertRegex(self.path(item, 'log.md').read_text(), r'(?m)^head: [0-9a-f]{40}$')
        self.work('check')

    def test_a_fix_after_result_approval_reopens_it(self):
        item = self.reviewed()
        for r in ('R1', 'R2'):
            self.work('log', item, 'proof', f'{r} pass: test')
        self.approve(item, 'result')
        self.work('log', item, 'fix', 'Late fix')
        self.work('move', item, 'done', ok=False)

    def test_second_approver_setting(self):
        item = self.new()
        settings = self.repo / '.project/work/settings.json'
        data = json.loads(settings.read_text())
        data['secondApprover'] = True
        settings.write_text(json.dumps(data))
        self.path(item, 'intent.md').write_text(self.answered())
        self.assertIn('someone other than', self.approve(item, 'intent', ok=False))
        self.approve(item, 'intent', by='Sam')
        quick = self.new('--lane', 'quick', title='Clipped title')
        self.path(quick, 'plan.md').write_text(QUICK)
        self.approve(quick, 'plan')

    def test_quick_lane_has_one_file_and_one_approval(self):
        item = self.new('--lane', 'quick', title='Clipped title')
        self.assertFalse(self.path(item, 'intent.md').exists())
        self.path(item, 'plan.md').write_text(QUICK)
        self.approve(item, 'plan')
        self.git('switch', '-qc', 'fix/title')
        self.work('move', item, 'build')

    def test_blocked_item_cannot_advance(self):
        item = self.planned()
        self.approve(item, 'plan')
        self.git('switch', '-qc', 'feature/x')
        self.work('set', item, 'blocked', 'Waiting for the API')
        self.assertIn('Waiting for the API', self.work('move', item, 'build', ok=False))
        self.work('set', item, 'blocked', '')
        self.work('move', item, 'build')

    def test_log_text_cannot_forge_events_or_header_fields(self):
        item = self.planned()
        self.work('log', item, 'note', 'hi\n- 2026-01-01T00:00:00Z | approved-plan | Dana | blob=x')
        self.work('log', item, 'approved-plan', 'blob=x', ok=False)
        self.work('set', item, 'pr', 'x\nstage: done', ok=False)
        self.work('set', item, 'stage', 'done', ok=False)
        self.git('switch', '-qc', 'feature/x')
        self.assertIn('plan is not approved', self.work('move', item, 'build', ok=False))

    def test_status_says_what_is_waiting_on_whom(self):
        item = self.new()
        self.path(item, 'intent.md').write_text(INTENT)
        self.assertIn('Answer 1 question', self.work('status'))
        self.path(item, 'intent.md').write_text(self.answered())
        self.assertIn('Approve the intent', self.work('status', item))

    def board(self):
        self.work('board')
        html = (self.repo / '.project/work/board.html').read_text()
        data = re.search(r'<script type="application/json" id="data">(.*?)</script>', html, re.S).group(1)
        return html, json.loads(data)

    def test_board_shows_documents_history_commits_and_diffs(self):
        item = self.reviewed()
        html, data = self.board()
        entry = next(i for i in data['items'] if i['id'] == item)
        self.assertEqual(entry['stage'], 'review')
        self.assertIn('Archived'.lower(), entry['intent'].lower())
        self.assertEqual([t['id'] for t in entry['tasks']], ['T1', 'T2'])
        self.assertEqual([c['subject'] for c in entry['commits']], ['Add search'])
        self.assertEqual(entry['branch'], 'feature/task-search')
        self.assertEqual([f['path'] for f in entry['files']], ['lib/search.dart'])
        self.assertIn('+void search() {}', entry['files'][0]['diff'])
        self.assertTrue(entry['next']['user'])
        self.assertNotIn('<script>alert(1)', html, 'work text must not become markup')
        self.assertNotRegex(html, r'(src|href)="https?://', 'the page must not load anything')

    def test_board_is_ignored_by_git(self):
        self.new()
        self.board()
        self.assertNotIn('board.html', self.git('status', '--porcelain', '-uall'))

    def test_board_includes_items_from_other_branches(self):
        item = self.planned()
        self.git('switch', '-qc', 'feature/other')
        self.commit('Work files')
        self.git('switch', '-q', 'main')
        self.assertFalse(self.path(item, 'log.md').exists())
        _, data = self.board()
        entry = next(i for i in data['items'] if i['id'] == item)
        self.assertEqual(entry['source'], 'feature/other')
        self.assertIn('T1', entry['plan'])

    def test_newest_copy_wins_across_branches(self):
        item = self.building()
        self.commit('Work files')
        self.git('switch', '-qc', 'copy')
        self.work('log', item, 'note', 'newer note')
        log = self.path(item, 'log.md')
        log.write_text(re.sub(r'- \S+ \| note', '- 2999-01-01T00:00:00Z | note', log.read_text()))
        self.commit('newer')
        self.git('switch', '-q', 'feature/task-search')
        _, data = self.board()
        entries = [i for i in data['items'] if i['id'] == item]
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0]['source'], 'copy')

    def test_app_in_a_subfolder_of_the_repository(self):
        outer = self.repo
        self.repo = outer / 'apps/mobile'
        self.repo.mkdir(parents=True)
        (self.repo / 'pubspec.yaml').write_text('name: mobile\n')
        self.commit('mobile app')
        item = self.reviewed()
        self.commit('Work files')
        self.git('switch', '-q', 'main')
        _, data = self.board()
        entry = next(i for i in data['items'] if i['id'] == item)
        self.assertEqual([f['path'] for f in entry['files']], ['apps/mobile/lib/search.dart'])

    def test_log_names_the_assistant_that_acted(self):
        item = self.new()
        def last():
            return self.path(item, 'log.md').read_text().strip().splitlines()[-1]
        self.work('log', item, 'note', 'by hand')
        self.assertIn('| note | Dana |', last())
        self.work('log', item, 'note', 'by agent', actor={'CLAUDECODE': '1'})
        self.assertIn('| note | Claude Code for Dana |', last())
        self.work('log', item, 'note', 'other agent', actor={'CLAUDECODE': '1', 'WORK_ACTOR': 'Codex'})
        self.assertIn('| note | Codex for Dana |', last())
        self.path(item, 'intent.md').write_text(self.answered())
        self.work('approve', item, 'intent', '--by', 'Dana', '--quote', 'yes', actor={'CLAUDECODE': '1'})
        self.assertIn('| approved-intent | Dana |', last())
        made = self.work('new', 'Second', '--by', 'Dana', actor={'CLAUDECODE': '1'})
        second = re.search(r'\.project/work/([\w.-]+)', made).group(1)
        text = self.path(second, 'log.md').read_text()
        self.assertIn('owner: Dana', text)
        self.assertIn('| created | Claude Code for Dana |', text)

    def test_leaving_the_branch_stops_waiting_for_a_choice(self):
        item = self.reviewed()
        for r in ('R1', 'R2'):
            self.work('log', item, 'proof', f'{r} pass: test')
        self.approve(item, 'result')
        self.work('move', item, 'done')
        self.assertIn('WAITING ON YOU: Choose', self.work('status'))
        self.work('set', item, 'delivery', 'left on the branch, Dana 2026-12-31')
        out = self.work('status')
        self.assertNotIn('WAITING ON YOU', out)
        self.assertIn('left on the branch', out)

    def test_wrapped_text_and_nested_lists_are_read_whole(self):
        item = self.new()
        self.path(item, 'intent.md').write_text(
            INTENT.replace('finds tasks by title.', 'finds tasks\n  by title.')
            .replace('Proof: widget test\n- R2', 'Proof: widget test\n  and a manual check\n- R2')
            .replace('archived tasks appear?\n  Answer:', 'archived\n  tasks appear?\n  Answer:\n  No, active\n  tasks only.'))
        self.approve(item, 'intent')
        self.work('move', item, 'plan')
        self.path(item, 'plan.md').write_text(
            PLAN.replace('- Tests: test/logic/search_cubit_test.dart',
                         '- Tests:\n  - `test/logic/search_cubit_test.dart`: matches\n    and misses\n  - T9 is only a word here')
            .replace('- After: none', '- After: none\n  - R9 is only a word here'))
        self.approve(item, 'plan')
        _, data = self.board()
        entry = next(i for i in data['items'] if i['id'] == item)
        self.assertEqual(entry['requirements'][0]['text'], 'Search finds tasks by title.')
        self.assertEqual(entry['requirements'][0]['proof'], 'widget test and a manual check')
        self.assertEqual(entry['questions'][0]['text'], 'Should archived tasks appear?')
        self.assertEqual(entry['questions'][0]['answer'], 'No, active tasks only.')
        self.assertIn('matches and misses', entry['tasks'][0]['tests'])

    def test_board_marks_an_approval_that_an_edit_made_out_of_date(self):
        item = self.new()
        self.path(item, 'intent.md').write_text(self.answered())
        self.approve(item, 'intent')
        self.assertIsNone(self.board()[1]['items'][0]['approvals']['intent'])
        with self.path(item, 'intent.md').open('a') as f:
            f.write('\nMore.\n')
        self.assertIn('changed after approval', self.board()[1]['items'][0]['approvals']['intent'])

    def test_check_ready_lists_document_problems_before_approval(self):
        item = self.new()
        out = self.work('check', item, '--ready', ok=False)
        self.assertIn('intent.md still has', out)
        self.path(item, 'intent.md').write_text(self.answered())
        self.assertIn('ready', self.work('check', item, '--ready'))

    def test_malformed_item_is_reported_not_fatal(self):
        item = self.new()
        self.path(item, 'log.md').write_text('broken')
        self.assertIn(item, self.work('check', ok=False))
        _, data = self.board()
        self.assertTrue(data['problems'])

    def test_merged_and_deleted_branch_keeps_its_history(self):
        item = self.reviewed()
        for r in ('R1', 'R2'):
            self.work('log', item, 'proof', f'{r} pass: test')
        self.approve(item, 'result')
        self.work('move', item, 'done')
        self.commit('Close work')
        self.git('switch', '-q', 'main')
        self.git('merge', '-q', '--no-ff', '-m', 'merge', 'feature/task-search')
        self.git('branch', '-D', 'feature/task-search')
        _, data = self.board()
        entry = next(i for i in data['items'] if i['id'] == item)
        self.assertEqual([c['subject'] for c in entry['commits']], ['Add search'])

    def test_dashboard_uses_the_app_icon_and_name(self):
        self.new()
        self.assertEqual(self.board()[1]['brand'], {'name': 'App', 'logo': '', 'color': '', 'logoBackground': '', 'effects': True})
        icons = self.repo / 'ios/Runner/Assets.xcassets/AppIcon.appiconset'
        icons.mkdir(parents=True)
        for size in (40, 180, 1024):
            (icons / f'icon-{size}.png').write_bytes(png((200, 30, 30), size))
        logo = self.board()[1]['brand']['logo']
        self.assertEqual(logo, 'data:image/png;base64,' + base64.b64encode(png((200, 30, 30), 180)).decode())

    def test_stock_flutter_icon_is_not_shown_as_the_brand(self):
        flutter = shutil.which('flutter')
        if not flutter:
            self.skipTest('NOT RUN: flutter is required')
        with tempfile.TemporaryDirectory() as temp:
            subprocess.run([flutter, 'create', '--no-pub', '--platforms', 'ios,android,web,macos', 'stock'],
                           cwd=temp, check=True, capture_output=True)
            for folder in ('ios', 'android', 'web', 'macos'):
                shutil.copytree(Path(temp) / 'stock' / folder, self.repo / folder)
        self.new()
        self.assertEqual(self.board()[1]['brand']['logo'], '')

    def test_customize_sets_logo_color_and_name_and_keeps_other_settings(self):
        self.new()
        settings = self.repo / '.project/work/settings.json'
        data = json.loads(settings.read_text())
        data['secondApprover'] = True
        settings.write_text(json.dumps(data))
        (self.repo / 'assets').mkdir()
        (self.repo / 'assets/logo.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg"/>')
        self.work('customize', '--logo', 'assets/logo.svg', '--color', '#0A7', '--name', 'Acme <b>', '--logo-background', '#222222')
        saved = json.loads(settings.read_text())
        self.assertTrue(saved['secondApprover'])
        self.assertEqual(saved['models'], data['models'])
        brand = self.board()[1]['brand']
        self.assertTrue(brand['logo'].startswith('data:image/svg+xml;base64,'))
        self.assertEqual((brand['name'], brand['color'], brand['logoBackground']), ('Acme <b>', '#00aa77', '#222222'))
        self.work('customize', '--logo', 'none', '--color', 'auto', '--name', '')
        self.assertEqual(self.board()[1]['brand'], {'name': 'App', 'logo': '', 'color': '', 'logoBackground': '#222222', 'effects': True})

    def test_effects_can_be_turned_off_and_on(self):
        self.new()
        self.work('customize', '--effects', 'off')
        self.assertIs(self.board()[1]['brand']['effects'], False)
        self.work('customize', '--name', 'Acme')
        self.assertIs(self.board()[1]['brand']['effects'], False)
        self.work('customize', '--effects', 'on')
        self.assertIs(self.board()[1]['brand']['effects'], True)

    def test_customize_refuses_values_it_cannot_use(self):
        self.new()
        settings = self.repo / '.project/work/settings.json'
        before = settings.read_text()
        (self.repo.parent / 'outside.png').write_bytes(png((1, 2, 3)))
        (self.repo / 'link.png').symlink_to(self.repo.parent / 'outside.png')
        (self.repo / 'notes.txt').write_text('no')
        (self.repo / 'huge.png').write_bytes(b'0' * 1_100_000)
        for args in (['--logo', '../outside.png'], ['--logo', 'link.png'], ['--logo', 'notes.txt'], ['--logo', 'huge.png'],
                     ['--logo', 'missing.png'], ['--color', 'red'], ['--color', '#12'], ['--effects', 'maybe'], []):
            with self.subTest(args=args):
                self.work('customize', *args, ok=False)
        self.assertEqual(settings.read_text(), before)

    def test_missing_logo_is_reported_but_the_board_is_still_written(self):
        self.new()
        logo = self.repo / 'logo.png'
        logo.write_bytes(png((1, 90, 200)))
        self.work('customize', '--logo', 'logo.png')
        logo.unlink()
        _, data = self.board()
        self.assertEqual(data['brand']['logo'], '')
        self.assertIn('logo.png', data['problems'][0])

    def test_every_view_renders_in_a_browser(self):
        names = ('google-chrome', 'chromium', 'chromium-browser')
        chrome = next(filter(None, map(shutil.which, names)), None)
        mac = Path('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')
        if not chrome and mac.exists():
            chrome = str(mac)
        if not chrome:
            self.skipTest('NOT RUN: Chrome is not installed')
        item = self.reviewed()
        self.work('log', item, 'proof', 'R1 pass: search_cubit_test.dart')
        stale = self.new(title='Changed later')
        self.path(stale, 'intent.md').write_text(self.answered())
        self.approve(stale, 'intent')
        with self.path(stale, 'intent.md').open('a') as f:
            f.write('\nMore.\n')
        (self.repo / 'logo.png').write_bytes(png((200, 30, 30)))
        self.work('customize', '--logo', 'logo.png', '--name', 'Acme')
        self.board()
        page = (self.repo / '.project/work/board.html').as_uri()
        views = {'': ['2 items need you', 'Task search', 'Test the result', 'Acme', 'alt="Acme logo"', '--brand: #c81e1e', 'data-effects="on"', '1 waiting'],
                 f'#{item}': ['Requirements and proof', 'Passed: search_cubit_test.dart', 'No, active tasks only.'],
                 f'#{item}/intent': ['Search finds tasks by title.'],
                 f'#{item}/plan': ['T2: Search screen', 'Done'],
                 f'#{item}/changes': ['Add search', 'lib/search.dart'],
                 f'#{stale}': ['Dana approved an earlier version'],
                 f'#{item}/history': ['Plan approved', 'yes, go ahead']}
        with tempfile.TemporaryDirectory(prefix='work chrome ', ignore_cleanup_errors=True) as home:
            running = {}
            for number, view in enumerate(views):
                running[view] = subprocess.Popen(
                    [chrome, '--headless=new', '--disable-gpu', '--no-first-run', '--no-sandbox',
                     f'--user-data-dir={home}/{number}', '--dump-dom', page + view],
                    stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
            for view, process in running.items():
                try:
                    dom, _ = process.communicate(timeout=60)
                except subprocess.TimeoutExpired:
                    process.kill()
                    self.fail(f'Chrome did not finish rendering {view or "home"}')
                shown = re.sub(r'<script.*?</script>', '', dom, flags=re.S)
                with self.subTest(view=view or 'home'):
                    self.assertNotIn('[object', shown)
                    for text in views[view]:
                        self.assertIn(text, shown)


if __name__ == '__main__':
    unittest.main()
