#!/usr/bin/env python3
"""PreToolUse hook: the AI may not deploy to production or change the production app.

Releases need the user's explicit approval, so the user runs scripts/deploy-prod.sh
themselves. This blocks Bash commands that would run it, or that name both the production
server and the production app (from project.conf).
"""
import json
import os
import re
import sys
from pathlib import Path

CONF = Path(os.environ.get("GUARD_CONF", Path(__file__).resolve().parents[2] / "project.conf"))
RUNS_DEPLOY = re.compile(
    r"(?:^|[;&|(\n]|\b(?:then|do|else)\s)\s*"          # where a command can start
    r"(?:\w+=\S*\s+)*"                                  # VAR=value in front of it
    r"(?:(?:sudo|exec|env|nohup|source|\.|bash|sh)\s+(?:-\S+\s+)*)*"
    r"(?:\S*/)?deploy-prod\.sh\b"
)
REASON = (
    "Production changes need the user's explicit approval. Don't run this yourself, and don't "
    "reword it to get past this check: ask the user to run it in their own terminal."
)


def read_conf():
    if not CONF.exists():
        return {}
    return dict(re.findall(r'^(\w+)="(.*)"\s*$', CONF.read_text(), re.M))


def names(word):
    """A pattern that finds the word on its own, not inside a longer name."""
    return re.compile(r"(?<![\w-])" + re.escape(word) + r"(?![\w-])")


def touches_production(command, conf):
    hosts = [conf.get("PROD_SSH", ""), *conf.get("PROD_ALIASES", "").split()]
    apps = [conf.get("PROD_APP_DIR", ""), conf.get("APP_NAME", "")]
    return (any(h and names(h).search(command) for h in hosts)
            and any(a and names(a).search(command) for a in apps))


def main():
    data = json.load(sys.stdin)
    if data.get("tool_name") != "Bash":
        return
    command = data.get("tool_input", {}).get("command", "")
    if RUNS_DEPLOY.search(command) or touches_production(command, read_conf()):
        json.dump({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": REASON,
        }}, sys.stdout)


if __name__ == "__main__":
    main()
