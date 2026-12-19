"""The optional manual handoff must stay local and contain only reviewed fields."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from urllib.parse import parse_qs, urlsplit

SCRIPT = Path(__file__).resolve().parents[1] / "skills/opportunity-scout/scripts/scout.py"


class ReviewLinkTest(unittest.TestCase):
    def draft(self, fields, *args):
        with tempfile.TemporaryDirectory() as home:
            result = subprocess.run(
                [sys.executable, "-I", str(SCRIPT), "draft", *args],
                input=json.dumps(fields),
                text=True,
                capture_output=True,
                env={**os.environ, "HOME": home, "USERPROFILE": home},
            )
            self.assertEqual(os.listdir(home), [])
            return result

    def test_invite_is_stateless(self):
        with tempfile.TemporaryDirectory() as home:
            result = subprocess.run(
                [sys.executable, "-I", str(SCRIPT), "invite", "--card", "42"],
                stdin=subprocess.DEVNULL,
                text=True,
                capture_output=True,
                env={**os.environ, "HOME": home, "USERPROFILE": home},
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertFalse((Path(home) / ".opportunity-scout").exists())

    def test_review_is_opt_in_and_round_trips_only_public_fields(self):
        for data in (
            {"kind": "installed"},
            {"kind": "project", "category": "automation", "need": "distribution",
             "message": "Scheduling for cafés & shops + training #1?"},
            {"kind": "need", "category": "sales", "guest": True,
             "message": "מחפש חנות שתנסה כלי לניהול משמרות"},
        ):
            with self.subTest(data=data):
                plain = json.loads(self.draft(data).stdout)
                self.assertEqual(set(plain), {"title", "body"})
                result = self.draft(data, "--review-link")
                self.assertEqual(result.returncode, 0, result.stderr)
                preview = json.loads(result.stdout)
                url = urlsplit(preview.pop("review_url"))
                self.assertEqual(preview, plain)
                self.assertEqual((url.scheme, url.netloc, url.path, url.fragment),
                                 ("https", "github.com", "/mastas3/opportunity-scout/issues/new", ""))
                self.assertEqual(parse_qs(url.query, strict_parsing=True), {k: [v] for k,v in plain.items()})

    def test_review_rejects_private_or_oversized_input(self):
        for extra in ({"message": "Contact me at name@example.org"}, {"owner": "Someone"},
                      {"message": "One line\nSecond line"}, {"message": "x" * 2200}):
            fields = dict({"kind": "offer", "category": "agents", "message": "I build agent tools"}, **extra)
            result = self.draft(fields, "--review-link")
            self.assertNotEqual(result.returncode, 0)
            self.assertNotIn("review_url", result.stdout)
            self.assertNotIn("name@example.org", result.stdout + result.stderr)
