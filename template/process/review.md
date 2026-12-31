# Review before a commit

Every piece of work gets a review by reviewers who didn't write it. The one who wrote the code is the least likely to see what's missing.

## How

Use **two separate reviewers,** each starting fresh. In Claude Code these are two subagents running side by side. In other tools, open a new session for each. Give each one only:

- the changes: `git diff HEAD`, plus new files from `git ls-files --others --exclude-standard`
- the documents it checks against
- its brief, below

If several sessions share the folder, name the files that belong to this work.

**Reviewer 1: is it what was asked for?** Give it the stories, use cases and approved design.

> Compare these changes with the requirements. List: criteria that are missing or half done; behaviour nobody asked for; and anything that looks done but is wrong. Quote the criterion for each. Say which criteria have no test. Don't change any files.

**Reviewer 2: is it well made?** Give it `CLAUDE.md`, `GLOSSARY.md` and `process/testing.md`.

> Check these changes against the project's written rules, and quote the rule for each break. Then look for: missing permission checks, unchecked input, exposed private data, database changes that could lose data, copied logic, misleading names, code nobody needs yet, and tests that can't fail. Say which are rule breaks and which are opinions. Skip anything the automatic checks already catch. Don't change any files.

Keep the two reports apart. Work can pass one and fail the other.

## Afterwards

1. Check each finding yourself. Reviewers can be wrong.
2. Fix the real ones, tests first, and run the full suite again.
3. Tell the user what was found, what was fixed, and what you left and why.

Repeat the review only if the fixes were large. For a change of wording or a few plain lines, read the diff yourself instead and say that's what you did.
