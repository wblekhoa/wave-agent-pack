![WAVE agent pack: a breaking wave of light and text characters curls around a star](docs/assets/cover.webp)

# WAVE agent pack

**Skills that streamline the way you work on your computer with AI agents.**

Thirteen skills cover the work from start to finish: agree on what to build, plan and review a screen, prove a release works, keep
what you learned, hand over to the next session, free up disk space. Each skill is one folder of plain text you
can read first, copy into your project, and check with one command. It works without any account, service or private tool of ours.

![Left, three lines of the design contract and one review finding. Right, the built screen with the same robot picture used twice.](docs/assets/real-result.webp)

A real result from TakeGrain, one of our own apps. The design contract said no duplicated pictures. A fresh Design Edit review of the
built screen found the same robot on two tiles, one of the seven fixes it listed.

## Start in a minute

In your project folder:

```sh
git clone https://github.com/wblekhoa/wave-agent-pack.git
mkdir -p .claude/skills
cp -R wave-agent-pack/skills/owner-elicitation .claude/skills/
```

Start a new session and ask for what you need, for example "Use owner-elicitation before you build this". Swap in any skill name
from the list below.

- Codex, Gemini CLI, and OpenClaw or Hermes set up to read it: use `.agents/skills/` instead of `.claude/skills/`.
- Read the skill's `SKILL.md` before you install it, as you would any script.
- Do not copy over a skill with the same name unless you know who owns it and how to restore it.
- Copying a folder does not prove that your agent found it. Try one request that should trigger the skill and one that should not.

## Skills

The examples are shortened. The storage scan is real output from a demo folder; the others are illustrative and use invented
products. Each skill's page shows a longer one.

### Design a screen

| Skill | Use it | You say | You get |
|---|---|---|---|
| [UX Architecture](skills/ux-architecture/README.md) | before an app gains several screens | "We are adding invoices, clients and reports. Plan the screens and navigation first." | A screen map with one home per item, navigation, paths and build order. "Dashboard" is cut because it served no job. |
| [UI Design Contract](skills/ui-design-contract/README.md) | before building one screen | "Write the contract for the unpaid invoices screen." | "First-read object: the oldest unpaid invoice. Primary action: send a reminder. Forbidden: four equal stat cards." |
| [Design Edit](skills/design-edit/README.md) | after building a screen | "The screen is built. Review it before we call it done." | "Not done yet: 3 things. 1. The Remind button is disabled with no reason shown. Say why." One fix per problem, never a score. |
| [Persona Walkthrough](skills/persona-walkthrough/README.md) | when a page must win one kind of visitor | "Walk our landing page as a freelancer on a phone, between two meetings." | "Almost left: fold 3, the price appears with no word on what is free." A simulation, not user data. |

They work in this order: map the screens, write a contract for each, build, then review. The persona walkthrough is for landing pages
and app homes.

### Work with an AI agent

| Skill | Use it | You say | You get |
|---|---|---|---|
| [Owner Elicitation](skills/owner-elicitation/README.md) | when a request is big or vague | "I want some kind of loyalty thing for my coffee shop app." | One round of questions with real options, then a record of what you decided. Nothing is built on a guess. |
| [In Your Own Words](skills/in-your-own-words/README.md) | before the work, or when it drifts | "Before you start, tell me what you think I want." | What it is for, what you want and why, what stays untouched, where it may be wrong. Then it stops for your correction. |
| [Reality Check](skills/reality-check/README.md) | right before a release | "We ship 1.4 today. Check the commit we are about to tag." | "needs-work, 6/8 promises proven. The notes say 'works offline'; nothing in this build shows it." |
| [Reflect](skills/reflect/README.md) | when the work is done | "Reflect on this session and save what's worth keeping." | "Kept: 2. Dropped: 2." The exact text of each lesson, and a test that would stop the mistake. Saved only on your yes. |
| [Learn](skills/learn/README.md) | when it works and you want to know why | "Teach me the caching idea we just used, then quiz me." | One small piece at a time, one question at a time. A concept passes only on a correct answer. |
| [Handoff](skills/handoff/README.md) | when a session has to stop | "I have to stop. Write a handoff for tomorrow." | The next command to run, what is verified and what is not, what already failed and why. |

In Your Own Words extends a skill by [Lauren Tan (poteto)](https://github.com/poteto). Reflect and Handoff differ in what they keep:
lessons for every later session, or the state of unfinished work for the next one.

### Research

| Skill | Use it | You say | You get |
|---|---|---|---|
| [Deep Research](skills/deep-research/README.md) | when a decision needs several current sources | "Should we move our search to a hosted service? Compare the options for our project." | A recommendation to adopt, adapt, reject or defer, with sources, counter-evidence and what is still uncertain. |

### Look after your Mac

| Skill | Use it | You say | You get |
|---|---|---|---|
| [Audit Mac Storage](skills/audit-mac-storage/README.md) | when the disk is almost full | "What is safe to clean on this Mac?" | "[cache] 353.0 MiB npm cache. [state] 494.0 MiB Codex home, never delete on age or size alone." Then it asks. |
| [Audit Codex Storage](skills/audit-codex-storage/README.md) | when Codex itself takes too much | "My Codex folder is huge. What is using it?" | Size by category, the largest files, what could not be read and the memory Codex uses. Nothing changes until you pick an item. |

## Verify

Every skill ships its own checks: 20 requests that should or should not trigger it, 8 situations that define a good answer, and tests
for any script. From the clone, with Node.js (tested with 22) and, for the two storage skills, Python 3:

```sh
cd wave-agent-pack
node skills/owner-elicitation/evals/verify.mjs
node scripts/receipt.mjs check
```

The first command checks one skill. The second compares the files of every skill with `verification-receipt.json`, so a forgotten
change shows up, and runs all the checks again where nothing changed. We write the receipts ourselves: they do not protect you
from someone who changes a skill and its receipt together, so clone from this repository. A pass does not prove that an agent will
follow a skill, or that every runtime will find it.

## Publication policy

- No private paths, secrets or company policy in any skill.
- Every skill names its owner, origin, licence and version in `skill-package.json`.
- A skill that reads your machine only reads. Cleaning needs your answer, item by item.
- `skills/` is the original. Installed folders are copies.
- A new or changed skill is published only after its checks pass and its receipt is written again.
- A skill moves to its own repository only when it gets its own maintainers, security policy, runtime, release rhythm or way to
  contribute.

## License

[MIT](LICENSE). Design Edit also contains parts adapted from an Apache-2.0 project. Some skills build on other people's open work; see
[Third-Party Notices](THIRD_PARTY_NOTICES.md).
