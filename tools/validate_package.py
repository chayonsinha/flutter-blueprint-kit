#!/usr/bin/env python3
"""Validate an unpacked kit. Requires Python 3 and Ruby (standard-library YAML)."""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from urllib.parse import unquote, urlsplit

PLUGIN = 'plugins/flutter-blueprint/'
TEMPLATE = PLUGIN + 'skills/flutter-project-bootstrap/assets/project-template/'
REFERENCE = 'reference/project-template/'
REFERENCE_DOCS = PLUGIN + 'skills/flutter-project-bootstrap/assets/reference-code/'
REQUIRED = [
    '.claude-plugin/marketplace.json', PLUGIN + '.claude-plugin/plugin.json', PLUGIN + 'LICENSE',
    PLUGIN + 'COMMANDS.md', PLUGIN + 'CHANGELOG.md', PLUGIN + 'skills/flutter-project-bootstrap/SKILL.md',
    PLUGIN + 'skills/flutter-project-architecture/SKILL.md',
    PLUGIN + 'agents/flutter-blueprint-architect.md', PLUGIN + 'agents/flutter-blueprint-builder.md', REFERENCE_DOCS + 'INDEX.md',
    *[f'{PLUGIN}commands/{c}.md' for c in ('help', 'plan', 'review', 'verify', 'feature', 'upgrade',
                                           'doctor', 'run', 'inspect', 'debug', 'ui-check', 'work')],
    *[TEMPLATE + p for p in ('docs/DART_MCP.md', 'docs/WORKFLOW.md', 'AGENTS.template.md', 'CLAUDE.template.md', 'Feature.md',
      'architect-agent/project-architect.md', '.project/memory/CONTEXT.md',
      '.project/memory/INDEX.md', '.project/memory/sessions/TEMPLATE.md',
      '.project/memory/decisions/TEMPLATE.md')],
]
REFERENCE_CODE = [REFERENCE + 'analysis_options.yaml', *[REFERENCE + p for p in (
    'lib/utils/result.dart', 'lib/utils/failures.dart',
    'lib/logic/repositories/base_repository.dart', 'lib/logic/providers/app_provider.dart',
    'test/architecture/layer_rules_test.dart', 'tool/work.dart', 'tool/work_board.dart')]]
CI_TEMPLATE = REFERENCE + '.github/workflows/ci.yml'
EXECUTABLE = [REFERENCE + 'scripts/build.sh', REFERENCE + 'scripts/tests/build_sh_test.sh']
# What Anthropic's plugin directory accepts from an unverified publisher (the portal's rules).
DIRECTORY_SUFFIXES = {'.md', '.txt', '.json', '.yaml', '.yml', '.png', '.jpg', '.jpeg', '.gif', '.webp', '.ico'}
DIRECTORY_NAMES = {'LICENSE', 'VERSION', '.gitignore', '.gitattributes'}
DIRECTORY_IMAGES = {'.png', '.jpg', '.jpeg', '.gif', '.webp', '.ico'}
DIRECTORY_TEXT_LIMIT = 500 * 1024
# Optional template guides and the <!-- if:name --> guard their references need elsewhere.
# A guard names exactly one condition. Don't nest guards; use separate blocks instead.
CONDITIONAL = {'FIREBASE.md': 'firebase', 'FIREBASE_COST_DESIGN.md': 'firebase',
               'AUTHENTICATION.md': 'auth', 'ADOPTION_AUDIT.md': 'adopt', 'ci.yml': 'ci'}
CONDITIONAL_REF = re.compile(r'\b(' + '|'.join(re.escape(n) for n in sorted(CONDITIONAL, key=len, reverse=True)) + r')\b')
GUARD_OPEN = re.compile(r'^\s*<!-- if:([a-z]+) -->\s*$')
GUARD_CLOSE = re.compile(r'^\s*<!-- /if -->\s*$')
# Names of private source apps that must never appear in the template. Kept out of the published repo:
# set KIT_SOURCE_LEAKS (comma-separated) locally or in CI to enable the check.
def source_leaks():
    return tuple(n.strip().upper() for n in os.environ.get('KIT_SOURCE_LEAKS', '').split(',') if n.strip())
# Apple targets are Swift Package Manager only; no template text may offer CocoaPods as an option.
COCOAPODS_ALLOWANCE = re.compile(r'(approved|allow(?:ed)?|optional|fallback to|or)\s+CocoaPods|CocoaPods\s+(?:was|is)\s+(?:approved|allowed)|mixed configuration', re.I)


