# Lessons from the first project

What cost time, and what to do about it.

| What happened | Do this instead |
|---|---|
| The user had to stop a design that followed the written use case literally. | Hold a Q&A before every use case (phase 4). |
| Stories were written straight from the documents, and gaps turned up while building. | Hold a project Q&A before writing any (phase 2). |
| The process map came nine days in and corrected a lot of what was already built. | Draw it in phase 1 if the workflow is complicated. |
| A planning screen was designed, built, redesigned, then removed, because the work it organised could be automatic. | Ask "should this step exist?" before "how should it look?" |
| The layout was changed after many screens were drawn, and they had to be restyled. | Settle the design system during the first use case or two. |
| On a later project, replaced drawings stayed on the page until the user asked for them to go. | Clear redundant drawings off the page whenever a design is updated ([design first](design-first.md#clear-away-redundant-drawings)). |
| Browser end-to-end tests made test-first work slow, and were dropped on the first day. | Test rules, sums and server code quickly. Open the screen to check the rest. |
| The test suite crept from 15 seconds to around a minute as tests grew. | Print the time of each stage. Use caches, parallel stages and cheap database set-up. Never skip tests in the gate. |
| Passing tests missed faults that one real order found. | The user tries each finished piece with real work. |
| An AI feature put an enquiry on the wrong customer. | When the AI isn't sure, it asks. A person confirms anything that matters. |
| The method had no separate review step before a commit. | Two fresh reviewers before each commit (`process/review.md`). |
| Words drifted: "line items" became "deliverables", "client" became "customer", and "stage" had three meanings. | Agree the words in `GLOSSARY.md` from phase 1. |
| Tests called a real, paid AI service. | Blank the key in test settings, and test that it's blank. |
| Seven finished features sat uncommitted and tangled together in one folder. | Commit each piece when it's done. |
| Sessions ran out of memory part-way through. | Hand over at half full, through a file. |
| The requirements index passed 80 KB and the tracker 380 KB, too big to read. | Keep the index short, and put decisions in the item they belong to. |
| The requirements were git-ignored, so they had no history, and a copy was made by hand before a big change. | Commit them if the repository is private. |
| The conversation log recorded a password the user had typed. | Type secrets in a terminal or a git-ignored `.env`, never in a prompt. The log hook masks common key formats, but can't spot a bare password. |
| The production guard also blocked harmless commands that mentioned the deploy script. | The template's guard matches commands more exactly, and has tests for both cases. It's still a safety net, not a wall: keep production credentials away from the AI if you can. |

## What worked, so keep it

- **One rule book that grows.** When the user said "always", it went into `CLAUDE.md`.
- **Recommendations first.** Most questions came with a recommended answer, which makes deciding quicker.
- **A tracker that notices.** Edited stories came back as open work without anyone having to remember them.
- **"What's next?" as a routine.** The AI recommends the next use case, and the user decides.
- **Dropping things.** Twelve stories and use cases were removed on purpose, and leftover code was cleaned up. Record them in `requirements/not-doing.md`.
