#!/usr/bin/env python3
"""Read-only disk audit for macOS: measures known storage groups, classifies each and prints the safe next step.

It never deletes, moves or changes anything. The only file it writes is the report named by --out.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HOME = Path.home()

# What kind of data a group is, and therefore what may happen to it (SKILL.md, section 2).
CLASSES = {
    'cache': 'rebuildable; delete after the user picks it',
    'app': 'application data; use the tool\'s own cleanup or uninstall it',
    'versions': 'old tool versions; keep the newest and any in use',
    'state': 'history or backups; never delete on age or size alone',
    'worktree': 'linked git worktree; follow its next step',
    'trash': 'already deleted by the user; emptying is permanent',
    'review': 'report only',
}

# (label, class, path relative to HOME)
GROUPS = [
    ('Codex home', 'state', '.codex'),
    ('Claude Code transcripts', 'state', '.claude/projects'),
    ('Claude Code file history', 'state', '.claude/file-history'),
    ('User cache folder', 'cache', '.cache'),
    ('Hugging Face cache', 'cache', '.cache/huggingface'),
    ('uv cache', 'cache', '.cache/uv'),
    ('Library caches', 'cache', 'Library/Caches'),
    ('Playwright browsers', 'cache', 'Library/Caches/ms-playwright'),
    ('pip cache', 'cache', 'Library/Caches/pip'),
    ('Homebrew cache', 'cache', 'Library/Caches/Homebrew'),
    ('npm cache', 'cache', '.npm'),
    ('Xcode DerivedData', 'cache', 'Library/Developer/Xcode/DerivedData'),
    ('Xcode archives', 'state', 'Library/Developer/Xcode/Archives'),
    ('iOS simulators', 'app', 'Library/Developer/CoreSimulator'),
    ('Docker', 'app', 'Library/Containers/com.docker.docker'),
    ('Android SDK', 'app', 'Library/Android'),
    ('Ollama models', 'app', '.ollama'),
    ('iPhone and iPad backups', 'state', 'Library/Application Support/MobileSync/Backup'),
    ('Trash', 'trash', '.Trash'),
]


def run(*args, timeout=30):
    """stdout, or None when the command is missing, fails or times out: unknown must never look like empty."""
    try:
        result = subprocess.run(args, capture_output=True, text=True, timeout=timeout)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return result.stdout if result.returncode == 0 else None


def measure(path, timeout):
    """(KiB, note). The note is 'timeout' or 'partial' when the number is not the whole truth."""
    try:
        result = subprocess.run(['du', '-sk', str(path)], capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return None, 'timeout'
    fields = result.stdout.split()
    if not fields or not fields[0].isdigit():
        return None, 'unreadable'
    return int(fields[0]), 'partial' if result.returncode else ''


def human(kib):
    size = float(kib)
    for unit in ('KiB', 'MiB', 'GiB'):
        if size < 1024:
            return f'{size:.0f} {unit}' if unit == 'KiB' else f'{size:.1f} {unit}'
        size /= 1024
    return f'{size:.1f} TiB'


def show_size(kib, note):
    if kib is None:
        return note
    return f'at least {human(kib)}' if note == 'partial' else human(kib)


def disk_free():
    usage = shutil.disk_usage('/')
    return {'freeGiB': round(usage.free / 2**30, 1), 'totalGiB': round(usage.total / 2**30, 1)}


def used_kib():
    usage = shutil.disk_usage('/')
    return (usage.total - usage.free) // 1024


def outside_groups(rows):
    """Used space that no measured row explains. An estimate: du counts copy-on-write files once per copy."""
    device = HOME.stat().st_dev
    sizes = {}
    for row in rows:
        path = Path(os.path.realpath(row['path']))
        if row['kib'] and path.exists() and path.stat().st_dev == device:  # a folder on another drive uses no space here
            sizes[path] = row['kib']
    measured = sum(kib for path, kib in sizes.items() if not any(parent in sizes for parent in path.parents))
    used = used_kib()
    return {'usedKib': used, 'measuredKib': measured, 'restKib': max(0, used - measured)}


def scan_groups(timeout):
    found = [(label, cls, HOME / rel) for label, cls, rel in GROUPS if (HOME / rel).exists()]
    with ThreadPoolExecutor(8) as pool:
        sizes = list(pool.map(lambda group: measure(group[2], timeout), found))
    rows = []
    for (label, cls, path), (kib, note) in zip(found, sizes):
        parents = [other for other, _, p in found if p in path.parents]
        rows.append({'label': label, 'class': cls, 'path': str(path), 'kib': kib, 'note': note,
                     'rootOwned': path.stat().st_uid == 0, 'inside': parents[0] if parents else None})
    return rows


def old_transcripts(projects, days, now=None):
    """Per project folder: top-level .jsonl files older than `days`. Subfolders are never counted."""
    now = now or time.time()
    rows = []
    if not projects.is_dir():
        return rows
    for folder in sorted(p for p in projects.iterdir() if p.is_dir()):
        count = size = 0
        for file in folder.glob('*.jsonl'):
            try:
                info = file.stat()
            except OSError:  # a running session can replace the file while we look
                continue
            if now - info.st_mtime > days * 86400:
                count += 1
                size += info.st_size
        if count:
            rows.append({'folder': folder.name, 'files': count, 'kib': size // 1024})
    return sorted(rows, key=lambda row: -row['kib'])


VERSION = re.compile(r'^\d+(\.\d+)*$')


def old_versions(folder, in_use):
    """Plain numeric versions other than the newest and those in use; any other name is never listed."""
    if in_use is None or not folder.is_dir():
        return []
    names = sorted((p.name for p in folder.iterdir() if VERSION.match(p.name)),
                   key=lambda name: [int(part) for part in name.split('.')])
    keep = set(names[-1:]) | set(in_use)
    return [name for name in names if name not in keep]


def versions_in_use(versions):
    """Versions a process is running, plus the launcher's target. None when running processes cannot be listed."""
    out = run('lsof', '-d', 'txt', '-Fn')
    if out is None:
        return None
    used = set()
    launcher = HOME / '.local/bin/claude'
    if launcher.exists():
        used.add(Path(os.path.realpath(launcher)).name)
    root = os.path.realpath(versions) + '/'
    for line in out.splitlines():
        if line.startswith('n' + root):
            used.add(line[1 + len(root):].split('/')[0])
    return used


