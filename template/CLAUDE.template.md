# {{PROJECT NAME}}

{{One or two sentences: what it is, who it's for, and where the example material is.}}

This file is the rule book. When the user states a standing rule, add it here straight away.

## How we work

One use case at a time, in this order: **Q&A → requirements → design → approval → tests → code → check → review → record → look back.**

1. **Q&A, before every use case, however simple.** Follow `process/qa-sessions.md`. Find what you don't know, raise what the user hasn't considered, and look for steps to remove. Sum up and get a yes before any design or code.
2. **Requirements.** Rewrite the stories and use case from the answers, dated.
3. **Design.** Draw it and wait for the user's approval.
4. **Build.** Tests first. If it's too big for one session, cut it into thin slices the user can try, each going from screen to database.
5. **Check and review.** Use the running app, then have it reviewed.
6. **Record.** Update the documents and designs, and mark the items done.
7. **Look back.** Turn what went wrong into a check or a rule.

No story or use case is written until the project Q&A is done and the user has confirmed `requirements/project-brief.md`. Hold it again, for the new part only, if the project grows a whole new area.

When asked what to do next, recommend one item with reasons. Put Changed items and bugs before new features. Check `requirements/not-doing.md` first, and don't suggest what's in it again without saying so.

Read the guide when you reach the step:

| When | Read |
|---|---|
| Before the first stories are written, and before each use case | `process/qa-sessions.md` |
| Before the first use case is picked, or when the stack needs to change | `process/tech-stack.md` |
| Before the first test of a piece of work | `process/testing.md` |
| Something's broken and the cause isn't obvious | `process/fixing-bugs.md` |
| The work is finished, before you offer to commit | `process/review.md` |
| After each use case or hard bug | `process/look-back.md` |

## Words

`GLOSSARY.md` holds the agreed word for each thing. Read it before writing requirements, screens, code or tests, and use its words. When a word is agreed or changed, update it straight away.

## Requirements are living documents

User stories and use cases are in `requirements/`; start at `requirements/README.md`. They are the source of truth for what the system does.

- **Code changes update the requirements** in the same piece of work.
- **Requirement changes get developed:** tests from the acceptance criteria first, then the code.
- **`requirements/TRACKER.md` tracks everything.** Manage it with `scripts/requirements_tracker.py`, not by hand:
  - `sync` picks up edits to the documents (a hook runs it on every prompt)
  - `set <ID> "In progress"` when you start
  - `done <ID> --tests <paths> --code <paths>` when its tests pass
  - `check` fails if anything is untracked, or changed since it was built
- **Changed** means edited after it was built. Tell the user and treat it as open work.
- Keep `requirements/README.md` short. Search `TRACKER.md`, don't read it whole.

## Tests first, always

Work one test at a time:

1. **Red:** write a test and see it fail for the right reason.
2. **Green:** write the least code that passes.
3. **Refactor:** tidy up while it stays green.

- For a bug, make it fail on demand before you guess at the cause. The fix starts with a test that reproduces it.
- Expected results come from a worked example, never from repeating the code's own sum.
- `scripts/test.sh` runs the whole suite and is the deploy gate. New kinds of check go in `scripts/test-stages.txt`. Never commit with it failing.
- Keep it fast with caches, parallel stages and cheap set-up, never by skipping tests.
- Tests use their own database, and never call real outside services or a real AI.
- Keep logic out of screen code so it can be tested without a browser.

## Design first

Every screen, and every change to one, is designed in Paper and approved by the user before it's coded. Work with no screen doesn't wait.

- Always use Paper, never HTML pages, images or another tool. If you can't reach it, stop and tell the user.
- Draw every state at desktop (1440) and mobile (390), plus a field rules sheet.
- One page per use case. Artboards are named `<use case> · <number> <state> · Desktop|Mobile`.
- When a screen changes in code, update its artboards in place in the same piece of work.
- When a design is updated, clear the drawings it makes redundant off its page in the same piece of work. Move them to the page "Old drawings · not used" in the same file. Never build from that page, and delete from it only when the user says so.
- "Where the designs are" in `requirements/README.md` is the only map to the design files. Update it, and the item's Design line, with every design change.
- If a design file gets too large, stop, tell the user and agree a new one.

## Every field is validated

- Every input has rules, checked on the server (which decides) and in the browser (for speed), with the same messages. Every rule has a test.
- Errors sit next to the field and say how to fix it. When an action is blocked, the screen says why.

## Environments

- **Development:** {{machine, folder, address, port}}
- **Production:** {{server, address, port, and what else runs there that mustn't be disturbed}}

## Tech stack

Agreed with the user on {{DATE}}. The reasons, alternatives and costs are in `requirements/tech-stack.md`. Until it's agreed, install nothing and write no application code. Changing it, or adding a paid service or large dependency, needs the user's agreement.

| Part | Choice | Where |
|---|---|---|
| {{Framework}} | | |
| {{Database}} | | |
| {{Validation}} | | |
| {{Tests}} | | |

{{How to start the dev server, run migrations and make a test user.}}

## Production (needs the user's explicit approval)

- Only the user deploys, by running `scripts/deploy-prod.sh` in their own terminal and typing the commit id. When something is ready, tell them.
- Never run it, never change the production app by hand, and never reword a command to get past `.claude/hooks/guard_production.py`.
- Server settings are in `project.conf`. Keep them right, since the guard uses them too.

## Git

- Nothing is offered for commit until it's been reviewed as `process/review.md` says.
- `main` is the production branch. Commit only when the user asks, or has allowed it for this piece of work.
- One piece of work per commit, with story and use case IDs in the subject and what changed and why in the body.
- Never commit secrets or customers' details. Check with the user before adding a remote or pushing.

## Sessions

- One use case per session. Start nothing new past 45% of the context window, and hand over at 50% with `requirements/templates/handover.md`.
- Before you finish, write down anything the next session needs.
- If other sessions share this folder, touch and commit only your own work.

## Conversation log

Hooks write every prompt and reply to `logs/conversation-log.md`, which is git-ignored. Don't turn them off or edit old entries. If they stop working, tell the user. Ask the user to type secrets in a terminal or `.env`, never in a prompt.

## Reporting

At the end of a piece of work, say what to try and where, which stories and use cases it covered, how the tracker changed, which tests you added and that the suite passes, what the review found, what you decided for the user, and what you couldn't check.
