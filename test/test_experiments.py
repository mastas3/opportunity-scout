"""Joint experiments: ranking, evidence, privacy and the path to a paid trial."""

import json
from pathlib import Path
import tempfile
import unittest

from test_projects import brief, entry, now, s


def aged(card, days):
    return dict(card, updated_at=s.iso(now - days * s.DAY))


class ExperimentTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.db = s.database(Path(temp.name))
        self.addCleanup(self.db.close)

    def look(self, rows, *briefs):
        return s.discover(
            self.db, list(briefs or [brief()]), True, lambda *_: rows, now
        )

    def urls(self, result, key="candidates"):
        return [c["url"] for c in result[key]]

    def test_two_sided_experiment_uses_both_sides_evidence(self):
        result = self.look([entry(4)])
        p = result["proposals"][0]
        self.assertEqual((p["kind"], p["project"]), ("reciprocal", "shift-tool"))
        self.assertEqual(p["card"], s.PUBLIC + "4")
        self.assertIn(brief()["give"], p["exchange"]["you_bring"])
        self.assertIn(brief()["goal"], p["exchange"]["you_get"])
        self.assertIn("Distribution & audience", p["exchange"]["they_bring"])
        self.assertIn("Workflow automation", p["exchange"]["they_get"])
        self.assertEqual(p["evidence"]["yours"], [brief()["evidence"]])
        self.assertEqual(p["evidence"]["shared_terms"], ["roster", "shops"])
        self.assertEqual(p["experiment"]["smallest_test"], brief()["test"])
        self.assertIn("Nobody is named yet", p["experiment"]["buyer_hypothesis"])
        self.assertIn("declines a priced", p["experiment"]["disprove"])
        self.assertIn("Hypothesis", p["status"])
        self.assertEqual(result["next_move"]["action"], "review_proposal")
        self.assertIn("not their own", result["next_move"]["reason"])

    def test_test_shape_follows_the_kind_of_help(self):
        buyers = {}
        for offer, need in (
            ("distribution", "automation"),
            ("pilots", "automation"),
            ("design", "distribution"),
            ("design", "automation"),
        ):
            p = self.look(
                [entry(4, offer=offer, need=need)],
                brief(need=[offer], offer=[need]),
            )["proposals"][0]
            buyers[p["experiment"]["buyer_hypothesis"]] = p["experiment"]["disprove"]
        self.assertEqual(len(buyers), 4)
        self.assertEqual(len(set(buyers.values())), 4)

    def test_one_way_fits_admit_what_is_missing(self):
        gap = self.look([entry(1, "offer", "distribution", None)])["proposals"][0]
        self.assertEqual(gap["kind"], "fills_gap")
        self.assertIn("asks for nothing", gap["exchange"]["they_get"])
        self.assertIn("worth their time", gap["open_questions"][0])
        self.assertIn("worth your time", gap["preview_for_them"])
        ask = self.look([entry(1, "need", "automation", None)])["proposals"][0]
        self.assertEqual(ask["kind"], "can_help")
        self.assertIn("not a budget", ask["experiment"]["buyer_hypothesis"])
        self.assertIn("nothing in return", ask["exchange"]["they_bring"])
        other = self.look([entry(1, offer="events", need="automation")])
        self.assertIn(
            "another route to Distribution",
            other["proposals"][0]["exchange"]["you_get"],
        )

    def test_weak_evidence_becomes_a_question(self):
        stale = aged(entry(1, body="Looking for people to work with"), 20)
        p = self.look([stale], brief(stage="planned"))["proposals"][0]
        asked = " ".join(p["open_questions"])
        for part in ("still planned", "too general", "20 days ago", "own claim"):
            self.assertIn(part, asked)

    def test_fresh_concrete_and_reciprocal_cards_rank_first(self):
        rows = [
            entry(1, "offer", "distribution", None),
            aged(entry(2, body="Happy to help with anything"), 1),
            aged(entry(3, body="I bring bakery owners together weekly."), 20),
            aged(entry(4, body="I bring bakery owners together weekly."), 1),
        ]
        order = self.urls(self.look(rows))
        self.assertEqual(order, [s.PUBLIC + str(n) for n in (4, 3, 2, 1)])
        # A stale, vague two-way label does not beat a fresh, specific contributor.
        rows[1] = aged(rows[1], 25)
        rows[0]["body"] = "I run a roster group for local shops."
        second = brief(id="market", offer=["web"], need=["distribution"])
        self.assertEqual(
            self.urls(self.look(rows, brief(), second))[2:],
            [s.PUBLIC + "1", s.PUBLIC + "2"],
        )

    def test_concrete_wording_is_not_limited_to_english(self):
        for message in (
            "Can edit podcasts",
            "תמלול הרצאות בעברית",
            "飲食店の予約管理を自動化できます",
        ):
            self.assertTrue(s.concrete(message), message)
        for message in ("Looking for people to work with", "אשמח לעזור"):
            self.assertFalse(s.concrete(message), message)

    def test_cross_project_trade_is_found_and_flagged(self):
        first = brief(offer=["design"], need=["distribution"])
        second = brief(
            id="receipts", stage="live", offer=["automation"], need=["sales"], terms=[]
        )
        p = self.look([entry(1)], first, second)["proposals"][0]
        self.assertEqual(p["kind"], "cross_project")
        self.assertEqual(p["pilot_draft"]["projects"], ["shift-tool", "receipts"])
        self.assertIn("employer or client", p["open_questions"][0])
        # A plan alone cannot pay for the trade.
        second["stage"] = "planned"
        p = self.look([entry(1)], first, second)["proposals"][0]
        self.assertEqual(p["kind"], "fills_gap")
        self.assertIn("nothing you have working", p["exchange"]["they_get"])

    def test_preview_never_contains_private_context(self):
        p = self.look([entry(4)])["proposals"][0]
        shown = p["preview_for_them"]
        for key in ("id", "evidence", "goal", "gap", "give", "test"):
            self.assertNotIn(brief()[key], shown)
        self.assertNotIn("roster", shown)
        # Remote text stays in one labeled field and out of the private pilot record.
        message = entry(4)["body"]
        self.assertEqual(p["evidence"]["their_untrusted_message"], message)
        p["evidence"].pop("their_untrusted_message")
        self.assertNotIn(message, json.dumps(p, ensure_ascii=False))

    def test_every_proposal_can_continue_to_payment(self):
        long = "a" * 240
        result = self.look(
            [
                entry(4),
                entry(1, "offer", "pilots", None),
                entry(2, "need", "automation", None),
            ],
            brief(id="a" * 40, evidence=long, give=long, test=long, gap=long),
        )
        drafts = [p["pilot_draft"] for p in result["proposals"]]
        self.assertEqual(len(drafts), 3)
        for draft in drafts:
            s.check_pilot(draft)
            self.assertEqual(draft["signal"], "hypothesis")
        best = s.pilot(self.db, "compare", payload=drafts)["recommendation"]
        self.assertEqual(best["id"], drafts[0]["id"])
        self.assertEqual(s.pilot(self.db, "start", payload=best)["stage"], "draft")

    def test_running_trial_comes_first_and_stopped_one_is_not_repeated(self):
        draft = self.look([entry(4)])["proposals"][0]["pilot_draft"]
        s.pilot(self.db, "start", payload=draft)
        result = self.look([entry(4), entry(5)])
        self.assertEqual(result["next_move"]["action"], "continue_pilot")
        self.assertEqual(result["next_move"]["pilot"], draft["id"])
        self.assertEqual([p["card"] for p in result["proposals"]], [s.PUBLIC + "5"])
        tracked = {c["url"]: c.get("tracked_pilot") for c in result["candidates"]}
        self.assertEqual(
            tracked, {s.PUBLIC + "4": draft["id"], s.PUBLIC + "5": None}
        )
        s.pilot(
            self.db,
            "advance",
            draft["id"],
            {
                "from": "draft",
                "to": "stopped",
                "evidence": "Owner declined the idea.",
                "owner_confirmed": True,
            },
        )
        result = self.look([entry(4)])
        self.assertEqual(result["proposals"], [])
        self.assertEqual(result["next_move"]["action"], "search_outside")

    def test_one_proposal_per_person(self):
        rows = [entry(n) for n in range(1, 7)]
        rows[1]["user"] = rows[0]["user"]
        result = self.look(rows)
        self.assertEqual(len(result["proposals"]), 3)
        self.assertEqual(len(result["candidates"]), 6)
        authors = {1 if p["card"][-1] in "12" else p["card"] for p in result["proposals"]}
        self.assertEqual(len(authors), 3)

    def test_outside_only_after_the_network_is_empty(self):
        second = brief(id="market", stage="live", offer=["pilots"], need=["distribution"])
        result = self.look([], brief(), second)
        self.assertEqual(result["next_move"]["action"], "search_outside")
        role = result["missing_roles"][0]
        self.assertEqual(role["need"], "distribution")
        self.assertEqual(role["projects"], ["shift-tool", "market"])
        self.assertIn("No person found", role["status"])
        pilots = next(r for r in result["missing_roles"] if r["need"] == "pilots")
        self.assertEqual(pilots["check_own_projects_first"], ["market"])
        nearby = self.look([entry(1, offer="events", need="design")])
        self.assertEqual(nearby["next_move"]["action"], "review_adjacent")
        route = nearby["adjacent"][0]["possible_route"][0]
        self.assertEqual((route["need"], route["through"]), ("distribution", "events"))
        local = s.discover(self.db, [brief()], False, lambda *_: self.fail())
        self.assertEqual(local["next_move"]["action"], "review_locally")
        s.pause(self.db, True)
        self.assertEqual(self.look([entry(4)])["next_move"]["action"], "stop")

    def test_saved_projects_get_experiments_for_top_leads_only(self):
        s.save_project(self.db, brief())
        s.configure(self.db, [], ["network"], my_id=20)
        rows = [entry(n) for n in range(1, 6)]
        s.refresh_network(self.db, lambda *_: rows, now)
        due = s.inbox(self.db, "new", now)
        self.assertEqual([("proposal" in lead) for lead in due], [True] * 3 + [False] * 2)
        self.assertEqual(due[0]["proposal"]["card"], due[0]["url"])
        s.mark(self.db, due[0]["id"], "saved")
        self.assertNotIn("proposal", s.inbox(self.db, "saved", now)[0])

    def test_people_see_bizcupid_and_old_cards_still_work(self):
        self.assertEqual(
            s.card("installed"),
            {"title": "[Scout] Installed", "body": "I installed BizCupid."},
        )
        s.save_project(self.db, brief())
        s.configure(self.db, [], ["network"])
        s.refresh_network(self.db, lambda *_: [entry(4)], now)
        notice = s.hint(self.db)
        self.assertIn("BizCupid", notice)
        self.assertIn("opportunity-scout skill", notice)


if __name__ == "__main__":
    unittest.main()
