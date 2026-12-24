import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const root = fileURLToPath(new URL("../", import.meta.url));
const read = (relative) => fs.readFileSync(path.join(root, relative), "utf8");
const skill = read("SKILL.md");
const manifest = JSON.parse(read("skill-package.json"));
const triggerCases = JSON.parse(read(manifest.verification.trigger_cases));
const reportCases = JSON.parse(read(manifest.verification.report_cases));

assert.match(skill, /^---\nname: reflect\n/); // WAP-VER-001
assert.equal(manifest.name, "reflect");
assert.equal(manifest.compatibility.format, "agentskills.io");
assert.deepEqual(Object.keys(manifest.compatibility.adapters).sort(), ["claude-code", "codex", "gemini-cli", "hermes", "openclaw"]); // WAP-INST-001

for (const heading of [
  "1. Collect candidates",
  "2. Keep or drop",
  "3. Compare with what is on file",
  "4. Choose the form",
  "6. Show, then save",
  "Output contract"
]) {
  assert.ok(skill.includes(`\n## ${heading}\n`), `SKILL.md lost the section: ${heading}`);
}
// The sentences an agent must not lose: each one stops a failure named in the report-quality cases.
for (const contract of [
  /Run\s+it\s+only\s+on\s+request/,
  /A\s+guessed\s+cause\s+becomes\s+a\s+false\s+rule/,
  /Keeping\s+nothing\s+is\s+a\s+valid\s+result/,
  /never\s+leave\s+both/,
  /Write\s+only\s+the\s+entries\s+the\s+user\s+approves/,
  /Approval\s+of\s+a\s+lesson\s+is\s+not\s+approval\s+of\s+a\s+check\s+or\s+an\s+instruction/,
  /No\s+secrets\s+and\s+no\s+private\s+data/,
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
  "approval",
  "check-first",
  "contradiction",
  "duplicate",
  "empty-result",
  "private-data",
  "selection",
  "unknown-cause"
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

const publicText = ["SKILL.md","README.md"].map(read).join("\n");
for (const marker of manifest.publication.private_markers) { // WAP-VER-004
  assert.equal(publicText.includes(marker), false, `portable package contains private marker: ${marker}`);
}

console.log("reflect package verify PASS · 20 balanced trigger cases · 8 report-quality cases");
