# Learn

Teaches you a concept from the work you just did, or any topic you name. It explains one small piece at a time, asks one question
at a time, and calls a concept learned only when you answer correctly. It can keep a short list for spaced review.

Not for: quick facts, writing documentation, or explaining a change in the middle of the work.

## Example

```text
It works now, but teach me how caching works. Then quiz me.
```

The kind of answer to expect (illustrative, invented product, shortened):

```text
Agent: First, in a sentence or two: what do you think a cache does?

You: it makes pages load faster?

Agent: Right about the effect. What is missing is how: a cache keeps a copy, so the next read is fast. The copy does
  not know that the original changed.
  In your shop, the price page read a copy made before you saved the new price.
  It is like a printed menu: the kitchen can change the price, the paper cannot.
  "Next" for the next piece, or ask me anything.

You: no questions, quiz me

Agent: You save a new price, and the cache keeps copies for 10 minutes. What does a visitor see right after, and why?

You: the old one, because the copy is still there

Agent: Correct: you said that the copy outlives the change, and that is the point. Passed.
  To read: src/prices/cache.js, where the 10 minutes are set.
  Do you want a review list? I would keep it in learning/review.md and ask you again tomorrow.
```

## Install

From the folder that holds your clone of this collection, copy the package into your project:

```sh
mkdir -p .claude/skills
cp -R wave-agent-pack/skills/learn .claude/skills/
```

Codex and Gemini CLI read `.agents/skills/` instead of `.claude/skills/`. Do not copy over an existing skill with the same
name unless you know who owns it and how to restore it.

## Personalize

Keep the package as it is and put these in your project's own instructions, or in a fork you own: what you
already know well, so comparisons fit you, the language you want to learn in, and where the review list is kept.

## Verify

```sh
node evals/verify.mjs
```

It checks that the skill still contains its rules and that its 20 trigger cases and 8 report cases are well formed. It does not prove that an
agent follows them. Start a fresh session, then try one request that should trigger the skill and one that should not.

## License

[MIT](LICENSE). The sources that informed it are in [Third-Party Notices](THIRD_PARTY_NOTICES.md).
