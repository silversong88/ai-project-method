# Q&A sessions

There are two, and neither is skipped:

| | When | About |
|---|---|---|
| **Project Q&A** | Once, after reading the source documents and before writing any story or use case | The whole project |
| **Use case Q&A** | Every time, before starting work on a use case | That use case only |

Both do the same two jobs:

1. **Find the gaps.** What don't you know, what's unclear, and where do the sources disagree?
2. **Prompt the user to think.** Raise what matters that they haven't mentioned, since they can't tell you about something they haven't thought of.

The second job is the easier one to forget. A Q&A that only clears up your own questions is half done.

## Prepare

1. Read everything relevant first. Never ask what the documents, the code or an earlier answer already says.
2. Go through the checklist below for this kind of Q&A. Mark each line **known**, **gap** (you need an answer) or **not considered** (nobody has mentioned it).
3. Look up any facts you can. Facts are your job, decisions are the user's.
4. Drop what truly doesn't apply. Put the rest in order, noting which questions depend on another answer.

## Ask

- **Two to four questions a round,** grouped by topic. Take as many rounds as it needs.
- **Ask only what can be answered now.** If a question depends on another that's still open, keep it for a later round. After each round, work out again what's now askable.
- **Give two to four options, each with its consequence.** Put your recommendation first and mark it. For open questions, like "what takes the most time today?", let them answer in their own words.
- **Say why it matters when you raise something new.** One line, with a real example: "You haven't mentioned refunds. If a customer cancels after paying, who can give the money back, and does it change the totals?"
- **"Not now" is a good answer.** Record it, so it's a decision and not an oversight.
- **Make each question stand alone.** The user may see only the question, not what you wrote before it.
- **Use real cases.** "A customer paid £2,000 of a £5,000 deposit today. What should the job show?" beats "How should part payments work?"
- **Follow surprises.** If an answer changes your picture, ask about that before going on with your list.
- **Pin down words.** If a word is vague, or used differently from `GLOSSARY.md`, ask which meaning is right and write it down there and then.
- **Point out contradictions.** If an answer doesn't match the documents, the system or an earlier decision, say so and ask which stands.
- **Challenge steps that exist out of habit.** Offer "drop it" as an option.
- **End with an open question:** "What haven't I asked that I should have?"

If the user doesn't know, find out who does. Write the question under open questions with that person's name, and say what can go ahead without it.

## Project Q&A checklist

| Area | Find out, or raise |
|---|---|
| Purpose | What problem is this solving, and why now? What does it cost to do nothing? |
| Success | How will they know it worked, in something they can count? |
| Today | How is it done now, what hurts most, and which parts work well and should stay? |
| People | Who uses it, who's affected but doesn't use it, and who decides when they disagree? |
| Permissions | Who mustn't see or do what? What happens when someone leaves? |
| Scope | What must the first useful version do? What is it not going to do? |
| Exceptions | What goes wrong in real life, and how often? Ask for the last awkward case. |
| Information | What must be recorded, who owns it, what's brought over from today, and how long is it kept? |
| Money | Does it handle payments, prices, tax or refunds? |
| Other systems | What must it connect to, and what happens when that's down? |
| Law and privacy | Whose personal data is it, and are there rules for the trade, records or accessibility? |
| Messages | Who needs to be told what, and by which route? |
| Where it's used | Phones, desks, on site, poor signal, shared computers, other languages? |
| Size | How many people and records now, and in two years? |
| When it fails | How long could they manage without it? What about backups? |
| AI | Where could it help, where must a person decide, and what will it cost? |
| Getting started | Who tries it first, how do people learn it, and does the old way run alongside? |
| Limits | Deadline, budget, who looks after it afterwards, and tools they must or mustn't use? |

**Afterwards:** write `requirements/project-brief.md` from the answers. Put new words in `GLOSSARY.md`, and ideas turned down for good in `requirements/not-doing.md`. Sum it up and wait for the user to confirm it. **Only then write the stories and use cases.**

## Use case Q&A checklist

Read the use case, its stories, the project brief, the source documents, and the screens and code either side of it. Start with a short summary: the flow as written, and each step the system or AI could take over.

| Area | Find out, or raise |
|---|---|
| Still right? | Has anything changed since this was written? Is it still needed? |
| Trigger | What starts this? Could the system start it? |
| Who | Who does it, who can change it, who's told, and who mustn't see it? |
| Today | How is it done now, and what takes the most time? |
| Automation | Can it happen by itself? Should a person confirm, or only be able to undo? |
| AI | Can it suggest, draft or check? What happens when it's wrong or unavailable? |
| Least input | What's the least someone must type? What can be worked out or filled in? |
| Limits | What are the smallest, largest and strangest values? |
| Exceptions | What if it's late, unpaid, cancelled, wrong, or done outside the system? |
| Two at once | What if two people do it together, or someone stops half way? |
| Undo | How is a mistake put right, and by whom? |
| Where | Which screen, on what device, and does it need a reminder somewhere? |
| Knock-on effects | What else changes: other use cases, totals, reports, messages, old records? |
| Settings | Which values will change, and who changes them? |
| Proof | What must be recorded about who did what, and when? |
| Done | How will the user test it with a real case? |

A simple use case may need only one round, but it still gets one. Go through the checklist, raise what hasn't been considered, and let the user confirm.

**Afterwards:**

1. Sum up what you've understood and wait for the user to confirm it.
2. Rewrite the use case and its stories. Mark each decision "decided by the user, `<date>`", and note what it replaced.
3. Update `GLOSSARY.md` and `requirements/not-doing.md`, and `requirements/project-brief.md` if the answer changes the whole project.
4. Fill in the use case's **Q&A** line with the date.
5. Run `python3 scripts/requirements_tracker.py sync`, then start the design.

A good use case Q&A usually ends with fewer steps, fields and screens than it started with. If yours adds them, look again.

## Stop when

Every line of the checklist is known, decided, marked "not now", or listed as an open question with a name against it, and you could write the result without guessing. If only small things are left, choose sensible defaults and list them in the summary.
