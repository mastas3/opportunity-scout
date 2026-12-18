"""Two private workspaces discover each other from public claims alone."""
from pathlib import Path
import json
import tempfile
import unittest
from test_projects import brief, entry, now, s


class Handoff(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.accounts = []
        for user in [11, 12]:
            db = s.database(Path(temp.name, str(user)))
            self.addCleanup(db.close)
            s.configure(db, [], ["network"], ["automation" if user == 11 else "distribution"], my_id=user)
            self.accounts.append(db)
        self.cards = [
            entry(11, offer="automation", need="distribution", body="Can adapt a working shift planner to one shop."),
            entry(12, body="I run a group of shops looking for an easier roster."),
        ]

    def test_reciprocal_private_trials_and_pause(self):
        for num, db in enumerate(self.accounts):
            share = ["automation", "distribution"]
            project = brief(
                id="local-only-" + str(num), offer=[share[num]], need=[share[1-num]],
                give=["LOCAL-A can configure a shift planner.", "LOCAL-B can invite one shop."][num],
                evidence=["LOCAL-A demo ran in the current build.", "LOCAL-B has a group of shops."][num],
                gap=["Find a pilot store.", "Need a scheduling demo."][num],
                goal="Test one paid week with one shop.",
            )

            def feed(url, params):
                self.assertEqual(url, s.NETWORK)
                self.assertNotIn("LOCAL-", json.dumps(params))
                self.assertNotIn("local-only", json.dumps(params))
                return self.cards

            def run():
                return s.discover(db, [project], network=True, read=feed, now=now)

            result = run()
            self.assertEqual(len(result["proposals"]), 1)
            proposal = result["proposals"][0]
            self.assertEqual(proposal["kind"], "reciprocal")
            self.assertEqual(proposal["card"], self.cards[1-num]["html_url"])
            self.assertNotIn("LOCAL-", proposal["preview_for_them"])
            self.assertNotIn("local-only", proposal["preview_for_them"])
            self.assertEqual(s.get(db, "pilots", {}), {})
            self.assertEqual(s.get(db, "projects", {}), {})
            self.assertEqual(db.execute("select count(*) from leads").fetchone()[0], 0)
            plan = proposal["pilot_draft"]
            self.assertEqual(plan["signal"], "hypothesis")
            s.pilot(db, "start", payload=plan)
            rerun = run()
            self.assertEqual(rerun["next_move"]["action"], "continue_pilot")
            self.assertEqual(rerun["proposals"], [])
            s.pause(db, True)
            paused = run()
            self.assertEqual(paused["network"], "paused")
            self.assertEqual(paused["next_move"]["action"], "stop")

    def test_plans_are_not_promised_and_working_evidence_wins(self):
        def proposals(*projects):
            return s.discover(self.accounts[0], list(projects), True, lambda *_: self.cards, now)["proposals"]
        idea = brief(id="a-plan", stage="planned", need=["web"])
        draft = proposals(idea)[0]
        self.assertIn("exploring", draft["preview_for_them"])
        current = brief(id="b-current", stage="live", terms=[], need=["design"])
        missing = brief(id="c-market", offer=["sales"])
        picked = proposals(idea, current, missing)[0]
        self.assertEqual(picked["kind"], "cross_project")
        self.assertEqual(picked["pilot_draft"]["projects"], ["c-market", "b-current"])

    def test_pause_during_unavailable_feed_does_not_trigger_outside_search(self):
        db = self.accounts[0]

        def cancel(*_):
            s.pause(db, True)
            raise OSError("offline")

        result = s.discover(db, [brief()], True, cancel, now)
        self.assertEqual(result["next_move"]["action"], "stop")
        self.assertEqual(result["proposals"], [])

    def test_invite_only_names_the_missing_role(self):
        links = s.invite(need="distribution")
        self.assertEqual(links, {
            "en": s.SITE + "#need-distribution",
            "he": s.SITE + "he/#need-distribution",
        })
        for invalid in ("distribution?note=secret", "other", "", None):
            with self.assertRaises(ValueError):
                s.invite(need=invalid)

    def test_invite_uses_the_site_and_keeps_legacy_fragments(self):
        self.assertEqual(s.SITE, "https://bizcupid.com/")
        self.assertEqual(
            s.LEGACY_SITE, "https://mastas3.github.io/opportunity-scout/"
        )
        expected = {
            "#need-distribution": s.invite(need="distribution"),
            "#pair-automation-distribution": s.invite("automation", "distribution"),
            "#card-12": s.invite(number=12),
        }
        for fragment, links in expected.items():
            self.assertEqual(links, {
                "en": "https://bizcupid.com/" + fragment,
                "he": "https://bizcupid.com/he/" + fragment,
            })
            for link in links.values():
                self.assertNotIn("?", link)
                self.assertEqual(link.count("#"), 1)
