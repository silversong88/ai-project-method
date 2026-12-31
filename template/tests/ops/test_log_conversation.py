"""The log hook records each prompt and response, and masks keys it can recognise."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HOOK = Path(__file__).resolve().parents[2] / ".claude" / "hooks" / "log_conversation.py"


class LogConversationTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)

    def send(self, **payload):
        subprocess.run([sys.executable, str(HOOK)], input=json.dumps({"session_id": "abcdef123456", **payload}),
                       text=True, check=True, env={**os.environ, "CLAUDE_PROJECT_DIR": str(self.dir)})
        return (self.dir / "logs" / "conversation-log.md").read_text()

    def test_logs_the_prompt_then_the_response(self):
        self.send(hook_event_name="UserPromptSubmit", prompt="Build UC-01")
        log = self.send(hook_event_name="Stop", last_assistant_message="Done, tests pass.")
        self.assertLess(log.index("Build UC-01"), log.index("Done, tests pass."))
        self.assertIn("session abcdef12", log)

    def test_logs_the_response_from_the_transcript(self):
        transcript = self.dir / "t.jsonl"
        transcript.write_text("\n".join(json.dumps(e) for e in [
            {"type": "user", "message": {"content": "hi"}},
            {"type": "assistant", "message": {"content": [{"type": "text", "text": "Hello back"}]}},
        ]))
        self.assertIn("Hello back", self.send(hook_event_name="Stop", transcript_path=str(transcript)))

    def test_masks_keys_and_labelled_passwords(self):
        fake_key = "sk-" + "a1b2" * 8
        log = self.send(hook_event_name="UserPromptSubmit",
                        prompt=f"use {fake_key} and password: hunter2 at postgres://bob:pw123@localhost/db")
        for secret in (fake_key, "hunter2", "pw123"):
            self.assertNotIn(secret, log)
        self.assertIn("localhost/db", log)


if __name__ == "__main__":
    unittest.main()
