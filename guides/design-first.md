# Design first

No screen is coded, or changed, before its design is approved. That includes small ones.

## Always use Paper

Every mock-up is drawn in [Paper](https://paper.design), through its MCP server. Don't swap in HTML pages, images or another tool, even for a quick idea.

[Paper's setup page](https://paper.design/docs/mcp) covers both ways to connect:

- **On the user's computer:** install Paper Desktop and keep the design file open in it.
- **From the cloud:** connect to Paper's remote server, `https://mcp.paper.design`, and have the user sign in.

If you can't reach Paper, say so and help the user connect it. Work with no screen can carry on, but screens wait.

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

When a screen changes in code, even in a small way, update its artboards in the same piece of work. Edit them in place.

## Clear away redundant drawings

Each use case's page shows only the current design, so nobody builds from an old one. When you update a design, clear up in the same piece of work:

1. **Look for what the change makes redundant:** an earlier version, a state that no longer exists, options that weren't picked, and a mobile version whose desktop has gone. Check other use cases' pages too if they show the same screen.
2. **Move them to a page called "Old drawings · not used"** in the same file. Never build from that page.
3. **Update the map and the Design line,** and tell the user what you moved.

- **Comparing versions:** drawings can sit side by side while the user chooses. Once they've picked, the rest are redundant.
- **Not sure it's redundant?** Leave it and ask. A drawing that shows something no other drawing does isn't redundant.
- **Deleting for good:** only when the user says so, because you may not be able to undo it. Ask when the use case is finished, or when the file is getting large.
- **The user's own sketches** are never redundant. Leave them alone.

## Keep the map right

"Where the designs are" in `requirements/README.md` is the only map from use case to design file and page. Update it whenever a design is added, moved or renamed. The tracker's `check` fails if a use case isn't on it, and a hook blocks Paper files that aren't listed.

**Design files can fill up.** The original project hit Paper's size limit twice, with a warning about losing data. Start a second file before the first gets large. Once a file is full, only read it, and put new designs in another.
