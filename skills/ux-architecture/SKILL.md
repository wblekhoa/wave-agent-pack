---
name: ux-architecture
description: Use before designing individual screens when an app gains several screens, a new section or a changed navigation. Writes one information-architecture section (decisions, homes for content, screen map, access, navigation, paths, build order) so the builder makes no structure decisions. Not for a single screen, a marketing page, a game, code structure, or colours and components.
---

# UX architecture

Someone always decides which screens exist, how they are grouped and how a person moves between them. When nobody writes it
down, each builder decides alone and the parts do not fit. This skill makes those decisions once, before any layout.

It produces structure only. It does not choose colours, type, spacing, components, breakpoints or code modules.

## Do not use it when

- One screen changes and the screen map and navigation stay the same.
- The page is a landing page, portfolio or campaign.
- The work is a game, a verdict on screens that already exist, or code structure.

## Inputs

The request or spec, who the product is for, the screens and routes that exist today, and the real objects that need a home. If
one is missing, ask or name it as open. Never fill it with a guess.

## Workflow

1. **Find the jobs.** Who does what, and where that came from. Every requirement gets a place in the structure or a written reason
   why not. Mark a job with no source `(assumed)`: give it the smallest place that would work, so the rest does not depend on it.
   Leave it out only when nothing at all shows that someone wants it, and list what to find out.
2. **Give each content item exactly one home.** One place where it is edited; every other place reads from it. Where
   requirements store the same fact twice or contradict each other, decide and write the decision down.
3. **Map the screens.** Place the existing ones first. Cut a screen that serves no job.
4. **Set the navigation** in the words the users use: at most 7 primary sections, or a written reason for more, and what it becomes
   at the narrowest supported size.
5. **Walk each job** from where the person lands, including first run, refusal, failure, and what happens to other people when
   something is cancelled or changed. There are no dead ends: every error has a way back.
6. **Order the build** by what depends on what.

## Output contract

Add one section called `## Information architecture` to the spec, or return it as a document if there is no spec. Do not rewrite
the requirements or repeat them. Keep it short enough that a builder reads all of it, in this order:

1. **Decisions**: the structure choices a builder would otherwise have to make, one line each with the reason.
2. **Content**: a table of `item | home | who changes it | shown also in | rule`.
3. **Screens**: a table of `screen | what the person does there | reached from | first thing on it`.
4. **Access**: a table of who can see and do what, if there is more than one kind of user.
5. **Navigation**: the primary sections for each kind of user, and the narrowest size.
6. **Paths**: a few lines for each path that branches or can fail. Skip the ones the screen table already explains.
7. **Focus and keyboard**: at most three lines for the whole product.
8. **Build order**, tied to any dates.
9. **Open questions**: only those whose answer would change the structure, each with the default you built in and who can answer.

In the reply, name the few decisions worth checking and point to the section. Do not repeat it.

If the structure changes during the build, change this section first and write the reason next to it.
