---
id: wave-agent-pack-releases
type: release
product: wave-agent-pack
title: "WAVE agent pack — Releases"
status: active
updated: 2026-12-27
summary: "No GitHub releases or tags exist; packages are versioned in their own skill-package.json on main, with each package's version history listed."
tags: [area/release]
relations:
  presentedBy: []
---
# WAVE agent pack — Releases (newest first)

## On `main` from 2026-12-27 (sync-account-sessions 0.4.0)

- 2026-12-27: sync-account-sessions 0.4.0: the short commands use every account the user agreed to and only name a new one; `prepare` ends
  with READY or NOT READY per account, checked on disk; the app's own search for missing sessions is now the fallback.
  `--agree` can save a yes without copying, so a first copy also compares all accounts. A copy that stopped early now exits with 1.

## On `main` since 2026-12-27 (f5ca732)

- 2026-12-27: README: a new second picture, three moments with a request and its answer. No package changed.

## On `main` since 2026-12-27 (5ca5b1e)

- 2026-12-27: sync-account-sessions 0.3.0: typing the name, or the name and `prepare`, runs to the end. It asks once per pair of accounts.

## On `main` since 2026-12-27 (086211b)

- 2026-12-27: sync-account-sessions 0.2.0: also covers the steps before a switch.

## On `main` since 2026-12-27 (95fca62)

- 2026-12-27: new package sync-account-sessions 0.1.0: shows one Claude account's Code sessions in another account on the same Mac.

## On `main` since 2026-12-26 (c018cdf)

- 2026-12-26: ux-architecture, deep-research and persona-walkthrough removed (reasons in `decisions.md`). Copies already installed keep
  working. owner-elicitation, reality-check and ui-design-contract 0.1.1: a trigger case no longer names a removed skill.
- 2026-12-25: shorter design-edit 0.2.0 and audit-mac-storage 0.3.0. The safety rules of audit-mac-storage are unchanged.
  design-edit has no limit of 8 findings any more: it gives one entry for each problem, the dangerous ones first.

## On `main` since 2026-12-25 (f7c337b)

- 2026-12-24: audit-codex-storage 0.2.0. Fixes: unreadable folders were reported as 0 bytes; full command lines, which can hold
  secrets, were in the report; Codex CLI processes were missed; the install commands failed in a new project. The skill now works
  without a retention planner. JSON report `schema_version` 2: `unreadable` replaces `safety.skipped_files`, and a process has
  `name` instead of `command`.
- 2026-12-24: audit-mac-storage 0.2.0. The scan now says how much used space it did not measure.

## On `main` since 2026-12-24 (40c2860)

- 2026-12-24: 3 more packages, each 0.1.0: reflect, learn, in-your-own-words.
- 2026-12-24: 8 new packages, each 0.1.0: ux-architecture, ui-design-contract, design-edit, persona-walkthrough,
  owner-elicitation, reality-check, handoff, audit-mac-storage. New root README, cover image and `scripts/receipt.mjs`.
  deep-research 0.2.1 and audit-codex-storage 0.1.1 are unchanged.

## GitHub releases

None published as of 2026-10-11 (checked: `gh release list -R wblekhoa/wave-agent-pack` and `git tag` both empty).

Packages are versioned in their own `skill-package.json` and ship on `main`; there are no GitHub releases or tags.
Package versions on `main`, for reference: deep-research 0.1.0 (96cc5d9, 2026-08-11), 0.2.0 (8ac61cf, 2026-08-12),
0.2.1 (2026-10-11, rename only); audit-codex-storage 0.1.0 (94fe09e, 2026-08-18), 0.1.1 (2026-10-11, rename only),
0.2.0 (f7c337b, 2026-12-25); audit-mac-storage 0.1.0 (40c2860, 2026-12-24), 0.2.0 (f7c337b, 2026-12-25);
the ten others 0.1.0 (40c2860, 2026-12-24).
