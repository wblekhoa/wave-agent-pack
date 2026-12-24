---
name: ui-design-contract
description: Use before building or redesigning a product screen or flow. Writes a short contract per screen (user and job, first-read object, primary action, density, hierarchy, forbidden defaults, finish evidence) so the build is judged against named decisions, not taste after the fact. Not for reviewing a built screen, marketing pages, copy-only or logic-only changes, or choosing tokens and components.
---

# UI design contract

Most generic screens were never decided; they were filled in. By the time a review says so, the layout is already paid for.
This skill writes down, before any layout, what makes this screen belong to this product.

## Do not use it when

- The screen is already built and needs a verdict. Review it instead.
- The page is a landing page, portfolio or campaign.
- The change is copy only, logic only, one small element, or a throwaway experiment.
- The question is which token or component to use. The design system decides that.

## Inputs

Name any that are missing. Never fill one with a guess.

1. The request or spec rows this screen answers.
2. Who the product is for, what it promises them, and any written point of view on how it should feel.
3. The running screen, if one exists. A redesign starts from what the screen does today.
4. The project's design system and its list of patterns to avoid, if it has them.

## Workflow

1. **Write the product lens.** One paragraph that answers: Who uses this screen, and what are they trying to finish? Which object,
   status or decision must they understand first? What happens every day, and what is rare but risky? Which framework,
   components and size limits already exist? Give each answer a source or mark it `(assumed)`. If the answers point to a choice
   of taste or direction, ask the person who owns it.
2. **Collect 3 to 5 references.** Skip this when the existing layout stays, and say so. Use real screens from adjacent products,
   not concept shots. Write each as `pattern → job it serves → lesson for this screen`. Take the pattern, never the look. A
   popular reference is not proof that a choice is right.
3. **Fill in the contract**, one block per screen, using the template below. Do this before any layout code.
4. **Test each line** against the table below. Rewrite the lines that fail.
5. **Build against it.** If a line has to change during the build, change the contract first and write down why. After the build,
   give the whole block to whoever reviews the screen.

## Template

```markdown
## Design contract: <screen>
**User and job:** <who completes what>
**First-read object:** <the one thing the eye must find first>
**Primary action:** <one observable action>
**Density:** <compact, balanced or spacious, and why this job needs it>
**Hierarchy:** <headline → key signal → controls → supporting information>
**Interaction model:** <table, canvas, editor, timeline, feed, form>
**Responsive priority:** <what stays, collapses or moves at the narrowest supported size>
**References:** <pattern → lesson, or "none: layout kept">
**Forbidden defaults:** <the generic patterns most likely to appear here>
**Finish evidence:** <captures, states, sizes and tests that will prove it is done>
```

A filled-in example is in [references/example-contract.md](references/example-contract.md).

## Line tests

| Line | Fails when |
|---|---|
| First-read object | It says "the dashboard" or "the hero". Put another product's name in: if the line still reads true, it is not specific yet. |
| Primary action | There are two equal actions. The job is not decided; go back to step 1. |
| Density | It has no reason from the job. |
| Hierarchy | It lists something the job does not need, or text that only explains the layout. |
| Responsive priority | It says "stack the columns" and stacking hides what the person compares to decide. |
| Forbidden defaults | It says "nothing generic". Each entry must be something a reviewer can point at. A plain screen is allowed; an interchangeable one is not. |
| Finish evidence | It skips a state the flow has: empty, loading, error, long content, first run, keyboard focus. Or it uses placeholder content. |

Finish evidence also includes one first-view test: a new user can name the first-read object and the primary action. For web, use
1280 and 375 px unless the project names other sizes. For native, use each supported device class.

## Output contract

Return, or add to the spec:

- the product lens paragraph;
- one complete contract block per screen;
- the finish evidence, copied into the acceptance criteria;
- a list of every `(assumed)` line and who can confirm it.

**Done when** every line is filled, every line passes its test, and no layout code was written first.
