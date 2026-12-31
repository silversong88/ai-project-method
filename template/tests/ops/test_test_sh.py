"""scripts/test.sh runs every stage side by side and reports each one."""
import os
import subprocess
import tempfile
import time
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "test.sh"


class TestShTest(unittest.TestCase):
    def run_stages(self, text):
        with tempfile.NamedTemporaryFile("w", suffix=".txt") as stages:
            stages.write(text)
            stages.flush()
            return subprocess.run(["bash", str(SCRIPT)], capture_output=True, text=True,
                                  env={**os.environ, "TEST_STAGES_FILE": stages.name})

    def test_passes_when_every_stage_passes(self):
        result = self.run_stages("# a comment\n\none|true\ntwo|echo quiet")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("✓ one", result.stdout)
        self.assertIn("✓ two", result.stdout)
        self.assertIn("All 2 stages passed", result.stdout)

    def test_runs_the_rest_when_one_fails_and_shows_only_its_output(self):
        result = self.run_stages("bad|echo went wrong; exit 3\ngood|echo all fine\n")
        self.assertEqual(result.returncode, 1)
        self.assertIn("✗ bad", result.stdout)
        self.assertIn("went wrong", result.stdout)
        self.assertIn("✓ good", result.stdout)
        self.assertNotIn("all fine", result.stdout)
        self.assertIn("1 of 2 stages failed", result.stdout)

    def test_fails_when_there_is_nothing_to_run(self):
        self.assertEqual(self.run_stages("# only a comment\n").returncode, 1)

    def test_runs_the_stages_at_the_same_time(self):
        started = time.monotonic()
        self.run_stages("".join(f"s{i}|sleep 1\n" for i in range(5)))
        self.assertLess(time.monotonic() - started, 3)


if __name__ == "__main__":
    unittest.main()
