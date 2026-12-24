# UX Architecture

Decides which screens exist, how they are grouped and how a person moves between them, before anyone designs a single
screen.

Not for: one screen, a marketing page, a game, code structure, or colours and components.

## Example

```text
We are adding invoices, clients and reports to our time tracker. Use ux-architecture to plan the
screens and navigation before we design anything.
```

The kind of answer to expect (illustrative, invented product, shortened):

```text
## Information architecture

Jobs
- Freelancer, sends an invoice for tracked hours (spec, section 2)
- Freelancer, checks who has not paid (assumed)

| screen        | job              | parent  | reached from        |
|---------------|------------------|---------|---------------------|
| Invoices      | check who owes   | primary | navigation          |
| Invoice       | send an invoice  | Invoices| Invoices, Client    |
| Client        | both             | Clients | Clients, Invoice    |

Navigation: Timer, Invoices, Clients, Reports (4 sections; tab bar at the narrowest size)
Longest path: 4 steps, Timer to a sent invoice
Cut: "Dashboard" served no job. Still assumed: 1 job
```

## Install

From the folder that holds your clone of this collection, copy the package into your project:

```sh
mkdir -p .claude/skills
cp -R wave-agent-pack/skills/ux-architecture .claude/skills/
```

Codex and Gemini CLI read `.agents/skills/` instead of `.claude/skills/`. Do not copy over an existing skill with the same
name unless you know who owns it and how to restore it.

## Personalize

Keep the package as it is and put these in your project's own instructions, or in a fork you own: your platform's
navigation conventions, supported sizes and any step limit.

## Verify

```sh
node evals/verify.mjs
```

It checks that the skill still contains its rules and that its 20 trigger cases and 8 report cases are well formed. It does not prove that an
agent follows them. Start a fresh session, then try one request that should trigger the skill and one that should not.

## License

[MIT](LICENSE). Parts are adapted from an MIT-licensed project; see [Third-Party Notices](THIRD_PARTY_NOTICES.md).
