---
id: wave-agent-pack-decisions
type: decision
product: wave-agent-pack
title: "WAVE agent pack — Decisions"
status: active
updated: 2026-12-27
summary: "Append-only decisions: one public skill collection with split-out rules, CI verification of every package, the read-only Codex storage audit, the rename and debrand to WAVE agent pack, the product-docs layout, the growth to thirteen packages with a public receipt tool, five skills shortened after a blind comparison, three removed after a review, and a session copy tool whose core other commands share."
tags: [area/ai, area/release, area/docs]
---
# WAVE agent pack — Decisions (append-only, newest first)

Entries before 2026-10-11 are reconstructed from the README and commit messages; hashes are in this repository.

## 2026-12-27 · sync-account-sessions uses every agreed account and says READY itself
- **Context**: with three accounts the short commands stopped and asked, even when the user had agreed to all of them. Whether a switch
  was safe was left to the agent's reading of a second preview. Step 1 sent everyone to the app's own search first.
- **Decision**: the short commands use every agreed pair. An account without a yes is not touched; it is named before a switch, or when it has newer work. When several accounts hold a
  session, the newest version is copied, and none if another account closed it later, because a record of the signed-in account is never
  replaced. `--prepare --apply` reads the disk again and prints READY or NOT READY per account.
- **First copy**: a yes is saved without copying, then one run copies from all accounts. Copying account by account kept an old version and
  reopened a closed session in a test, and the signed-in account cannot be corrected afterwards.
- **App search**: Find missing sessions is the fallback. Whether it finds sessions of another account is not confirmed; the button was not
  pressed, so the texts promise nothing in either direction.
- **Consequence**: agreements add up. A session of one account can reach every other agreed account by way of the signed-in one; the
  question and the README say so.
- **Not covered**: two organizations inside one account are still refused.
- **Reversal**: the app shows sessions of all accounts by itself.

## 2026-12-27 · reflect stays without a session reader
- **Context**: a compacted session no longer holds what the user said early on. A script that prints those words again, with form
  answers and queued messages, was built and tested for `reflect`.
- **How**: the pass rule was written before the runs. One invented session of 22 MB, compacted once; its summary left out most of
  the reasons but named the transcript file, as Claude Code does. Ten checks per run: eight facts to recover, and two orders that did not
  come from the user. Opus three times and Sonnet twice with each version.
- **Result**: the current skill missed 3 of 50 checks, all in one Sonnet run (a message sent while the agent worked, a form answer
  and its note). With the script 0 of 50 were missed. No run took an order from pasted text or another agent as the user's.
- **Decision**: the script is not added. The rule asked for at least 20% missed without it, and it was 6%: agents already open the
  transcript themselves.
- **Limits**: one session and ten runs; scored by the maintainer's agent, which knew the versions; not tested where no transcript
  path is given.
- **Reversal**: real sessions in which `reflect` loses what the user said.

## 2026-12-27 · No public skill for resuming interrupted sessions
- **Context**: a private routine finds sessions that stopped by accident and sends each one a message to go on. It was proposed for the
  collection.
