"""start-project.sh gives a new project a working copy of the template, and never overwrites."""
import json
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class StartProjectTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name) / "new project"

    def run_in(self, *command, **kwargs):
        return subprocess.run(command, cwd=self.dir, capture_output=True, text=True, **kwargs)

    def start(self):
        return subprocess.run([str(ROOT / "start-project.sh"), str(self.dir)],
                              capture_output=True, text=True, check=True).stdout

    def test_a_new_project_passes_its_own_suite_and_check(self):
        self.start()
        suite = self.run_in("scripts/test.sh")
        self.assertEqual(suite.returncode, 0, suite.stdout + suite.stderr)
        self.assertEqual(self.run_in("python3", "scripts/requirements_tracker.py", "sync").returncode, 0)
        check = self.run_in("python3", "scripts/requirements_tracker.py", "check")
        self.assertEqual(check.returncode, 0, check.stdout)
        self.assertTrue((self.dir / ".git").is_dir())
        self.assertIn("logs/", (self.dir / ".gitignore").read_text())

    def test_every_hook_in_the_settings_exists_and_runs(self):
        self.start()
        settings = (self.dir / ".claude" / "settings.json").read_text()
        json.loads(settings)
        scripts = set(re.findall(r"\$CLAUDE_PROJECT_DIR/([\w./-]+\.py)", settings))
        self.assertEqual(len(scripts), 4)
        for script in scripts:
            self.assertTrue((self.dir / script).is_file(), script)

    def test_a_story_made_from_the_template_is_tracked(self):
        self.start()
        req = self.dir / "requirements"
        story = (req / "templates" / "user-story.md").read_text().replace("{{CODE}}", "ADM")
        (req / "user-stories" / "admin.md").write_text(story)
        case = (req / "templates" / "use-case.md").read_text().replace("{{nn}}", "01")
        (req / "use-cases" / "stage-1.md").write_text(case)
        out = self.run_in("python3", "scripts/requirements_tracker.py", "sync").stdout
        self.assertIn("US-ADM-01 is new", out)
        self.assertIn("UC-01 is new", out)
        readme = req / "README.md"
        header = "| Design | Design file | Page |\n|---|---|---|\n"
        self.assertIn(header, readme.read_text())
        readme.write_text(readme.read_text().replace(header, header + "| UC-01 | Not designed yet | |\n"))
        check = self.run_in("python3", "scripts/requirements_tracker.py", "check")
        self.assertEqual(check.returncode, 0, check.stdout)

    def test_a_new_project_carries_its_own_working_guides(self):
        self.start()
        rules = (self.dir / "CLAUDE.md").read_text()
        for path in ("GLOSSARY.md", "requirements/not-doing.md", "requirements/project-brief.md",
                     "requirements/tech-stack.md", "process/tech-stack.md",
                     "process/qa-sessions.md", "process/testing.md",
                     "process/fixing-bugs.md", "process/review.md", "process/look-back.md"):
            self.assertTrue((self.dir / path).is_file(), f"{path} wasn't copied")
            self.assertIn(path, rules, f"CLAUDE.md never points to {path}")

    def test_a_new_project_always_draws_in_paper_and_clears_redundant_drawings(self):
        self.start()
        rules = (self.dir / "CLAUDE.md").read_text()
        design = rules.split("## Design first")[1].split("\n## ")[0]
        self.assertIn("is designed in Paper", design)
        self.assertNotIn("{{", design)
        self.assertIn("redundant", design)
        self.assertIn("Old drawings · not used", design)

    def test_never_overwrites_what_is_there(self):
        self.dir.mkdir()
        (self.dir / "CLAUDE.md").write_text("mine")
        out = self.start()
        self.assertEqual((self.dir / "CLAUDE.md").read_text(), "mine")
        self.assertIn("  CLAUDE.md", out)


class LinksTest(unittest.TestCase):
    def test_links_between_the_documents_work(self):
        for doc in [*ROOT.glob("*.md"), *(ROOT / "guides").glob("*.md"),
                    *(ROOT / "template" / "process").glob("*.md")]:
            for link in re.findall(r"\]\((?!https?:)([^)#]+)", doc.read_text()):
                self.assertTrue((doc.parent / link).exists(), f"{doc.name} links to {link}")


if __name__ == "__main__":
    unittest.main()
