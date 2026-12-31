# Writing tests worth having

Read this before you write the first test for a piece of work.

## The loop

One test, then just enough code to pass it, then the next test. Don't write all the tests first: you'd be testing what you imagine, not what you've learned. Tidy up between steps while everything passes, and leave larger restructuring for the review.

## What to test

- **What someone using it would notice,** through the same functions the app uses. If a test breaks when you tidy the code but nothing visible changed, it's testing the wrong thing.
- **Pick the highest sensible point.** One test through the real server function often beats five on its helpers. Decide where the tests go, and tell the user in a line if it matters.
- **Name tests after behaviour:** "a voided payment doesn't count towards the balance".

## Expected results come from outside the code

- Use a known answer: a worked example from the user, the story's own figures, a real past job.
- Never work out the expected value the way the code does. That test can't fail.

```text
Bad:   expect(total(items)).toBe(items.reduce((sum, i) => sum + i.price, 0))
Good:  expect(total([£10.00, £5.00])).toBe(£15.00)
```

## Stand-ins for other services

- Replace only what's outside the system: payment, email, AI, the clock. Never your own code.
- **A stand-in must behave like the real thing.** Copy its answers and its errors from a recorded reply or the service's documentation. If you guessed, say so.
- Use a real test database, not a pretend one.