def package_files(root):
    """Files a release would contain: Git-visible files in a repository, else every file."""
    if (root / '.git').exists() and shutil.which('git'):
        result = subprocess.run(['git', 'ls-files', '-z', '--cached', '--others', '--exclude-standard'],
                                cwd=root, capture_output=True)
        if result.returncode == 0:
            # --cached also lists tracked files deleted from the working tree; skip those.
            return [root / p for p in result.stdout.decode().split('\0') if p and (root / p).is_file()]
    return [p for p in root.rglob('*') if p.is_file() and '.git' not in p.relative_to(root).parts]


def guard_errors(rel, content):
    """Check if-guard balance and that optional-guide references sit inside the matching guard."""
    errors, stack = [], []
    own = CONDITIONAL.get(Path(rel).name)
    for number, line in enumerate(content.splitlines(), 1):
        opened = GUARD_OPEN.match(line)
        if opened:
            stack.append(opened.group(1))
            continue
        if GUARD_CLOSE.match(line):
            if not stack:
                errors.append(f'{rel}:{number}: <!-- /if --> without an open guard')
            else:
                stack.pop()
            continue
        for name in CONDITIONAL_REF.findall(line):
            need = CONDITIONAL[name]
            if need != own and need not in stack:
                errors.append(f'{rel}:{number}: reference to {name} must be inside <!-- if:{need} -->')
    if stack:
        errors.append(f'{rel}: unclosed <!-- if:{stack[-1]} --> guard')
    return errors


def ci_template_errors(path):
    """The optional GitHub Actions template stays checks-only, pinned and explicitly unconfigured."""
    if not path.is_file():
        return [f'missing CI template: {CI_TEMPLATE}']
    text = path.read_text()
    errors = []
    if not re.search(r'^permissions:\s*\n\s+contents: read\s*$', text, re.M):
        errors.append(f'{CI_TEMPLATE}: top-level permissions must be contents: read')
    for action in re.findall(r'uses:\s*(\S+)', text):
        if not re.fullmatch(r'[\w.-]+/[\w.-]+@[0-9a-f]{40}', action):
            errors.append(f'{CI_TEMPLATE}: action not pinned to a full commit SHA: {action}')
    if 'REPLACE_WITH_PINNED_FLUTTER_VERSION' not in text:
        errors.append(f'{CI_TEMPLATE}: Flutter version must stay a placeholder for bootstrap to pin')
    if re.search(r'secrets\.|pull_request_target|\bdeploy\b', text):
        errors.append(f'{CI_TEMPLATE}: template must not use secrets, pull_request_target or deploy')
    return errors


def gitattributes_errors(root):
    """Plugin directory rule: every line-ending rule must pin eol=lf, so installs match what was validated."""
    errors = []
    for path in [root / '.gitattributes', *root.glob('**/.gitattributes')]:
        if not path.is_file() or '.git' in path.relative_to(root).parts[:-1]:
            continue
        rel = path.relative_to(root).as_posix()
        for number, line in enumerate(path.read_text().splitlines(), 1):
            attrs = line.split('#', 1)[0].split()[1:]
            sets_text = any(a == 'text' or a.startswith(('text=', 'eol=')) or a == 'crlf' for a in attrs)
            if sets_text and 'eol=lf' not in attrs:
                errors.append(f'{rel}:{number}: line-ending rule must include eol=lf (or use -text)')
    return sorted(set(errors))


