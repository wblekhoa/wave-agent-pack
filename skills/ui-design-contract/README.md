# UI Design Contract

Writes a short contract for each screen before any layout, so the build is judged against named decisions and not
against taste after the fact.

Not for: a screen that is already built, a marketing page, or a choice of token or component.

## Example

```text
Use ui-design-contract for the unpaid invoices screen before you write any layout code.
```

The kind of answer to expect (illustrative, invented product, shortened):

```text
## Design contract: Unpaid invoices
User and job: a freelancer finds who to remind today
First-read object: the oldest unpaid invoice, with its days overdue
Primary action: send a reminder
Density: compact, because the job is comparing 10 to 40 rows
Responsive priority: client, amount and days overdue stay; issue date moves into the row's detail
Forbidden defaults: four equal stat cards above the list; a chart with no decision behind it
Finish evidence: 1280 and 375 px; empty, loading, error, 40 rows, long client name, keyboard focus

Assumed: "10 to 40 rows", to be confirmed by the product owner
```

A complete block is in [references/example-contract.md](references/example-contract.md).

## Install

From the folder that holds your clone of this collection, copy the package into your project:

```sh
mkdir -p .claude/skills
cp -R wave-agent-pack/skills/ui-design-contract .claude/skills/
```

Codex and Gemini CLI read `.agents/skills/` instead of `.claude/skills/`. Do not copy over an existing skill with the same
name unless you know who owns it and how to restore it.

## Personalize

Keep the package as it is and put these in your project's own instructions, or in a fork you own: your design system,
your list of patterns to avoid, and the sizes you support.

## Verify

```sh
node evals/verify.mjs
```

It checks that the skill still contains its rules and that its 20 trigger cases and 8 report cases are well formed. It does not prove that an
agent follows them. Start a fresh session, then try one request that should trigger the skill and one that should not.

## License

[MIT](LICENSE). Parts are adapted from an MIT-licensed project; see [Third-Party Notices](THIRD_PARTY_NOTICES.md).
