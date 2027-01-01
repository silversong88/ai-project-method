# The method

Four ideas hold it together:

1. **Documents drive the code.** User stories and use cases say what the system does. Code that isn't in them isn't finished, and a story that has changed since it was built is open work.
2. **Decide before you draw, draw before you build.** An answer is quicker to change than a drawing, and a drawing is quicker to change than code.
3. **The user holds the gates.** They choose what's next, approve each design, and are the only one who can deploy.
4. **Rules are enforced by scripts where possible.** An AI forgets between sessions. Hooks, tests and checks don't.

## Phase 0: ground rules

Do this before any product work. Every later session relies on it.

**Ask the user** (skip what they've already told you):

- What is it, in a sentence? The project Q&A in phase 2 goes deeper.
- Where does development run, and where will production run? What else is on those machines that mustn't be disturbed?
- What are the addresses for each, and who controls the domain names?
- Can you reach Paper? Every mock-up is drawn there, so check now by listing its files. If you can't, help the user [connect it](guides/design-first.md#always-use-paper).
- Is there any technology they must use, or want to avoid? Don't choose the tech stack yet. You'll recommend one at the end of phase 2, once the requirements show what's needed.
- Should the requirements be committed? Recommend yes if the repository is private. They're ignored by default, because they can hold customer names and business detail.
- Do they want every prompt and reply logged locally? The log is on by default.

**Set up:**

| What | Where |
|---|---|
| The rule book, read at the start of every session | `CLAUDE.md` (from `CLAUDE.template.md`) |
| The production guard, conversation log, tracker and design-map hooks | `.claude/` |
| The test runner, which is also the deploy gate | `scripts/test.sh`, stages in `scripts/test-stages.txt` |
| The deploy script only a person can run | `scripts/deploy-prod.sh`, settings in `project.conf` |
| The requirements tracker | `scripts/requirements_tracker.py` |
| Tests for all of the above | `tests/ops/` |
| The project brief, glossary and list of rejected ideas | `requirements/project-brief.md`, `GLOSSARY.md`, `requirements/not-doing.md` |
| The tech stack, with the reasons for it | `requirements/tech-stack.md` |
| Working guides for Q&A, the tech stack, tests, bugs, reviews and looking back | `process/` |

Run `scripts/test.sh`, which also tests the guard. Then make the first commit, if the user agrees.

## Phase 1: read the source documents

Read everything the user supplied, including diagrams and examples of real work. Then report back:

- the kinds of people involved, what each one does, and which of them will use the system
- the stages work goes through, from first contact to finished
- what the documents don't say, or disagree on, as a numbered list. These start the project Q&A

Real examples matter most. They show the exceptions that a tidy workflow diagram leaves out.

**Start the glossary.** Fill in `GLOSSARY.md` with the words the business uses, one agreed word for each thing. Ask about any word that means two things, or two words that mean one. It grows during every Q&A.

**Draw a process map if the workflow is complicated.** Make a Mermaid diagram of how the business works, and give every step a permanent code (`s0001`, `s0002`…). The user can then reply "s0067 comes before s0063". Codes never change meaning and are never reused. Mark steps where AI could help differently. The original project drew this map nine days in and found large corrections, so draw it now.

## Phase 2: project Q&A, stories and use cases, tech stack

### First, the project Q&A

**Don't write a story or use case until this is done.** The source documents say what someone thought to write down. This Q&A finds what's missing, and gets the user thinking about things they haven't considered: exceptions, permissions, privacy, what happens when something fails, what the first version leaves out.

Follow the project half of [process/qa-sessions.md](template/process/qa-sessions.md). Write the answers into `requirements/project-brief.md`, sum them up, and wait for the user to confirm.

### Then, the stories and use cases

Write them from the confirmed brief and the source documents, into `requirements/`, using the files in `requirements/templates/`.

- **User stories** (`US-<ROLE>-<nn>`), one file per role: what a person needs and why, with acceptance criteria that can be tested.
- **Use cases** (`UC-<nn>`), one file per stage or area: who acts, what must be true first, the main flow in numbered steps, the alternative flows (`2a`, `2b`…) and how things stand at the end.
- **`README.md`:** roles, stages, ID scheme, index, design map, open questions. Keep it short: it's an index.

Add each use case to the design map as "Not designed yet", then run `python3 scripts/requirements_tracker.py sync`. The tracker lists every item with its status, tests, code and a fingerprint of its text. If a finished item's text changes, it becomes **Changed**, and the next prompt tells the AI it needs development.

**Gates 1a and 1b:** the user has confirmed the project brief, and then confirms or corrects the stories and use cases.

### Last, the tech stack

**Recommend what to build it with, and justify it.** This waits until now because the requirements should decide the technology, not the other way round.

Follow [process/tech-stack.md](template/process/tech-stack.md). Tie every choice to something this project needs, check current versions, prices and support dates instead of relying on memory, and give real alternatives for the choices that are hard to change. Write it in `requirements/tech-stack.md`, and explain it to the user in plain words.

**Gate 1c:** the user agrees the tech stack. Until then, install nothing and write no application code. Afterwards, record it in `CLAUDE.md`, set up the empty project, and add its checks to `scripts/test-stages.txt`.

## Phase 3: pick the next use case

Work on one use case at a time. Recommend one, and say why in a few lines:

- what depends on it, and what it depends on
- whether the user could try it with real work the same day
- what the smallest useful version is, and what can wait

Start with the one that creates the records everything else needs. After that, finish what's broken or marked Changed before starting something new.

**If it's too big for one session, slice it.** Each slice is thin but complete: it goes from the screen to the database, and the user can try it when it's done. "Record a payment, one method, no refunds" is a slice. "All the database tables" isn't. For each, write down what must be finished first, using `requirements/templates/plan.md`, and do any tidying that makes the slices easier before them.

Check `requirements/not-doing.md` before you suggest anything new.

**Gate 2:** the user picks.

## Phase 4: use case Q&A

**Do this before starting any use case, every time.** Never go straight from a written use case to a design. It was written early, with the whole project in mind. This Q&A looks at one use case closely: it finds what's still unknown, and raises what the user hasn't thought of. It also looks for steps to remove, because a first draft usually describes how work is done by hand today.

Follow the use case half of [process/qa-sessions.md](template/process/qa-sessions.md). Don't ask again what the project Q&A settled, unless something has changed. A simple use case may need only one round.

Sum up what you've understood and wait for the user to confirm it. Then **rewrite the use case and stories from the answers**, with the date and who decided, and run `sync`. New or changed words go in `GLOSSARY.md`, and ideas the user turned down go in `requirements/not-doing.md`. An answer that lives only in the chat is lost.

## Phase 5: design

Draw every screen and state in Paper, at desktop (1440 wide) and mobile (390 wide), including errors, empty states and a list of every field with its rules and messages. [guides/design-first.md](guides/design-first.md) has the details.

**Gate 3:** show the user, change it until they approve, and record the approval on the use case's **Design** line. Copy the approved field rules into the stories as acceptance criteria.

Work with no screen skips this phase.

## Phase 6: build

Read [process/testing.md](template/process/testing.md) first. For a bug, follow [process/fixing-bugs.md](template/process/fixing-bugs.md).

1. Mark the items: `python3 scripts/requirements_tracker.py set <ID> "In progress"`.
2. Take one acceptance criterion. Write a test for it and see it fail, for the right reason.
3. Write the least code that passes. Tidy up while it stays green. Then take the next one, until every criterion has at least one test.
4. Within a slice, go inside out: rules and sums first, then the database and server, then the screen.
5. If something has to differ from the design, change the design too. If it's more than a detail, ask again.

Keep logic out of screen code so it can be tested without a browser. Write each field rule once and use it in both the browser and the server. The server's answer is the one that counts.

## Phase 7: check, review and record

A piece of work is finished when all of these are true:

- [ ] `scripts/test.sh` passes, every stage
- [ ] The screens have been opened and used in the running app, on desktop and phone sizes
- [ ] Two fresh reviewers have checked it, one against the requirements and one against the rules, and their real findings are fixed ([process/review.md](template/process/review.md))
- [ ] Any test data made for that has been removed
- [ ] Stories and use cases describe what was built
- [ ] The designs match the app, redundant drawings are off their pages, and the design map is right
- [ ] Items are marked done: `python3 scripts/requirements_tracker.py done <ID> --tests <paths> --code <paths>`
- [ ] `python3 scripts/requirements_tracker.py check` passes

Then tell the user what to try and where, what you decided for them, which tests you added, what the review found, how the tracker changed, and what you couldn't check.

**Gate 4:** commit when the user asks. One piece of work per commit, with the story and use case IDs in the subject.

**Then the user tries it with real work.** Don't skip this. In the original project, putting one real order through found several faults that a passing test suite hadn't. Treat what they find like this:

- **It doesn't do what the use case says:** it's a bug. Follow [process/fixing-bugs.md](template/process/fixing-bugs.md).
- **It does, but the use case is wrong:** go back to phase 4. Change the requirement first, then the code.

**Look back.** After each use case, spend a few minutes on how the work went, and turn what went wrong into an automatic check or a rule ([process/look-back.md](template/process/look-back.md)). Suggest up to three changes, and make the ones the user agrees to.

## Phase 8: deploy

Leave production until there's enough to be useful, but plan it before the first deploy: the server's software, database, secrets, service, `scripts/remote/activate.sh` and `scripts/remote/restart.sh`, backups, and removing test data.

**Gate 5:** the user runs `scripts/deploy-prod.sh` in their own terminal and types the commit id. The script refuses anything that isn't committed, on `main` and passing its tests. It checks the site afterwards and puts the previous release back if it's down. It can't undo a database migration. The AI never runs it.

The original project hadn't deployed to production when this was written. The deploy script is tested against a stand-in server only, so try it on a spare server or a harmless first release before you depend on it.

## Every few weeks

- Run `check` and clear anything Changed or stuck In progress.
- Look for uncommitted work, unused code from dropped ideas and out-of-date designs. Ask the user whether the "Old drawings · not used" page can be emptied.
- Look at the test times. Speed the suite up with caching and running things side by side, never by skipping tests.
- Move old detail out of `CLAUDE.md` and `requirements/README.md`.