def directory_errors(root, files):
    """Keep the submitted plugin folder within the plugin directory's rules for unverified publishers."""
    errors, text_bytes = [], 0
    images = [p.relative_to(root / PLUGIN).as_posix() for p in files
              if p.suffix.lower() in DIRECTORY_IMAGES and p.relative_to(root).as_posix().startswith(PLUGIN)]
    for path in files:
        rel = path.relative_to(root).as_posix()
        if not rel.startswith(PLUGIN):
            continue
        inner = rel[len(PLUGIN):]
        parts = inner.split('/')
        if path.suffix.lower() not in DIRECTORY_SUFFIXES and path.name not in DIRECTORY_NAMES:
            errors.append(f'{rel}: file type the plugin directory refuses; keep code in reference/')
        if path.name.lower() in ('agents.md', 'claude.md', 'claude.local.md'):
            errors.append(f'{rel}: the plugin directory refuses this file name; ship it as *.template.md')
        if any(p in ('.claude', 'node_modules') for p in parts[:-1]):
            errors.append(f'{rel}: folder the plugin directory refuses')
        if '.claude-plugin' in parts[:-1] and (parts[0] != '.claude-plugin' or (
                path.name != 'plugin.json' and path.suffix.lower() not in DIRECTORY_IMAGES)):
            errors.append(f'{rel}: only plugin.json and images may sit in the plugin\'s .claude-plugin')
        if any(p in ('agents', 'commands') for p in parts[1:-1]):
            errors.append(f'{rel}: an agents/commands folder outside the plugin root is refused')
        if path.suffix.lower() not in DIRECTORY_IMAGES:
            data = path.read_bytes()
            for image in images if inner != '.claude-plugin/plugin.json' else ():  # its icon field is allowed
                if image.encode() in data:
                    errors.append(f'{rel}: names the image {image}; the plugin directory refuses that')
            text_bytes += len(data)
            if data.startswith(b'#!'):
                errors.append(f'{rel}: starts with #!; the plugin directory refuses scripts')
            if b'\0' in data:
                errors.append(f'{rel}: contains NUL bytes')
    if text_bytes > DIRECTORY_TEXT_LIMIT:
        errors.append(f'{PLUGIN}: {text_bytes} bytes of non-image files exceeds {DIRECTORY_TEXT_LIMIT}')
    return errors


