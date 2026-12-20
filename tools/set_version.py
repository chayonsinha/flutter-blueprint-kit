#!/usr/bin/env python3
"""Prepare a stable kit release; does not commit, tag, push or install anything."""
import argparse
from datetime import date
import json
from pathlib import Path
import re
import sys

VERSION = re.compile(r'(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)')

def prepare(root, version):
    if not VERSION.fullmatch(version):
        raise ValueError('use MAJOR.MINOR.PATCH without v, leading zeros or prerelease suffixes')
    manifest = root / 'plugins/flutter-blueprint/.claude-plugin/plugin.json'
    data = json.loads(manifest.read_text())
    current = data['version']
    if not VERSION.fullmatch(current):
        raise ValueError('canonical current version is invalid')
    if tuple(map(int, version.split('.'))) <= tuple(map(int, current.split('.'))):
        raise ValueError('new version must be greater than current version')
    portable = manifest.parent.parent / 'plugin.json'
    shared = json.loads(portable.read_text())
    if any(shared.get(key) != data[key] for key in ('name', 'version')):
        raise ValueError('portable manifest differs from Claude identity or version')
    shared['version'] = version
    markers = [root / 'plugins/flutter-blueprint/skills' / name / 'VERSION' for name in
               ('flutter-project-bootstrap', 'flutter-project-architecture')]
    if any(p.read_text().strip() != current for p in markers):
        raise ValueError('skill versions already disagree; resolve drift before release')
    changelog = root / 'plugins/flutter-blueprint/CHANGELOG.md'
    text = changelog.read_text()
    if text.count('## Unreleased\n') != 1:
        raise ValueError('expected exactly one Unreleased section')
    start = text.index('## Unreleased\n') + len('## Unreleased\n')
    end = text.find('\n## ', start)
    end = len(text) if end == -1 else end
    notes = text[start:end].strip()
    if not notes or notes == 'No changes yet.':
        raise ValueError('add release notes under Unreleased first')
    if re.search(r'^## ' + re.escape(version) + r'(?:\s|$)', text, re.M):
        raise ValueError('version already appears in changelog')
    data['version'] = version
    updates = {portable: json.dumps(shared, indent=2) + '\n',
               manifest: json.dumps(data, indent=2) + '\n',
               **{p: version + '\n' for p in markers},
               changelog: text[:start] + '\nNo changes yet.\n\n' +
               f'## {version} — {date.today().isoformat()}\n\n' + notes + '\n' + text[end:]}
    # Validate all inputs before any write; restore originals on ordinary write failures.
    originals = {p: p.read_bytes() for p in updates}
    try:
        for path, content in updates.items():
            path.write_text(content)
    except OSError:
        for path, original in originals.items():
            path.write_bytes(original)
        raise
    return current

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('version')
    args = parser.parse_args()
    try:
        old = prepare(Path(__file__).resolve().parents[1], args.version)
    except (OSError, ValueError, KeyError) as exc:
        print(f'Cannot prepare release: {exc}', file=sys.stderr)
        return 1
    print(f'Prepared {old} -> {args.version}. Review changes, run validation, then commit/tag explicitly.')
    return 0

if __name__ == '__main__':
    sys.exit(main())
