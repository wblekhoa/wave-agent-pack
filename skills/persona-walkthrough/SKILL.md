---
name: persona-walkthrough
description: Use when a landing page, portfolio, product site, store listing or first-run screen must win one specific visitor. A fresh agent takes a five-second test as that person, walks the page fold by fold, and returns the moment they almost left plus fixes tied to folds. Not for product UI flows, internal tools, logic changes, a beauty score, or replacing research with real users.
---

# Persona walkthrough

A design review asks whether a page holds up. This asks whether one particular visitor would stay and act.

The result is a simulation of one person: a strong hypothesis to check against real visits, never user data. Say so in every report.

## Do not use it when

- The page has no visitor to win, such as an internal tool or a settings screen.
- The question is about a task flow inside a product, or about design-system rules.
- Someone wants evidence of what real users do. Use analytics, interviews or usability tests.

## Inputs

Name any that are missing.

1. **The persona**, taken from what the project already knows about its audience. Fill in what is known and write "unknown" for the
   rest. A guess makes the findings look stronger than they are.
   - Who they are and what situation they are in.
   - How they arrive (search, a link in a message, a store page) and what they saw just before.
   - Device, how well they know the field, and how much of a hurry they are in.
   - Main fears, what reassures them, and how often they need reassurance.
   - What "done" means to them, and what would make them act now.
2. **Captures of the real page:** the first stable view, then one capture for each screen of scrolling. Default to a 390×844 phone, and
   add 1440 px desktop if the persona would use one. Cover each language the page ships in. Load the page fresh, and do not
   click or tab before capturing. Capture again anything blank or caught mid-animation.
3. **The page's job** in one line: what this visitor should do.

## Workflow

1. **Start a fresh walker.** Give a new subagent or session only the persona, the page's job, the captures in fold order and
   [references/walker-brief.md](references/walker-brief.md). Leave out your summary and what you changed. Use one walker per
   persona: two audiences that disagree show whom the page serves today. If no fresh agent is available, follow the brief
   yourself and label the result "walked by the builder".
2. **Read the report in order:** before arrival, five-second test, folds, verdict, fixes.
3. **Triage.**
   - A "No" or "Partly" in the five-second test comes first, then the fold where the persona almost left.
   - Every fix you keep names its fold and the reaction it answers.
   - Drop any fix that asks for proof the product does not have: testimonials, numbers, client names. Never invent proof.
   - Before keeping a fix, find where the value is set in the source. If you cannot find it, the fix is not ready.
   - If a recorded decision set it on purpose, do not change it. Cite the decision and ask whether to reopen it.
4. **Fix, capture again, walk again** with a new walker and the same persona. Compare the five-second answers and the "almost left"
   fold. A fix that moved neither is not done.

## Output contract

Report:

- the persona, including its unknown fields;
- the three five-second answers, before and after;
- the moment the persona almost left, and the moment they were most engaged;
- the fixes made, each with its fold;
- what is left, including decisions to reopen;
- the sentence "This is a simulation of one persona, a hypothesis to check against real visits, not data."

**Done when** the five-second answers are "Yes" on every captured device, or the gap is handed over with a reason, and a fresh
walker has re-walked every fix you kept.
