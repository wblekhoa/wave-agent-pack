# In Your Own Words

Before the work starts, or in the middle of it, the agent tells you what it understood: what the product is for, what you want
and why, what it will leave alone, and where it may be wrong. Then it stops, so you can correct it while that is still cheap.

Extended from the skill of the same name by [Lauren Tan (poteto)](https://github.com/poteto).

Not for: status updates, summaries of a document, or a round of questions (that is the `owner-elicitation` skill).

## Example

```text
Add an export to the invoices page. The accountant keeps asking me for numbers.
But first, in your own words.
```

The kind of answer to expect (illustrative, invented product, shortened):

```text
What this is for: it lets people who work alone send invoices without learning bookkeeping.
What you want: to stop being the messenger. Every month your accountant asks and you copy numbers by hand.
  The export matters only if the accountant can use it without asking you again.
What I will leave alone: how invoices look and are numbered. I will not decide who else may see the numbers.
Where I may be wrong:
- I assume once a month is enough, because you mentioned no other rhythm
- I assume a spreadsheet file, not access for the accountant

I'll wait for your corrections.
```

## Install

From the folder that holds your clone of this collection, copy the package into your project:

```sh
mkdir -p .claude/skills
cp -R wave-agent-pack/skills/in-your-own-words .claude/skills/
```

Codex and Gemini CLI read `.agents/skills/` instead of `.claude/skills/`. Do not copy over an existing skill with the same
name unless you know who owns it and how to restore it.

## Personalize

Keep the package as it is and put these in your project's own instructions, or in a fork you own: where your
goal document is, the language to answer in, and when you want to hear the task back without asking.

## Verify

```sh
node evals/verify.mjs
```

It checks that the skill still contains its rules and that its 20 trigger cases and 8 report cases are well formed. It does not prove that an
agent follows them. Start a fresh session, then try one request that should trigger the skill and one that should not.

## License

[MIT](LICENSE). The idea and the name come from [Lauren Tan (poteto)](https://github.com/poteto), whose skill of the same name is part of
Cursor's `pstack` plugin, also MIT. The original is a single instruction and may be all you need; what this version adds is listed in
[Third-Party Notices](THIRD_PARTY_NOTICES.md).
