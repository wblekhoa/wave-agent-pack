# Design Edit

Reviews a built screen or flow like a user would, then returns what has to change: one concrete fix per problem. It never
returns a score.

Not for: planning a screen, logic-only or copy-only changes, or scoring beauty.

## Example

```text
The unpaid invoices screen is built. Use design-edit on it before we call it done.
```

The kind of answer to expect (illustrative, invented product, shortened):

```text
Not done yet: 3 things have to change.
1. "Remind" button: it is disabled with no reason when the client has no email. Show "Add an email to remind them" with a
   link to the client.
2. List at 375 px: days overdue is hidden, but the spec keeps it. Show it and drop the issue date.
3. Empty state: reads "No data". Write "Nobody owes you anything" and show the last paid invoice.
Could be better: right-align the amounts.
Not checked: 40 rows, keyboard focus after sending.
```

## Install

From the folder that holds your clone of this collection, copy the package into your project:

```sh
mkdir -p .claude/skills
cp -R wave-agent-pack/skills/design-edit .claude/skills/
```

Codex and Gemini CLI read `.agents/skills/` instead of `.claude/skills/`. Do not copy over an existing skill with the same
name unless you know who owns it and how to restore it.

## Personalize

Keep the package as it is and put these in your project's own instructions, or in a fork you own: your design system's
checks, supported sizes, and who reviews when no fresh agent is available.

## Verify

```sh
node evals/verify.mjs
```

It checks that the skill still contains its rules and that its 20 trigger cases and 8 report cases are well formed. It does not prove that an
agent follows them. Start a fresh session, then try one request that should trigger the skill and one that should not.

## License

MIT, with parts adapted from an Apache-2.0 project and an MIT project. See [LICENSE](LICENSE) and [Third-Party Notices](THIRD_PARTY_NOTICES.md).
