# Sessions and handover

An AI session has limited memory, called its context window. Plan for many short sessions, with everything that matters written in files.

## What goes where

| Kind of knowledge | Where it lives |
|---|---|
| Standing rules | `CLAUDE.md` |
| What the project is for, and its limits | `requirements/project-brief.md` |
| What it's built with, and why | `requirements/tech-stack.md` |
| What the system does, and decisions about it | `requirements/` |
| What each word means | `GLOSSARY.md` |
| Ideas that were turned down | `requirements/not-doing.md` |
| What's built, and how it's tested | `requirements/TRACKER.md` |
| Work that's half done | `requirements/handover-<topic>.md` |
| A list of several pieces of work | `requirements/<topic>-plan.md` |
| The user's preferences | The assistant's own memory, if it has one |

If the next session would need it, it isn't safe in the chat.

## Size

- One use case per session. For anything large, design and build in separate sessions. The approval between them is a natural break.
- Start nothing new past 45% of the context window. Hand over at 50%. Never go past 60%.
- If one use case won't fit in a session, cut it into thin, complete slices (phase 3 of [METHOD.md](../METHOD.md)).
- Search long files, don't read them whole. The tracker and the requirements index both get big.

## Handing over

1. Look back on the session (`process/look-back.md`) if it finished a use case or a hard bug.
2. Finish or safely stop the step you're on. Leave the tests passing, or say exactly what fails.
3. Write the handover file from `requirements/templates/handover.md`.
4. Start a new session whose brief points to that file and repeats the rules on size and shared folders. If you can't start sessions, give the user the brief to paste.
5. The old session does no more work and can be archived.

A good handover lets someone who has seen nothing else take the next step without asking you anything.

## Several pieces of work

When the user hands over a list, group it and write a plan from `requirements/templates/plan.md`: a table of targets, each with its stories, status and handover file. Then:

- **One coordinating session** owns the plan, starts each target's session and reports to the user. It doesn't build.
- **One target at a time** if they touch the same files.
- **Each target ends** with passing tests, a review, a clean tracker and a review note: where to look, what to try, what was decided.
- **If the user wants little involvement,** agree what that covers. The usual version, for this list only, is one Q&A at the start that covers every use case on it, then no design approval. Write down every decision, and let them review each finished target without holding up the next. Still ask before anything that can't be undone, costs money or contradicts an earlier decision.

## Sharing one folder

Several sessions in one folder will trip over each other. Prefer a git worktree for each. If the requirements are git-ignored, a worktree won't contain them, so point its session at the main folder's copy.

If sessions must share a folder:

- only one session writes to any file at a time
- commit each finished piece promptly, once the user allows it, with only your own changes
- agree database migration numbers before generating them
- run the full test suite one session at a time if tests share a database
- don't restart a shared server, or tidy changes you didn't make, without asking
