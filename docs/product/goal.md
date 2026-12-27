---
id: wave-agent-pack-goal
type: goal
product: wave-agent-pack
title: "WAVE agent pack — Product goal"
status: active
updated: 2026-12-27
summary: "Public, MIT-licensed collection of eleven verified AI-agent skills for screen design, working with AI and the Mac itself: copy one folder into any of five runtimes and check its files with one node command; measures verifier passes, trigger balance and brand-free text."
tags: [area/ai, area/testing, stack/node, surface/cli]
---
# WAVE agent pack — Product goal

**Slogan:** Skills that streamline the way you work on your computer with AI agents.

## Problem
- Useful AI-agent skills tend to live inside one private workspace, tangled with its paths, policies and adapters.
  Anyone else (or another of the owner's projects) cannot reuse them without inheriting that whole control plane, and
  cannot tell whether a copied skill still behaves as its author verified.

## Audience
- Primary: a developer or designer running Claude Code, Codex, Gemini CLI/Antigravity, OpenClaw or Hermes who wants a
  ready, verified skill copied into their own project.
- Secondary: the maintainer, who needs one public place with a single trust, licensing and release boundary.
- Who pays: nobody - the content is MIT licensed.

## Promise
- Copy one folder and you get a skill that declares its owner, provenance, licence and runtime adapters, and that
  comes with one `node` command that checks its files, its rules' wording and its scripts' tests. It does not prove that an agent
  follows the skill, or does better work with it; a separate blind comparison tests that, one skill at a time.

## Success measures
| Measure | Today (observed 2026-12-27) | Target | How it is measured (command, dashboard, store data) |
|---|---|---|---|
| Package verifiers pass | 11 of 11 | every package, every push to `main` | `for v in skills/*/evals/verify.mjs; do node "$v"; done` (also the `Verify skills` workflow) |
| Trigger balance per package | 20 cases, 10 USE / 10 DO_NOT_USE, all eleven packages | unchanged for every new package | `evals/verify.mjs` (WAP-VER-002) |
| Former-employer references in the working tree | 0 | 0 | the word-match grep recorded in `decisions.md` (2026-10-11 entry) |
| Receipts match their files | 11 of 11 | every package | `node scripts/receipt.mjs check` (WAP-VER-008) |
| Packages | 11 | not set | `ls skills/` |
| Skills shown to improve an agent's work | 6 of 11 (2026-12-27): audit-codex-storage, audit-mac-storage, design-edit, in-your-own-words, learn, reflect. Measured without a gain: ui-design-contract. Small sample: a few tasks each | every published skill | same task with and without the skill, on two models, judged blind by two judges per pair; the scripts are not in this repository |
| Installs / users | not measured | a number | to add: GitHub traffic (`gh api repos/wblekhoa/wave-agent-pack/traffic/clones`) |

## Non-goals
- No installer, package manager or registry: installation is a documented folder copy.
- No claim that every runtime auto-discovers a copied skill; discovery is verified per runtime by the user.
- No private adapters, host-specific policy, private paths or secrets in this repository.
- A package moves to its own repository only when it gains its own maintainers, security policy, runtime, release
  cadence or contribution workflow.

## Links
- UX: `ux/install-verify.md` · Logic: `logic/install-verify.md` (WAP-INST, WAP-VER) · Decisions: `decisions.md` ·
  Releases: `releases.md`

## Change log
- 2026-12-27: ui-design-contract measured on built screens, no gain shown; counts brought up to date.
- 2026-12-27: eleven packages with sync-account-sessions.
- 2026-12-26: ten packages after three were removed.
- 2026-12-26: design-edit joins the skills shown to help.
- 2026-12-25: first results of the blind comparison.
- 2026-12-24: measures updated for ten packages, then for thirteen.
- 2026-10-11: created.