def validate(root):
    """Return actionable static validation errors for an unpacked Path."""
    errors = []
    for name in REQUIRED:
        if not (root / name).is_file():
            errors.append(f'missing required file: {name}')
    for name in REFERENCE_CODE:
        if not (root / name).is_file():
            errors.append(f'missing reference code file: {name}')
    for name in EXECUTABLE:
        path = root / name
        if not path.is_file():
            errors.append(f'missing reference release file: {name}')
        elif not os.access(path, os.X_OK):
            errors.append(f'reference release file not executable: {name}')
    files = package_files(root)
    errors.extend(directory_errors(root, files))
    for path in files:
        rel = path.relative_to(root).as_posix()
        if path.name in ('.DS_Store', 'Thumbs.db'):
            errors.append(f'machine artifact: {rel}')
        if rel.startswith((TEMPLATE, REFERENCE)) and path.suffix in ('.md', '.sh', '.yaml', '.yml', '.json', '.dart'):
            text = path.read_text(errors='replace')
            for leak in source_leaks():
                if leak.lower() in text.lower():
                    errors.append(f'{rel}: source-application reference {leak} in the project template')
            if path.suffix == '.md' and rel.startswith(TEMPLATE):
                errors.extend(guard_errors(rel, text))
            for line_no, line in enumerate(text.splitlines(), 1):
                if COCOAPODS_ALLOWANCE.search(line) and not re.search(r'\b(no|not|never)\b', line, re.I):
                    errors.append(f'{rel}:{line_no}: offers CocoaPods; Apple targets use Swift Package Manager only')
    errors.extend(ci_template_errors(root / CI_TEMPLATE))
    errors.extend(gitattributes_errors(root))
    manifests = {}
    for name, path in (('plugin', root / PLUGIN / '.claude-plugin/plugin.json'),
                       ('marketplace', root / '.claude-plugin/marketplace.json')):
        try:
            data = json.loads(path.read_text())
            if not isinstance(data, dict) or not isinstance(data.get('name'), str):
                raise ValueError('expected object with string name')
            manifests[name] = data
        except (OSError, ValueError) as exc:
            errors.append(f'{path.name}: {exc}')
    if 'plugin' in manifests:
        version = manifests['plugin'].get('version')
        if not isinstance(version, str) or not re.fullmatch(r'(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)', version):
            errors.append('plugin.json: version must be MAJOR.MINOR.PATCH')
        else:
            for name in ('flutter-project-bootstrap', 'flutter-project-architecture'):
                marker = root / PLUGIN / 'skills' / name / 'VERSION'
                if not marker.is_file() or marker.read_text().strip() != version:
                    errors.append(f'{name}: version marker missing or differs from plugin.json')
            changelog = root / PLUGIN / 'CHANGELOG.md'
            if not changelog.is_file() or not re.search(
                r'^## ' + re.escape(version) + r'(?:\s|$)', changelog.read_text(), re.M
            ):
                errors.append('CHANGELOG.md: missing current version entry')
    if len(manifests) == 2:
        entries = manifests['marketplace'].get('plugins', [])
        if not isinstance(entries, list) or not any(
            isinstance(e, dict) and e.get('name') == manifests['plugin']['name']
            and e.get('source') == './' + PLUGIN.rstrip('/') for e in entries
        ):
            errors.append('marketplace.json: missing matching local plugin entry')
    try:
        portable = json.loads((root / PLUGIN / 'plugin.json').read_text())
        catalog = json.loads((root / '.agents/plugins/marketplace.json').read_text())
        if any(portable[key] != manifests['plugin'][key] for key in ('name', 'version')):
            errors.append('portable plugin.json differs from Claude name or version')
        if (catalog['name'] != manifests['marketplace']['name'] or not any(
                entry['name'] == portable['name'] and entry['source'] ==
                {'source': 'local', 'path': './' + PLUGIN.rstrip('/')} for entry in catalog['plugins'])):
            errors.append('Codex marketplace.json must point to the shared plugin')
    except (OSError, ValueError, KeyError, TypeError) as exc:
        errors.append(f'Codex package: {exc}')
    ruby = shutil.which('ruby')
    if not ruby:
        errors.append('frontmatter: Ruby is required for YAML validation; install it and retry')
    for path in root.rglob('*.md'):
        if '.git' in path.relative_to(root).parts:
            continue
        content = path.read_text()
        # Inline Markdown links used by this kit; excludes fenced examples.
        prose = re.sub(r'^(`{3,})[^\n]*\n.*?^\1\s*$', '', content, flags=re.M | re.S)
        for target in re.findall(r'\]\(([^)]+)\)', prose):
            target = target.strip().strip('<>')
            parsed = urlsplit(target)
            if parsed.scheme or parsed.netloc or not parsed.path:
                continue
            if not (path.parent / unquote(parsed.path)).exists():
                errors.append(f'{path.relative_to(root)}: broken link {target}')
        rel_path = path.relative_to(root).as_posix()
        rel_parts = rel_path[len(PLUGIN):].split('/') if rel_path.startswith(PLUGIN) else []
        is_command = len(rel_parts) == 2 and rel_parts[0] == 'commands'
        is_entry = path.name == 'SKILL.md' or (len(rel_parts) == 2 and rel_parts[0] == 'agents') or is_command
        if is_entry and ruby:
            match = re.match(r'\A---\r?\n(.*?)\r?\n---(?:\r?\n|$)', content, re.S)
            if not match:
                errors.append(f'{path.relative_to(root)}: missing frontmatter')
                continue
            result = subprocess.run([ruby, '-ryaml', '-rjson', '-e',
                'puts JSON.generate(YAML.safe_load(STDIN.read))'],
                input=match.group(1), text=True, capture_output=True)
            try:
                data = json.loads(result.stdout)
                if result.returncode or not isinstance(data, dict):
                    raise ValueError('invalid YAML mapping')
                for key in (('description',) if is_command else ('name', 'description')):
                    if not isinstance(data.get(key), str) or not data[key].strip():
                        raise ValueError(f'missing/non-string {key}')
                if path.name == 'SKILL.md' and data['name'] != path.parent.name:
                    raise ValueError('name differs from skill directory')
            except ValueError as exc:
                errors.append(f'{path.relative_to(root)}: invalid frontmatter ({exc})')
    return errors

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--claude', action='store_true', help='require strict Claude CLI validation too')
    args = parser.parse_args()
    errors = validate(args.root.resolve())
    if args.claude:
        cli = shutil.which('claude')
        if not cli:
            errors.append('Claude validation required but CLI unavailable')
        else:
            for target in (PLUGIN + '.claude-plugin/plugin.json', '.claude-plugin/marketplace.json', '.', PLUGIN):
                result = subprocess.run([cli, 'plugin', 'validate', target, '--strict'], cwd=args.root)
                if result.returncode:
                    errors.append(f'Claude strict validation failed: {target}')
    else:
        print('NOT RUN: Claude runtime validation (use --claude); discovery/app/release tests are separate')
    for error in errors:
        print('FAIL:', error)
    print(f'Package validation: {len(errors)} error(s)')
    return bool(errors)

if __name__ == '__main__':
    sys.exit(main())
