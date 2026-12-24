---
name: reality-check
description: Use as the last check before a product, site, app or package is released, or before a spec is marked verified. Starts from NEEDS WORK and moves only on evidence captured from the exact build going out, re-testing earlier "done" and "PASS" claims. Not for reviewing a diff, walking one screen, or giving a quality score.
---

# Reality check

A diff review asks whether a change follows the rules. A screen review asks whether one screen holds up. Neither answers the
release question: does the whole thing that is about to go out work, proven from that build?

Start from `needs-work`. Every earlier "done", "tested" or "PASS" is a claim until evidence from this build supports it.
This skill judges. It never deploys, publishes or tags.

## Do not use it when

- Work is still in progress, or nothing has been reviewed yet. Review the change first.
- The change is documentation only, or a throwaway experiment.
- Someone wants a grade. This skill never scores quality.

## Inputs

Collect these first and name any that are missing. Never fill a gap with a guess.

1. **The build:** the exact commit or artifact going out. Evidence from any other build does not count.
2. **The promise:** the request in the requester's words, the spec, and its acceptance lines.
3. **The release check:** the command the project itself uses before a release. If there is none, say so. That alone keeps the
   result at `needs-work`.
4. **Earlier verdicts:** review results for this change, with their findings.
5. **Outgoing claims:** release notes, store text or page copy that says what the build does.

## Workflow

1. **Run the release check** on that commit, in a clean checkout, after the setup the project documents. Keep the command, the
   exit code and the last lines of output. A check that could not run is `unknown`, never a pass.
2. **Count the promise.** Write one row per acceptance line: the quoted line, the evidence, and `proven`, `missing` or
   `unknown`. Report `<proven>/<total>`.
3. **Walk the main journeys** on the real build, start to finish. Take them from the spec; if it names none, use the product's
   main task. Record what each step showed. For each control you use, capture the state before and after. Check a web page at
   the widths the spec names, otherwise 1280 and 375 px; check a native app on each device class it supports.
4. **Measure what has a budget.** Report load time or size as a number. It counts against the build only when the spec sets a
   limit and the number misses it.
5. **Re-test earlier verdicts.** Mark each earlier finding `gone`, `still present` or `not checked`, with evidence. Treat a
   review that found nothing as a flag: re-test its scope here and say what you checked.
6. **Check the outgoing claims.** A claim with no matching evidence is a finding.
7. **Get a fresh judgement.** Give a reviewer who did not build it (a new subagent or session, or a person) the inputs, the
   evidence from steps 1 to 6 and this file. Leave out the builder's summary. If no fresh reviewer is available, judge it
   yourself and write "self-reviewed" beside the disposition.
8. **Fix, then start again.** A fix makes a new build, so steps 1 to 6 run again on it. Old evidence does not carry over.

## Automatic fails

Any one of these blocks `ready`:

- The release check fails, is `unknown`, or does not exist.
- A main journey breaks, or a control it uses does nothing.
- A web journey works at one width and breaks at another.
- An acceptance line is not `proven`, or a measured number misses its budget.
- No review was recorded for this change.
- An earlier finding is still present.
- An outgoing claim has no matching evidence.
- Evidence is missing, blank, from another build, or does not show what its name says.

## Output contract

Return these fields in this order:

- `build`: the commit or artifact that was checked.
- `disposition`: `failed`, `needs-work` or `ready`. It is derived, not chosen. `failed` if the release check exits non-zero or a
  main journey breaks. `ready` only if no automatic fail holds. `needs-work` in every other case, including doubt.
- `promise`: `<proven>/<total>`, then each row that is not `proven`.
- `automatic_fails`: each one that holds, with its evidence.
- `required_fixes`: most important first. Each names the file, capture or element, what was expected (quote the line), what
  happened, and what would prove it fixed.
- `not_checked`: journeys, widths, devices and states nobody captured. Never report these as passed.
- `for_a_human`: what only a person can judge, such as feel, tone and taste.

**Done when** the disposition is recorded next to the build it belongs to, every automatic fail is fixed or handed to the person
who decides on the release, and `not_checked` is stated.
