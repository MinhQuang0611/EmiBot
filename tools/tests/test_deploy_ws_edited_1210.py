"""deploy.sh stops when a workspace file was edited on the host (dev, 2026-12-10).

Karen's 08/12 rules were written straight into workspace-emi's AGENTS.md and skills/department-forwards.md; deploy
7e18dae copied the repo's versions over them. Now the workspace is compared with the last deployed commit first.
"""
import os
import shutil
import subprocess
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "..", "..", "deploy", "deploy.sh")
BASH = shutil.which("bash")


def git(repo, *args):
    subprocess.run(["git", "-C", repo, "-c", "user.name=t", "-c", "user.email=t@t", *args], check=True,
                   capture_output=True)


@unittest.skipUnless(BASH and shutil.which("git"), "needs bash and git")
class DeployWorkspaceEditedTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.repo = os.path.join(self.tmp, "repo")
        self.ws = os.path.join(self.tmp, "ws")
        os.makedirs(os.path.join(self.repo, "skills"))
        os.makedirs(self.ws)
        for rel, text in [("AGENTS.md", "rules v1\n"), ("MEMORY.md", "m\n"), ("skills/a.md", "a v1\n")]:
            with open(os.path.join(self.repo, rel), "w", newline="\n") as f:
                f.write(text)
        git(self.repo, "init", "-q")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-q", "-m", "v1")
        self.assertEqual(self.run_deploy().returncode, 0)  # first deploy: workspace seeded, DEPLOYED_VERSION written

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def run_deploy(self, *args):
        env = dict(os.environ, EMI_REPO=self.repo, EMI_WS=self.ws, EMI_BACKUP_ROOT=self.tmp,
                   EMI_LOGS=os.path.join(self.tmp, "logs"), EMI_NO_PULL="1")
        return subprocess.run([BASH, SCRIPT, *args], env=env, capture_output=True, text=True, encoding="utf-8")

    def ws_text(self, rel):
        with open(os.path.join(self.ws, rel), encoding="utf-8") as f:
            return f.read()

    def new_commit(self):
        with open(os.path.join(self.repo, "AGENTS.md"), "w", newline="\n") as f:
            f.write("rules v2\n")
        git(self.repo, "commit", "-q", "-am", "v2")

    def test_unchanged_workspace_deploys(self):
        self.new_commit()
        r = self.run_deploy()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("CHANGED  AGENTS.md", r.stdout)
        self.assertEqual(self.ws_text("AGENTS.md"), "rules v2\n")

    def test_host_edit_stops_before_anything_is_copied(self):
        with open(os.path.join(self.ws, "skills/a.md"), "a", newline="\n") as f:
            f.write("Karen 08/12: VCC to front office\n")
        self.new_commit()
        r = self.run_deploy()
        self.assertEqual(r.returncode, 7, r.stdout + r.stderr)
        self.assertIn("WS_EDITED", r.stdout)
        self.assertIn("skills/a.md", r.stdout)
        self.assertEqual(self.ws_text("AGENTS.md"), "rules v1\n")  # nothing copied
        self.assertIn("VCC", self.ws_text("skills/a.md"))

    def test_file_made_on_the_host_stops_too(self):
        with open(os.path.join(self.ws, "skills/new.md"), "w") as f:
            f.write("host only\n")
        r = self.run_deploy()
        self.assertEqual(r.returncode, 7, r.stdout + r.stderr)
        self.assertIn("skills/new.md", r.stdout)

    def test_force_overwrites_and_keeps_the_old_copy(self):
        with open(os.path.join(self.ws, "AGENTS.md"), "w", newline="\n") as f:
            f.write("edited on host\n")
        self.new_commit()
        r = self.run_deploy("--force")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("WS_EDITED (--force", r.stdout)
        self.assertEqual(self.ws_text("AGENTS.md"), "rules v2\n")
        backups = [d for d in os.listdir(self.tmp) if d.startswith("emi-ws-backup-")]
        self.assertTrue(any(os.path.exists(os.path.join(self.tmp, d, "AGENTS.md")) for d in backups))

    def test_memory_is_not_checked(self):
        with open(os.path.join(self.ws, "MEMORY.md"), "a") as f:
            f.write("Emi's own note\n")
        self.assertEqual(self.run_deploy().returncode, 0)


if __name__ == "__main__":
    unittest.main()
