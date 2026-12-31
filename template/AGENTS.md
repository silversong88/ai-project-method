Read `CLAUDE.md` in this folder and follow it. It's the rule book for every AI assistant, not only Claude.

If you aren't Claude Code, the hooks in `.claude/` don't run for you. Do this by hand:

- Run `python3 scripts/requirements_tracker.py sync` when you start and `check` before you finish.
- Use only the design files listed under "Where the designs are" in `requirements/README.md`.
- Add each prompt and reply to `logs/conversation-log.md`, leaving out secrets.
- Never run `scripts/deploy-prod.sh` or change the production server.
