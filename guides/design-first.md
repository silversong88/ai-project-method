# Design first

No screen is coded, or changed, before its design is approved. That includes small ones.

## What to draw

- **Every screen and state, twice:** desktop (1440 wide) and mobile (390 wide).
- **States:** normal, empty, loading if it's slow, errors, no permission, and long or awkward content.
- **A field rules sheet:** every field, its rules, and the exact error messages. Messages say how to fix the problem: "Enter a full UK postcode, like TW7 5BG", not "Invalid postcode".
- **Realistic content** based on the user's own examples, never placeholder text. Leave out real personal details if the design will be shared.

## Settle the design system early

Agree the shell before drawing many screens: navigation, page header, cards, tabs, dialogs, colours and type. The original project changed its layout eleven days in and had to restyle the pages already drawn. The layout it settled on:

- one main button per page, one secondary at most, and the rest in a ⋯ menu
- the few facts that matter always visible, and everything else in tabs
- no stacked side columns
- on a phone, the main button fixed at the bottom, and anything with a field to fill in opens full screen

In code, use named colours and sizes from one theme file, never raw values, and have a test check it.

## Keep the design files tidy

- One page per use case, named like `UC-01 · Client and quote`.
- Name each artboard like `UC-01 · 2 Field errors · Desktop`.
- Desktop versions go along the top in flow order, with each mobile version directly below.
- Undecided ideas go on a page of their own. Leave the user's own sketches alone.

## Get approval

Show the design and say what to look at. Then wait. "Looks nice" with a change request isn't approval. When they approve, write the date on the use case's **Design** line.

## Keep designs and app the same

When a screen changes in code, even in a small way, update its artboards in the same piece of work. Edit them in place and don't leave old versions behind.

"Where the designs are" in `requirements/README.md` is the only map from use case to design file and page. Update it whenever a design is added, moved or renamed. The tracker's `check` fails if a use case isn't on it, and a hook blocks Paper files that aren't listed.

**Design files can fill up.** The original project hit Paper's size limit twice, with a warning about losing data. Start a second file before the first gets large. Once a file is full, only read it, and put new designs in another.

## If you don't use Paper

- **Figma or another tool:** put its file IDs in the map. The hook only watches Paper, so check the map yourself, or adapt `.claude/hooks/paper_designs.py`.
- **No design tool:** make static HTML pages in `designs/<UC-id>/`, one per state, and put that folder in the map. Everything else still applies.
