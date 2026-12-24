# Reality Check

The last check before a release. It starts from `needs-work` and moves only on evidence captured from the exact build
that is going out.

Not for: reviewing a diff, judging one screen, scoring quality, or doing the release itself.

## Example

```text
We want to ship 1.4 today. Use reality-check on the commit we are about to tag.
```

The kind of answer to expect (illustrative, invented product, shortened):

```text
build: 4be21c7
disposition: needs-work
promise: 6/8
- "Reminders respect quiet hours": missing, no test and no capture
- "Export opens in a spreadsheet": unknown, the export was never opened
automatic_fails:
- "Reminders respect quiet hours" has no evidence
- "Export opens in a spreadsheet" is unknown, and unknown is never a pass
- Release notes say "works offline"; nothing in this build shows it
- The earlier finding "Back loses the draft" is still present, see captures/draft-after-back.png
required_fixes: 1. keep the draft on Back. 2. prove or remove "works offline". 3. test quiet hours.
  4. open the export in a spreadsheet
not_checked: tablets
for_a_human: whether the new sound is pleasant
```

## Install

From the folder that holds your clone of this collection, copy the package into your project:

```sh
mkdir -p .claude/skills
cp -R wave-agent-pack/skills/reality-check .claude/skills/
```

Codex and Gemini CLI read `.agents/skills/` instead of `.claude/skills/`. Do not copy over an existing skill with the same
name unless you know who owns it and how to restore it.

## Personalize

Keep the package as it is and put these in your project's own instructions, or in a fork you own: your release command,
main journeys, supported devices and who decides on a release.

## Verify

```sh
node evals/verify.mjs
```

It checks that the skill still contains its rules and that its 20 trigger cases and 8 report cases are well formed. It does not prove that an
agent follows them. Start a fresh session, then try one request that should trigger the skill and one that should not.

## License

[MIT](LICENSE). Parts are adapted from an MIT-licensed project; see [Third-Party Notices](THIRD_PARTY_NOTICES.md).
