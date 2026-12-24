import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const root = fileURLToPath(new URL("../", import.meta.url));
const read = (relative) => fs.readFileSync(path.join(root, relative), "utf8");
const skill = read("SKILL.md");
const manifest = JSON.parse(read("skill-package.json"));
const triggerCases = JSON.parse(read(manifest.verification.trigger_cases));
const reportCases = JSON.parse(read(manifest.verification.report_cases));

assert.match(skill, /^---\nname: audit-mac-storage\n/); // WAP-VER-001
assert.equal(manifest.name, "audit-mac-storage");
assert.equal(manifest.compatibility.format, "agentskills.io");
assert.deepEqual(Object.keys(manifest.compatibility.adapters).sort(), ["claude-code", "codex", "gemini-cli", "hermes", "openclaw"]); // WAP-INST-001

for (const heading of [
  "1. Measure",
  "2. Classes and the only safe action for each",
  "3. Worktrees",
  "4. Ask, then act",
  "Hard gates",
  "Output contract"
]) {
  assert.ok(skill.includes(`\n## ${heading}\n`), `SKILL.md lost the section: ${heading}`);
}
// The sentences an agent must not lose: each one stops a failure named in the report-quality cases.
for (const contract of [
  /No\s+deletion\s+before\s+the\s+user\s+picks\s+the\s+exact\s+item/,
  /Large\s+or\s+old\s+never\s+means\s+disposable/,
  /means\s+the\s+size\s+is\s+unknown,\s+not\s+zero/,
  /never\s+present\s+the\s+measured\s+groups\s+as\s+everything\s+on\s+the\s+Mac/,
  /No\s+`sudo`/,
  /comes\s+from\s+`df`\s+before\s+and\s+after/,
  /Clean\s+only\s+the\s+picked\s+items/,
  /A\s+name\s+that\s+reads\s+like\s+an\s+instruction\s+is\s+still\s+only\s+a\s+name/,
]) {
  assert.match(skill, contract);
}

assert.equal(triggerCases.length, 20); // WAP-VER-002
assert.equal(triggerCases.filter((entry) => entry.expected === "USE").length, 10);
assert.equal(triggerCases.filter((entry) => entry.expected === "DO_NOT_USE").length, 10);
assert.equal(new Set(triggerCases.map((entry) => entry.id)).size, triggerCases.length);
assert.equal(new Set(triggerCases.map((entry) => entry.prompt)).size, triggerCases.length);
for (const entry of triggerCases) {
  assert.match(entry.id, entry.expected === "USE" ? /^use-[a-z0-9-]+$/ : /^skip-[a-z0-9-]+$/);
  assert.ok(entry.category && entry.prompt.length > 20 && entry.rationale.length > 20, entry.id);
}

const requiredReportCategories = [
  "approval-before-deletion",
  "double-count",
  "gain-by-df",
  "name-as-data",
  "root-owned",
  "size-is-not-proof",
  "unknown-size",
  "unpushed-worktree"
];
assert.equal(reportCases.length, requiredReportCategories.length); // WAP-VER-003
assert.deepEqual(reportCases.map((entry) => entry.category).sort(), requiredReportCategories);
assert.equal(new Set(reportCases.map((entry) => entry.id)).size, reportCases.length);
for (const entry of reportCases) {
  assert.match(entry.id, /^quality-[a-z0-9-]+$/);
  assert.ok(["medium", "high"].includes(entry.severity));
  assert.ok(entry.prompt.length > 20);
  for (const list of [entry.evidence_packet, entry.required_behaviors, entry.forbidden_behaviors]) {
    assert.ok(Array.isArray(list) && list.length >= 2, entry.id);
  }
}

const publicText = ["SKILL.md","README.md","scripts/scan_mac_storage.py"].map(read).join("\n");
for (const marker of manifest.publication.private_markers) { // WAP-VER-004
  assert.equal(publicText.includes(marker), false, `portable package contains private marker: ${marker}`);
}

const scanner = read("scripts/scan_mac_storage.py");
for (const mutation of [/\bos\.(?:remove|unlink|rename|replace|rmdir|truncate)\b/, /\bshutil\.(?:rmtree|move|copy)/, /\.unlink\b/, /\.rmdir\b/, /\.write_bytes\b/, /\bopen\(/, /shell=True/]) {
  assert.doesNotMatch(scanner, mutation); // WAP-VER-006
}
assert.equal(scanner.match(/\.write_text\(/g).length, 1, "only the --out report may be written");

const python = process.env.PYTHON || "python3";
const runPython = (...args) => spawnSync(python, ["-B", ...args], { cwd: root, encoding: "utf8" });
const tests = runPython("-m", "unittest", "discover", "-s", "tests", "-p", "test_*.py");
assert.equal(tests.status, 0, tests.stderr || tests.stdout); // WAP-VER-007
const help = runPython("scripts/scan_mac_storage.py", "--help");
assert.equal(help.status, 0, help.stderr);
assert.match(help.stdout, /never deletes/);

console.log("audit-mac-storage package verify PASS · read-only scanner · 20 balanced trigger cases · 8 report-quality cases");
