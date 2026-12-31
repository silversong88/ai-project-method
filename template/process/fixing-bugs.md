# Fixing bugs

For anything that isn't obvious at first look. The rule that matters most: **no theories until one command shows the bug.**

Never show passwords, keys or customers' details in what you run or report.

## 1. Make it fail on demand

Find one command that fails because of this bug: a test, a request to the dev server, a small script. It's good enough when:

- it shows **the exact symptom the user described**, not a different fault nearby
- it gives the same answer every time (for a bug that comes and goes, repeat it until it fails often)
- it takes seconds
- you've run it and seen it fail

If you can't get there, stop. Say what you tried and ask for what's missing, such as the steps, a screenshot or the record it happened on.

## 2. Shrink it

Remove data and steps one at a time, and rerun after each. Stop when everything left is needed for it to fail.

## 3. List the possible causes

Write three to five, most likely first. Each needs a prediction: "If it's this, then changing that will fix it." Show the user the list, since they may rule some out at once. Carry on without waiting.

## 4. Test one at a time

Change one thing per try. Mark temporary logging with a tag like `[DEBUG-a4f2]` so it's easy to find and remove. If the problem is speed, measure before you change anything.

## 5. Fix it

1. Turn the shrunken case into a test, and see it fail.
2. Fix the cause, not the symptom.
3. See the test pass, then rerun the original case from step 1.

If no test can reach the bug properly, that's a finding about the code. Tell the user.

## 6. Finish

- [ ] The original case works
- [ ] The new test passes, and so does the full suite
- [ ] Temporary logging and scripts are gone
- [ ] The commit message says what the cause was
- [ ] If the use case was wrong or silent, it's been corrected

Then do a short look back: what would have caught this sooner?
