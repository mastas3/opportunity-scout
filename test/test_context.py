"""Synthetic cards used by the two-language matching experiment on the website."""
import tempfile
import unittest
from pathlib import Path

from test_projects import brief, entry, now, s

FOCUS = {"audience": ["cafés", "בתי קפה"], "problem": ["roster", "משמרות"]}


def cards(offer):
    return [
        entry(1, offer="automation", need="design",
              body="I build roster tools for shops. Looking for a designer."),
        entry(2, offer=offer, need="automation",
              body="I help five cafés. Can you automate a roster for one shop?"),
        entry(3, offer="distribution", need="video",
              body="I run a community of shops. I need a video for our launch."),
    ]


class ContextTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.db = s.database(Path(tmp.name))
        self.addCleanup(self.db.close)
        s.save_project(self.db, brief())
        s.configure(self.db, [], ["network"], my_id=20)

    def run_sample(self, offer, **changes):
        return s.discover(self.db, [brief(**changes)], True,
                          lambda url, params: cards(offer), now)

    def test_label_changes_order_and_local_context_recovers_a_question(self):
        before = self.db.total_changes
        for label, profile, expected in [
            ("distribution", {}, [2, 3]), ("design", {}, [3, 2]),
            ("design", {"focus": FOCUS}, [2, 3]),
        ]:
            result = self.run_sample(label, **profile)
            self.assertEqual([p["card"] for p in result["proposals"]],
                             [s.PUBLIC + str(x) for x in expected])
        top = result["proposals"][0]
        self.assertEqual(top["kind"], "can_help")
        self.assertTrue(top["evidence"]["focus_matches"]["both"])
        self.assertIn("arrange one trial", top["open_questions"][0])
        for term in ("roster", "cafés", "משמרות"):
            self.assertNotIn(term, top["preview_for_them"].casefold())
        self.assertEqual(self.db.total_changes, before)

    def test_literal_hebrew_context_alone_never_promises_an_exchange(self):
        project = brief(focus=FOCUS, terms=[])
        message = "בתי קפה צריכים משמרות"
        self.assertEqual(s.project_fits({"x": project}, message), (0, []))
        _, fits = s.project_fits({"x": project}, message, external=True)
        self.assertTrue(fits[0]["focus_matches"]["both"])
        _, fits = s.project_fits({"x": project}, "בתי קפה למשמרות", ["distribution"])
        self.assertFalse(fits[0]["focus_matches"]["both"])

    def test_one_clue_cannot_count_twice_and_priority_breaks_ties(self):
        lens = {"audience": ["shop"], "problem": ["shop", "shop"]}
        self.assertTrue(self.run_sample("design", focus=lens)["proposals"][0]["card"].endswith("/3"))
        projects = {"a": brief(id="a"), "b": brief(id="b", focus={"priority": True})}
        _, fits = s.project_fits(projects, "", ["distribution"])
        self.assertEqual(fits[0]["project"], "b")
        _, fits = s.project_fits({"a": brief(focus=lens)}, "shop", ["distribution"])
        self.assertFalse(fits[0]["focus_matches"]["both"])

    def test_focus_is_local_bounded_and_correctable(self):
        for focus in [None, 1, [], {"priority": 1}, {"tags": []}, {"problem": "abc"},
                      {"audience": ["x"]}, {"audience": ["a"*49]},
                      {"problem": ["word"]*9}, {"problem": ["bad\nkey"]}]:
            with self.assertRaises(ValueError):
                s.validate_project(brief(focus=focus))
        s.save_project(self.db, brief(focus=FOCUS))
        saved = s.get(self.db, "projects", {})["shift-tool"]
        self.assertEqual(saved["focus"], FOCUS)
        s.save_project(self.db, brief())
        self.assertNotIn("focus", s.get(self.db, "projects", {})["shift-tool"])
