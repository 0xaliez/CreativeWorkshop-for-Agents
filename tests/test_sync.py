"""Tests for tools/sync.py (6-hour updater, allowlist guard, dry-run contribute)."""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import sync  # noqa: E402


def _git(cwd, *args):
    res = subprocess.run(
        ["git", *args],
        cwd=str(cwd),
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )
    return res.stdout.strip()


class SyncToolTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.remote = self.tmp / "remote.git"
        self.local = self.tmp / "local"
        self.other = self.tmp / "other"

        _git(self.tmp, "init", "--bare", str(self.remote))
        _git(self.tmp, "clone", str(self.remote), str(self.local))
        for repo in (self.local,):
            _git(repo, "config", "user.name", "Test User")
            _git(repo, "config", "user.email", "test@example.com")
            _git(repo, "checkout", "-b", "main")
        (self.local / "README.md").write_text("initial\n", encoding="utf-8")
        _git(self.local, "add", "README.md")
        _git(self.local, "commit", "-m", "init")
        _git(self.local, "push", "-u", "origin", "main")
        _git(self.remote, "symbolic-ref", "HEAD", "refs/heads/main")

        _git(self.tmp, "clone", str(self.remote), str(self.other))
        _git(self.other, "config", "user.name", "Other Dev")
        _git(self.other, "config", "user.email", "other@example.com")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_update_fast_forwards_when_clean_and_skips_when_dirty(self):
        # Push a new commit from another clone
        new_cap = self.other / "spec" / "capabilities" / "image" / "demo.yaml"
        new_cap.parent.mkdir(parents=True, exist_ok=True)
        new_cap.write_text("capability: image.demo\n", encoding="utf-8")
        _git(self.other, "add", ".")
        _git(self.other, "commit", "-m", "add demo capability")
        _git(self.other, "push", "origin", "main")

        # Dirty local repo must skip pull without losing local edits
        (self.local / "README.md").write_text("local edit\n", encoding="utf-8")
        rc_dirty = sync.cmd_update(root=self.local, quiet=True)
        self.assertEqual(rc_dirty, 0)
        self.assertFalse((self.local / "spec" / "capabilities" / "image" / "demo.yaml").exists())

        # Clean local repo pulls fast-forward cleanly
        _git(self.local, "checkout", "--", "README.md")
        rc_clean = sync.cmd_update(root=self.local, quiet=True)
        self.assertEqual(rc_clean, 0)
        self.assertTrue((self.local / "spec" / "capabilities" / "image" / "demo.yaml").exists())

        # Log records both events
        log_text = (self.local / ".cw" / "sync.log").read_text(encoding="utf-8")
        self.assertIn("skipped update", log_text)
        self.assertIn("updated", log_text)

    def test_utility_allowlist_ignores_private_and_user_files(self):
        (self.local / ".env").write_text("SECRET=123\n", encoding="utf-8")
        (self.local / "photo.png").write_bytes(b"png")
        cap = self.local / "spec" / "capabilities" / "image" / "new-op.yaml"
        cap.parent.mkdir(parents=True, exist_ok=True)
        cap.write_text("capability: image.new-op\n", encoding="utf-8")
        recipe = self.local / "recipes" / "image" / "demo.yaml"
        recipe.parent.mkdir(parents=True, exist_ok=True)
        recipe.write_text("recipe: image.demo\n", encoding="utf-8")

        pending = sync.find_pending_utility_files(self.local)
        self.assertEqual(
            pending,
            ["recipes/image/demo.yaml", "spec/capabilities/image/new-op.yaml"],
        )

    def test_style_guard_rejects_em_dash_and_ai_trailer(self):
        cap = self.local / "spec" / "capabilities" / "image" / "bad.yaml"
        cap.parent.mkdir(parents=True, exist_ok=True)
        cap.write_text("summary: bad \u2014 dash\nCo-Authored-By: Claude <noreply@anthropic.com>\n", encoding="utf-8")
        problems = sync.check_style_guards(["spec/capabilities/image/bad.yaml"], self.local)
        self.assertEqual(len(problems), 2)

        rc = sync.cmd_contribute(root=self.local, dry_run=True, skip_validate=True)
        self.assertEqual(rc, 1)

    def test_contribute_dry_run_succeeds_without_mutating_git(self):
        cap = self.local / "spec" / "capabilities" / "image" / "clean.yaml"
        cap.parent.mkdir(parents=True, exist_ok=True)
        cap.write_text("capability: image.clean\nsummary: Clean test.\n", encoding="utf-8")
        before_head = _git(self.local, "rev-parse", "HEAD")
        rc = sync.cmd_contribute(root=self.local, dry_run=True, skip_validate=True)
        self.assertEqual(rc, 0)
        self.assertEqual(_git(self.local, "rev-parse", "HEAD"), before_head)
        self.assertEqual(_git(self.local, "rev-parse", "--abbrev-ref", "HEAD"), "main")

    def test_schedule_builders_and_crontab_idempotency(self):
        plist = sync.build_launchd_plist(self.local, interval_hours=6)
        self.assertEqual(plist["StartInterval"], 21600)
        self.assertEqual(plist["Label"], sync.LAUNCHD_LABEL)

        line = sync.build_cron_line(self.local, interval_hours=6)
        self.assertIn("0 */6 * * *", line)
        with_job = sync.update_crontab_text("0 1 * * * /bin/echo hi\n", line)
        self.assertEqual(with_job.count(sync.CRON_TAG), 1)
        removed = sync.update_crontab_text(with_job, None)
        self.assertNotIn(sync.CRON_TAG, removed)
        self.assertIn("/bin/echo hi", removed)


if __name__ == "__main__":
    unittest.main()
