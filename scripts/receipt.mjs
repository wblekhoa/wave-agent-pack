#!/usr/bin/env node
// Writes and checks skills/<name>/verification-receipt.json with this repository alone (WAP-VER-008).
//   node scripts/receipt.mjs check [name...]   run every check again and compare it with the receipt; exit 1 on any problem.
//                                              Without names it also compares the folders with the README list.
//   node scripts/receipt.mjs write <name...>   run every check, then write the receipt
// A receipt is written by whoever changed the package: it catches a forgotten change, not a forger.
import { spawnSync } from "node:child_process";
import crypto from "node:crypto";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const RECEIPT = "verification-receipt.json";
const SKILLS = fileURLToPath(new URL("../skills/", import.meta.url));
const sha256 = (data) => crypto.createHash("sha256").update(data).digest("hex");

// Tool leftovers are not package content: Python and Finder create them while the tests run.
const IGNORED = new Set(["__pycache__", ".DS_Store"]);

export function listFiles(root, base = "") {
  const files = [];
  for (const entry of fs.readdirSync(path.join(root, base), { withFileTypes: true })) {
    if (IGNORED.has(entry.name)) continue;
    const relative = base ? `${base}/${entry.name}` : entry.name;
    if (entry.isDirectory()) files.push(...listFiles(root, relative));
    else if (entry.isFile()) files.push(relative);
    else throw new Error(`not a regular file: ${relative}`);
  }
  // The receipts written before this tool sort names this way; a fixed locale keeps the hash equal on every machine.
  return base ? files : files.sort((a, b) => a.localeCompare(b, "en"));
}

// Named by `check`, because the receipt says nothing about what is inside them.
export function leftovers(root) {
  return fs.readdirSync(root, { recursive: true }).filter((file) => IGNORED.has(path.basename(file))).sort();
}

export function sourceHash(root) {
  const hash = crypto.createHash("sha256");
  for (const file of listFiles(root)) {
    if (file === RECEIPT) continue;
    hash.update(file).update("\0").update(fs.readFileSync(path.join(root, file))).update("\0");
  }
  return hash.digest("hex");
}

