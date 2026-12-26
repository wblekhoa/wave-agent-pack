import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import scan_mac_storage as scan  # noqa: E402

DAY = 86400


def tree(**changes):
    facts = dict(locked=False, missing=False, inUse=False, error=False, dirty=0, onRemote=True, branch='topic', ignored=0)
    return {**facts, **changes}


def listing(root):
    return sorted((str(p.relative_to(root)), p.lstat().st_mtime_ns, p.lstat().st_size) for p in root.rglob('*'))


class TempHome(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(os.path.realpath(folder.name))


class Sizes(TempHome):
    def test_units(self):
        self.assertEqual([scan.human(n) for n in (0, 2048, 3 * 2**20, 2**31)], ['0 KiB', '2.0 MiB', '3.0 GiB', '2.0 TiB'])

    def test_timeout_is_unknown_not_zero(self):
        with mock.patch.object(scan.subprocess, 'run', side_effect=subprocess.TimeoutExpired('du', 1)):
            self.assertEqual(scan.measure('/x', 1), (None, 'timeout'))
        self.assertEqual(scan.show_size(None, 'timeout'), 'timeout')

    def test_partial_size_reads_as_at_least(self):  # WAP-VER-009
        done = subprocess.CompletedProcess([], 1, stdout='2048\t/x\n', stderr='denied')
        with mock.patch.object(scan.subprocess, 'run', return_value=done):
            self.assertEqual(scan.measure('/x', 1), (2048, 'partial'))
        self.assertEqual(scan.show_size(2048, 'partial'), 'at least 2.0 MiB')

    def test_no_output_is_unreadable(self):
        done = subprocess.CompletedProcess([], 1, stdout='', stderr='denied')
        with mock.patch.object(scan.subprocess, 'run', return_value=done):
            self.assertEqual(scan.measure('/x', 1), (None, 'unreadable'))

    def test_nested_group_names_its_parent(self):
        (self.root / '.cache/uv').mkdir(parents=True)
        with mock.patch.object(scan, 'HOME', self.root):
            rows = {row['label']: row for row in scan.scan_groups(30)}
        self.assertEqual(rows['uv cache']['inside'], 'User cache folder')
        self.assertIsNone(rows['User cache folder']['inside'])

    def test_every_group_has_a_known_class(self):
        self.assertEqual({cls for _, cls, _ in scan.GROUPS} - set(scan.CLASSES), set())


class Unmeasured(TempHome):  # WAP-VER-009
    def rest(self, used, rows):
        with mock.patch.object(scan, 'HOME', self.root), mock.patch.object(scan, 'used_kib', return_value=used):
            return scan.outside_groups(rows)

    def row(self, name, kib):
        (self.root / name).mkdir(parents=True, exist_ok=True)
        return {'path': str(self.root / name), 'kib': kib}

    def test_nested_sizes_count_once(self):
        rows = [self.row('.cache', 100), self.row('.cache/uv', 60), self.row('.npm', 50)]
        self.assertEqual(self.rest(1000, rows), {'usedKib': 1000, 'measuredKib': 150, 'restKib': 850})

    def test_nested_size_counts_when_its_parent_is_unknown(self):
        rows = [self.row('.cache', None), self.row('.cache/uv', 60)]
        self.assertEqual(self.rest(1000, rows)['measuredKib'], 60)

    def test_copy_on_write_never_makes_it_negative(self):
        self.assertEqual(self.rest(100, [self.row('.npm', 500)])['restKib'], 0)

    def test_missing_worktree_is_not_an_error(self):
        self.assertEqual(self.rest(100, [{'path': str(self.root / 'gone'), 'kib': 0}])['restKib'], 100)


class Transcripts(TempHome):
    def test_counts_only_old_top_level_files(self):
        project = self.root / 'project'
        (project / 'sub').mkdir(parents=True)
        for name, age in (('old.jsonl', 40), ('new.jsonl', 1), ('old.txt', 40), ('sub/old.jsonl', 40)):
            file = project / name
            file.write_text('x' * 4096)
            os.utime(file, (time.time() - age * DAY,) * 2)
        self.assertEqual(scan.old_transcripts(self.root, 30), [{'folder': 'project', 'files': 1, 'kib': 4}])


class Versions(TempHome):
    def setUp(self):
        super().setUp()
        for name in ('2.1.9', '2.1.10', '2.1.11', '2.1.12-beta', 'notes'):
            (self.root / name).touch()

    def test_keeps_newest_used_and_unknown_names(self):
        self.assertEqual(scan.old_versions(self.root, {'2.1.9'}), ['2.1.10'])

    def test_lists_nothing_when_use_is_unknown(self):
        self.assertEqual(scan.old_versions(self.root, None), [])

    def test_lsof_failure_means_unknown(self):
        with mock.patch.object(scan, 'run', return_value=None):
            self.assertIsNone(scan.versions_in_use(self.root))

    def test_reads_running_version_and_launcher(self):
        launcher = self.root / 'home/.local/bin/claude'
        launcher.parent.mkdir(parents=True)
        launcher.symlink_to(self.root / '2.1.11')
        with mock.patch.object(scan, 'HOME', self.root / 'home'), \
                mock.patch.object(scan, 'run', return_value=f'p1\nn{self.root}/2.1.9\nn/usr/lib/other\n'):
            self.assertEqual(scan.versions_in_use(self.root), {'2.1.9', '2.1.11'})


class Worktrees(TempHome):
    def test_next_step(self):
        cases = [
            (tree(), 'remove: plain git worktree remove'),
            (tree(ignored=2), 'remove: plain git worktree remove; 2 ignored entries go too'),
            (tree(locked=True, missing=True), 'leave: locked'),
            (tree(missing=True), 'user decides: folder not found, it may be moved or on an unmounted drive'),
            (tree(missing=True, branch=None), 'user decides: folder not found, it may be moved or on an unmounted drive; '
                                              'its detached commit may be kept only by this record'),
            (tree(inUse=True, dirty=3), 'leave: a running process works in it'),
            (tree(inUse=None), 'review: running processes could not be listed'),
            (tree(error=True), 'review: git could not read it'),
            (tree(dirty=3), 'user decides: 3 uncommitted change(s)'),
            (tree(onRemote=False), 'push first: the branch is on no remote'),
            (tree(onRemote=False, branch=None), 'user decides: detached commit that is on no remote branch'),
        ]
        for facts, expected in cases:
            with self.subTest(expected):
                self.assertEqual(scan.next_step(facts), expected)

    def test_porcelain_skips_main_checkout(self):
        text = ('worktree /r\nHEAD a\nbranch refs/heads/main\n\n'
                'worktree /r/a b\nHEAD b\nbranch refs/heads/feat/x\nlocked reason\n\nworktree /r/c\nHEAD c\ndetached\n')
        self.assertEqual(scan.parse_worktrees(text), [
            {'path': '/r/a b', 'locked': True, 'branch': 'feat/x'}, {'path': '/r/c', 'locked': False, 'branch': None}])

    def test_find_repos_skips_linked_worktrees_and_node_modules(self):
        for folder in ('one/.git', 'node_modules/dep/.git', 'a/b/c/d/e/.git', 'linked'):
            (self.root / folder).mkdir(parents=True)
        (self.root / 'linked/.git').write_text('gitdir: elsewhere')
        self.assertEqual(scan.find_repos(self.root, []), [self.root / 'one'])

    @unittest.skipIf(os.geteuid() == 0, 'root can read everything')
    def test_folder_without_permission_is_named(self):
        closed = self.root / 'closed'
        closed.mkdir(mode=0)
        self.addCleanup(closed.chmod, 0o700)
        unreadable = []
        self.assertEqual(scan.find_repos(self.root, unreadable), [])
        self.assertEqual(unreadable, [f'folder {closed}'])

    def test_real_worktree_is_read_and_left_as_it_was(self):
        env = {**os.environ, 'GIT_CONFIG_GLOBAL': os.devnull, 'GIT_CONFIG_NOSYSTEM': '1'}
        repo, linked = self.root / 'repo', self.root / 'linked'

        def git(*args):
            subprocess.run(['git', '-c', 'user.name=t', '-c', 'user.email=t@example.com', *args],
                           check=True, capture_output=True, env=env)

        git('init', '-q', str(repo))
        git('-C', str(repo), 'commit', '-q', '--allow-empty', '-m', 'start')
        git('-C', str(repo), 'worktree', 'add', '-q', '-b', 'topic', str(linked))
        git('-C', str(repo), 'config', 'status.showUntrackedFiles', 'no')  # must not hide the new file
        (linked / 'draft.txt').write_text('unsaved')
        before = listing(self.root)
        rows = scan.scan_worktrees(repo, 30, [], [])
        self.assertEqual([(r['branch'], r['dirty'], r['onRemote'], r['next']) for r in rows],
                         [('topic', 1, False, 'user decides: 1 uncommitted change(s)')])
        self.assertEqual(listing(self.root), before)

    def test_failed_list_is_reported_not_empty(self):
        unreadable = []
        with mock.patch.object(scan, 'run', return_value=None):
            self.assertEqual(scan.scan_worktrees(self.root, 30, [], unreadable), [])
        self.assertEqual(unreadable, [f'worktrees of {self.root}'])


class CommandLine(TempHome):
    def call(self, *args, platform='darwin'):
        out, err = io.StringIO(), io.StringIO()
        with mock.patch.object(scan, 'HOME', self.root), mock.patch.object(scan, 'run', return_value=None), \
                mock.patch.object(scan.sys, 'platform', platform), \
                mock.patch.object(scan.sys, 'argv', ['scan_mac_storage.py', *args]), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = scan.main()
        return code, out.getvalue(), err.getvalue()

    def test_refuses_other_systems(self):
        with self.assertRaises(SystemExit) as stop:
            self.call(platform='linux')
        self.assertEqual(stop.exception.code, 2)

    def test_scan_changes_nothing_in_the_home_folder(self):
        (self.root / '.npm').mkdir()
        (self.root / '.npm/pack.tgz').write_text('x')
        before = listing(self.root)
        code, out, _ = self.call()
        self.assertFalse(code)
        self.assertIn('npm cache', out)
        self.assertIn('could not be listed', out)
        self.assertIn('used was not measured', out)
        self.assertEqual(listing(self.root), before)

    def test_what_could_not_be_read_is_named(self):
        (self.root / '.local/share/claude/versions').mkdir(parents=True)
        _, out, _ = self.call('--repos', str(self.root / 'typo'))
        self.assertIn('[unknown]', out)
        self.assertIn('Claude Code versions in use', out)
        self.assertIn(f"{self.root / 'typo'}: not a folder", out)

    def test_out_is_the_only_file_written(self):
        report = self.root / 'report.json'
        self.call('--out', str(report))
        self.assertEqual([p.name for p in self.root.rglob('*')], ['report.json'])
        self.assertIsNone(json.loads(report.read_text())['localSnapshots'])


if __name__ == '__main__':
    unittest.main()
