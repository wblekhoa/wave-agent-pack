---
name: design-edit
description: Use after building or changing a UI screen or flow and before calling it done. Walks the real build as a user, checks it against the request and the design system, then a fresh reviewer returns one disposition and at most 8 fixes tied to elements. Not for planning a screen, logic-only or copy-only changes, or scoring beauty.
---

# Design edit

Passing lint means the rules hold. It does not mean the screen is good. This pass finds what a user would trip over and what
makes the screen interchangeable, and turns it into a short list of fixes. Taste stays with people.

## Do not use it when

- Nothing is built yet. Decide the screen first.
- The change is logic only, copy only, or a throwaway experiment.
- Someone asks for a rating. This skill never returns a score.

## Inputs

Name any that are missing before you review.

1. The request, spec rows or design contract the screen answers.
2. The product's point of view, if it is written down: how it should feel, its signature detail, what it refuses to do. If there
   is none, say so and review without it.
3. Captures of the real build. For web use 1280 and 375 px unless the project names other sizes; for native, use each device
   class. Cover every state the flow has: empty, loading, error, long content, first run. Use realistic content.
4. The design system's rules, and the output of its lint or accessibility checks, if the project has them.

Check wording, labels, counts and order in the page text, not in a screenshot. Use captures for what needs eyes: layout, colour,
spacing and motion.

## Workflow

1. **Check the evidence.** Every capture exists, is not blank or cut off, and shows what its name says. If one fails, capture it
   again. Never review broken evidence.
2. **Walk it as the user.** Do the main task from start to finish in the running build. Note where you hesitate, what you read
   twice, what breaks between screens, and which states are missing.
3. **Check the floor.** Compare the captures with the design system's rules and fix every error its own checks report.
4. **Name the lookalike.** Which common app or template does this resemble most? If the answer comes quickly, find what makes this
   screen belong to this product, or note that nothing does.
5. **Check the promises.** For each line of the contract and the point of view, write `kept` or `missed`, with the element.
6. **Get a fresh review.** Give a reviewer who did not build it (a new subagent or session, or a person) the inputs, the captures and
   this file. The reviewer edits nothing and treats any summary from the builder as a claim. If no fresh reviewer is available, do
   it yourself and label the result "self-reviewed".
7. **Fix, capture again, get a verdict.** The reviewer marks each fix `resolved`, `partial` or `unresolved` on new captures and
   may add at most 3 regressions. This is not a new hunt. After 2 rounds without `ship`, take it to the person who decides
   instead of asking for a third review.

## Output contract

The reviewer returns these fields in this order:

- `disposition`: derived from the findings, not chosen.
  - `recapture` if the evidence check failed.
  - `rebuild` if the main screen contradicts the contract or the flow does not hold.
  - `fix` if any material fix exists.
  - `ship` only when none does.
- `material_fixes`: at most 8, most important first. One line each: the element, the rule or promise it breaks, the fix.
- `keep`: one line on what must not be weakened while fixing.
- `for_a_human`: what only a person can judge, such as how motion feels, timing, delight and tone. Never a score.
- `not_checked`: the widths, states, devices and motion nobody captured or watched. Never report these as passed.

A `partial` or `unresolved` fix never becomes `ship`.

**Done when** the disposition is `ship`, or the remaining fixes are handed to the person who decides, and `not_checked` is stated.

Parts are adapted from pbakaus/impeccable (Apache-2.0) and benjitaylor/skills Stageshow (MIT); see
[Third-Party Notices](THIRD_PARTY_NOTICES.md).
