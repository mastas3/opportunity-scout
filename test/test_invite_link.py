"""End-to-end CLI checks for optional invitation trials."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://bizcupid.com/"
TRIALS = ("buyer", "demo", "prototype")
FORMS = {
    "#card-7": ["--card", "7"],
    "#need-distribution": ["--need", "distribution"],
    "#pair-automation-distribution": ["--offer", "automation", "--need", "distribution"],
}


def expected(fragment):
    return {"en": SITE + fragment, "he": SITE + "he/" + fragment}


class InviteTrialTest(unittest.TestCase):
    cli = ROOT / "skills/opportunity-scout/scripts/scout.py"

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)

    def run_cli(self, *args):
        env = {k: os.environ[k] for k in ("PATH", "SYSTEMROOT") if k in os.environ}
        env.update(
            HOME=str(self.home),
            USERPROFILE=str(self.home),
            PYTHONDONTWRITEBYTECODE="1",
            PYTHONIOENCODING="utf-8",
        )
        return subprocess.run(
            [sys.executable, "-I", str(self.cli), "invite", *args],
            env=env,
            cwd=str(self.home),
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=30,
        )

    def links(self, result):
        return json.loads(result.stdout)

    def test_trial_links_in_both_languages(self):
        for fragment, args in FORMS.items():
            for trial in TRIALS:
                with self.subTest(fragment=fragment, trial=trial):
                    result = self.run_cli(*args, "--trial", trial)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(self.links(result), expected(fragment + "-" + trial))

    def test_legacy_links_unchanged(self):
        for fragment, args in FORMS.items():
            with self.subTest(fragment=fragment):
                result = self.run_cli(*args)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(self.links(result), expected(fragment))

    def test_invalid_trial_rejected(self):
        for bad in ("coffee", "Buyer", "buyer demo", "buyer-demo", "pilot", ""):
            with self.subTest(trial=bad):
                result = self.run_cli("--need", "distribution", "--trial", bad)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, "")

    def test_stateless(self):
        args = FORMS["#card-7"] + ["--trial", "demo"]
        first = self.run_cli(*args)
        second = self.run_cli(*args)
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertEqual(first.stdout, second.stdout)
        self.assertEqual(list(self.home.iterdir()), [])


if __name__ == "__main__":
    unittest.main()
