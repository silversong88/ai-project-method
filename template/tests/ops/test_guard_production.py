"""The guard hook stops the AI deploying to production or changing the production app."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HOOK = Path(__file__).resolve().parents[2] / ".claude" / "hooks" / "guard_production.py"
CONF = """\
APP_NAME="myapp"
PROD_SSH="prodbox"
PROD_ALIASES="203.0.113.7"
PROD_APP_DIR="/srv/myapp"
"""


class GuardProductionTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.conf = Path(tmp.name) / "project.conf"
        self.conf.write_text(CONF)

    def run_hook(self, command, tool="Bash"):
        payload = {"hook_event_name": "PreToolUse", "tool_name": tool, "tool_input": {"command": command}}
        result = subprocess.run([sys.executable, str(HOOK)], input=json.dumps(payload), capture_output=True,
                                text=True, check=True, env={**os.environ, "GUARD_CONF": str(self.conf)})
        return json.loads(result.stdout)["hookSpecificOutput"] if result.stdout.strip() else None

    def assertDenied(self, command):
        out = self.run_hook(command)
        self.assertIsNotNone(out, f"expected deny for: {command}")
        self.assertEqual(out["permissionDecision"], "deny")
        self.assertIn("approval", out["permissionDecisionReason"])

    def assertAllowed(self, command):
        self.assertIsNone(self.run_hook(command), f"expected allow for: {command}")

    def test_blocks_running_the_deploy_script(self):
        for command in ("scripts/deploy-prod.sh", "bash scripts/deploy-prod.sh", "bash -x ./scripts/deploy-prod.sh",
                        "cd /work/myapp && scripts/deploy-prod.sh --yes", "X=1 scripts/deploy-prod.sh",
                        "git status\nscripts/deploy-prod.sh", "if true; then scripts/deploy-prod.sh; fi"):
            self.assertDenied(command)

    def test_blocks_touching_the_production_app(self):
        for command in ("ssh prodbox 'rm -rf /srv/myapp/current'", "rsync -a build/ prodbox:/srv/myapp/releases/x",
                        "scp app.tar 203.0.113.7:/srv/myapp/", "ssh prodbox 'systemctl restart myapp'"):
            self.assertDenied(command)

    def test_allows_ordinary_work(self):
        for command in ("git status", "ssh prodbox uptime", "cat scripts/deploy-prod.sh",
                        "cat scripts/test.sh scripts/deploy-prod.sh", "ls /srv/myapp"):
            self.assertAllowed(command)

    def test_ignores_other_tools(self):
        self.assertIsNone(self.run_hook("scripts/deploy-prod.sh", tool="Read"))

    def test_still_blocks_the_deploy_script_before_production_is_set_up(self):
        self.conf.write_text('APP_NAME="myapp"\nPROD_SSH=""\nPROD_ALIASES=""\nPROD_APP_DIR=""\n')
        self.assertDenied("scripts/deploy-prod.sh")
        self.assertAllowed("echo myapp")


if __name__ == "__main__":
    unittest.main()