def git(cwd, *args):
    # No optional locks and no fsmonitor: reading status must not rewrite an index or start a daemon.
    return run('git', '--no-optional-locks', '-c', 'core.fsmonitor=false', '-C', str(cwd), *args, timeout=60)


def find_repos(root, unreadable, depth=4):
    """Main checkouts under a folder: a .git directory, not the .git file of a linked worktree."""
    root, repos = Path(root), []
    for dirpath, dirnames, _ in os.walk(root, onerror=lambda error: unreadable.append(f'folder {error.filename}')):
        here = Path(dirpath)
        if (here / '.git').is_dir():
            repos.append(here)
        if len(here.relative_to(root).parts) >= depth:
            dirnames[:] = []
        dirnames[:] = [d for d in dirnames if d != 'node_modules' and not d.startswith('.')]
    return repos


def process_folders():
    """Working folders of running processes, or None when they cannot be listed."""
    out = run('lsof', '-a', '-d', 'cwd', '-Fn')
    if out is None:
        return None
    return [os.path.realpath(line[1:]) for line in out.splitlines() if line.startswith('n/')]


def next_step(tree):
    """The safe next step for one worktree, from facts only, never from age or size."""
    if tree['locked']:
        return 'leave: locked'
    if tree['missing']:
        # A missing folder is also what an unplugged drive or a moved folder looks like, so never call it gone.
        kept = '' if tree['branch'] else '; its detached commit may be kept only by this record'
        return f'user decides: folder not found, it may be moved or on an unmounted drive{kept}'
    if tree['inUse']:
        return 'leave: a running process works in it'
    if tree['inUse'] is None:
        return 'review: running processes could not be listed'
    if tree['error']:
        return 'review: git could not read it'
    if tree['dirty']:
        return f"user decides: {tree['dirty']} uncommitted change(s)"
    if not tree['onRemote'] and not tree['branch']:
        return 'user decides: detached commit that is on no remote branch'
    step = 'remove: plain git worktree remove' if tree['onRemote'] else 'push first: the branch is on no remote'
    if tree['ignored']:
        step += f"; {tree['ignored']} ignored entries go too"
    return step


def parse_worktrees(text):
    """Linked worktrees from `git worktree list --porcelain`; the first entry is the main checkout."""
    rows = []
    for block in text.strip().split('\n\n'):
        lines = block.splitlines()
        fields = dict(line.partition(' ')[::2] for line in lines)
        if 'worktree' in fields:
            branch = fields.get('branch')
            rows.append({'path': fields['worktree'], 'locked': 'locked' in fields,
                         'branch': branch.removeprefix('refs/heads/') if branch else None})
    return rows[1:]


def scan_worktrees(repo, timeout, folders, unreadable):
    rows = []
    listed = git(repo, 'worktree', 'list', '--porcelain')
    if listed is None:
        unreadable.append(f'worktrees of {repo}')
    for tree in parse_worktrees(listed or ''):
        path = Path(tree['path'])
        real = os.path.realpath(path)
        tree.update(repo=str(repo), missing=not path.exists(), error=False, dirty=0, ignored=0, onRemote=False,
                    kib=0, note='',
                    inUse=None if folders is None else any(f == real or f.startswith(real + '/') for f in folders))
        if not tree['missing']:
            # Named explicitly: with status.showUntrackedFiles=no in the user's config, new files would not show.
            status = git(path, 'status', '--porcelain', '--ignored', '--untracked-files=normal')
            remote = git(path, 'branch', '-r', '--contains', 'HEAD')
            lines = (status or '').splitlines()
            tree['error'] = status is None or remote is None
            tree['ignored'] = sum(line.startswith('!!') for line in lines)
            tree['dirty'] = len(lines) - tree['ignored']
            tree['onRemote'] = bool((remote or '').strip())
            tree['kib'], tree['note'] = measure(path, timeout)
        tree['next'] = next_step(tree)
        rows.append(tree)
    return rows


