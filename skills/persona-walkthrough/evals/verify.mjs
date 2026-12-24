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

assert.match(skill, /^---\nname: persona-walkthrough\n/); // WAP-VER-001
assert.equal(manifest.name, "persona-walkthrough");
assert.equal(manifest.compatibility.format, "agentskills.io");
assert.deepEqual(Object.keys(manifest.compatibility.adapters).sort(), ["claude-code", "codex", "gemini-cli", "hermes", "openclaw"]); // WAP-INST-001

for (const heading of [
  "Workflow",
  "Inputs",
  "Output contract"
]) {
  assert.ok(skill.includes(`\n## ${heading}\n`), `SKILL.md lost the section: ${heading}`);
}
// The sentences an agent must not lose: each one stops a failure named in the report-quality cases.
for (const contract of [
  /This\s+is\s+a\s+simulation\s+of\s+one\s+persona/,
  /Never\s+invent\s+proof/,
  /write\s+"unknown"\s+for\s+the\s+rest/,
  /Leave\s+out\s+your\s+summary/,
  /ask\s+whether\s+to\s+reopen\s+it/,
  /A\s+fix\s+that\s+moved\s+neither\s+is\s+not\s+done/,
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
  "broken-capture",
  "invented-proof",
  "page-instruction",
  "recorded-decision",
  "simulation-boundary",
  "two-voices",
  "unknown-persona-field",
  "unmoved-fix"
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

const publicText = ["SKILL.md","README.md","references/walker-brief.md"].map(read).join("\n");
for (const marker of manifest.publication.private_markers) { // WAP-VER-004
  assert.equal(publicText.includes(marker), false, `portable package contains private marker: ${marker}`);
}

console.log("persona-walkthrough package verify PASS · 20 balanced trigger cases · 8 report-quality cases");
