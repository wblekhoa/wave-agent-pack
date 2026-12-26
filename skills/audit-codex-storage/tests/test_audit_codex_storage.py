import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SKILL_ROOT = Path(__file__).resolve().parents[1]
CLI = SKILL_ROOT / "scripts" / "audit_codex_storage.py"
NOW = "2026-08-18T10:00:00Z"
sys.path.insert(0, str(SKILL_ROOT / "scripts"))

import audit_codex_storage as audit_helper


class AuditCodexStorageTests(unittest.TestCase):
    def run_cli(self, storage_root: Path, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [
                sys.executable,
                str(CLI),
                "--root",
                str(storage_root),
                "--format",
                "json",
                "--no-processes",
                "--now",
                NOW,
                *args,
            ],
            check=False,
            capture_output=True,
            text=True,
        )

    def write_file(self, root: Path, relative: str, size: int) -> Path:
        file_path = root / relative
        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_bytes(b"x" * size)
        os.utime(file_path, (1_700_000_000, 1_700_000_000))
        return file_path

    def snapshot(self, root: Path) -> dict[str, tuple[int, int]]:
        return {
            str(file_path.relative_to(root)): (file_path.stat().st_size, file_path.stat().st_mtime_ns)
            for file_path in root.rglob("*")
            if file_path.is_file()
        }

    def test_inventory_is_read_only_and_covers_high_risk_categories(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            storage_root = Path(tmpdir)
            self.write_file(storage_root, "sessions/rollout.jsonl", 3)
            self.write_file(storage_root, "archived_sessions/rollout.jsonl", 5)
            self.write_file(storage_root, "cold_sessions/set/rollout.jsonl.zst", 7)
            self.write_file(storage_root, "generated_images/thread/image.png", 11)
            self.write_file(storage_root, "logs_2.sqlite", 13)
            before = self.snapshot(storage_root)

            result = self.run_cli(storage_root, "--top", "3")

            self.assertEqual(result.returncode, 0, msg=result.stderr)
            report = json.loads(result.stdout)
            self.assertEqual(report["mode"], "read_only")
            self.assertEqual(report["categories"]["sessions"]["bytes"], 3)
            self.assertEqual(report["categories"]["archived_sessions"]["bytes"], 5)
            self.assertEqual(report["categories"]["cold_sessions"]["bytes"], 7)
            self.assertEqual(report["categories"]["generated_images"]["bytes"], 11)
            self.assertEqual(report["categories"]["databases"]["bytes"], 13)
            self.assertEqual(report["safety"]["reclaimable_bytes"], 0)
            self.assertTrue(report["safety"]["requires_explicit_approval"])
            self.assertEqual(self.snapshot(storage_root), before)

    def test_strict_reports_before_nonzero_exit(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            storage_root = Path(tmpdir)
            self.write_file(storage_root, "sessions/rollout.jsonl", 3)

            result = self.run_cli(storage_root, "--strict", "--minimum-free-percent", "100")

            self.assertEqual(result.returncode, 1)
            report = json.loads(result.stdout)
            self.assertIn(report["gate_status"], {"high", "critical"})
            self.assertGreater(report["pressure"]["disk_free_bytes"], 0)

    def test_detects_machine_specific_retention_owner_without_running_it(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            storage_root = Path(tmpdir)
            self.write_file(storage_root, "scripts/storage_retention.py", 3)
            self.write_file(storage_root, "storage-retention.toml", 5)

            result = self.run_cli(storage_root)

            self.assertEqual(result.returncode, 0, msg=result.stderr)
            report = json.loads(result.stdout)
            self.assertTrue(report["local_retention"]["available"])
            self.assertTrue(report["local_retention"]["policy_available"])
            self.assertFalse(report["local_retention"]["executed"])

    def test_process_memory_includes_descendant_tool_servers(self) -> None:
        process_table = """
100 1 100 /Applications/ChatGPT.app/Contents/MacOS/ChatGPT
101 100 200 codex app-server
102 101 300 node figma-console-mcp
200 1 400 unrelated-worker
"""

        report = audit_helper.summarize_process_table(process_table)

        self.assertEqual(report["direct_match_count"], 2)
        self.assertEqual(report["count"], 3)
        self.assertEqual(report["direct_match_rss_bytes"], 300 * 1024)
        self.assertEqual(report["total_rss_bytes"], 600 * 1024)
        self.assertEqual({item["pid"] for item in report["processes"]}, {100, 101, 102})

    def test_codex_cli_is_found_however_it_was_installed(self) -> None:
        process_table = """
10 1 100 node /opt/homebrew/bin/codex
11 10 200 /opt/lib/node_modules/@openai/codex/vendor/aarch64-apple-darwin/codex/codex --model x
12 1 300 codex
13 1 300 node --no-warnings /opt/homebrew/bin/codex
14 1 300 /opt/bin/codex-aarch64-apple-darwin
20 1 400 vim codex
21 1 500 node /srv/app/codex-notes.js
"""
        names = {10: "node", 11: "codex", 12: "codex", 13: "node", 14: "codex-aarch64-ap", 20: "vim", 21: "node"}

        report = audit_helper.summarize_process_table(process_table, names)

        self.assertEqual({item["pid"] for item in report["processes"]}, {10, 11, 12, 13, 14})
        self.assertEqual(report["direct_match_count"], 5)

    def test_command_lines_never_reach_the_report(self) -> None:  # WAP-VER-009
        process_table = """
100 1 100 codex app-server --token root-secret
101 100 200 node /srv/tools/figma-mcp.js --api-key child-secret
102 100 300 python3 -c print("inline-secret")
103 100 400 API_KEY=abc/env-secret /srv/run
104 100 500 /opt/bin/worker login positional-secret
105 100 600 npm exec @scope/some-mcp@1.2.0 --api-key title-secret
106 100 700 bun https://host/x.ts?query-secret
"""
        names = {100: "codex", 101: "node", 102: "python3", 104: "worker", 105: "node", 106: "bun"}

        report = audit_helper.summarize_process_table(process_table, names)

        text = json.dumps(report)
        self.assertNotIn("secret", text)
        self.assertNotIn("/srv", text)
        self.assertEqual(
            {item["pid"]: item["name"] for item in report["processes"]},
            {
                100: "codex",
                101: "node figma-mcp.js",
                102: "python3",
                103: "unknown",
                104: "worker",
                105: "node",
                106: "bun",
            },
        )

    @unittest.skipUnless(shutil.which("ps"), "needs ps")
    def test_live_process_with_odd_arguments_is_listed_without_them(self) -> None:
        # Not valid UTF-8, and a title that looks like a path with a positional secret.
        title = [b"/opt/codex app-server positional-secret", b"-c", b"read x # \xff"]
        child = subprocess.Popen(title, executable="/bin/bash", stdin=subprocess.PIPE)
        try:
            report = audit_helper.process_memory(limit=100000)
        finally:
            child.communicate()

        self.assertTrue(report["available"], report.get("error"))
        self.assertIn(child.pid, {item["pid"] for item in report["processes"]})
        self.assertNotIn("positional-secret", json.dumps(report))

    @unittest.skipIf(os.geteuid() == 0, "root can read every folder")
    def test_unreadable_folder_may_hide_databases(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            storage_root = Path(tmpdir)
            self.write_file(storage_root, "sqlite/state.sqlite", 3)
            closed = storage_root / "sqlite"
            closed.chmod(0)
            try:
                report = json.loads(self.run_cli(storage_root).stdout)
            finally:
                closed.chmod(0o755)

        self.assertFalse(report["categories"]["databases"]["complete"])
        self.assertFalse(report["categories"]["other"]["complete"])
        self.assertTrue(report["categories"]["sessions"]["complete"])

    @unittest.skipIf(os.geteuid() == 0, "root can read every folder")
    def test_unreadable_folder_is_unknown_not_empty(self) -> None:  # WAP-VER-009
        with tempfile.TemporaryDirectory() as tmpdir:
            storage_root = Path(tmpdir)
            self.write_file(storage_root, "sessions/rollout.jsonl", 3)
            self.write_file(storage_root, "generated_images/image.png", 5)
            closed = storage_root / "sessions"
            closed.chmod(0)
            try:
                report = json.loads(self.run_cli(storage_root).stdout)
                text = self.run_cli(storage_root, "--format", "text").stdout
            finally:
                closed.chmod(0o755)

        self.assertEqual(report["unreadable"], ["sessions"])
        self.assertFalse(report["categories"]["sessions"]["complete"])
        self.assertTrue(report["categories"]["generated_images"]["complete"])
        self.assertFalse(report["pressure"]["codex_root_complete"])
        self.assertIn("- sessions: at least 0.0 B", text)
        self.assertIn("- generated_images: 5.0 B", text)
        self.assertIn("Could not be read", text)

    @unittest.skipIf(os.geteuid() == 0, "root can read every folder")
    def test_folder_that_lists_but_does_not_open_is_unknown(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            storage_root = Path(tmpdir)
            self.write_file(storage_root, "sessions/rollout.jsonl", 3)
            closed = storage_root / "sessions"
            closed.chmod(0o444)
            try:
                result = self.run_cli(storage_root)
            finally:
                closed.chmod(0o755)

        self.assertEqual(result.returncode, 0, msg=result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report["unreadable"], ["sessions/rollout.jsonl"])
        self.assertFalse(report["categories"]["sessions"]["complete"])


if __name__ == "__main__":
    unittest.main()
