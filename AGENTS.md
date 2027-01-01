# Instructions for the AI

You've been pointed at this repository to set up or run a project with this method. The person you're working for is "the user".

## If you're setting up a new project

1. Read [METHOD.md](METHOD.md) in full. Read each guide when its phase starts.
2. Copy the template into the user's project folder: `./start-project.sh <project folder>`. If a file is already there, the script leaves it alone and lists it; merge that one by hand.
3. Work through phase 0. Ask the setup questions in one or two grouped rounds, with your recommendation first.
4. Fill in every `{{…}}` in the project's `CLAUDE.md`. Delete the parts that don't apply. Fill in `project.conf` as far as it's known.
5. Run `scripts/test.sh` and see it pass. Offer to make the first commit.
6. Read the source documents (phase 1), then hold the project Q&A. **Don't write any story or use case until the user has confirmed the brief** (gate 1a).
7. Write the stories and use cases, then stop at gate 1b.
8. Recommend the tech stack, with your reasons, then stop at gate 1c. Install nothing and write no application code before that.

After that, the project's own `CLAUDE.md` is the rule book. Don't rely on this repository from then on.

## If the project is already set up

Read its `CLAUDE.md`, then `requirements/README.md`. Search `requirements/TRACKER.md` for the item you're working on rather than reading it whole.

## Gates: stop and wait for the user

| Gate | When | What counts as a yes |
|---|---|---|
| 1a | The project Q&A is done, before any story or use case is written | They confirm the project brief |
| 1b | The stories and use cases are written | They confirm them, or correct them |
| 1c | You've recommended a tech stack and justified it, before anything is installed | They agree it, or change it |
| 2 | You recommend the next use case | They pick it |
| 2a | The Q&A for that use case is done, before any design or code | They confirm your summary |
| 3 | The design is drawn | They approve that design in words |
| 4 | Work is tested, reviewed and ready to commit | They ask for the commit, or allowed commits for this piece of work beforehand |
| 5 | Work is ready for production | They run the deploy script themselves |

Silence isn't a yes. A yes for one design or commit doesn't cover the next. The user can loosen gates 1 to 4 for a stated piece of work, for example "do this list without waiting for me". Write down what they loosened and for which work.

## Rules that always apply

- **Q&A first, twice over.** Once for the whole project before any story is written, and again before you start each use case. Find what you don't know, and raise what the user hasn't considered.
- **Tests first.** Write a failing test, then the code, then tidy up. A bug fix starts with a test that reproduces the bug.
- **No theory before a failing command.** For a bug, first make it fail on demand.
- **Someone else reviews it.** Two fresh reviewers check each piece of work before you offer to commit it.
- **One word for each thing.** Use the words in `GLOSSARY.md`, and add to it as they're agreed.
- **Design first.** No screen, or change to a screen, is coded before its design is approved.
- **Always draw in Paper.** Never swap in HTML pages, images or another tool. If you can't reach Paper, stop and tell the user.
- **Clear redundant drawings.** When a design is updated, move the drawings it replaces off its page in the same piece of work. Delete them only when the user says so.
- **Requirements and code stay in step.** Change one and you change the other in the same piece of work.
- **Every field is validated,** in the browser and on the server, with the same rules and messages.
- **Never deploy to production,** and never reword a command to get past the guard.
- **Say what happened.** Report failing tests, skipped steps and anything you couldn't check.
- **Write rules down.** When the user states a standing rule, add it to `CLAUDE.md` straight away, so they never have to repeat it.

## If you aren't Claude Code

The hooks in `template/.claude/` won't run, so do their work yourself:

- **At the start of each piece of work,** run `python3 scripts/requirements_tracker.py sync` and treat what it prints as open work.
- **Before you say you're done,** run `python3 scripts/requirements_tracker.py check`.
- **Before you open a design file,** check it's listed under "Where the designs are" in `requirements/README.md`.
- **Conversation log:** append each prompt and your reply to `logs/conversation-log.md`, if the user wants a log. Leave secrets out.
- **Production:** nothing blocks you automatically, so take extra care never to run `scripts/deploy-prod.sh` or change the production server. The script refuses without a terminal and a typed commit id, but don't rely on that.

If your tool reads a different rules file, point that file at `CLAUDE.md` rather than copying it.
