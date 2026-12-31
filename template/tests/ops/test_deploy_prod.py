"""scripts/deploy-prod.sh only ships tested, committed code, and only after a person approves it.

Each test builds a throwaway git repo holding a copy of the script, and swaps ssh for a
fake that runs the remote commands locally against a temporary "server" folder.
"""
import os
import pty
import select
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "deploy-prod.sh"
FAKE_SSH = '#!/usr/bin/env bash\nshift\nexec bash -c "$*"\n'


class DeployProdTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        self.repo = self.tmp / "repo"
        self.server = self.tmp / "server" / "myapp"
        self.health = self.tmp / "health"
        (self.repo / "scripts").mkdir(parents=True)
        shutil.copy(SCRIPT, self.repo / "scripts" / "deploy-prod.sh")
        self.set_test_result(passing=True)
        self.write_conf()
        (self.repo / ".gitignore").write_text("logs/\n")
        (self.repo / "app.txt").write_text("v1\n")
        fake_ssh = self.tmp / "fake-ssh"
        fake_ssh.write_text(FAKE_SSH)
        fake_ssh.chmod(0o755)
        self.env = {**{k: v for k, v in os.environ.items() if k != "CLAUDECODE"},
                    "DEPLOY_SSH": str(fake_ssh), "DEPLOY_HEALTH_RETRIES": "1"}
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.email", "test@example.com")
        self.git("config", "user.name", "Test")
        self.commit("first")

    def write_conf(self, ssh="fakebox"):
        (self.repo / "project.conf").write_text(
            f'APP_NAME="myapp"\nPROD_SSH="{ssh}"\nPROD_ALIASES=""\n'
            f'PROD_APP_DIR="{self.server}"\nPROD_HEALTH_URL="file://{self.health}"\n')

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.repo, check=True, capture_output=True, text=True).stdout

    def commit(self, message):
        self.git("add", "-A")
        self.git("commit", "-q", "-m", message)
        return self.sha()

    def sha(self):
        return self.git("rev-parse", "--short", "HEAD").strip()

    def set_test_result(self, passing):
        test_sh = self.repo / "scripts" / "test.sh"
        test_sh.write_text(f"#!/usr/bin/env bash\nexit {0 if passing else 1}\n")
        test_sh.chmod(0o755)

    def run_without_terminal(self, **env):
        return subprocess.run(["bash", "scripts/deploy-prod.sh"], cwd=self.repo, env={**self.env, **env},
                              stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=60)

    def run_in_terminal(self, typed):
        """Run the script with a real terminal, typing `typed` at the approval prompt."""
        main_fd, sub_fd = pty.openpty()
        proc = subprocess.Popen(["bash", "scripts/deploy-prod.sh"], cwd=self.repo, env=self.env,
                                stdin=sub_fd, stdout=sub_fd, stderr=sub_fd, start_new_session=True)
        os.close(sub_fd)
        output, sent = b"", False
        while True:
            if not select.select([main_fd], [], [], 30)[0]:
                proc.kill()
                self.fail(f"deploy script hung; output so far:\n{output.decode()}")
            try:
                chunk = os.read(main_fd, 4096)
            except OSError:
                break
            if not chunk:
                break
            output += chunk
            if not sent and b"to approve" in output:
                os.write(main_fd, typed.encode() + b"\n")
                sent = True
        proc.wait(timeout=30)
        os.close(main_fd)
        return proc.returncode, output.decode()

    def assertRefused(self, typed, reason):
        code, out = self.run_in_terminal(typed)
        self.assertNotEqual(code, 0)
        self.assertIn(reason, out)
        self.assertFalse(self.server.exists())

    def current(self):
        return (self.server / "current" / "REVISION").read_text().strip()

    def test_refuses_when_run_by_an_ai(self):
        result = self.run_without_terminal(CLAUDECODE="1")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("must be run by a person", result.stderr)

    def test_refuses_without_a_terminal(self):
        result = self.run_without_terminal()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("no terminal", result.stderr)

    def test_refuses_until_production_is_set_up(self):
        self.write_conf(ssh="")
        self.commit("no server yet")
        self.assertRefused(self.sha(), "PROD_SSH is empty")

    def test_refuses_uncommitted_changes(self):
        (self.repo / "app.txt").write_text("edited\n")
        self.assertRefused("x", "uncommitted changes")

    def test_refuses_other_branches(self):
        self.git("checkout", "-q", "-b", "feature")
        self.assertRefused("x", "only come from main")

    def test_refuses_when_tests_fail(self):
        self.set_test_result(passing=False)
        self.commit("break tests")
        self.assertRefused(self.sha(), "Tests failed")

    def test_refuses_when_the_typed_id_is_wrong(self):
        self.assertRefused("nope", "Not approved")

    def test_deploys_after_approval_and_runs_the_release_steps(self):
        self.health.write_text("ok")
        remote = self.repo / "scripts" / "remote"
        remote.mkdir()
        for name in ("activate", "restart"):
            step = remote / f"{name}.sh"
            step.write_text(f'#!/usr/bin/env bash\ntouch "$APP_DIR/{name}-ran"\n')
            step.chmod(0o755)
        sha = self.commit("add steps")
        code, out = self.run_in_terminal(sha)
        self.assertEqual(code, 0, out)
        self.assertEqual(self.current(), sha)
        self.assertTrue((self.server / "activate-ran").exists())
        self.assertTrue((self.server / "restart-ran").exists())

    def test_rolls_back_when_the_health_check_fails(self):
        self.health.write_text("ok")
        first = self.sha()
        code, out = self.run_in_terminal(first)
        self.assertEqual(code, 0, out)
        (self.repo / "app.txt").write_text("v2\n")
        second = self.commit("second")
        self.health.unlink()
        code, out = self.run_in_terminal(second)
        self.assertNotEqual(code, 0)
        self.assertIn("Rolled back", out)
        self.assertEqual(self.current(), first)

    def test_keeps_only_the_five_newest_releases(self):
        self.health.write_text("ok")
        for i in range(7):
            (self.repo / "app.txt").write_text(f"release {i}\n")
            sha = self.commit(f"release {i}")
            code, out = self.run_in_terminal(sha)
            self.assertEqual(code, 0, out)
        self.assertEqual(len(list((self.server / "releases").iterdir())), 5)
        self.assertEqual(self.current(), sha)


if __name__ == "__main__":
    unittest.main()
