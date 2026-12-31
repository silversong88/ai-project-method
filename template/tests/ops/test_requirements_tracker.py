"""scripts/requirements_tracker.py keeps requirements/TRACKER.md in step with the user stories and use cases.

Every story and use case gets a row with its status, and a fingerprint of its text
from when it was last built. When a built item's text changes, it's flagged as
needing development, and every change is written to the tracker's change log.
"""
import json
import shutil
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "requirements_tracker.py"

PO_STORIES = """\
# User stories: Project Owner (PO)

Intro text.

---

### US-PO-01 · Record a new client
**As a** Project Owner, **I want to** record a client.

Acceptance criteria
- I can create a client.

### US-PO-02 · Build a quote
**As a** Project Owner, **I want to** build a quote.
"""

STAGE_1 = """\
# Use cases: Stage 1

---

## UC-01 · Capture a new client and quote
**Primary actor:** Project Owner

1. Create the client.
"""


class RequirementsTrackerTest(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.dir, ignore_errors=True)
        (self.dir / "user-stories").mkdir()
        (self.dir / "use-cases").mkdir()
        self.write("user-stories/project-owner.md", PO_STORIES)
        self.write("use-cases/stage-1.md", STAGE_1)

    # helpers

    def write(self, rel, text):
        (self.dir / rel).write_text(text)

    def edit(self, rel, old, new):
        path = self.dir / rel
        path.write_text(path.read_text().replace(old, new))

    def run_tracker(self, *args):
        return subprocess.run(
            [sys.executable, str(SCRIPT), *args, "--dir", str(self.dir)],
            capture_output=True, text=True,
        )

    def tracker(self):
        return (self.dir / "TRACKER.md").read_text()

    def row(self, item_id):
        for line in self.tracker().splitlines():
            if line.startswith(f"| {item_id} "):
                return [cell.strip() for cell in line.strip("|").split("|")]
        self.fail(f"no tracker row for {item_id}:\n{self.tracker()}")

    def hook(self):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "hook", "--dir", str(self.dir)],
            input=json.dumps({"hook_event_name": "UserPromptSubmit", "prompt": "hi"}),
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        if not result.stdout.strip():
            return ""
        return json.loads(result.stdout)["hookSpecificOutput"]["additionalContext"]

    # sync

    def test_sync_creates_a_row_for_every_story_and_use_case(self):
        self.assertEqual(self.run_tracker("sync").returncode, 0)
        self.assertEqual(self.row("US-PO-01")[:3], ["US-PO-01", "Record a new client", "Not started"])
        self.assertEqual(self.row("US-PO-02")[:3], ["US-PO-02", "Build a quote", "Not started"])
        self.assertEqual(self.row("UC-01")[:3], ["UC-01", "Capture a new client and quote", "Not started"])

    def test_check_passes_when_tracker_is_up_to_date(self):
        self.run_tracker("sync")
        result = self.run_tracker("check")
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_check_fails_when_a_story_is_missing_from_the_tracker(self):
        self.run_tracker("sync")
        self.write("user-stories/designer.md", "# Designer\n\n### US-DES-01 · See my work\nText.\n")
        result = self.run_tracker("check")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("US-DES-01", result.stdout)

    def test_new_story_is_added_logged_and_announced(self):
        self.run_tracker("sync")
        self.write("user-stories/designer.md", "# Designer\n\n### US-DES-01 · See my work\nText.\n")
        context = self.hook()
        self.assertEqual(self.row("US-DES-01")[2], "Not started")
        self.assertIn("US-DES-01", context)
        self.assertIn("US-DES-01 added", self.tracker())

    def test_changing_a_built_story_flags_it_for_development(self):
        self.run_tracker("sync")
        self.assertEqual(self.run_tracker("done", "US-PO-01", "--tests", "tests/clients.test.ts").returncode, 0)
        self.edit("user-stories/project-owner.md", "- I can create a client.", "- I can create and archive a client.")
        context = self.hook()
        self.assertEqual(self.row("US-PO-01")[2], "Changed")
        self.assertIn("US-PO-01", context)
        self.assertIn("needs development", context)
        self.assertIn("US-PO-01 changed after it was built", self.tracker())

    def test_changed_story_stays_flagged_until_rebuilt(self):
        self.run_tracker("sync")
        self.run_tracker("done", "US-PO-01")
        self.edit("user-stories/project-owner.md", "- I can create a client.", "- I can create and archive a client.")
        self.run_tracker("sync")
        self.run_tracker("sync")
        self.assertEqual(self.row("US-PO-01")[2], "Changed")
        self.assertNotEqual(self.run_tracker("check").returncode, 0)
        self.run_tracker("done", "US-PO-01")
        self.assertEqual(self.row("US-PO-01")[2], "Done")
        self.assertEqual(self.run_tracker("check").returncode, 0)

    def test_changing_an_unbuilt_story_is_logged_but_not_flagged(self):
        self.run_tracker("sync")
        self.edit("user-stories/project-owner.md", "build a quote.", "build and send a quote.")
        context = self.hook()
        self.assertEqual(self.row("US-PO-02")[2], "Not started")
        self.assertEqual(context, "")
        self.assertIn("US-PO-02 updated", self.tracker())

    def test_removed_story_is_marked_removed(self):
        self.run_tracker("sync")
        self.edit("user-stories/project-owner.md", "### US-PO-02 · Build a quote", "### Notes")
        self.run_tracker("sync")
        self.assertEqual(self.row("US-PO-02")[2], "Removed")
        self.assertIn("US-PO-02 removed", self.tracker())

    def test_done_records_tests_and_code_and_keeps_them_across_syncs(self):
        self.run_tracker("sync")
        self.run_tracker("done", "UC-01", "--tests", "tests/quote.test.ts", "--code", "src/quotes/")
        self.run_tracker("sync")
        row = self.row("UC-01")
        self.assertEqual(row[2:5], ["Done", "tests/quote.test.ts", "src/quotes/"])
        self.assertIn("UC-01 built", self.tracker())

    def test_set_status_marks_work_in_progress(self):
        self.run_tracker("sync")
        self.assertEqual(self.run_tracker("set", "US-PO-01", "In progress").returncode, 0)
        self.assertEqual(self.row("US-PO-01")[2], "In progress")

    def test_rejects_unknown_ids_and_statuses(self):
        self.run_tracker("sync")
        self.assertNotEqual(self.run_tracker("done", "US-XX-99").returncode, 0)
        self.assertNotEqual(self.run_tracker("set", "US-PO-01", "Whenever").returncode, 0)

    def test_change_log_keeps_earlier_entries(self):
        self.run_tracker("sync")
        self.run_tracker("done", "US-PO-01")
        self.write("user-stories/designer.md", "# Designer\n\n### US-DES-01 · See my work\nText.\n")
        self.run_tracker("sync")
        log = self.tracker().split("## Change log", 1)[1]
        self.assertIn("US-PO-01 built", log)
        self.assertIn("US-DES-01 added", log)

    # design map: the README says which Paper file and page holds each use case

    def write_readme(self, live_rows, map_rows):
        live = "\n".join(f"| {name} | {file_id} | Things |" for name, file_id in live_rows)
        mapped = "\n".join(f"| {item} | {file} | {page} |" for item, file, page in map_rows)
        self.write("README.md", textwrap.dedent("""\
            # Requirements

            ## Where the designs are

            Live design files:

            | Design file | File ID | Holds |
            |---|---|---|
            {live}

            | Design | Design file | Page |
            |---|---|---|
            {mapped}

            ## Roles
            """).format(live=live, mapped=mapped))

    LIVE = [("App designs · 1", "01AAAAAAAAAAAAAAAAAAAAAAA1")]

    def test_check_passes_when_every_use_case_is_mapped_to_a_live_file(self):
        self.write_readme(self.LIVE, [("UC-01", "App designs · 1", "UC-01 · Client and quote")])
        self.run_tracker("sync")
        result = self.run_tracker("check")
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_check_accepts_use_cases_with_no_screen_or_not_designed_yet(self):
        self.write("use-cases/stage-3.md", "# Stage 3\n\n## UC-11 · Final price\nText.\n\n## UC-52 · Sync\nText.\n")
        self.write_readme(self.LIVE, [
            ("UC-01", "App designs · 1", "UC-01 · Client and quote"),
            ("UC-11", "Not designed yet", ""),
            ("UC-52", "No screen", ""),
        ])
        self.run_tracker("sync")
        result = self.run_tracker("check")
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_check_fails_when_a_use_case_is_missing_from_the_design_map(self):
        self.write_readme(self.LIVE, [])
        self.run_tracker("sync")
        result = self.run_tracker("check")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("UC-01 isn't in the README's design map", result.stdout)

    def test_check_fails_when_the_design_map_names_a_file_that_isnt_live(self):
        self.write_readme(self.LIVE, [("UC-01", "App designs", "UC-01 · Client and quote")])
        self.run_tracker("sync")
        result = self.run_tracker("check")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("UC-01's design is mapped to \"App designs\", which isn't a live design file", result.stdout)

    def test_check_fails_when_a_mapped_design_has_no_page(self):
        self.write_readme(self.LIVE, [("UC-01", "App designs · 1", "")])
        self.run_tracker("sync")
        result = self.run_tracker("check")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("UC-01's design map row has no page", result.stdout)

    def test_check_fails_when_the_readme_has_no_design_map(self):
        self.write("README.md", "# Requirements\n\n## Roles\n")
        self.run_tracker("sync")
        result = self.run_tracker("check")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("README.md has no \"Where the designs are\" section", result.stdout)

    def test_hook_reports_design_map_problems_on_every_prompt(self):
        self.write_readme(self.LIVE, [])
        self.hook()
        context = self.hook()
        self.assertIn("UC-01 isn't in the README's design map", context)

    def test_hook_is_silent_when_there_is_no_requirements_folder(self):
        shutil.rmtree(self.dir)
        self.assertEqual(self.hook(), "")


if __name__ == "__main__":
    unittest.main()
