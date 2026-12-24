# Owner Elicitation

Turns a vague or large request into decisions first: rounds of questions with real options, recorded in the owner's
words, before anything is built.

Not for: small or reversible work, answers that are already written down, or facts you can look up.

## Example

```text
I want some kind of loyalty thing for my coffee shop app. Use owner-elicitation before you build
anything.
```

The kind of answer to expect (illustrative, invented product, shortened):

```text
Decided already: the app is iPhone only (from your first message)

1. What should bring people back? (pick any)
   a. A stamp card: the tenth coffee is free (recommended). Risk: rewards people who would come anyway
   b. A weekly drink only members see. Risk: needs a new idea every week
   c. Order ahead and skip the queue. Risk: the counter has to keep up
   d. New: regulars name a drink on the board. Risk: hard to measure
   e. Something else
2. How much may free coffee cost you each month? (pick one; say if picking is also the go-ahead to spend it)
   a. Up to $50 (recommended for the first month). Risk: may be too small to notice
   b. Up to $200. Risk: spent before you know that it works
   c. Nothing yet: test with ten regulars first. Risk: slower to learn from
   d. Something else
3. What did I not ask about that matters to you?
```

A longer form and the record template are in [references/form-and-record.md](references/form-and-record.md).

## Install

From the folder that holds your clone of this collection, copy the package into your project:

```sh
mkdir -p .claude/skills
cp -R wave-agent-pack/skills/owner-elicitation .claude/skills/
```

Codex and Gemini CLI read `.agents/skills/` instead of `.claude/skills/`. Do not copy over an existing skill with the same
name unless you know who owns it and how to restore it.

## Personalize

Keep the package as it is and put these in your project's own instructions, or in a fork you own: where decisions are
recorded, which question tool to use and who owns which kind of decision.

## Verify

```sh
node evals/verify.mjs
```

It checks that the skill still contains its rules and that its 20 trigger cases and 8 report cases are well formed. It does not prove that an
agent follows them. Start a fresh session, then try one request that should trigger the skill and one that should not.

## License

[MIT](LICENSE).
