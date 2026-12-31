#!/usr/bin/env python3
"""Append each user prompt and Claude's response to logs/conversation-log.md.

Run by Claude Code hooks (UserPromptSubmit and Stop) with the hook JSON on stdin.
`--backfill <transcript.jsonl>` logs every exchange already in a transcript.

Keys and tokens in well-known formats are masked. A bare password can't be recognised, so
never paste one into a prompt; the log must stay git-ignored either way.
"""
import json
import os
import re
import sys
from datetime import datetime

PROJECT_DIR = os.environ.get(
    "CLAUDE_PROJECT_DIR",
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
)
LOG_PATH = os.path.join(PROJECT_DIR, "logs", "conversation-log.md")


SECRETS = re.compile(
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?-----END [A-Z ]*PRIVATE KEY-----"
    r"|\bsk-[A-Za-z0-9_-]{16,}|\bgh[pousr]_[A-Za-z0-9]{20,}|\bgithub_pat_\w{20,}|\bAKIA[0-9A-Z]{16}\b"
    r"|(?<=://)[^\s:/@]+:[^\s/@]+(?=@)",
    re.S,
)
LABELLED = re.compile(r"(?i)\b(password|passwd|secret|api[_ -]?key|token)(\s*[:=]\s*)(\S+)")


def mask(text):
    return LABELLED.sub(r"\1\2[masked]", SECRETS.sub("[masked]", text))


def append(text):
    text = mask(text)
    os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)
    new_file = not os.path.exists(LOG_PATH)
    with open(LOG_PATH, "a", encoding="utf-8") as f:
        if new_file:
            f.write("# Conversation log\n\nEvery prompt sent to Claude and the response it gave.\n")
        f.write(text)


def prompt_entry(prompt, session_id, when=None):
    when = when or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    return f"\n---\n\n## {when} · session {session_id[:8]}\n\n### Prompt\n\n{prompt.strip()}\n"


def response_entry(response):
    return f"\n### Response\n\n{response.strip() or '_(no text response)_'}\n"


def is_user_prompt(entry):
    msg = entry.get("message")
    return (
        entry.get("type") == "user"
        and not entry.get("isMeta")
        and isinstance(msg, dict)
        and isinstance(msg.get("content"), str)
    )


def assistant_text(entry):
    msg = entry.get("message")
    if entry.get("type") != "assistant" or not isinstance(msg, dict):
        return []
    content = msg.get("content")
    if not isinstance(content, list):
        return []
    return [b["text"] for b in content if b.get("type") == "text" and b.get("text", "").strip()]


def read_transcript(path):
    entries = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            try:
                entries.append(json.loads(line))
            except json.JSONDecodeError:
                pass
    return entries


def last_response(transcript_path):
    """All assistant text written since the most recent user prompt."""
    parts = []
    for entry in read_transcript(transcript_path):
        if is_user_prompt(entry):
            parts = []
        else:
            parts.extend(assistant_text(entry))
    return "\n\n".join(parts)


def backfill(transcript_path):
    session_id = os.path.splitext(os.path.basename(transcript_path))[0]
    out, parts, open_prompt = "", [], False
    for entry in read_transcript(transcript_path):
        if is_user_prompt(entry):
            if open_prompt:
                out += response_entry("\n\n".join(parts))
            when = entry.get("timestamp", "")[:19].replace("T", " ") + " UTC"
            out += prompt_entry(entry["message"]["content"], session_id, when)
            parts, open_prompt = [], True
        else:
            parts.extend(assistant_text(entry))
    if open_prompt and parts:
        out += response_entry("\n\n".join(parts))
    append(out)


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "--backfill":
        backfill(sys.argv[2])
        return
    data = json.load(sys.stdin)
    event = data.get("hook_event_name")
    session_id = data.get("session_id", "unknown")
    if event == "UserPromptSubmit":
        append(prompt_entry(data.get("prompt", ""), session_id))
    elif event == "Stop":
        response = ""
        if data.get("transcript_path") and os.path.exists(data["transcript_path"]):
            response = last_response(data["transcript_path"])
        response = response or data.get("last_assistant_message", "")
        append(response_entry(response))


if __name__ == "__main__":
    main()
