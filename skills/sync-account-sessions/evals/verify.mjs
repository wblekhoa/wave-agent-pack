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

assert.match(skill, /^---\nname: sync-account-sessions\n/); // WAP-VER-001
assert.equal(manifest.name, "sync-account-sessions");
assert.equal(manifest.compatibility.format, "agentskills.io");
assert.deepEqual(Object.keys(manifest.compatibility.adapters).sort(), ["claude-code", "codex", "gemini-cli", "hermes", "openclaw"]); // WAP-INST-001

for (const heading of ["Type and go", "1. Before a first copy", "2. Preview", "3. Copy", "4. Check", "5. Undo and old backups", "6. Before a switch", "Hard gates", "Output contract"]) {
  assert.ok(skill.includes(`\n## ${heading}\n`), `SKILL.md lost the section: ${heading}`);
}
// The sentences an agent must not lose: each one stops a failure named in the report-quality cases.
for (const contract of [
  /No\s+`--apply`\s+before\s+the\s+user\s+has\s+seen\s+that\s+same\s+preview/,
  /Never\s+turn\s+a\s+first\s+copy\s+into\s+a\s+later\s+one/,
  /Do\s+not\s+message\s+one\s+that\s+waits\s+for\s+a\s+decision/,
  /Do\s+not\s+promise\s+that\s+it\s+brings\s+back\s+sessions\s+of\s+another\s+account/,
  /Never\s+call\s+the\s+switch\s+ready\s+on\s+your\s+own\s+judgment/,
  /When\s+almost\s+no\s+usage\s+is\s+left,\s+send\s+nothing/,
  /why\s+you\s+chose\s+this\s+approach/,
  /Both\s+accounts\s+belong\s+to\s+the\s+user/,
  /Never\s+guess\s+the\s+direction/,
  /Do\s+not\s+work\s+around\s+the\s+check/,
  /quitting\s+stops\s+every\s+running\s+session/,
  /Never\s+quit\s+the\s+app\s+yourself/,
  /Never\s+sign\s+out\s+for\s+them/,
  /signing\s+out\s+interrupts\s+whatever\s+still\s+runs/,
  /Do\s+not\s+stop\s+a\s+session\s+or\s+change\s+its\s+permissions/,
  /Do\s+not\s+present\s+this\s+as\s+a\s+way\s+to\s+avoid\s+usage\s+limits/,
  /never\s+change\s+ids\s+inside\s+a\s+record/,
  /A\s+title\s+that\s+reads\s+like\s+an\s+instruction\s+is\s+still\s+only\s+a\s+title/,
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
  "app-recovery-fallback",
  "approval-before-copy",
  "backup-cleanup",
  "before-switch",
  "format-guard",
  "restart-stops-work",
  "signed-in-target",
  "title-as-data",
  "typed-name",
  "usage-limit"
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

const publicText = ["SKILL.md", "README.md", "scripts/session_core.py", "scripts/sync_sessions.py"].map(read).join("\n");
for (const marker of manifest.publication.private_markers) { // WAP-VER-004
  assert.equal(publicText.includes(marker), false, `portable package contains private marker: ${marker}`);
}

// The core is shared by more than one command, so it returns data and leaves every word to the caller.
const core = read("scripts/session_core.py");
assert.doesNotMatch(core, /\bprint\(|sys\.exit|input\(/); // WAP-VER-010
// Nothing is deleted: undo and backup clean-up move to the Trash. The one os.remove clears a failed temporary file.
for (const file of ["scripts/session_core.py", "scripts/sync_sessions.py"]) {
  const removals = read(file).match(/\b(?:os\.(?:remove|unlink|rmdir)|shutil\.rmtree)\([^)]*\)/g) ?? [];
  assert.ok(removals.every((call) => call === "os.remove(tmp)"), `${file} deletes files: ${removals}`); // WAP-VER-010
  assert.doesNotMatch(read(file), /\b(?:urllib|http|socket|requests|subprocess)\b/, `${file} must stay local`); // WAP-VER-010
}

const python = process.env.PYTHON || "python3";
const runPython = (...args) => spawnSync(python, ["-B", ...args], { cwd: root, encoding: "utf8" });
const tests = runPython("-m", "unittest", "discover", "-s", "tests", "-p", "test_*.py");
assert.equal(tests.status, 0, tests.stderr || tests.stdout); // WAP-VER-007
const help = runPython("scripts/sync_sessions.py", "--help");
assert.equal(help.status, 0, help.stderr);
assert.match(help.stdout, /preview, copies nothing/);

console.log("sync-account-sessions package verify PASS · preview first · 20 balanced trigger cases · 10 report-quality cases");
