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

Decisions
- The client's email lives on the client. Invoices read it, because the two lists disagreed last month.
- No "Dashboard": it served no job.

| item         | home   | who changes it | shown also in | rule                 |
|--------------|--------|----------------|---------------|----------------------|
| client email | Client | freelancer     | Invoice       | needed before "Send" |

| screen   | what the person does there | reached from    | first thing on it |
|----------|----------------------------|-----------------|-------------------|
| Invoices | sees who owes money        | navigation      | oldest unpaid     |
| Invoice  | sends it                   | Invoices, Client| amount and client |

Navigation: Timer, Invoices, Clients, Reports. Tab bar at the narrowest size
Sending fails: the invoice stays a draft, with "Try again" on it
Open: do clients want to pay from their own page? Default: a link in the invoice email, no account (assumed)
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
