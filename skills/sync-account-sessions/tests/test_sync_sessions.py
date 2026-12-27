"""Runs the real command on a throwaway HOME: A and B stand for two accounts as the desktop app stores them."""
import io, json, os, subprocess, sys, tempfile, unittest
from pathlib import Path
from unittest import mock

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
import session_core as core  # noqa: E402
import sync_sessions  # noqa: E402

A, B = "aaaaaaaa-0000/org-a", "bbbbbbbb-0000/org-b"
T0 = 1_760_000_000_000


class Machine(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.home = Path(os.path.realpath(folder.name))
        self.app = self.home / "Library/Application Support/Claude"
        self.root = self.app / "claude-code-sessions"
        self.projects = self.home / ".claude/projects/demo"
        self.projects.mkdir(parents=True)
        for org in (A, B):
            (self.root / org).mkdir(parents=True)
        self.sign_in("bbbbbbbb-0000")
        names = {n: getattr(core, n).replace(os.path.expanduser("~"), str(self.home), 1)
                 for n in ("ROOT", "BACKUPS", "PROJECTS", "TRASH", "CACHE", "CONFIG", "LOCK")}
        patch = mock.patch.multiple(core, **names)
        patch.start()
        self.addCleanup(patch.stop)
        saved = mock.patch.object(sync_sessions, "CONSENT", str(self.home / ".claude/sync-account-sessions.json"))
        saved.start()
        self.addCleanup(saved.stop)

    def sign_in(self, account):
        self.app.mkdir(parents=True, exist_ok=True)
        (self.app / "config.json").write_text(json.dumps({"lastKnownAccountUuid": account}))

    def path(self, org, name):
        return self.root / org / f"local_{name}.json"

    def add(self, org, name, at=0, talk=True, **fields):
        cli = fields.setdefault("cliSessionId", f"cli-{name}")
        record = {"sessionId": f"local_{name}", "title": f"Session {name}", "cwd": str(self.home), "isArchived": False,
                  "lastActivityAt": T0 + at * 60_000, "extra": {"kept": True}, **fields}
        self.path(org, name).write_text(json.dumps(record))
        if talk and isinstance(cli, str):
            log = self.projects / f"{cli}.jsonl"
            log.write_text("{}\n")
            os.utime(log, (T0 / 1000, T0 / 1000))
        return record

    def read(self, org, name):
        return json.loads(self.path(org, name).read_text())

    def run_cli(self, *args, code=0):
        r = subprocess.run([sys.executable, "-B", str(SCRIPTS / "sync_sessions.py"), *args], capture_output=True, text=True,
                           env={**os.environ, "HOME": str(self.home)})
        self.assertEqual(r.returncode, code, r.stdout + r.stderr)
        return r.stdout + r.stderr

    def copy(self, *args, src="aaaaaaaa", dst="bbbbbbbb", code=0):
        return self.run_cli("--from", src, "--to", dst, *args, code=code)

    def backup(self):
        return sorted(self.app.glob("claude-code-sessions-backup-*"))[-1]

    def files(self):
        return {str(p.relative_to(self.app)): p.read_bytes() for p in self.app.rglob("*") if p.is_file()}


class BeforeASwitch(Machine):
    def test_the_second_preview_lists_only_what_still_runs(self):
        self.sign_in("aaaaaaaa-0000")
        self.add(A, "stopped", at=1)
        self.add(A, "running", at=1)
        self.add(A, "gone", at=1, talk=False)
        self.assertIn("the next time you sign in", self.copy("--apply"))
        self.assertIn("Nothing to copy", self.copy())
        self.add(A, "running", at=9)
        out = self.copy()
        self.assertIn("0 to add, 1 to update", out)
        self.assertIn("Session running", out)
        self.assertNotIn("Session stopped", out)
        self.assertIn("skipped  Session gone", out)


class TypeAndGo(Machine):
    def agree(self, kind="copy"):
        return self.copy("--apply", "--agree", kind)

    def asks(self, flag="--bring-back"):
        before = self.files()
        self.assertIn("has not agreed", self.run_cli(flag, "--apply"))
        self.assertEqual(self.files(), before)

    def test_the_first_copy_asks_and_later_ones_do_not(self):
        self.add(A, "one")
        self.asks()
        self.copy("--apply")  # a plain copy is a yes to that copy only
        self.add(A, "two")
        self.asks()
        self.agree()
        self.add(A, "three")
        self.assertIn("Preview only", self.run_cli("--bring-back"))
        self.assertIn("1 added", self.run_cli("--bring-back", "--apply"))
        self.add(B, "four")
        self.assertIn("1 added", self.run_cli("--prepare", "--apply"))  # the yes covers both directions
        self.assertTrue(self.path(A, "four").exists())

    def test_messages_need_their_own_yes(self):
        self.add(A, "one")
        self.agree()
        self.assertIn("Messages to sessions: ask", self.run_cli("--bring-back"))
        self.agree("messages")
        self.assertIn("Messages to sessions: agreed", self.run_cli("--bring-back"))
        self.agree("copy")
        self.assertIn("Messages to sessions: ask", self.run_cli("--bring-back"))

    def test_undo_takes_the_yes_back_even_when_records_changed_since(self):
        self.add(A, "one")
        self.agree("messages")
        self.add(B, "one", at=9)
        self.assertIn("left alone", self.run_cli("--undo", str(self.backup())))
        self.add(A, "two")
        self.asks()

    def test_a_refused_undo_takes_the_yes_back_too(self):
        self.sign_in("aaaaaaaa-0000")
        self.add(B, "one", at=1)
        self.add(A, "one", at=5)
        self.agree()
        self.sign_in("bbbbbbbb-0000")
        self.assertIn("asks first again", self.run_cli("--undo", str(self.backup()), code=1))
        self.add(A, "two")
        self.asks()

    def test_undo_of_a_replaced_record_the_app_changes_later(self):
        self.sign_in("aaaaaaaa-0000")
        self.add(B, "one", at=1)
        self.add(A, "one", at=5)
        self.agree()
        self.run_cli("--undo", str(self.backup()))
        self.add(B, "one", at=2)
        self.asks("--prepare")

    def test_never_chooses_an_account_the_user_may_not_mean(self):
        c, a2 = "cccccccc-0000/org-c", "aaaaaaaa-0000/org-z"
        for org in (c, a2):
            (self.root / org).mkdir(parents=True)
        self.add(A, "one")
        self.add(c, "other")
        self.assertIn("More than one", self.run_cli("--bring-back", "--apply", code=1))
        os.utime(self.path(c, "other"), (T0 / 1000, T0 / 1000))
        self.add(a2, "old")
        os.utime(self.path(a2, "old"), (T0 / 1000, T0 / 1000))
        self.copy("--apply", "--agree", "copy", src=A)
        self.add(A, "two")
        self.assertIn("1 added", self.run_cli("--bring-back", "--apply"))
        self.add(c, "fresh")
        os.utime(self.path(c, "fresh"), (4_000_000_000, 4_000_000_000))
        self.assertIn("cccccccc", self.run_cli("--bring-back", "--apply", code=1))
        self.assertFalse(self.path(B, "fresh").exists() or self.path(B, "old").exists())

    def test_a_broken_consent_file_is_no_yes(self):
        self.add(A, "one")
        for bad in ("{", "[]", '{"pairs": [1, [2, 3], ["x"]]}', '{"pairs": 5, "messages": 1}'):
            (self.home / ".claude/sync-account-sessions.json").write_text(bad)
            self.asks()

    def test_stops_without_a_known_or_a_second_account(self):
        self.add(B, "mine")
        self.assertIn("No other account", self.run_cli("--prepare", code=1))
        self.add(A, "one")
        self.sign_in("")
        self.assertIn("does not say which account", self.run_cli("--bring-back", "--apply", code=1))
        self.assertIn("stand alone", self.run_cli("--bring-back", "--prepare", code=2))
        self.assertIn("stand alone", self.run_cli("--prepare", "--to", "bbbbbbbb", code=2))
        self.assertIn("--agree needs", self.run_cli("--bring-back", "--apply", "--agree", "copy", code=2))


class Preview(Machine):
    def test_writes_nothing_without_apply(self):
        self.add(A, "one")
        before = self.files()
        out = self.copy()
        self.assertIn("1 to add", out)
        self.assertIn("Preview only", out)
        self.assertEqual(self.files(), before)

    def test_both_sides_must_be_named(self):
        self.add(A, "one")
        self.assertIn("Name both sides", self.run_cli("--apply", code=1))
        self.assertIn("Name both sides", self.run_cli("--from", "aaaaaaaa", "--apply", code=1))
        self.assertFalse(self.path(B, "one").exists())

    def test_same_account_unknown_and_short_names_are_refused(self):
        (self.root / "aaaaaaaa-0000/org-c").mkdir()
        self.add(A, "one")
        self.assertIn("same account", self.copy(dst="aaaaaaaa-0000/org-c", code=1))
        self.assertIn("1 to add", self.copy())  # the unused organization folder does not make the short name ambiguous
        self.add("aaaaaaaa-0000/org-c", "two")
        self.assertIn("matches 2", self.copy(code=1))
        self.assertIn("matches 0", self.copy(src=A, dst="cccccccc", code=1))
        self.assertIn("matches 0", self.copy(src=A, dst="bbb", code=1))

    def test_list_marks_the_signed_in_account(self):
        self.add(A, "one")
        self.add(B, "two")
        line = next(x for x in self.run_cli("--list").splitlines() if x.startswith(B))
        self.assertIn("signed in", line)

    def test_a_new_account_without_sessions_can_be_the_target(self):
        self.add(A, "one")
        self.assertIn(B, self.run_cli("--list"))
        self.copy("--apply")
        self.assertTrue(self.path(B, "one").exists())


class Copy(Machine):
    def test_adds_a_missing_session_byte_for_byte_and_private(self):
        self.add(A, "one")
        os.chmod(self.path(A, "one"), 0o644)
        self.copy("--apply")
        self.assertEqual(self.path(B, "one").read_bytes(), self.path(A, "one").read_bytes())
        self.assertEqual(self.path(B, "one").stat().st_mode & 0o777, 0o600)
        for part in (self.backup(), self.backup() / "bbbbbbbb-0000", self.backup() / B):
            self.assertEqual(part.stat().st_mode & 0o777, 0o700)
        self.assertEqual((self.backup() / B / "manifest.json").stat().st_mode & 0o777, 0o600)
        self.assertIn("1 written, 1 unchanged", self.run_cli("--verify"))

    def test_existing_records_of_the_signed_in_account_are_never_replaced(self):
        self.add(A, "one", at=60, title="newer")
        self.add(B, "one", title="older")
        self.add(A, "two")
        out = self.copy("--apply")
        self.assertIn("1 existing records differ and stay", out)
        self.assertEqual(self.read(B, "one")["title"], "older")
        self.assertTrue(self.path(B, "two").exists())

    def test_nothing_is_replaced_when_the_signed_in_account_is_unknown(self):
        self.add(A, "one", at=60, title="newer")
        self.add(B, "one", title="older")
        (self.app / "config.json").write_text("{}")
        self.assertIn("does not say which account", self.copy("--apply"))
        self.assertEqual(self.read(B, "one")["title"], "older")

    def test_updates_an_older_record_of_a_signed_out_account_after_a_backup(self):
        self.sign_in("aaaaaaaa-0000")
        self.add(A, "one", at=60, title="newer")
        self.add(B, "one", title="older")
        self.copy("--apply")
        self.assertEqual(self.read(B, "one")["title"], "newer")
        saved = self.backup() / B / "local_one.json"
        self.assertEqual(json.loads(saved.read_text())["title"], "older")
        self.assertEqual(saved.stat().st_mode & 0o777, 0o600)

    def test_an_older_record_never_replaces_a_newer_one(self):
        self.sign_in("aaaaaaaa-0000")
        self.add(A, "one", title="older")
        self.add(B, "one", at=60, title="newer")
        self.assertIn("Nothing to copy", self.copy("--apply"))
        self.assertEqual(self.read(B, "one")["title"], "newer")

    def test_an_older_conversation_never_replaces_a_newer_one(self):
        self.sign_in("aaaaaaaa-0000")
        self.add(A, "one", title="older", cliSessionId="cli-before")
        self.add(B, "one", at=60, title="newer", cliSessionId="cli-after")
        self.assertIn("Nothing to copy", self.copy("--apply"))
        self.assertEqual(self.read(B, "one")["title"], "newer")

    def test_a_shared_transcript_does_not_hide_the_newer_record(self):
        self.sign_in("aaaaaaaa-0000")
        self.add(A, "one", at=60, title="newer")
        self.add(B, "one", title="older")
        late = T0 / 1000 + 86_400
        os.utime(self.projects / "cli-one.jsonl", (late, late))
        self.copy("--apply")
        self.assertEqual(self.read(B, "one")["title"], "newer")

    def test_a_session_deleted_in_the_source_is_archived_not_deleted(self):
        self.sign_in("aaaaaaaa-0000")
        self.add(B, "one")
        mark = self.root / A / "deleted_one"
        mark.write_text("1")
        self.add(A, "two")
        gone = T0 / 1000 + 600
        os.utime(mark, (gone, gone))
        last_lines = gone + 60  # still written just after the session was deleted
        os.utime(self.projects / "cli-one.jsonl", (last_lines, last_lines))
        self.copy("--apply")
        self.assertTrue(self.read(B, "one")["isArchived"])

    def test_archiving_follows_the_latest_change(self):
        self.sign_in("aaaaaaaa-0000")
        self.add(A, "one", isArchived=True, archiveSetAtMs=T0 + 60_000)
        self.add(B, "one")
        (self.root / B / "archived-sessions.idx").write_text('{"v":1,"archived":[]}')
        self.copy("--apply")
        self.assertTrue(self.read(B, "one")["isArchived"])
        self.assertEqual(json.loads((self.root / B / "archived-sessions.idx").read_text()), {"v": 1, "archived": ["local_one"]})

    def test_leaves_out_sessions_that_should_not_come_back(self):
        self.add(A, "gone", talk=False)
        self.add(A, "deleted")
        self.add(A, "deleted-by-transcript")
        self.add(A, "archived", isArchived=True)
        self.add(A, "scheduled", scheduledTaskId="task")
        self.add(A, "fine")
        (self.root / B / "deleted_deleted").write_text("1")
        (self.root / B / "deleted_cli-deleted-by-transcript").write_text("1")
        out = self.copy("--apply")
        self.assertIn("transcript is gone", out)
        self.assertIn("1 scheduled runs left out", out)
        self.assertEqual([p.name for p in (self.root / B).glob("local_*")], ["local_fine.json"])
        self.copy("--apply", "--include-archived", "--include-scheduled")
        self.assertTrue(self.path(B, "archived").exists() and self.path(B, "scheduled").exists())

    def test_transcripts_are_never_touched(self):
        self.add(A, "one")
        log = self.projects / "cli-one.jsonl"
        before = (log.read_bytes(), log.stat().st_mtime_ns)
        self.copy("--apply")
        self.assertEqual((log.read_bytes(), log.stat().st_mtime_ns), before)

    def test_links_are_not_followed(self):
        self.add(A, "one")
        outside = self.home / "outside.json"
        outside.write_text(self.path(A, "one").read_text())
        self.path(A, "link").symlink_to(outside)
        self.path(B, "one").symlink_to(outside)
        out = self.copy("--apply")
        self.assertIn("not written", out)
        self.assertTrue(self.path(B, "one").is_symlink())
        self.assertFalse(self.path(B, "link").exists())


class Safety(Machine):
    def test_a_changed_format_stops_before_writing(self):
        for n in range(4):
            self.add(A, f"s{n}")
        self.add(B, "other")
        for n in range(4):
            self.path(A, f"s{n}").write_text(json.dumps({"id": n, "conversation": "x"}))
        self.assertIn("Stopped, nothing was written", self.copy("--apply", code=1))
        for n in range(4):
            self.add(A, f"s{n}", lastActivityAt="2026-12-26")
        self.assertIn("Stopped, nothing was written", self.copy("--apply", code=1))
        self.assertEqual(len(list((self.root / B).glob("local_*"))), 1)

    def test_one_odd_record_is_left_out_and_the_rest_copied(self):
        for n in range(4):
            self.add(A, f"s{n}")
        self.add(A, "odd", lastActivityAt="yesterday")
        self.copy("--apply")
        self.assertEqual(len(list((self.root / B).glob("local_s*"))), 4)
        self.assertFalse(self.path(B, "odd").exists())

    def plan(self):
        by = {o[0]: o for o in core.orgs()}
        idx = core.transcripts()
        return by[A], by[B], *core.plan(by[A], by[B], idx)[:2], core.flips(by[A], by[B], idx), idx

    def test_a_record_the_app_wrote_after_the_plan_wins(self):
        self.add(A, "one")
        self.add(A, "two", at=60)
        self.add(B, "two")
        src, dst, new, upd, turn, idx = self.plan()
        self.add(B, "one", title="written by the app")
        real = core.write_atomic

        def app_writes_first(path, *rest, **more):
            done = real(path, *rest, **more)
            if path.endswith("local_two.json") and "backup" in path:
                self.add(B, "two", title="written by the app too")
            return done

        with mock.patch.object(core, "write_atomic", app_writes_first):
            done = core.apply(src, dst, new, upd, core.new_stamp(), turn, idx)
        self.assertEqual(sorted(done["busy"]), ["local_one.json", "local_two.json"])
        self.assertEqual(done["written"], [])
        self.assertEqual(self.read(B, "one")["title"], "written by the app")
        self.assertEqual(self.read(B, "two")["title"], "written by the app too")

    def test_a_replaced_record_the_app_wrote_after_the_plan_wins(self):
        self.add(A, "one", at=60)
        self.add(B, "one")
        src, dst, new, upd, turn, idx = self.plan()
        self.add(B, "one", at=99, title="written by the app")
        done = core.apply(src, dst, new, upd, core.new_stamp(), turn, idx)
        self.assertEqual((done["busy"], done["written"]), (["local_one.json"], []))
        self.assertEqual(self.read(B, "one")["title"], "written by the app")

    def test_a_write_during_the_final_flush_wins(self):
        self.add(A, "one", at=60)
        self.add(B, "one")
        src, dst, new, upd, turn, idx = self.plan()
        real = core.os.utime

        def app_writes(path, *rest, **more):
            real(path, *rest, **more)
            if os.path.dirname(path) == str(self.root / B):
                self.path(B, "one").write_text('{"title": "written by the app"}')

        with mock.patch.object(core.os, "utime", app_writes):
            done = core.apply(src, dst, new, upd, core.new_stamp(), turn, idx)
        self.assertEqual((done["busy"], done["written"]), (["local_one.json"], []))
        self.assertEqual(self.read(B, "one")["title"], "written by the app")

    def test_a_target_record_that_cannot_be_judged_is_left_alone(self):
        self.add(A, "one")
        self.add(B, "one", lastActivityAt="yesterday", title="odd")
        out = self.copy("--apply")
        self.assertIn("cannot read", out)
        self.assertNotIn("in use by the app", out)
        self.assertEqual(self.read(B, "one")["title"], "odd")

    def test_a_sign_in_during_the_copy_stops_it(self):
        self.sign_in("aaaaaaaa-0000")
        self.add(A, "one", at=60, isArchived=True, archiveSetAtMs=T0 + 60 * 60_000)
        self.add(B, "one", title="mine")
        index = self.root / B / "archived-sessions.idx"
        index.write_text('{"v":1,"archived":["local_other"]}')
        before, real = (self.path(B, "one").read_bytes(), index.read_bytes()), core.write_atomic

        def switch(path, *rest, **more):
            done = real(path, *rest, **more)
            if path.endswith("local_one.json") and "backup" in path:
                self.sign_in("bbbbbbbb-0000")
            return done

        with mock.patch.object(core, "write_atomic", switch), mock.patch.object(sys, "argv", ["x", "--from", A, "--to", B, "--apply"]), \
                mock.patch.object(sys, "stdout", io.TextIOWrapper(io.BytesIO())) as out:
            sync_sessions.main()
            out.seek(0)
            text = out.read()
        self.assertIn("signed-in account changed", text)
        self.assertEqual((self.path(B, "one").read_bytes(), index.read_bytes()), before)

    def test_a_stopped_copy_leaves_the_index_alone(self):
        for n in "one", "two":
            self.add(A, n, isArchived=True)
        index = self.root / B / "archived-sessions.idx"
        index.write_text('{"v":1,"archived":[]}')
        src, dst, *_, idx = self.plan()
        asked = iter([False, True])
        done = core.apply(src, dst, list(src[1].items()), [], core.new_stamp(), {}, idx, stop=lambda: next(asked, True))
        self.assertEqual((len(done["written"]), index.read_text()), (1, '{"v":1,"archived":[]}'))

    def test_a_full_disk_ends_the_copy_and_what_was_written_can_be_undone(self):
        for n in range(3):
            self.add(A, f"s{n}")
        src, dst, new, upd, turn, idx = self.plan()
        real, count = core.os.replace, []

        def full(a, b):
            if os.path.dirname(b) == str(self.root / B):
                count.append(b)
                if len(count) == 2:
                    raise OSError(28, "No space left on device")
            real(a, b)

        with mock.patch.object(core.os, "replace", full):
            done = core.apply(src, dst, new, upd, core.new_stamp(), turn, idx)
        self.assertIn("No space left", done["error"])
        self.assertEqual(len(done["written"]), 1)
        self.assertEqual(len(list((self.root / B).iterdir())), 1)
        core.undo(core.read_backup(str(self.backup())))
        self.assertEqual(list((self.root / B).iterdir()), [])

    def test_a_target_of_an_unknown_shape_stops_too(self):
        self.add(A, "one")
        for n in range(3):
            self.add(B, f"s{n}", sessionId="another-id")
        self.assertIn("unknown shape", self.copy("--apply", code=1))
        self.assertFalse(self.path(B, "one").exists())

    def test_sessions_that_were_never_used_do_not_look_like_a_new_format(self):
        self.add(A, "one")
        for n in range(4):
            self.add(B, f"draft{n}", cliSessionId=None)
        self.copy("--apply")
        self.assertTrue(self.path(B, "one").exists())

    def test_a_long_row_without_a_conversation_is_a_new_format(self):
        self.add(A, "one")
        for n in range(20):
            self.add(B, f"s{n}", cliSessionId=None)
        self.assertIn("unknown shape", self.copy("--apply", code=1))

    def test_a_broken_target_record_is_busy_only_while_it_is_new(self):
        self.add(A, "one")
        self.path(B, "one").write_text("")
        self.assertIn("in use by the app", self.copy("--apply"))
        os.utime(self.path(B, "one"), (1_700_000_000, 1_700_000_000))
        self.assertIn("cannot read", self.copy("--apply"))
        self.assertEqual(self.path(B, "one").read_text(), "")

    def test_the_open_organization_of_the_target_is_chosen(self):
        self.add(A, "one")
        self.add(B, "old")
        (self.root / "bbbbbbbb-0000/org-new").mkdir()
        (self.app / "config.json").write_text(json.dumps({"lastKnownAccountUuid": "bbbbbbbb-0000", "lastActiveOrgUuid": "org-new"}))
        self.copy("--apply")
        self.assertTrue(self.path("bbbbbbbb-0000/org-new", "one").exists())
        self.assertFalse(self.path(B, "one").exists())

    def test_linked_folders_are_not_accounts(self):
        self.add(A, "one")
        outside = self.home / "outside"
        outside.mkdir()
        (self.root / "bbbbbbbb-0000/org-link").symlink_to(outside)
        (self.root / "cccccccc-0000").symlink_to(self.root / "aaaaaaaa-0000")
        self.assertEqual(sorted(o[0] for o in core.orgs()), [A, B])

    def test_a_copy_keeps_the_time_of_the_record(self):
        self.add(A, "one")
        os.utime(self.path(A, "one"), (1_700_000_000, 1_700_000_000))
        self.copy("--apply")
        self.assertEqual(self.path(B, "one").stat().st_mtime, 1_700_000_000)

    def test_stops_when_the_signed_in_account_changes(self):
        for n in range(3):
            self.add(A, f"s{n}")
        src, dst, new, upd, turn, idx = self.plan()
        asked = iter([False, True])
        done = core.apply(src, dst, new, upd, core.new_stamp(), turn, idx, stop=lambda: next(asked))
        self.assertTrue(done["stopped"])
        self.assertEqual(len(done["written"]), 1)

    def test_a_failed_write_leaves_the_target_and_no_temporary_file(self):
        self.add(B, "one")
        before = self.path(B, "one").read_bytes()
        with mock.patch.object(core.os, "replace", side_effect=OSError("disk")):
            self.assertRaises(OSError, core.write_atomic, str(self.path(B, "one")), b"x")
        self.assertEqual(self.path(B, "one").read_bytes(), before)
        self.assertEqual([p.name for p in (self.root / B).iterdir()], ["local_one.json"])

    def test_only_one_copy_runs_at_a_time(self):
        self.add(A, "one")
        held = core.lock(wait=True)
        self.addCleanup(held.close)
        self.assertIn("Another copy is running", self.copy("--apply", code=1))


class Undo(Machine):
    def replaced(self):
        self.sign_in("aaaaaaaa-0000")
        self.add(A, "one", at=60, title="newer")
        self.add(B, "one", title="older")
        self.copy("--apply")
        return str(self.backup())

    def test_a_replaced_record_that_changed_since_is_left_alone(self):
        backup = self.replaced()
        self.add(B, "one", at=99, title="worked on since")
        self.assertIn("left alone", self.run_cli("--undo", backup))
        self.assertEqual(self.read(B, "one")["title"], "worked on since")

    def test_a_write_while_undo_runs_wins(self):
        backup, real = self.replaced(), core.os.fsync

        def app_writes(fd):
            real(fd)
            self.path(B, "one").write_text('{"title": "written by the app"}')

        with mock.patch.object(core.os, "fsync", app_writes):
            done = core.undo(core.read_backup(backup))
        self.assertEqual((done[0]["back"], done[0]["kept"]), ([], ["local_one.json"]))
        self.assertEqual(self.read(B, "one")["title"], "written by the app")

    def test_a_sign_in_while_undo_runs_keeps_the_record(self):
        done = core.undo(core.read_backup(self.replaced()), stop=lambda: True)
        self.assertEqual(done[0]["kept"], ["local_one.json"])
        self.assertEqual(self.read(B, "one")["title"], "newer")

    def test_the_undo_command_watches_for_a_sign_in(self):
        backup, real = self.replaced(), core.os.fsync

        def switch(fd):
            real(fd)
            self.sign_in("bbbbbbbb-0000")

        with mock.patch.object(core.os, "fsync", switch), mock.patch.object(sys, "argv", ["x", "--undo", backup]), \
                mock.patch.object(sys, "stdout", io.TextIOWrapper(io.BytesIO())):
            sync_sessions.main()
        self.assertEqual(self.read(B, "one")["title"], "newer")

    def test_undo_waits_for_the_lock_and_for_a_known_account(self):
        backup = self.replaced()
        held = core.lock(wait=True)
        self.assertIn("Another copy is running", self.run_cli("--undo", backup, code=1))
        held.close()
        self.sign_in("")
        self.assertIn("does not say who is", self.run_cli("--undo", backup, code=1))
        self.assertEqual(self.read(B, "one")["title"], "newer")

    def test_the_index_follows_an_undo(self):
        self.sign_in("aaaaaaaa-0000")
        self.add(A, "one", isArchived=True, archiveSetAtMs=T0 + 60_000)
        self.add(B, "one")
        index = self.root / B / "archived-sessions.idx"
        index.write_text('{"v":1,"archived":[]}')
        self.copy("--apply")
        self.assertIn("local_one", index.read_text())
        self.run_cli("--undo", str(self.backup()))
        self.assertNotIn("local_one", index.read_text())

    def test_puts_back_what_was_replaced_and_bins_what_was_added(self):
        self.sign_in("aaaaaaaa-0000")
        self.add(A, "one", at=60, title="newer")
        self.add(B, "one", title="older")
        self.add(A, "two")
        self.copy("--apply")
        self.assertIn("1 records put back, 1 added", self.run_cli("--undo", str(self.backup())))
        self.assertEqual(self.read(B, "one")["title"], "older")
        self.assertFalse(self.path(B, "two").exists())
        self.assertEqual(len(list((self.home / ".Trash").glob("local_two.json*"))), 1)

    def test_newer_work_is_left_alone(self):
        self.add(A, "one")
        self.copy("--apply")
        self.add(B, "one", at=99, title="worked on since")
        self.assertIn("left alone", self.run_cli("--undo", str(self.backup())))
        self.assertEqual(self.read(B, "one")["title"], "worked on since")

    def test_replaced_records_wait_until_the_account_is_signed_out(self):
        self.sign_in("aaaaaaaa-0000")
        self.add(A, "one", at=60, title="newer")
        self.add(B, "one", title="older")
        self.copy("--apply")
        self.sign_in("bbbbbbbb-0000")
        self.assertIn("signed in", self.run_cli("--undo", str(self.backup()), code=1))
        self.assertEqual(self.read(B, "one")["title"], "newer")

    def test_a_manifest_that_points_elsewhere_is_refused(self):
        self.add(A, "one")
        self.copy("--apply")
        path = self.backup() / B / "manifest.json"
        good = json.loads(path.read_text())
        for bad in ({"sha256": {}}, {"src": ""}, {"added": ["../../../config.json"]}, {"overwritten": ["local_../x.json"]}, {"dst": "../.."}, {"added": [7]}, {"added": None}):
            path.write_text(json.dumps({**good, **bad}))
            self.assertIn("not a manifest", self.run_cli("--undo", str(self.backup()), code=1))
        self.assertTrue(self.path(B, "one").exists() and (self.app / "config.json").exists())


class Backups(Machine):
    def test_old_backups_are_listed_then_moved_to_the_trash(self):
        for day in range(1, 7):
            folder = self.app / f"claude-code-sessions-backup-2020010{day}-120000" / B
            folder.mkdir(parents=True)
            (folder / "manifest.json").write_text("{}")
        other = self.app / "claude-code-sessions-backup-20200101-by-hand"
        other.mkdir()
        self.assertIn("Nothing moved", self.run_cli("--old-backups", "30"))
        self.assertEqual(len(list(self.app.glob("*-backup-*"))), 7)
        self.assertIn("Moved 3", self.run_cli("--old-backups", "30", "--apply"))
        self.assertEqual(sorted(p.name[-15:] for p in self.app.glob("*-120000")), [f"2020010{d}-120000" for d in (4, 5, 6)])
        self.assertTrue(other.exists())
        self.assertEqual(len(list((self.home / ".Trash").iterdir())), 3)


if __name__ == "__main__":
    unittest.main()
