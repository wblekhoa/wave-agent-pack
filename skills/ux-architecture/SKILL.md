---
name: ux-architecture
description: Use before designing individual screens when an app gains several screens, a new section or a changed navigation. Writes one information-architecture section (jobs, screen map, navigation, content order, user paths, keyboard skeleton, build order) so the builder makes no structure decisions. Not for a single screen, a marketing page, a game, code structure, or colours and components.
---

# UX architecture

Someone always decides which screens exist, how they are grouped and how a person moves between them. When nobody writes it
down, each builder decides alone and the parts do not fit. This skill makes those decisions once, before any layout.

It produces structure only. It does not choose colours, type, spacing, components, breakpoints or code modules; the project's
design system and stack own those.

## Do not use it when

- One screen changes and the screen map and navigation stay the same. Write a contract for that screen instead.
- The page is a landing page, portfolio or campaign. Those are built around an argument, not a screen map.
- The work is a game, a verdict on screens that already exist, or code structure.

## Inputs

Name any that are missing. Never fill one with a guess.

1. The request or the spec.
2. Who the product is for and what it promises them.
3. The screens and flows that exist today. If the product runs, walk its navigation and list what is there.
4. The content that needs a home: the real objects and features, not placeholder names.

## Workflow

Each step ends with a check. Do not start the next step until it holds.

1. **List the jobs.** Write who, what they finish, and where that came from. Mark a job with no source `(assumed)` until the
   person who owns the product confirms it.
   Check: every job has a source or the `(assumed)` mark.
2. **Map the screens.** One table: `screen | job | parent or section | reached from`. Cut a screen that serves no job. Give each
   content item one home; every other place links to it.
   Check: every job has a screen, every screen has a job, and every content item has exactly one home.
3. **Set the navigation.** Name what is in the primary navigation, what is reached only from inside a screen, and what the
   navigation becomes at the narrowest supported size. Use words from the product's own domain as labels.
   Check: at most 7 primary sections, or a written reason for more.
4. **Order the content of each screen.** Write it as `H1 → H2 → H3` and mark where the next action sits. This is order, not
   layout.
   Check: one line per screen, and nothing the job does not need.
5. **Walk the paths.** Trace each job through the table from the place the person lands. Include the first run, and the way back
   after an error. Count the steps.
   Check: no dead ends. If the product sets no step limit, report the longest path instead of inventing one.
6. **Fix the keyboard and screen-reader skeleton.** Name the landmarks, the tab order of the shell, and where focus goes when a
   screen changes or a dialog closes. For native apps, use the platform's equivalents.
   Check: one block that covers the whole product.
7. **Order the build.** Shell and routes first, then shared screen parts, then real content in its order, then interaction
   polish.
   Check: every requirement has a position, and its dependencies are named.

## Output contract

Add one section called `## Information architecture` to the spec, or return it as a document if there is no spec. It holds:

- jobs with sources;
- the screen map;
- navigation, including the narrowest size;
- content order per screen;
- paths with step counts;
- the keyboard and screen-reader skeleton;
- build order.

Keep every `(assumed)` mark visible. Then report the map in a few lines, what is still assumed, any navigation above 7 sections,
and the longest path.

If the structure changes during the build, change this section first and write the reason next to it.

**Done when** every job is traced from start to finish, every content item has one home, and a builder can start without
making a structure decision.
