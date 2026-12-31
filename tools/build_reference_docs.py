#!/usr/bin/env python3
"""Render reference/project-template/ (real, tested source) into the Markdown copies the plugin ships.

The plugin directory accepts only documents from unverified publishers, so the plugin carries each
reference file as a fenced block in Markdown with its SHA-256; bootstrap writes the block out and
checks the hash. Run after editing anything under reference/; tests/test_reference_docs.py fails
when the copies are stale. Use --check to compare without writing.
"""
import argparse
import hashlib
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'reference/project-template'
PLUGIN = ROOT / 'plugins/flutter-blueprint'
OUTPUT = PLUGIN / 'skills/flutter-project-bootstrap/assets/reference-code'
LANGUAGES = {'.dart': 'dart', '.sh': 'bash', '.yml': 'yaml', '.yaml': 'yaml'}
# Destination path (relative to the new project's root) and when bootstrap writes the file.
DESTINATIONS = {
    'scripts/build.sh': ('build.sh', 'Android/iOS release tooling selected (docs/RELEASES.md)'),
    'scripts/tests/build_sh_test.sh': ('tests/scripts/build_sh_test.sh',
                                       'Android/iOS release tooling selected (docs/RELEASES.md)'),
    '.github/workflows/ci.yml': ('.github/workflows/ci.yml', 'GitHub Actions selected (docs/TESTING.md)'),
}
DESTINATIONS['analysis_options.yaml'] = ('analysis_options.yaml',
                                         'always: merged into the generated file (docs/FLUTTER_BLUEPRINT.md)')
for _tool in ('tool/work.dart', 'tool/work_board.dart'):
    DESTINATIONS[_tool] = (_tool, 'always: tracked work and its dashboard (docs/WORKFLOW.md)')
ALWAYS = 'always: reference code (docs/FLUTTER_BLUEPRINT.md)'
# Plugin-side names. The plugin directory flags plugin files whose names appear in shell commands, so
# a copy never carries its file's own name (`build.sh.md` would match `./build.sh`).
DOC_NAMES = {
    'analysis_options.yaml': 'lint-settings',
    'lib/utils/result.dart': 'dart-result',
    'lib/utils/failures.dart': 'dart-failures',
    'lib/logic/repositories/base_repository.dart': 'dart-base-repository',
    'lib/logic/providers/app_provider.dart': 'dart-app-provider-setup',
    'test/utils/result_test.dart': 'dart-test-result',
    'test/logic/base_repository_test.dart': 'dart-test-base-repository',
    'test/logic/app_provider_test.dart': 'dart-test-app-provider-setup',
    'test/architecture/layer_rules_test.dart': 'dart-test-layer-rules',
    'scripts/build.sh': 'release-script',
    'scripts/tests/build_sh_test.sh': 'release-script-scenarios',
    '.github/workflows/ci.yml': 'github-actions-workflow',
    'tool/work.dart': 'work-tracker',
    'tool/work_board.dart': 'work-dashboard-page',
}


def doc_name(rel):
    """Plugin-side name: a neutral, flat name (see DOC_NAMES), never the file's own name."""
    return DOC_NAMES[rel] + '.md'


def fence_for(text):
    longest = max((len(m) for m in re.findall(r'`+', text)), default=0)
    return '`' * max(4, longest + 1)


def render():
    """Return {plugin-relative Path: content} for every reference file plus INDEX.md."""
    files, rows = {}, []
    for path in sorted(p for p in SOURCE.rglob('*') if p.is_file()):
        rel = path.relative_to(SOURCE).as_posix()
        data = path.read_bytes()
        text = data.decode('utf-8')
        if not text.endswith('\n') or '\r' in text:
            raise ValueError(f'{rel}: reference files must use LF and end with a newline')
        digest = hashlib.sha256(data).hexdigest()
        dest, when = DESTINATIONS.get(rel, (rel, ALWAYS))
        fence = fence_for(text)
        name = doc_name(rel)
        files[Path(name)] = (
            f'# Reference file: `{dest}`\n\n'
            f'Write the fenced block below to `{dest}` in the destination project, exactly as it is: no\n'
            f'reformatting, the same line endings (LF) and one final newline. Before any edit, its SHA-256\n'
            f'must be:\n\n`{digest}`\n\n'
            f'When to write it and which edits are allowed afterwards: [INDEX.md](INDEX.md).\n\n'
            f'{fence}{LANGUAGES.get(path.suffix, "")}\n{text}{fence}\n')
        rows.append(f'| [{name}]({name}) | `{dest}` | {when} | `{digest[:16]}…` |')
    files[Path('INDEX.md')] = INDEX_HEAD + '\n'.join(rows) + '\n' + INDEX_TAIL
    return files


INDEX_HEAD = """# Reference code

Tested source the bootstrap writes into a new project, kept as Markdown so the plugin ships only
documents. The kit's own tests analyze and run the originals; each file below carries its SHA-256.

| Reference file | Destination | Written when | SHA-256 (prefix) |
| --- | --- | --- | --- |
"""

INDEX_TAIL = """
## Writing a reference file

1. Write the reference file's fenced block to the destination path exactly: same bytes, LF line endings,
   one final newline. Do not reformat, reflow or "fix" anything. Extracting it is faster and safer than
   retyping it, and long files need not be read first. On macOS, Linux or WSL:
   `awk '/^````/{n++; next} n==1' <reference file> > <destination>`.
2. Compute the written file's SHA-256 with the host's tool (`shasum -a 256 <path>` on macOS,
   `sha256sum <path>` on Linux, `Get-FileHash -Algorithm SHA256 <path>` in PowerShell) and compare it
   with the reference file's full hash. On a mismatch, write the file again from the block and recheck;
   never edit a file toward a hash. Record the check in the session note.
3. Only after the hash matches, make the documented edits: replace `package:blueprint_app/` with the
   app's package name in Dart files, merge the lint settings into the generated `analysis_options.yaml`
   (keep its `include:` line), set `APP_ID` and the other config-block values in `build.sh`, set
   the pinned Flutter version and default branch in `ci.yml`. Make `build.sh` and its suite executable.
4. Run the checks the owning guide names (analyze and test for Dart; the suite for `build.sh`).
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='fail if the shipped copies are stale')
    args = parser.parse_args()
    files = render()
    stale = []
    existing = {p.relative_to(OUTPUT) for p in OUTPUT.rglob('*') if p.is_file()} if OUTPUT.exists() else set()
    for rel, content in files.items():
        target = OUTPUT / rel
        if not target.is_file() or target.read_text() != content:
            stale.append(rel.as_posix())
            if not args.check:
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(content)
    for rel in sorted(existing - set(files)):
        stale.append(f'{rel.as_posix()} (no source)')
        if not args.check:
            (OUTPUT / rel).unlink()
    if args.check and stale:
        print('Stale reference copies (run tools/build_reference_docs.py):', *stale, sep='\n  ')
        return 1
    print(f'Reference copies: {len(files)} file(s), {len(stale)} updated' if not args.check else 'Reference copies are current')
    return 0


if __name__ == '__main__':
    sys.exit(main())
