# Example contract

Invented product: Tideline, an app that tells kayakers whether today's water suits them.

**Product lens.** A weekend kayaker checks the app at breakfast to decide whether to load the car (source: product brief). They
must understand one decision first: go or stay. Checking today's window happens every trip; changing the skill level is rare but
risky, because a wrong level makes every answer unsafe. The app is native, and phones are the only supported device class
`(assumed)`.

```markdown
## Design contract: Today
**User and job:** a weekend kayaker decides before breakfast ends whether to go out today
**First-read object:** the safe window for the chosen launch spot, for example "07:40 to 10:15"
**Primary action:** set a reminder for the start of the window
**Density:** spacious; one decision, read once, often outdoors in bright light
**Hierarchy:** safe window → wind and tide that limit it → launch spot → later days
**Interaction model:** one time strip that can be dragged to see how conditions change
**Responsive priority:** the window and its limiting reason stay on the first view; later days scroll
**References:** departure board → the time is the headline, the reason comes second
**Forbidden defaults:** a grid of equal weather tiles; a circular "score"; a greeting above the window
**Finish evidence:** smallest and largest supported phone; states: no safe window, no signal, first run without a launch
spot, long spot name, larger text setting; test that the reminder fires at the start of the window
```

**Line test applied.** The first draft of the first-read object was "today's conditions". Any weather app could say that, so it
failed the name-swap test and became the safe window for one launch spot.
