# Handoff

Writes one document that lets the next session, or the next person, continue without this conversation. It gathers the
state from commands, never from memory.

Not for: finished work, continuing from someone else's handoff, or saving lessons for later.

## Example

```text
I have to stop here. Use handoff so tomorrow's session can continue.
```

The kind of answer to expect (illustrative, invented product, shortened):

```text
Next action: run `npm test -- cart` in ../shop-cart, then fix the rounding case it reports

Verified: cart totals (npm test, 42 passed, commit 91c0a2e)
Not verified: tax for mixed baskets, written but never run
Failed: rounding each line first. Totals drift by a cent above 3 lines; round once, at the end
State: branch cart-totals, 2 commits not pushed. docs/prices.md was changed by someone else, leave it
Waiting for a person: whether shipping is taxed. Do not settle this alone
```

## Install

From the folder that holds your clone of this collection, copy the package into your project:

```sh
mkdir -p .claude/skills
cp -R wave-agent-pack/skills/handoff .claude/skills/
```

Codex and Gemini CLI read `.agents/skills/` instead of `.claude/skills/`. Do not copy over an existing skill with the same
name unless you know who owns it and how to restore it.

## Personalize

Keep the package as it is and put these in your project's own instructions, or in a fork you own: where handoffs are
saved, extra state to collect and what must be redacted.

## Verify

```sh
node evals/verify.mjs
```

It checks that the skill still contains its rules and that its 20 trigger cases and 8 report cases are well formed. It does not prove that an
agent follows them. Start a fresh session, then try one request that should trigger the skill and one that should not.

## License

[MIT](LICENSE).