def scan(days, timeout, repo_roots):
    versions = HOME / '.local/share/claude/versions'
    snapshots = run('tmutil', 'listlocalsnapshots', '/')
    folders = process_folders() if repo_roots else None
    unreadable = []
    in_use = versions_in_use(versions) if versions.is_dir() else None
    if versions.is_dir() and in_use is None:
        unreadable.append('Claude Code versions in use')
    worktrees = []
    for root in (Path(name).expanduser() for name in repo_roots):
        if not root.is_dir():
            unreadable.append(f'--repos folder {root}: not a folder')
            continue
        for repo in find_repos(root, unreadable):
            worktrees += scan_worktrees(repo, timeout, folders, unreadable)
    groups = scan_groups(timeout)
    return {
        'at': time.strftime('%Y-%m-%dT%H:%M:%S%z'),
        'classes': CLASSES,
        'groups': groups,
        'outside': outside_groups(groups + worktrees),
        'oldClaudeVersions': old_versions(versions, in_use),
        'oldTranscripts': old_transcripts(HOME / '.claude/projects', days),
        'localSnapshots': None if snapshots is None else sum(l.startswith('com.apple') for l in snapshots.splitlines()),
        'worktrees': worktrees,
        'unreadable': unreadable,
        'disk': disk_free(),
    }


def print_report(report, days):
    disk = report['disk']
    print(f"Disk: {disk['freeGiB']} GiB free of {disk['totalGiB']} GiB")
    print('Sizes come from du, which counts copy-on-write files once per copy. Judge gains by df.')
    for cls, meaning in CLASSES.items():
        rows = sorted((g for g in report['groups'] if g['class'] == cls), key=lambda g: -(g['kib'] or 0))
        if rows:
            print(f'\n[{cls}] {meaning}')
        for group in rows:
            marks = '  (root-owned)' if group['rootOwned'] else ''
            marks += f"  (inside {group['inside']})" if group['inside'] else ''
            print(f"  {show_size(group['kib'], group['note']):>18}  {group['label']}  {group['path']}{marks}")
    if report['oldClaudeVersions']:
        print('\n[versions] Claude Code versions not newest and not in use:', ', '.join(report['oldClaudeVersions']))
    if report['oldTranscripts']:
        total = human(sum(row['kib'] for row in report['oldTranscripts']))
        files = sum(row['files'] for row in report['oldTranscripts'])
        print(f'\n[state] Claude Code transcripts older than {days} days: {total} in {files} file(s)')
    if report['localSnapshots'] is None:
        print('\n[review] Time Machine local snapshots: could not be listed')
    elif report['localSnapshots']:
        print(f"\n[review] Time Machine local snapshots: {report['localSnapshots']}")
    if report['worktrees']:
        print(f"\n[worktree] {len(report['worktrees'])} linked worktree(s)")
        for tree in sorted(report['worktrees'], key=lambda t: -(t['kib'] or 0)):
            print(f"  {show_size(tree['kib'], tree['note']):>18}  {tree['path']}  "
                  f"[{tree['branch'] or 'detached'}] next: {tree['next']}")
    outside = report['outside']
    print(f"\n[unknown] About {human(outside['restKib'])} of {human(outside['usedKib'])} used was not measured: "
          'documents, photos, apps, macOS and any group above without a size')
    if report['unreadable']:
        print('\n[unknown] Could not be read, so nothing is claimed about:')
        for item in report['unreadable']:
            print(f'  {item}')


def main(argv=None):
    parser = argparse.ArgumentParser(description='Read-only disk audit for macOS (never deletes).')
    parser.add_argument('--json', action='store_true', help='print JSON instead of the table')
    parser.add_argument('--out', help='also write the JSON report to this file')
    parser.add_argument('--days', type=int, default=30, help='transcript age in days (default 30)')
    parser.add_argument('--timeout', type=int, default=120, help='seconds allowed for each size (default 120)')
    parser.add_argument('--repos', action='append', default=[], metavar='FOLDER',
                        help='look for git worktrees under this folder; repeat for more folders')
    args = parser.parse_args(argv)
    if sys.platform != 'darwin':
        parser.exit(2, 'This audit knows macOS storage only.\n')
    report = scan(args.days, args.timeout, args.repos)
    text = json.dumps(report, indent=2)
    if args.out:
        Path(args.out).write_text(text + '\n')
    if args.json:
        print(text)
    else:
        print_report(report, args.days)
    return 0


if __name__ == '__main__':
    sys.exit(main())