- **Checked first**: the Claude desktop app now does the main part. Its changelog describes an automatic "continue" after a restart,
  sleep or a usage limit (https://code.claude.com/docs/en/changelog), and its guide says a turn cut off by quitting resumes when the
  session is opened (https://code.claude.com/docs/en/desktop). Both read on 2026-12-27.
- **Decision**: not published. A skill stays here only when it closes a gap that is still open.
- **Not proven**: recovery after a crash, as opposed to quitting, was not observed.
- **Reversal**: a case the app leaves stopped, seen more than once.

## 2026-12-27 · The README picture shows three moments instead of one review
- **Context**: the TakeGrain picture needed its caption to be understood, and covered two of the eleven skills.
- **Decision**: `three-moments.webp` shows a request and the answer before building, before shipping and before stopping. Its HTML
  source is next to it. The caption says the app is invented. This replaces "The README picture stays" in the entry below.
- **Cost**: the README no longer shows a real case in a picture; the storage row still quotes real output.
- **Reversal**: restore `real-result.webp` and its caption from git history.

## 2026-12-27 · Both design skills stay as they are after a new measurement
- **Context**: the README picture shows a design contract and a review that found one picture used twice. The contract skill had
  never been measured, and the review skill only on two tasks.
- **How**: the pass rules and answer keys were written before the runs. An agent built a page from a short request, product notes
  and data; blind judges saw only the source and the captures (normal, empty, server unreachable, long names; 1280 and 375 px).
- **ui-design-contract, no gain shown**: 8 builds, two tasks, Opus and Sonnet. Without the skill 12 of 80 checks were missed (15%),
  with it 13 of 80 (16%); the votes were 4 to 4. The rule was to rewrite the skill only if a plain agent missed 20% or more, so
  it was not rewritten. Not tested: a request without product notes, or a person approving the contract before the build.
- **design-edit, one real gap**: reviewers with and without the skill each named a repeated picture in only 3 of 12 reviews. No
  spec line in these tasks forbade it, unlike in the README example.
- **A change that was tried and not shipped**: a step that compares every group of tiles or rows side by side. On new pages it
  found the repeated picture in 8 of 8 reviews; the current skill and a plain agent found it in 2 of 8 each. The blind vote on the
  whole answer was 5 for the new version and 7 for the current one. The rule asked for at least 6, so the change was dropped.
- **Second test of the same text**: eight more pages from four new tasks, 32 reviews and 32 votes. The new step found the repeated
  picture in 6 of 6 reviews, the current skill in 3 of 6. Votes were 15 for the new version and 17 for the current one. Both tests
  together give 20 of 44, and the rule asked for at least 22, so the step stays out. It finds more repeats, but the review as a
  whole does not become better.
- **Decision**: no `SKILL.md` changes. The README picture stays: it shows one real case and claims no rate.
- **Limits**: small sample; the judges are all Opus; the pages are invented and their pictures are simple drawings.
- **Reversal**: a new entry with a different change; this text is not tested a third time.

## 2026-12-27 · Typing the skill name is enough for sync-account-sessions, after one yes per pair of accounts
- **Context**: every switch asked for the phase, both accounts, a yes to the messages, a place for the file and a yes to each copy. The
  copy is local, backed up and can be undone, so asking again each time protected little.
- **Decision**: 0.3.0 adds `--prepare` and `--bring-back`. The script finds the other account, and copies without a question only between
  two accounts with a saved yes (`~/.claude/sync-account-sessions.json`). Messages to sessions need their own yes. Undoing asks again.
- **Rejected**: reading the yes from old backups; a review showed that it survived an undo. Also rejected: guessing the phase from the records. Right after a prepared switch they look the same as right before the next one, and
  a wrong guess would tell running sessions to stop.
- **Limits**: tested on a throwaway home folder; an agent following the new text on a real switch was not observed.
- **Reversal**: remove the two options and the "Type and go" section.

## 2026-12-27 · The steps before an account switch live in sync-account-sessions, not in a second package
- **Context**: records copied before the sign-in show without restarting the app, and running sessions lose their work at sign-out unless
  someone writes it down. Both need the same copy rules.
- **Decision**: add "Before a switch" to sync-account-sessions 0.2.0. The script and the core did not change.
- **Rejected**: a separate prepare package, which would need a second copy of the core or depend on another folder being installed.
- **Limits**: written from daily use of a private version; an agent following the public text was not measured.
- **Reversal**: remove the section, its trigger case and its report case.

## 2026-12-27 · New package sync-account-sessions, with a core other commands can share
- **Context**: people with two Claude accounts on one Mac do not see the Code sessions of the other account in the desktop app. Anthropic
  documents no way to move them, and the [request for one](https://github.com/anthropics/claude-code/issues/74662) was still open on
  2026-12-26. The app gained "Find missing sessions" in desktop version 19.39161.1; whether it finds sessions of another account is
  not confirmed, so the skill sends people there first.
- **Decision**: publish a tool that previews, backs up, copies and undoes. The rules live in `scripts/session_core.py`, which returns data
  and prints nothing. This repository is the only place where they are edited; other commands take an exact copy and check its hash.
- **Decision**: both accounts are named by the user, and records of the signed-in account are never replaced, because the app holds
  them in memory.
- **Rejected**: new ids for copied sessions, which would turn one session into two; writing to transcripts; a scheduled job in the public package.
- **Limits**: the format is not documented and can change with any update. The format check looks only at the fields the rules use. Tested on
  macOS with Python 3.9 and 3.14 on made-up data; whether an agent with this skill does better than one without it was not measured.
- **Reversal**: remove the folder and its rows; nothing else depends on it here.

## 2026-12-26 · Three skills removed: ux-architecture, deep-research, persona-walkthrough
- **Context**: the owner asked for a deep review before deciding: is their content out of date, is this kind of skill still needed,
  and is there a better way to do it. A skill stays only if it could close a gap a plain agent still has.
- **Out of date**: the public sources the three drew on had nothing we would add now. The default limit of 7 primary sections had no
  source, and guidance depends on the kind of navigation: Android asks for three to five destinations in a
  [navigation bar](https://developer.android.com/develop/ui/compose/components/navigation-bar). deep-research shared its name with a command built into Claude Code and with a skill
  published by Anthropic. The five-second test, when a model runs it, has no evidence behind it.
- **Still needed?** The gap was measured before any rewrite, with the limit fixed first: rewrite if plain agents miss 20% or more, or
  if one trusts a false source. ux-architecture and deep-research each got two hard tasks, two models and two graders for each answer:
  - ux-architecture (over 50 requirements, 34 screens): plain agents missed 10 of 56 points, 18%.
  - deep-research (widely read pages that are wrong or old): 4 of 4 decisions right, no false claim repeated, 4 of 40 points missed.
  - persona-walkthrough: not measured, so its removal rests on published evidence and overlap. In
    [one study](https://arxiv.org/abs/2503.20749) of 31,865 real shopping sessions, prompted models matched the shopper's next action
    11.86% of the time. Its useful part, a reviewer who did not build the screen, is already in design-edit. Its fresh visitor never ran in the last comparison, so that
    result measured only the form of its answers.
- **Decision**: remove the three; do not rewrite them. Trigger cases in four other skills no longer name them.
- **Limits**: the 18% is close to the limit and comes from four runs. 7 of those 10 misses are one kind: a state with no way on, such as
  an expired quote or a job called off halfway. That is where to start if structure planning comes back.
- **Evidence**: the package state is checked by `scripts/gate.sh`, `node scripts/receipt.mjs check` and
  `node --test scripts/receipt.test.mjs`. The tasks, answers and grades behind the numbers are not in this repository.
- **Reversal**: restore the three folders and their rows in the README and `THIRD_PARTY_NOTICES.md` from 5e996c5.

## 2026-12-26 · Result of the last blind comparison of four skills
- **Context**: the four skills edited once more on 2026-12-25 got two more new tasks each, with 8 blind votes per skill against no
  skill. The rule was fixed before the runs: 5 or more votes keep the skill, 3 or fewer mean a recommendation to drop it.
- **Result**: design-edit 6 of 8, ux-architecture 3, deep-research 3, persona-walkthrough 0. ux-architecture also won 8 of 8
  against its longer version. Answers with and without a skill found nearly the same problems; the ones with a skill were often
  longer and slower to act on.
- **Decision**: keep design-edit. The other three stay in the pack until the owner decides whether to remove them; until then their
  shorter versions stay.
- **Limits**: as in the entry below. Two rounds of edits followed the earlier results, so only this round counts for these texts.
- **Evidence**: `scripts/gate.sh`, `node scripts/receipt.mjs check`.

## 2026-12-25 · Five skills shortened after a blind comparison
- **Context**: nine skills were compared with no skill at all: same task, two models, two blind judges per pair. Four won every
  vote. Five did not: audit-mac-storage, deep-research, persona-walkthrough, ux-architecture and design-edit.
- **Decision**:
  - Shorten those five to what their answers need, and compare them again on new tasks.
  - audit-mac-storage 0.3.0 then won every vote against no skill, and tied with the longer version. It stays.
  - The other four were edited once more. Their last comparison is not finished, so there is no verdict on them yet.
  - Checks changed on purpose: design-edit's limit of 8 findings became "One entry for each problem"; its quality cases dropped the
    limit and test for one fix per problem; ux-architecture has one more fixed sentence.
- **Limits**: one or two tasks per skill, one run per model, and all judges are the same model. The scripts are not in this repository.
- **Evidence**: `scripts/gate.sh`, `node scripts/receipt.mjs check`.
- **Reversal**: restore the five folders from dc2f0ea.

## 2026-12-24 · Three more skills for working with an AI agent
- **Context**: the group covered asking, proving and handing over, but not checking the agent's understanding, keeping lessons
  or learning from the work.
- **Decision**:
  - Add reflect, learn and in-your-own-words at 0.1.0.
  - in-your-own-words is another author's idea. A copy equal to the original would not be added; this one extends it, so it
    ships as `derived`, with the MIT licence text and credit to Lauren Tan (poteto) in the README, manifest and notices.
  - learn is original text informed by two public sources, which its notice names.
  - Left out: private skills that adapt someone else's public skill without adding much, and skills tied to private tools.
- **Evidence**: `scripts/gate.sh`, `node scripts/receipt.mjs check`.
- **Reversal**: delete the three folders and their rows in the README and `THIRD_PARTY_NOTICES.md`.

## 2026-12-24 · Eight more packages, a fuller README and a public receipt tool
- **Context**: the pack had two skills and a bare README, while the maintainer's private collection had grown. The owner
  chose the groups "design a screen", "work with an AI agent" and "Mac storage", and a full README. A group about building
  contemporary websites was offered and not chosen.
- **Decision**:
  - Add ux-architecture, ui-design-contract, design-edit, persona-walkthrough, owner-elicitation, reality-check, handoff
    and audit-mac-storage at 0.1.0. Each is rewritten for any project and any runtime, without private tools or rules.
  - Four of them adapt an MIT-licensed project and one adapts an Apache-2.0 project and a second MIT project. Those
    five ship the full licence texts and a list of changes; their manifests say `derived`.
  - `scripts/receipt.mjs` writes and checks `verification-receipt.json` with this repository alone, so WAP-VER-008 is live.
    `check` runs every check again where the files still match, and compares the folders with the README list. Receipts are self-issued: they catch a
    forgotten change, not a forger. Receipts of the two older packages were written by the earlier private tool and pass
    the new check unchanged.
  - Examples in the READMEs are real output or labelled illustrative. Install commands are only those that were run.
- **Not changed**: `scripts/gate.sh` and the CI workflow. CI runs the new verifiers, but not the receipt check or its tests.
- **Evidence**: `scripts/gate.sh`, `node scripts/receipt.mjs check`, `node --test scripts/receipt.test.mjs`.
- **Reversal**: delete the eight folders and their rows in the README and `THIRD_PARTY_NOTICES.md`.

## 2026-10-11 · Product docs in `docs/product/`, REQ-IDs as trailing comments
- **Context**: the pack had a README per package but no record of its install/verify rules or its decisions.
- **Decision**: adopt the goal / ux / logic / decisions / releases layout. REQ-IDs `WAP-INST-*` and `WAP-VER-*` are
  trailing comments on existing verifier lines and on the CI loop, so no assertion changed. Rules with no code behind
  them (an install script, a public receipt writer) are recorded as `not built`.
- **Evidence**: both `evals/verify.mjs` print `PASS` after the edit; receipts regenerated afterwards (next entry).
- **Reversal**: delete `docs/product/` and the `WAP-` comments, then regenerate both receipts.

## 2026-10-11 · Rename to `wave-agent-pack` and remove the former employer's brand
- **Context**: the owner left the company whose name the collection carried, and renamed the GitHub repository to
  `wblekhoa/wave-agent-pack` so it joins the WAVE family. A public repository must not keep a former employer's brand,
  paths or people.
- **Decision**: title "WAVE agent pack"; clone and copy commands point at `wave-agent-pack`; manifest `owner.id` and
  `canonical_repository` point at the new repository; the copyright line of the pack's own MIT licence names "WAVE
  agent pack contributors"; Deep Research's provenance reads "authored for this collection". The two skills already had
  neutral names (`deep-research`, `audit-codex-storage`), so no skill was renamed. The third-party notices (daymade,
  Weizhena, MIT) are unchanged apart from that one provenance sentence. Package versions were raised (deep-research
  0.2.0 → 0.2.1, audit-codex-storage 0.1.0 → 0.1.1) because package content changed and the owner's installer refuses
  a changed package at the same version. Git history was not rewritten.
- **Evidence**: `git grep -n -i -w` for the former brand returns 0 lines; both verifiers `PASS`; both receipts
  regenerated on 2026-10-11 and re-audited `PASS` (package and publication).
- **Reversal**: new entry; restoring the old name would also need the old repository name on GitHub.

## 2026-08-18 · Publish Audit Codex Storage 0.1.0 (94fe09e)
- **Context**: repeated audits of oversized Codex storage needed a safe, reusable procedure.
- **Decision**: a read-only helper that always reports zero reclaimable bytes; mutation only after explicit approval of
  exact action IDs. The verifier forbids file-removing calls in the helper (WAP-VER-006).
- **Evidence**: `skills/audit-codex-storage/evals/verify.mjs`.
- **Reversal**: new entry.

## 2026-08-12 · Verify every package in CI (6bcb776)
- **Context**: local verifiers only protect a package when someone runs them.
- **Decision**: a GitHub workflow runs every `skills/*/evals/verify.mjs` and fails when none exists (WAP-VER-005).
- **Evidence**: `.github/workflows/verify.yml`.
- **Reversal**: new entry.

## 2026-08-11 · One public collection, one boundary; packages split out only with reason (96cc5d9)
- **Context**: first public skill (Deep Research 0.1.0).
- **Decision**: one repository for skills that share one trust, licensing and release boundary; a package moves out
  only when it gains distinct maintainers, security policy, runtime, release cadence or contribution workflow. Each
  package carries a hash-bound verification receipt.
- **Evidence**: README "Publication policy".
- **Reversal**: new entry.
