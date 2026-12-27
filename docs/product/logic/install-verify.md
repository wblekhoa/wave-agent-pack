---
id: wave-agent-pack-logic-install-verify
type: logic
product: wave-agent-pack
title: "WAVE agent pack — Install and verify (logic)"
status: active
updated: 2026-12-27
summary: "Rules WAP-INST and WAP-VER for what a skill package must declare and prove (five adapters, balanced trigger cases, no private markers, CI runs every verifier, receipts match their files), with live versus not-built status and evidence."
tags: [area/testing, area/ai, stack/node, stack/python, surface/cli]
reqPrefix: [WAP-INST, WAP-VER]
relations:
  specifiedBy: [wave-agent-pack-ux-install-verify]
  implements: [skills/design-edit/evals/verify.mjs, skills/audit-codex-storage/evals/verify.mjs, skills/audit-mac-storage/evals/verify.mjs, skills/sync-account-sessions/evals/verify.mjs, scripts/receipt.mjs, .github/workflows/verify.yml]
---
# WAVE agent pack — Install and verify (logic)

## Purpose
- Decide what a package must contain and prove before it counts as installable, and how that proof runs locally and in
  CI.
- Success signal: every package verifier exits 0 on `main`; a package that breaks any rule below fails its verifier.

## Rules

Evidence notes: each live REQ-ID is a trailing comment on the line that checks it, in every package verifier
(`skills/*/evals/verify.mjs`) unless the row names one package. The verifiers run locally and in the `Verify skills`
workflow.

| REQ-ID | Rule (behaviour-changing) | Status (live / not built / blocked) | Evidence (code path or test) |
|---|---|---|---|
| WAP-INST-001 | A package declares runtime adapters for exactly `claude-code`, `codex`, `gemini-cli`, `hermes` and `openclaw`, each with the folder it is copied to. | live | `skills/*/evals/verify.mjs` (`compatibility.adapters` assertion) |
| WAP-INST-002 | An install script copies a package into the target runtime folder, refuses to overwrite a skill it does not own, and checks discovery. | not built | install is a manual folder copy documented in the READMEs |
| WAP-VER-001 | `SKILL.md` frontmatter starts with `name: <package>`, and the manifest `name` equals the package name. | live | `skills/*/evals/verify.mjs` |
| WAP-VER-002 | A package has exactly 20 trigger cases: 10 `USE`, 10 `DO_NOT_USE`, all ids unique. | live | `skills/*/evals/verify.mjs` |
| WAP-VER-003 | Report-quality cases cover exactly the package's required categories (8 each, 10 for `sync-account-sessions`), one case per category, unique ids, each with ≥2 evidence items, required and forbidden behaviours. | live | `skills/*/evals/verify.mjs` |
| WAP-VER-004 | The portable text contains none of the package's configured private markers (`publication.private_markers`). | live | `skills/*/evals/verify.mjs` (audit-codex-storage checks `SKILL.md`, README, helper and decision model; newer packages check `SKILL.md`, README, references and scripts) |
| WAP-VER-005 | CI runs every `skills/*/evals/verify.mjs` on pushes to `main`, pull requests and manual dispatch, and fails when no verifier exists. | live | `.github/workflows/verify.yml` |
| WAP-VER-006 | A package's storage helper contains no file-removing or renaming call (`os.remove`, `unlink`, `shutil.rmtree`, `os.rename`). The `audit-mac-storage` scanner writes only the report named by `--out`. | live | `skills/audit-codex-storage/evals/verify.mjs`, `skills/audit-mac-storage/evals/verify.mjs` |
| WAP-VER-007 | The storage helpers' Python unit tests pass. | live | `skills/audit-codex-storage/evals/verify.mjs`, `skills/audit-mac-storage/evals/verify.mjs` (run `python3 -m unittest` on `tests/`) |
| WAP-VER-008 | Anyone with this repository alone can regenerate and check `verification-receipt.json`. `check` fails a package whose files changed without running its code, runs every check again on the others, fails a folder without a manifest or receipt, and fails when the folders and the README list differ. | live | `scripts/receipt.mjs` (`write <name>`, `check [name]`), tests in `scripts/receipt.test.mjs` |
| WAP-VER-009 | A storage helper never shows unknown as empty: a folder it cannot read is named and its size reads `at least`, and the Mac scan says how much used space it did not measure. The Codex helper lists processes by program name, plus the script file name for an interpreter, and never copies the command line. | live | `skills/audit-codex-storage/tests/`, `skills/audit-mac-storage/tests/` |
| WAP-VER-010 | `sync-account-sessions` copies nothing without `--apply`, lets the short commands copy only between accounts with a saved yes for that pair, which an undo removes, names the accounts it left out, says READY only for what it finds on disk after the copy, backs up every record it replaces, and never replaces a record of the signed-in account. It stops on a record format it does not know, deletes nothing (undo and backup clean-up move to the Trash), uses no network, and never writes to a transcript. `session_core.py` prints nothing, so more than one command can share it. | live | `skills/sync-account-sessions/tests/`, `skills/sync-account-sessions/evals/verify.mjs` |

## States and transitions
| State | Trigger | Next state | Edge case |
|---|---|---|---|
| package changed | edit any file under `skills/<name>/` | receipt stale | the receipt hashes every package file except itself |
| receipt stale | `node scripts/receipt.mjs write <name>` | receipt current | a changed package must raise its version, or installs owned by the private installer refuse to update |
| receipt current | push / pull request | CI green or red | CI runs the verifiers only; it does not check receipts. A receipt is self-issued and does not stop a forger |

## Fixed vs flexible
- Fixed: the five adapters; balanced 20-case trigger set; no private markers in portable text; CI runs every verifier.
- Flexible: package wording, report-quality categories per package, which runtimes a future package adds (would change
  WAP-INST-001 for that package).

## Open questions
- Should CI also run `node scripts/receipt.mjs check` and its tests, so a stale receipt fails the build? The tool exists; the
  workflow is the owner's to change.

## Change log
- 2026-12-27: WAP-VER-010 live.
- 2026-12-24: WAP-VER-009 live.
- 2026-12-24: WAP-VER-008 live; WAP-VER-006 and WAP-VER-007 cover the second storage helper.
- 2026-10-11: created; REQ-IDs added as trailing comments in both verifiers and the workflow in the same commit.
