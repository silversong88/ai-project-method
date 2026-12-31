# Recommending the tech stack

Do this once the stories and use cases are confirmed, and before the first use case is picked. Do it again, for one part only, if a later need doesn't fit what was chosen.

The AI recommends and explains. The user decides. Nothing is installed and no application code is written until they do.

## 1. Work out what the choice depends on

Take these from the brief, stories and use cases, and give the ID or section each one comes from:

- what it must do that not every tool does well: live updates, working offline, large files, printing, heavy reports
- how many people and records, now and in two years
- the devices it's used on, and the systems it must connect to
- privacy, security and where data may be kept
- where it will run, and what's already running there
- the budget, for building it and for every month after
- who looks after it, and what they already know
- anything the user said they must or mustn't use

If something that would change the choice is missing, ask about it first.

## 2. Look things up

Tools, prices and support dates change, and what you remember may be out of date. For each serious candidate, check its own website or documentation for the current stable version, how long it's supported, its licence, its price, and whether it works with the rest and with the server. Note the link and the date you checked. If you couldn't check something, say so.

## 3. Choose

- **Start with the fewest parts that meet the need.** Each extra part is one more thing to update, pay for and fix.
- **Prefer well-established tools** with good documentation. They're better supported, and an AI makes fewer mistakes with them.
- **Prefer one language throughout,** so each field rule is written once and runs in the browser and on the server.
- **It must suit this method:** quick automated tests, a separate test database, database changes kept as files, and deploys that can be undone.
- **Consider buying or using something ready-made** for the whole job or a part of it, and say so if that's the better answer.
- If the user already has a preference, assess it fairly. Go with it unless it causes a real problem, and say what that problem is.

Cover each part the project needs, and mark the rest "not needed": application framework, database, field rules, sign-in, styling, file storage, background jobs, messages, AI, tests, hosting, backups and error reporting.

## 4. Present it

Write it in `requirements/tech-stack.md`, then give the user a short version in plain words. They may not be technical, so say what each part does and what the choice means for them.

- **The recommendation** in a sentence or two, and the main reason.
- **Each part:** the choice, what it does, why it fits *this* project (with the requirement it answers), and its main drawback.
- **One or two real alternatives** for the choices that are hard to change later, usually the framework, database and hosting. Say why each came second, and what would make it the better choice.
- **Cost:** to start, each month, and what makes it go up.
- **How hard it would be to change later,** for each main part.
- **Risks,** and anything you're unsure of.

"It's popular" or "it's modern" isn't a reason. If a choice doesn't trace back to something this project needs, leave it out.

If one risky part could sink the plan, suggest a small throwaway trial of just that part before deciding.

## 5. After the user agrees

1. Date the approval in `requirements/tech-stack.md`, and note anything they changed.
2. Fill in the short table in `CLAUDE.md`, with how to start, test and update the app.
3. Set up the empty project. Add its checks to `scripts/test-stages.txt` and see `scripts/test.sh` pass.
4. Put options they ruled out for good in `requirements/not-doing.md`.

Later changes to the stack need the user's agreement too, including a new paid service or a large new dependency.
