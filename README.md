# AI project method

A way of building software with an AI coding assistant, where a person decides what gets built and approves how it looks, and the AI does the work in between. It comes from a real business system built this way. Between mid-November and mid-December 2026, that project went from an empty folder to about 160 finished user stories and use cases, in 150 commits.

## Start a new project with it

1. Make a folder for the new project. Put in everything that describes the work: workflow diagrams, notes, examples of real jobs, screenshots.
2. Open your AI assistant in that folder.
3. Paste this, with the address of this repository:

```text
Read AGENTS.md in <address of this repository> and follow it to set up this project.
My source documents are in this folder. Start at phase 0, and stop at every gate for my answer.
```

If the repository is private, the assistant needs access to it: a signed-in `git` or `gh`, or a copy cloned to your machine.

## The method in one picture

```mermaid
flowchart TD
  A[0 Ground rules] --> B[1 Read the source documents]
  B --> Q[2 Project Q&A]
  Q --> C[2 Stories and use cases]
  C --> T[2 Tech stack, recommended and justified]
  T --> D[3 Pick the next use case]
  D --> E[4 Use case Q&A]
  E --> F[5 Design, desktop and mobile]
  F --> G{You approve?}
  G -- change it --> F
  G -- yes --> H[6 Build, tests first]
  H --> I[7 Check, review and record]
  I --> J{You try it}
  J -- something's off --> E
  J -- good --> L[Look back]
  L --> D
  I -. when you decide .-> K[8 You deploy]
```

## What's here

| Path | What it is |
|---|---|
| [AGENTS.md](AGENTS.md) | Where an AI starts: what to read, what to do, where to stop |
| [METHOD.md](METHOD.md) | The whole method, phase by phase |
| [guides/design-first.md](guides/design-first.md) | How screens are drawn, approved and kept in step with the app |
| [guides/sessions-and-handover.md](guides/sessions-and-handover.md) | Working across many AI sessions without losing the thread |
| [guides/lessons.md](guides/lessons.md) | What went wrong the first time, and what to do instead |
| [guides/prompts.md](guides/prompts.md) | Short prompts for you to use at each step |
| [template/process/](template/process/) | Working guides each project keeps: [Q&A sessions](template/process/qa-sessions.md), [choosing the tech stack](template/process/tech-stack.md), tests, bugs, reviews and looking back |
| [template/](template/) | Files to copy into the new project: rules, hooks, scripts and their tests, requirement templates |
| [start-project.sh](start-project.sh) | Copies the template in, without overwriting anything |

## What it needs

- **Any AI assistant that can edit files and run commands.** The hooks in the template run by themselves only in Claude Code. [AGENTS.md](AGENTS.md) says what other assistants do by hand.
- **A design tool the AI can draw in.** The original used [Paper](https://paper.design) through its MCP server. Figma or plain HTML mock-ups work too.
- **Python 3, bash and git** for the scripts. The method doesn't depend on any language or framework.

## Credits

The review by two separate reviewers, the glossary, the bug routine, the look back, complete slices, the test rules, asking questions in dependency order and the list of rejected ideas are adapted from [Matt Pocock's skills](https://github.com/mattpocock/skills) (MIT licence), rewritten to fit this method.

## Licence

[MIT](LICENSE).
