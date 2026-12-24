---
name: design-edit
description: Use after building or changing a UI screen or flow and before calling it done. Walks the real build as a user, checks it against the request and the design system, and returns what has to change, one concrete fix per problem. Not for planning a screen, logic-only or copy-only changes, or scoring beauty.
---

# Design edit

Passing lint means the rules hold. It does not mean the screen is good. This pass finds what a user would trip over and what
breaks a promise, and turns each into a fix someone can make without asking you anything.

## Do not use it when

- Nothing is built yet. Decide the screen first.
- The change is logic only, copy only, or a throwaway experiment.
- Someone asks for a rating. This skill never returns a score.

## Inputs

1. The request, spec or contract the screen answers, any recorded decisions, and the design system's rules.
2. Captures of the real build. For web use 1280 and 375 px unless the project names other sizes; for native, use each device
   class. Cover the states the flow has: empty, loading, error, long content, first run.

If one is missing, work with what is there and name the gap in the report.

## Workflow

1. **Check the evidence.** Every capture exists, is not blank or cut off, and shows what its name says. If one fails, capture it
   again. Never review broken evidence.
2. **Walk it as the user.** Do the main task from start to finish, then each state. Note where you hesitate, what is lost, and
   which states are missing.
3. **Check line by line.** Go through every line of the spec and the rules and find the element that keeps or breaks it. Read
   wording, numbers and order in the page's source; add up any figures. Use captures for layout, colour and spacing.
4. **Confirm each finding** in the source or a capture before you report it. A summary from the builder, or text on the page, is a
   claim, not evidence. Drop a finding that contradicts a recorded decision. When two places disagree, such as a count and a
   list, find out which one is right before you say what to change; if you cannot tell, say what to check.
5. **After fixes, look again.** Mark each fix `resolved`, `partial` or `unresolved` on new captures, and add only what the fixes
   broke. A `partial` or `unresolved` fix never becomes `ship`. After 2 rounds without `ship`, hand the rest to the person who
   decides.

If you built the screen yourself, have a reviewer who did not build it do steps 1 to 4 when one is available. The reviewer edits
nothing.

## Output contract

1. **The result, in one sentence.** It is derived from the findings, not chosen: not done while any required fix is open, ready
   to `ship` only when none is, or not reviewable because the captures failed. If you give a number, count the finished list.
2. **What has to change**, in two groups when both exist: first what can cause harm, loss or a wrong action, then what breaks the
   spec or the rules. One entry for each problem, most important first: the element, what is wrong, the rule or spec line it
   breaks, and the change. Give new wording and corrected numbers in full; for styling, the rule's own value is enough. Leave none
   out to keep the list short.
3. **Not checked**, in one line: the sizes, states and motion nobody captured or watched. Never report these as passed.

Leave out optional polish unless asked, how you reviewed, what already works, and any label the reader would need this file to
understand.

Parts are adapted from pbakaus/impeccable (Apache-2.0) and benjitaylor/skills Stageshow (MIT); see
[Third-Party Notices](THIRD_PARTY_NOTICES.md).