export function frontmatter(text) {
  const block = /^---\n([\s\S]*?)\n---\n/.exec(text)?.[1];
  if (!block) return null;
  const fields = {};
  for (const line of block.split("\n")) {
    const match = /^([a-z-]+): (\S.*)$/.exec(line);
    // An unquoted ": " or " #" changes the meaning of a plain YAML value, and some runtimes then drop the skill.
    if (!match || (!/^".*"$/.test(match[2]) && /: | #/.test(match[2]))) return null;
    fields[match[1]] = match[2];
  }
  return fields;
}

const UNSAFE = [
  [/\/Users\/(?!Shared\b)[A-Za-z0-9._-]+/, "home path"],
  [/\/home\/[a-z0-9._-]+\//, "home path"],
  [/[A-Za-z0-9._%+-]+@(?!example\.)[A-Za-z0-9-]+\.(?:com|net|org|io|dev)\b/, "email address"],
  [/\b(?:sk-[-_A-Za-z0-9]{20,}|gh[opsu]_[A-Za-z0-9]{30,}|xox[abp]-[-A-Za-z0-9]{10,}|AKIA[A-Z0-9]{16})/, "secret-like value"],
  [/-----BEGIN [A-Z ]*PRIVATE KEY-----/, "private key"],
];

export function runChecks(root, name) {
  const read = (file) => fs.readFileSync(path.join(root, file), "utf8");
  const files = listFiles(root);
  const manifest = JSON.parse(read("skill-package.json"));
  const skill = read("SKILL.md");
  const meta = frontmatter(skill);
  const checks = [];
  const add = (id, ok, message) => checks.push({ id, status: ok ? "PASS" : "FAIL", message });

  add("frontmatter", Boolean(meta) && Object.keys(meta).every((key) => ["name", "description", "license", "compatibility"].includes(key)),
    "SKILL.md frontmatter holds only portable single-line fields");
  add("identity", meta?.name === name && manifest.name === name && Boolean(meta?.description) && meta.description.length <= 1024,
    "folder, SKILL.md and manifest share one name; description is 1024 characters or less");
  add("version", /^\d+\.\d+\.\d+$/.test(manifest.version), `version=${manifest.version}`);
  add("license-file", files.includes("LICENSE") && Boolean(manifest.license), `license=${manifest.license}`);

  const sources = manifest.provenance?.sources ?? [];
  const notices = files.includes("THIRD_PARTY_NOTICES.md") ? read("THIRD_PARTY_NOTICES.md") : "";
  add("provenance", manifest.provenance?.kind === "derived"
    ? sources.length > 0 && sources.every((source) => source.license && notices.includes(source.url))
    : manifest.provenance?.kind === "original" && sources.length === 0,
  `kind=${manifest.provenance?.kind}, sources=${sources.length}; every source is named in THIRD_PARTY_NOTICES.md`);

  const broken = [];
  const unsafe = [];
  for (const file of files.filter((entry) => entry !== RECEIPT)) {
    const text = read(file);
    for (const [pattern, label] of UNSAFE) if (pattern.test(text)) unsafe.push(`${file}: ${label}`);
    if (!file.endsWith(".md")) continue;
    for (const [, target] of text.matchAll(/\]\(([^)#\s]+)[^)]*\)/g)) {
      if (/^[a-z]+:/.test(target)) continue;
      const resolved = path.resolve(root, path.dirname(file), target);
      if (!resolved.startsWith(path.resolve(root) + path.sep) || !fs.existsSync(resolved)) broken.push(`${file}: ${target}`);
    }
  }
  add("public-safety", unsafe.length === 0, unsafe.join("; ") || "no home path, email address, private key or secret-like value");
  add("local-links", broken.length === 0, broken.join("; ") || "every relative link stays inside the package and resolves");

  const lines = skill.split("\n").length;
  const bytes = Buffer.byteLength(skill);
  add("context-budget", lines <= 500 && bytes <= 24000, `SKILL.md lines=${lines}/500, bytes=${bytes}/24000`);

  // The verifier runs on a copy, so a package that leans on anything outside its own folder fails here.
  const copy = fs.mkdtempSync(path.join(os.tmpdir(), "skill-package-"));
  try {
    fs.cpSync(root, path.join(copy, name), { recursive: true });
    const run = spawnSync(process.execPath, [manifest.verification.test], { cwd: path.join(copy, name), encoding: "utf8" });
    const output = (run.status === 0 ? run.stdout : run.stderr).trim();
    add("verifier", run.status === 0, output.split("\n").at(run.status === 0 ? -1 : 0) || `exit code ${run.status}, no message`);
  } finally {
    fs.rmSync(copy, { recursive: true, force: true });
  }
  return { manifest, checks };
}

export function buildReceipt(root, name, now = new Date()) {
  const { manifest, checks } = runChecks(root, name);
  const digest = (file) => ({ path: file, sha256: sha256(fs.readFileSync(path.join(root, file))) });
  return {
    schema_version: 4,
    name,
    version: manifest.version,
    evaluated_at: now.toISOString(),
    evaluator: "scripts/receipt.mjs",
    source_hash: sourceHash(root),
    package_status: checks.every((check) => check.status === "PASS") ? "PASS" : "FAIL",
    entrypoint: digest("SKILL.md"),
    test: { ...digest(manifest.verification.test), execution: "isolated-package-copy" },
    checks,
  };
}

export function checkReceipt(root, name) {
  for (const file of ["skill-package.json", RECEIPT]) {
    if (!fs.existsSync(path.join(root, file))) return [`${file} is missing`];
  }
  const receipt = JSON.parse(fs.readFileSync(path.join(root, RECEIPT), "utf8"));
  const manifest = JSON.parse(fs.readFileSync(path.join(root, "skill-package.json"), "utf8"));
  const problems = [];
  if (receipt.name !== name || receipt.version !== manifest.version) problems.push("receipt names another package or version");
  if (receipt.source_hash !== sourceHash(root)) problems.push("package files changed after the receipt was written");
  if (receipt.package_status !== "PASS") problems.push(`package_status is ${receipt.package_status}`);
  // A changed copy is not trusted, so its verifier must not run.
  if (problems.length) return problems;
  for (const check of runChecks(root, name).checks) if (check.status !== "PASS") problems.push(`${check.id}: ${check.message}`);
  return problems;
}

// Every folder counts, with or without a manifest: a package that lost its manifest must fail, not disappear.
export function packageNames(skills) {
  return fs.readdirSync(skills, { withFileTypes: true }).filter((entry) => !entry.isFile()).map((entry) => entry.name).sort();
}

export function listProblems(names, readme) {
  const listed = new Set([...readme.matchAll(/\]\(skills\/([^/)]+)\/README\.md\)/g)].map((match) => match[1]));
  return [
    ...[...listed].filter((name) => !names.includes(name)).map((name) => `README lists ${name}, but skills/${name} does not exist`),
    ...names.filter((name) => !listed.has(name)).map((name) => `README does not list skills/${name}`),
  ];
}

function main([command, ...names]) {
  const all = packageNames(SKILLS);
  const unknown = names.filter((name) => !all.includes(name));
  if (!["check", "write"].includes(command) || unknown.length || (command === "write" && !names.length)) {
    console.error(unknown.length ? `Unknown package: ${unknown.join(", ")}` : "Usage: receipt.mjs check [name...] | write <name...>");
    return 2;
  }
  let failed = false;
  for (const name of names.length ? names : all) {
    const root = path.join(SKILLS, name);
    if (command === "write") {
      const receipt = buildReceipt(root, name);
      const failures = receipt.checks.filter((check) => check.status === "FAIL");
      if (failures.length) {
        failed = true;
        console.error(`${name} FAIL, receipt not written`);
        for (const check of failures) console.error(`  ${check.id}: ${check.message}`);
        continue;
      }
      fs.writeFileSync(path.join(root, RECEIPT), `${JSON.stringify(receipt, null, 2)}\n`);
      console.log(`${name} receipt written`);
      continue;
    }
    const problems = checkReceipt(root, name);
    failed ||= problems.length > 0;
    console.log(`${name} receipt ${problems.length ? `FAIL: ${problems.join("; ")}` : "PASS"}`);
    for (const file of leftovers(root)) console.log(`  note: not covered by the receipt: ${file}`);
  }
  if (command === "check" && !names.length) {
    const problems = listProblems(all, fs.readFileSync(path.join(SKILLS, "..", "README.md"), "utf8"));
    failed ||= problems.length > 0;
    console.log(`README list ${problems.length ? `FAIL: ${problems.join("; ")}` : "PASS"}`);
  }
  return failed ? 1 : 0;
}

if (process.argv[1] && import.meta.url === pathToFileURL(fs.realpathSync(process.argv[1])).href) {
  process.exitCode = main(process.argv.slice(2));
}
