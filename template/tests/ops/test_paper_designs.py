"""The Paper hook keeps Claude on the live Paper files and the design map up to date.

Before a Paper call it blocks any file the README's design map doesn't list as live
(the retired file, a stray copy, a new file not added to the map yet). After Claude
first changes a Paper file in a session, it reminds Claude to update the map and the
Design lines, so development builds from the latest design.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

HOOK = Path(__file__).resolve().parents[2] / ".claude" / "hooks" / "paper_designs.py"
LIVE_ID = "01AAAAAAAAAAAAAAAAAAAAAAA1"
RETIRED_ID = "01BBBBBBBBBBBBBBBBBBBBBBB2"

README = textwrap.dedent(f"""\
    # Requirements

    ## Where the designs are

    | Design file | File ID | Holds |
    |---|---|---|
    | App designs · 1 | {LIVE_ID} | UC-01 |

    Retired: "App designs · 1 (retired, full)" ({RETIRED_ID}).

    | Design | Design file | Page |
    |---|---|---|
    | UC-01 | App designs · 1 | UC-01 · Client and quote |

    ## Roles
    """)


class PaperDesignsHookTest(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.dir, ignore_errors=True)
        (self.dir / "requirements").mkdir()
        (self.dir / "requirements" / "README.md").write_text(README)
        (self.dir / "state").mkdir()

    def run_hook(self, event, tool, tool_input, session="s1"):
        payload = {"hook_event_name": event, "tool_name": tool, "tool_input": tool_input, "session_id": session}
        env = {**os.environ, "PAPER_HOOK_REQUIREMENTS": str(self.dir / "requirements"),
               "PAPER_HOOK_STATE": str(self.dir / "state")}
        result = subprocess.run([sys.executable, str(HOOK)], input=json.dumps(payload),
                                capture_output=True, text=True, env=env)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)["hookSpecificOutput"] if result.stdout.strip() else None

    def before(self, tool, tool_input):
        return self.run_hook("PreToolUse", tool, tool_input)

    def after(self, tool, tool_input, session="s1"):
        out = self.run_hook("PostToolUse", tool, tool_input, session)
        return out["additionalContext"] if out else ""

    # before a Paper call

    def test_allows_calls_to_a_live_file(self):
        self.assertIsNone(self.before("mcp__paper__get_screenshot", {"fileId": LIVE_ID, "nodeId": "1-0"}))
        self.assertIsNone(self.before("mcp__paper__write_html", {"fileId": LIVE_ID, "html": "<div/>"}))

    def test_blocks_the_retired_file(self):
        out = self.before("mcp__paper__get_screenshot", {"fileId": RETIRED_ID, "nodeId": "1-0"})
        self.assertEqual(out["permissionDecision"], "deny")
        self.assertIn("isn't a live Paper file", out["permissionDecisionReason"])
        self.assertIn("requirements/README.md", out["permissionDecisionReason"])

    def test_blocks_a_new_file_until_it_is_added_to_the_map(self):
        new_id = "01CCCCCCCCCCCCCCCCCCCCCCC3"
        self.assertEqual(self.before("mcp__paper__write_html", {"fileId": new_id})["permissionDecision"], "deny")
        readme = self.dir / "requirements" / "README.md"
        readme.write_text(readme.read_text().replace(
            f"| App designs · 1 | {LIVE_ID} | UC-01 |",
            f"| App designs · 1 | {LIVE_ID} | UC-01 |\n| App designs · 3 | {new_id} | UC-60 |"))
        self.assertIsNone(self.before("mcp__paper__write_html", {"fileId": new_id}))

    def test_allows_calls_without_a_file(self):
        self.assertIsNone(self.before("mcp__paper__list_resources", {}))
        self.assertIsNone(self.before("mcp__paper__create_file", {"name": "App designs · 3"}))

    def test_does_nothing_without_the_requirements(self):
        shutil.rmtree(self.dir / "requirements")
        self.assertIsNone(self.before("mcp__paper__get_screenshot", {"fileId": RETIRED_ID}))

    def test_ignores_other_tools(self):
        self.assertIsNone(self.before("Read", {"fileId": RETIRED_ID}))

    # after a Paper change

    def test_the_first_change_reminds_about_redundant_drawings(self):
        context = self.after("mcp__paper__write_html", {"fileId": LIVE_ID, "html": "<div/>"})
        self.assertIn("redundant", context)
        self.assertIn("Old drawings · not used", context)

    def test_reminds_to_update_the_map_after_the_first_change_to_a_file(self):
        context = self.after("mcp__paper__write_html", {"fileId": LIVE_ID, "html": "<div/>"})
        self.assertIn("App designs · 1", context)
        self.assertIn("Where the designs are", context)
        self.assertIn("Design line", context)

    def test_reminds_once_per_file_per_session(self):
        self.after("mcp__paper__write_html", {"fileId": LIVE_ID})
        self.assertEqual(self.after("mcp__paper__update_styles", {"fileId": LIVE_ID}), "")
        self.assertIn("App designs · 1", self.after("mcp__paper__update_styles", {"fileId": LIVE_ID}, session="s2"))

    def test_always_reminds_after_pages_or_files_change(self):
        self.after("mcp__paper__write_html", {"fileId": LIVE_ID})
        self.assertIn("page", self.after("mcp__paper__create_page", {"fileId": LIVE_ID, "name": "UC-60 · New"}))
        self.assertIn("page", self.after("mcp__paper__update_pages", {"fileId": LIVE_ID}))
        self.assertIn("new Paper file", self.after("mcp__paper__create_file", {"name": "App designs · 3"}))

    def test_reminds_to_update_the_live_files_after_archiving_or_renaming_files(self):
        for tool in ("archive_resources", "unarchive_resources", "rename_resource"):
            context = self.after(f"mcp__paper__{tool}", {"resourceIds": [LIVE_ID]})
            self.assertIn("live files table", context)
            self.assertNotIn("None", context)

    def test_says_nothing_after_reading(self):
        self.assertEqual(self.after("mcp__paper__get_screenshot", {"fileId": LIVE_ID}), "")
        self.assertEqual(self.after("mcp__paper__find_nodes", {"fileId": LIVE_ID}), "")


if __name__ == "__main__":
    unittest.main()
