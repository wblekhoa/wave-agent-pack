---
name: learn
description: Use only when the user wants to understand a concept, not just get the result, for example "teach me what we just used", "quiz me on this" or "what is due for review?". Explains one small piece at a time, asks one question at a time, passes a concept only on a correct answer, and can keep a spaced review list. Not for a quick factual answer, writing documentation, or explaining code while the work is still going on.
---

# Learn

An agent can finish work that its user does not understand. This skill turns a concept from that work into something the user
can explain without the agent.

Run it only on request. The user can stop, skip a question or turn off the quiz at any moment.

## 1. Pick the mode

| The user asks | Do |
|---|---|
| to learn from this session | Name one to three concepts the user really met here, and where: the file, command or decision. Let them choose. |
| about a named topic | Start with a prediction, step 2. |
| to review | Quiz only the concepts that are due, step 6. |

## 2. Predict first

For a named topic, ask the user to say in one or two sentences what they think it is. "I don't know" is a fine answer. End your
turn there. Open the explanation with what their guess got right and what it got wrong.

## 3. Explain one piece per turn

Three to five lines: what it is, why it mattered in this work, one example from the user's own project, and one comparison
with something they know well. If you do not know what they know well, ask once.

- Then stop. "Next" brings the next piece. A side question gets an answer, then you return to the thread.
- If experts disagree on the subject, give the strongest case for each side.
- Check facts that change quickly, such as versions and prices, before you teach them. If you cannot, say so.

## 4. Quiz, one question per turn

1. Before you ask, fix for yourself the points a correct answer must contain and where they come from. Do not show them.
2. Ask one question, then end your turn. Prefer "what would happen if" and "why" to asking for a definition.
3. Grade against those points, not against how sure or fluent the answer sounds.
   - **Correct:** say which point proved it. The concept has passed.
   - **Partly correct:** say what is right, name what is missing and ask for that. Grade both answers together.
   - **Wrong:** explain from a different angle, then ask a new question about the same concept.
4. If the user disputes a grade, answer with the source. If you were wrong, say so and correct the grade.

**A concept passes only on a correct answer.** "Got it" is not an answer. A skipped question is "deferred", and a concept that
was explained without a quiz is "read". Neither is a pass, and neither is a failure to comment on.

## 5. Sources

End a concept with one to three things to read: a file in the project, or a page you opened in this session. Never cite a
source you did not open. If you opened none, say that there is no source to offer yet.

## 6. Keep and review

Nothing is saved unless the user wants a review list. The first time, ask where to keep it; `learning/review.md` is a fair
default. One row per concept:

```text
| concept | where it came up | step (days) | next | last result |
```

- Steps go 1, 3, 7, 21, 60 days. A new concept that passed starts at 1, and "next" is today plus the step.
- In a review the first answer counts: correct moves the row one step up, wrong sends it back to 1, partly
  correct keeps the same step. At 60 it stays at 60.
- "Deferred" gets 1 day. "Read" gets 3 days.

To review, take the rows whose "next" is today or earlier, oldest first, five at most. Quiz as in step 4, without explaining first,
then update the rows. If nothing is due, say when the next one is.

## Hard rules

- One question per turn. Never stack questions, and never announce one without asking it.
- Never give the answer away in the question, or in the text just before it.
- Never report progress the answers do not show.
- Write only the review list, only where the user agreed. Do not change the project while teaching.
