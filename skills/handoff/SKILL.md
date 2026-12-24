---
name: handoff
description: Use only when the user explicitly asks to hand the current work to another session, agent, device or person, for example "write a handoff" or "prepare context for the next session". Gathers real state from commands, then writes one document a reader with no chat history can act on. Not for finished work, status updates, resuming from someone else's handoff, or on a guess that the session is ending.
---

# Handoff

Write one document that lets a reader who never saw this conversation take the next action correctly, and stops them from
repeating what already failed.

Run it only on request. An unrequested handoff interrupts the work it is meant to protect.

## 1. Gather the state

Do not write from memory; that is where handoffs go wrong. In every repository and worktree touched during the session, run:

```sh
git status --short --branch
git log --oneline -5
git log '@{u}..HEAD' --oneline
git worktree list
```

- If `@{u}` fails, the branch has no upstream. Report "local-only branch", not "clean".
- If the folder is not a git repository, write "not version-controlled, state is the folder as of <time>".
- If something was deployed or published, read back what is live from the platform, compare it with the latest push, and note
  the rollback command. Committed is not pushed, and pushed is not deployed.
- If the project keeps a plan, task list or session notes, read the active one and point to it instead of copying it.
- If there are changes that this session did not make, name them as someone else's, so nobody commits them by accident.

These commands only read. Do not commit, push, stash or clean up as part of a handoff.

## 2. Match the length to the work

| Session | Write |
|---|---|
| A few turns | Goal, state, next step, files to read |
| A normal task | The full structure below |
| Long, or following a plan | The full structure, plus the plan file and its current phase |

## 3. Structure

1. **Goal:** the original request, and how the scope changed.
2. **Progress**
   - Verified: each item with its evidence (command and result, test name, commit).
   - Not verified: each item with the reason.
   - Failed: what was tried, why it did not work, and what that rules out.
   - Decisions: what was chosen, and what was rejected and why.
3. **State:** for each repository, the branch, upstream, uncommitted files and whose they are, unpushed commits, and what is live.
   Add anything temporary this session created and whether it can be removed.
4. **Forward**
   - Holds: decisions that belong to the user. The next session must not settle these alone.
   - Open items, each with what would reopen it, and the remaining risks.
   - Reading order: the files to open first.
   - Next step: one sentence that can be acted on immediately.
5. **Freshness:** when it was written, and which change would make it out of date.

Leave out sections that have nothing in them. Leave out the back-and-forth of the chat.

## 4. Hard gates

- **No evidence, not verified.** "Looks right" goes under "Not verified".
- **A failed attempt without its reason is useless.** "The cache did not help, because the slow part is the network call" saves
  the next session an hour. "We tried caching" does not.
- **No secrets.** Never include keys, tokens, passwords, connection strings or personal data. Point to the place instead: "the
  key is in `.env` as `PAYMENTS_KEY`". Handoffs get pasted into other tools.
- **Temporary paths are not state.** A scratch folder may be gone when this is read. Give the steps to recreate the content.
- **A request to write a handoff is not approval for anything in it.** Holds stay holds.

## 5. Cold-read test

Read the draft as someone who has only this document, and fix or delete each line that fails:

- Every path exists, and every command can be run as written.
- Nothing points back into the chat ("as discussed", "the file I mentioned").
- Every "verified" has evidence beside it.
- The next step is one sentence, and it does not depend on an unanswered hold.

## Output contract

Print the handoff itself, starting with its heading, with no introduction and no closing remarks. Use the language of the
conversation; keep code, paths and commands as they are.

Save it to a file only when the user asks. Use the project's existing handoff or notes folder; if there is none, ask where.
