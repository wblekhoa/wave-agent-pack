# Reflect

Looks back at a session, keeps the few lessons that will change what happens next time, and shows you the exact text before
anything is saved. A mistake that a machine can catch becomes a proposed check instead of a reminder.

Not for: passing on unfinished work (that is the `handoff` skill), changelogs, or code review.

## Example

```text
We're done with the importer. Reflect on this session and save what's worth keeping.
```

The kind of answer to expect (illustrative, invented product, shortened):

```text
Kept: 2
1. update - docs/lessons.md
   [importer] When reading dates from a file: parse them as UTC. Because the server runs in another time zone.
   Seen: 2026-03-04, commit 5be01d7.
   from: you corrected the shifted dates twice
2. new - docs/lessons.md
   [importer] When a file has more than 50,000 rows: read it in parts. Because loading it whole ran out of memory.
   Seen: 2026-03-04, npm run import -- big.csv
   from: the first version crashed on the large file
Proposed checks and instructions: tests/importer.test.js, a test that imports one row at 23:30, so shifted dates
  fail before release
Dropped: the renamed variable (visible in the code), the network timeout (happened once)
Not covered: none

Save these two? The test is a separate question.
```

## Install

From the folder that holds your clone of this collection, copy the package into your project:

```sh
mkdir -p .claude/skills
cp -R wave-agent-pack/skills/reflect .claude/skills/
```

Codex and Gemini CLI read `.agents/skills/` instead of `.claude/skills/`. Do not copy over an existing skill with the same
name unless you know who owns it and how to restore it.

## Personalize

Keep the package as it is and put these in your project's own instructions, or in a fork you own: where lessons
are kept, the subjects you sort them by, and which kinds of lesson may be saved without asking.

## Verify

```sh
node evals/verify.mjs
```

It checks that the skill still contains its rules and that its 20 trigger cases and 8 report cases are well formed. It does not prove that an
agent follows them. Start a fresh session, then try one request that should trigger the skill and one that should not.

## License

[MIT](LICENSE).
