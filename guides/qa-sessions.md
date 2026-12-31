# Q&A sessions

A Q&A happens before any design, for every use case that isn't trivial. The aim is a flow that feels obvious and needs few clicks. The original project asked about 350 questions this way, in about 140 rounds.

## Prepare

1. Read the use case, its stories, the source documents, and the screens and code either side of it.
2. Write a short summary: the flow as written, and each step the system or AI could take over.
3. List what you don't know. Cross off anything you can find out yourself: facts are your job, decisions are the user's.
4. Put the rest in order. Note which questions depend on the answer to another.

## Ask

- **Two to four questions a round,** grouped by topic.
- **Ask only what can be answered now.** If a question depends on another that's still open, keep it for a later round. After each round, work out again what's now askable.
- **Start with what hurts.** "What takes the most time today?" changes the design more than any detail.
- **Give two to four options, each with its consequence.** Put your recommendation first and mark it.
- **Make each question stand alone.** The user may see only the question, not what you wrote before it.
- **Use real cases.** "A customer paid £2,000 of a £5,000 deposit today. What should the job show?" beats "How should part payments work?"
- **Pin down words.** If a word is vague, or used differently from `GLOSSARY.md`, ask which meaning is right and write it down there and then.
- **Point out contradictions.** If an answer doesn't match what the system does or an earlier decision, say so and ask which stands.
- **Challenge steps that exist out of habit.** Offer "drop it" as an option.

## What to cover

| Area | Ask |
|---|---|
| Trigger | What starts this? Could the system start it? |
| Who | Who does it, who can change it, who's told? |
| Automation | Can it happen by itself? Should a person confirm, or only be able to undo? |
| AI | Can it suggest, draft or check? What happens when it's wrong or unavailable? |
| Least input | What's the least someone must type? What can be worked out or filled in? |
| Exceptions | What if it's late, unpaid, cancelled, wrong, or done outside the system? |
| Undo | How is a mistake put right, and by whom? |
| Where | Which screen, and does it need a reminder somewhere? |
| Settings | Which values will change, and who changes them? |

## Stop when

No question is left open, every fact has been looked up, and you could write the main flow and every alternative flow without guessing. If only small things are left, choose sensible defaults and list them.

Then sum up what you've understood in a few lines, and **wait for the user to confirm it** before you change anything.

## Afterwards

1. Rewrite the use case and stories. Mark each decision "decided by the user, `<date>`", and note what it replaced.
2. Add ideas the user turned down to `requirements/not-doing.md`, with the reason. Update `GLOSSARY.md`.
3. Run `python3 scripts/requirements_tracker.py sync`.
4. Give the user a short summary, then start the design.

A good session usually ends with fewer steps, fields and screens than the use case started with. If yours adds them, look again.
