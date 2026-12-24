---
name: reflect
description: Use only when the user asks to look back at the work and keep what was learned, for example "reflect on this session", "save the lessons" or "make sure this mistake does not happen again". Finds the few lessons worth keeping, checks them against the lessons on file, shows each exact change, and writes only what the user approves. Not for passing on unfinished work, writing a changelog, reviewing code, or on a guess that the session is ending.
---

# Reflect

Keep the few things from this session that will change what someone does next time. A lesson file that takes everything is
soon a file nobody reads, so most candidates should be dropped.

Run it only on request, and not in the middle of the work.

## 1. Collect candidates

Go through the session from start to end and note each:

- **Correction:** the user said something was wrong, or asked for the same thing twice.
- **Solved problem:** a bug or surprise whose cause was found.
- **Failed attempt:** something that was tried and was worse, with the reason.
- **Decision:** a choice whose reason is not visible in the result.

For each one, point to what happened: the message, the command and its output, or the commit. If the cause was never found,
write "cause unknown". A guessed cause becomes a false rule. If the early part of the session is no longer available to you,
say which part you could not see.

## 2. Keep or drop

Keep a candidate only if it does at least one of these:

- prevents a mistake that would cost real time, money or trust;
- saves the user from explaining the same thing again;
- records why, where the code or document shows only what.

Drop it if the project already states it, if the code makes it obvious, if it happened once by accident, or if it is only nice
to know. Keeping nothing is a valid result: say so and stop.

## 3. Compare with what is on file

Find where the project keeps lessons: a lessons, memory or decisions file, or the agent's own memory. Read the part about the
same subject before you write.

- **Same lesson:** improve the existing entry. Do not add a second one.
- **Contradiction:** never leave both. Replace the old rule and keep a short note of what it was and why it changed.
- **No place for lessons:** suggest one file, `docs/lessons.md`, and ask.

## 4. Choose the form

For each lesson, take the first form that fits:

1. **A check.** The mistake can be recognised by a machine, can happen again and is easy to miss. Propose a test, a lint rule or
   a guard in the script. A check stops the mistake; a sentence only hopes to.
2. **A standing instruction.** Every session has to know it. Propose one line for the project's instruction file.
3. **A lesson.** Everything else, including all matters of taste and judgement.

Look first for a check that already exists and did not run. Repairing it beats adding another.

A check or a standing instruction changes how the project works. Propose it here and build it only when the user says so.

## 5. Write it short

One lesson is one entry with four parts:

```text
[area] When <situation>: <what to do>. Because <cause>. Seen: <date, commit or file>.
```

Write the instruction so that someone who was not here can act on it. "Be careful with dates" fails. "Parse dates as UTC in the
importer, because the server runs in another time zone" passes. An entry that needs a paragraph is usually two lessons.

## 6. Show, then save

Show every proposed change as the exact text with its file, and the candidates you dropped with a reason of a few words. Then
wait.

- Write only the entries the user approves. If they already said to save without asking, write them and show what was written.
- **Approval of a lesson is not approval of a check or an instruction.** Each needs its own yes.
- **No secrets and no private data.** Leave out keys, customer details and remarks about people. Name the place, not the value.
- Do not delete an old lesson to make room. Do not commit unless the user asked for it.

## Output contract

```text
Kept: <number>
1. new | update | replace - <file>
   <the exact entry>
   from: <what happened in this session>
Proposed checks and instructions: <each with its file, what it would stop and, for an instruction, the exact line, or "none">
Dropped: <each with a short reason, or "none">
Not covered: <parts of the session you could not see, or "none">
```
