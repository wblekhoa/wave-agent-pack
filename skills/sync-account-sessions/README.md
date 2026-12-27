# Sync Account Sessions

You use two Claude accounts of your own on one Mac. After switching, the Code sessions of the other account are gone from the sidebar.
This skill copies their records across, so you can open them again. If the other account has used the Code tab on this
Mac before, run it before you switch: the sessions are there when you sign in, without restarting the app.

**Read this first**

- It is not made or supported by Anthropic. It works on files whose format is not documented and can change with any app update. The
  script checks the format and stops when it does not recognize it.
- The app has its own **Find missing sessions** in the Code session list, made for sessions that got lost. On the one Mac we looked at, the
  app's log showed it passing over most sessions of another account as not lost. Try it when this skill does not help.
- Use it only between accounts that are yours. The records hold session titles, folder paths, permission settings and connector
  settings. Do not copy them into or out of an account that an employer manages.
- It is not a way around usage limits. Your agreement with Anthropic applies to each account.

It does not cover other computers, cloud sessions, claude.ai chats, Claude Code in the terminal, Windows or Linux.

## Example

Before you switch, type this in a Code session (in Claude Code; in other agents, ask for the skill by name):

```text
/sync-account-sessions prepare
```

After you signed in to the other account:

```text
/sync-account-sessions
```

That is all you type. The first time, it asks one question: are both accounts yours, and may it copy, tell running sessions to wrap up and
continue the ones that were cut off. After that it runs to the end and reports once. Undoing the copy takes that yes back.

With three or more accounts it uses all the ones you agreed to, so a session can reach each of them. It names an account you have not
agreed to and leaves it alone until you say yes.

`prepare` ends with one line per account, checked on disk after the copy:

```text
READY: 11 of 12 open sessions will show in 9f8e7d6c-demo/studio
  will not show  Old import script: its transcript is gone, so it could not open
```

If it says `NOT READY`, wait before you switch. You still sign out and in yourself, and if you did not prepare, you quit and reopen the app
and type it once more.

Real output of the preview on made-up demo data:

```text
From 1a2b3c4d-demo/personal
To   9f8e7d6c-demo/studio  (signed in)

  + 2026-12-20 16:40  Fix the checkout form
  + 2026-12-19 09:05  Plan the spring release
  skipped  Old import script: its transcript is gone, so it could not open

2 to add, 0 to update, 0 to archive or reopen, 1 skipped, 1 scheduled runs left out (--include-scheduled)
Preview only. Add --apply to copy.
```

## What it does to your files

- The script writes in `~/Library/Application Support/Claude`: session records, the app's list of archived sessions
  (`archived-sessions.idx`, kept in step with them) and the backups. It also keeps a cache and a lock file in `~/Library/Caches`.
  Nothing leaves your Mac.
- Never writes to your conversations in `~/.claude/projects`.
- Copies nothing without `--apply`. The short commands `--bring-back` and `--prepare` copy only between accounts you
  agreed to, pair by pair. That answer is saved in `~/.claude/sync-account-sessions.json`, and undoing a copy or
  deleting that file takes it back. Before it replaces a record it saves the old one in a backup folder next to the originals, readable
  only by you.
- Never replaces a record of the signed-in account. The app holds those in memory. It checks again right before each write, and a
  record that changed since the preview was made stays as it is.
- Never brings back a session you deleted in the target account.
- Moves things to the Trash instead of deleting them, and only for `--undo` and `--old-backups`.

## Install

From the folder that holds your clone of this collection, copy the package into your project:

```sh
mkdir -p .claude/skills
cp -R wave-agent-pack/skills/sync-account-sessions .claude/skills/
```

Codex and Gemini CLI read `.agents/skills/` instead of `.claude/skills/`. Do not copy over an existing skill with the same
name unless you know who owns it and how to restore it.

It needs Python 3.9 or newer and nothing else. You can also use the script without an AI, for example when your usage has run out
and you still want your sessions in the other account:

```sh
python3 scripts/sync_sessions.py --help
python3 scripts/sync_sessions.py --prepare --apply
```

This copies the records only. Nobody asks the running sessions to wrap up or writes down where each one stopped.

## Personalize

Keep `scripts/session_core.py` as it is and write your own command on top of it, the way `sync_sessions.py` does. The core holds the
rules and prints nothing, so updating it stays one file to replace.

## Verify

```sh
node evals/verify.mjs
```

It checks that the skill still contains its rules, that its 20 trigger cases and 10 report cases are well formed, and runs the unit tests
on a throwaway home folder. It does not prove that your app version shows the copied sessions: open one to see.

## License

[MIT](LICENSE).
