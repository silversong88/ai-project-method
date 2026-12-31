# Look back

After each use case, and after any bug that was hard to find. It takes a few minutes. It's about **how we work,** not the feature.

Do it in the session that did the work, before handing over. Ask:

- What did the user have to correct, or say twice?
- What did a review, a test or the user find that should have been caught earlier?
- What took a long time to find or work out?
- Which rule was ignored, unclear or no longer true?
- Which steps were slow or repeated by hand?

## Turn each answer into the strongest fix that fits

1. **An automatic check,** if a script could spot it: a test, a lint rule, a hook, a stage in `scripts/test-stages.txt`.
2. **A pointer,** if something was hard to find: one line saying where it is.
3. **A written rule,** only if it needs judgement. Reviews go in `process/review.md`, tests in `process/testing.md`, and rules for every session in `CLAUDE.md`.
4. **A deletion,** if a rule isn't earning its place.

Give the user up to three suggestions, most useful first, and make the ones they agree to. If nothing went wrong, say so and move on.
