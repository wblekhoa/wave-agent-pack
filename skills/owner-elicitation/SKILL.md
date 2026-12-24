---
name: owner-elicitation
description: Use before building when work starts from a new product idea, a large or vague request, or a taste, direction or money decision that only the person who owns the outcome can make. Runs rounds of option questions and records each answer until every important item is decided. Not for small reversible work, or for answers already in the conversation or the project files.
---

# Owner elicitation

A vague request answered with a finished build is an expensive guess. This skill turns the request into decisions first. The
"owner" is whoever will live with the result: usually the user you are talking to.

## Use it when

- A new product, feature set or concept starts, or a big request has no clear scope, taste or direction.
- The next step depends on something only the owner can settle: direction, look and feel, money, a commitment to others.

## Do not use it when

- The work is small or easy to undo. Do it, and state the assumption you made.
- The answer is already in the conversation, the spec or the decision log. Read it there. Asking again costs trust.
- You need a fact, not a choice. Look the fact up.

If nothing is left after these checks, skip the form and build.

## 1. Sort what is known

Read the decision log, the spec and any list of open questions. Give every item one status:

| Status | Meaning | Ask about it? |
|---|---|---|
| DECIDED | The owner chose it, and you can point to where | No |
| PROPOSED | You or someone else suggested it; the owner has not confirmed | Yes |
| OPEN | Nobody has an answer | Yes |

Go wide before deep. Confirm the direction first, and write detailed plans only for the direction that was picked. Detail
written on an unconfirmed direction is thrown away with it.

## 2. Compose a round

Use the richest question tool the runtime has: a form, a multiple-choice prompt, or a numbered list with lettered options.
The rules are the same in all of them.

- Ask about every PROPOSED or OPEN item that matters now, grouped by topic. If the tool caps the number of questions, put
  the ones that block the most other work first and run another round.
- Write each item as a real question to a person, never as a field label.
- Give every question options. A question without options gets skipped.
- Offer options that differ in kind, not variations of one idea: 4 to 8 when the tool allows. Put at least one direction
  nobody has mentioned next to the current proposal, and mark it as new.
- Allow several picks wherever choices can be combined, and always leave a way to answer "something else".
- Mark the option you recommend in its label. Never pre-select it.
- Put the trade-off on the option itself, in one short line that starts with "Risk:".
- If an option spends money or needs an approval, say so in the question, with the amount. Ask in the same place whether
  picking it is the go-ahead, so nobody approves a cost by accident.
- End with one open question: "What did I not ask about that matters to you?"

A filled-in sample is in [references/form-and-record.md](references/form-and-record.md).

## 3. After each round

1. Record the answers close to the owner's own words, using the record template in the same file: context, what was decided,
   what was offered and not chosen, risks the owner accepted, and how to reverse it.
2. Update the status of every item.
3. Rewrite whatever the answers proved wrong. Do not patch around it, and mark the replaced decision as superseded.
4. If the reply is "none of these" or "not what I meant", do not defend the proposal. Widen it: offer 6 to 8 directions per
   area and ask what is missing. The same word often means something else to the owner than it did to you.
5. Turn the new unknowns into the next round.

**A default nobody touched is not an answer.** An untouched slider, a pre-filled value or a skipped question stays
PROPOSED. Build on it only as "default chosen by the assistant, not confirmed", and list it in the report.

## 4. Stop

Stop when every important item is DECIDED, or when the owner says it is enough. Small unanswered items keep your proposed
default under the label above. Then build.

If the owner stops while an important item is still OPEN, build only the parts that do not depend on it, and list the parts that
wait. Never spend money or commit to others on an OPEN or PROPOSED item.

## Output contract

At the end of each round, report:

- the decisions made, in the owner's terms;
- what is still open, and which piece of work each open item blocks;
- the defaults you will use without confirmation;
- the next step: another round, or the build.

**Done when** the record is written, every item has a current status, and no untouched default is recorded as a decision.
