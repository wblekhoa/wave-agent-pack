# Design Edit

Reviews a built screen or flow like a user would, then returns one derived disposition and at most 8 fixes tied to
elements. It never returns a score.

Not for: planning a screen, logic-only or copy-only changes, or scoring beauty.

## Example

```text
The unpaid invoices screen is built. Use design-edit on it before we call it done.
```

The kind of answer to expect (illustrative, invented product, shortened):

```text
disposition: fix
material_fixes:
1. Row "Remind" button: disabled with no reason shown when the client has no email. Say why, link to the client.
2. List at 375 px: days overdue is hidden, but the contract keeps it. Keep it, drop the issue date.
3. Empty state: reads "No data". Say that nobody owes anything and show the last paid invoice.
keep: the oldest invoice is the first thing the eye finds; do not add cards above it
for_a_human: whether the reminder confirmation feels too formal
not_checked: 40 rows, keyboard focus after sending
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
