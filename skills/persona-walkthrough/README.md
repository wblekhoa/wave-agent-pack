# Persona Walkthrough

Walks a landing page, portfolio or app home as one named visitor and reports where that visitor almost left. The result
is a simulation, not user data.

Not for: internal tools, task flows inside a product, or evidence of what real users do.

## Example

```text
Use persona-walkthrough on our landing page as a freelancer who came from a friend's link, on a
phone, between two meetings.
```

The kind of answer to expect (illustrative, invented product, shortened):

```text
Persona: freelancer, phone, 2 minutes. Unknown: which tool they use today
Five-second test
- What is this? Yes, "invoices from tracked hours"
- Is it for me? Partly, the picture shows a team of ten
- What do I do next? Yes, "Try it"
Almost left: fold 3, the price appears with no word on what is free
Most engaged: fold 2, a timer turning into an invoice
Fixes: 1. fold 1, show one person's week instead of the team. 2. fold 3, state the free limit first
Dropped: "add testimonials". The product has none, and proof is never invented

This is a simulation of one persona, a hypothesis to check against real visits, not data.
```

## Install

From the folder that holds your clone of this collection, copy the package into your project:

```sh
mkdir -p .claude/skills
cp -R wave-agent-pack/skills/persona-walkthrough .claude/skills/
```

Codex and Gemini CLI read `.agents/skills/` instead of `.claude/skills/`. Do not copy over an existing skill with the same
name unless you know who owns it and how to restore it.

## Personalize

Keep the package as it is and put these in your project's own instructions, or in a fork you own: your written audience
notes, the languages you ship and the devices your visitors use.

## Verify

```sh
node evals/verify.mjs
```

It checks that the skill still contains its rules and that its 20 trigger cases and 8 report cases are well formed. It does not prove that an
agent follows them. Start a fresh session, then try one request that should trigger the skill and one that should not.

## License

[MIT](LICENSE). Parts are adapted from an MIT-licensed project; see [Third-Party Notices](THIRD_PARTY_NOTICES.md).
