// node --test scripts/receipt.test.mjs
import assert from "node:assert/strict";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import test from "node:test";
import { fileURLToPath } from "node:url";
import {
  buildReceipt, checkReceipt, frontmatter, leftovers, listFiles, listProblems, packageNames, runChecks, sourceHash,
} from "./receipt.mjs";

const source = fileURLToPath(new URL("../skills/design-edit/", import.meta.url));
const NAME = "design-edit";

function copyPackage(t) {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "receipt-test-"));
  t.after(() => fs.rmSync(dir, { recursive: true, force: true }));
  const root = path.join(dir, NAME);
  fs.cpSync(source, root, { recursive: true });
  return root;
}
const failing = (root) => runChecks(root, NAME).checks.filter((check) => check.status === "FAIL").map((check) => check.id);

test("the hash matches a receipt written by the earlier tool", () => {
  const receipt = JSON.parse(fs.readFileSync(path.join(source, "verification-receipt.json"), "utf8"));
  assert.equal(sourceHash(source), receipt.source_hash);
});

test("a changed file makes the receipt stale, a rewrite makes it current", (t) => {
  const root = copyPackage(t);
  assert.deepEqual(checkReceipt(root, NAME), []);
  fs.appendFileSync(path.join(root, "README.md"), "\nOne more line.\n");
  assert.match(checkReceipt(root, NAME).join(), /changed after/);
  const receipt = buildReceipt(root, NAME);
  assert.equal(receipt.package_status, "PASS");
  fs.writeFileSync(path.join(root, "verification-receipt.json"), JSON.stringify(receipt));
  assert.deepEqual(checkReceipt(root, NAME), []);
});

test("check runs the checks again instead of trusting the stored PASS", (t) => {
  const root = copyPackage(t);
  const file = path.join(root, "verification-receipt.json");
  fs.writeFileSync(path.join(root, "evals", "verify.mjs"), "throw new Error('broken verifier');\n");
  const receipt = JSON.parse(fs.readFileSync(file, "utf8"));
  fs.writeFileSync(file, JSON.stringify({ ...receipt, source_hash: sourceHash(root) }));
  assert.match(checkReceipt(root, NAME).join(), /^verifier: ./);
  fs.writeFileSync(path.join(root, "evals", "verify.mjs"), "process.exit(3);\n");
  assert.deepEqual(checkReceipt(root, NAME), ["package files changed after the receipt was written"]);
  assert.match(runChecks(root, NAME).checks.at(-1).message, /exit code 3/);
});

test("a folder that lost its manifest or receipt fails, and a missing or unlisted package is named", (t) => {
  const root = copyPackage(t);
  fs.rmSync(path.join(root, "verification-receipt.json"));
  assert.deepEqual(checkReceipt(root, NAME), ["verification-receipt.json is missing"]);
  fs.rmSync(path.join(root, "skill-package.json"));
  assert.deepEqual(packageNames(path.dirname(root)), [NAME]);
  assert.deepEqual(checkReceipt(root, NAME), ["skill-package.json is missing"]);
  const link = (name) => `[x](skills/${name}/README.md)`;
  assert.deepEqual(listProblems(["a", "b"], link("a") + link("b")), []);
  assert.deepEqual(listProblems(["a", "b"], link("a") + link("c")),
    ["README lists c, but skills/c does not exist", "README does not list skills/b"]);
});

test("tool leftovers do not change the file list", (t) => {
  const root = copyPackage(t);
  const before = listFiles(root);
  fs.mkdirSync(path.join(root, "__pycache__"));
  fs.writeFileSync(path.join(root, "__pycache__", "x.pyc"), "x");
  assert.deepEqual(listFiles(root), before);
  assert.deepEqual(leftovers(root), ["__pycache__"]);
});

test("a home path, a broken link and an unnamed source each fail their own check", (t) => {
  const root = copyPackage(t);
  // The package's own verifier repeats some of these checks; emptied here so only the shared checks can fail.
  fs.writeFileSync(path.join(root, "evals", "verify.mjs"), "");
  assert.deepEqual(failing(root), []);
  fs.appendFileSync(path.join(root, "README.md"), `\n${["", "Users", "someone", "notes"].join("/")}\n`);
  assert.deepEqual(failing(root), ["public-safety"]);
  fs.writeFileSync(path.join(root, "README.md"), "[missing](nowhere.md) [outside](../../README.md)\n");
  assert.deepEqual(failing(root), ["local-links"]);
  fs.writeFileSync(path.join(root, "README.md"), "ok\n");
  fs.writeFileSync(path.join(root, "THIRD_PARTY_NOTICES.md"), "none\n");
  assert.deepEqual(failing(root), ["provenance"]);
});

test("frontmatter that another YAML parser would read differently is refused", () => {
  assert.equal(frontmatter("---\nname: a\ndescription: use this: always\n---\n"), null);
  assert.equal(frontmatter("---\nname: a\ndescription: fine\n---\n").description, "fine");
});
