"""Cross-account network simulations. No posts or real payments."""

from pathlib import Path
import tempfile
import unittest
from test_projects import brief, entry, now, s


def trial(**changes):
    seed = dict(
        id="store",
        projects=["roster", "calendar"],
        signal="comparable",
        novelty="not_seen",
        origin="outside",
        offer="Adapt one weekly schedule.",
        buyer="Shop owner",
        partner="Local retail group",
        why_now="A demo is usable.",
        source="Example vendor catalog",
        test="Ask for a paid week.",
        risk="An existing free schedule may work.",
        stop="No store willing to pay.",
    )
    return {**seed, **changes}


class Exchange(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.a, self.b = [s.database(Path(temp.name, str(i))) for i in [1, 2]]
        for i, db in enumerate([self.a, self.b], 1):
            self.addCleanup(db.close)
            s.configure(
                db,
                [],
                ["network"],
                ["automation" if i == 1 else "distribution"],
                ["distribution" if i == 1 else "automation"],
                my_id=i,
            )
        self.rows = [entry(1, offer="automation", need="distribution"), entry(2)]
        self.comments = {1: [], 2: []}

    def feed(self, url, params):
        if url == s.NETWORK:
            return [
                {**r, "comments": len(self.comments[r["number"]])} for r in self.rows
            ]
        for i in self.comments:
            if url == s.NETWORK + f"/{i}/comments":
                return self.comments[i]
        raise AssertionError(url)

    def check(self, db, one, two=None):
        return s.introduction(db, one, two, self.feed, now)

    def comment(self, user, to, body):
        cid = len(self.comments[to]) + 1
        self.comments[to].append(
            dict(
                user={"id": user, "type": "User"},
                body=body,
                id=cid,
                created_at=s.iso(now),
                updated_at=s.iso(now),
                html_url=s.PUBLIC + f"{to}#issuecomment-{cid}",
            )
        )

    def test_full_two_agent_loop_and_withdrawal(self):
        for db in (self.a, self.b):
            self.assertEqual(s.refresh_network(db, self.feed, now)["matched"], 1)
        draft = self.check(self.a, 1, 2)
        self.assertFalse(draft["mutual"])
        self.assertEqual(self.comments[2], [])
        self.comment(1, 2, draft["preview_only"])
        s.refresh_network(self.b, self.feed, now)
        self.assertTrue(
            any(r["url"].endswith("#discussion") for r in s.inbox(self.b, "new", now))
        )
        self.assertEqual(self.check(self.b, 2)["incoming"], [1])
        reply = self.check(self.b, 2, 1)
        self.assertTrue(reply["received"])
        self.assertFalse(reply["mutual"])
        self.comment(2, 1, reply["preview_only"])
        self.assertTrue(self.check(self.b, 2, 1)["mutual"])
        joined = self.check(self.a, 1, 2)
        self.assertTrue(joined["mutual"])
        self.comment(1, 2, joined["preview_only"])
        self.assertFalse(self.check(self.b, 2, 1)["mutual"])

    def test_no_interest_from_other_users_edits_or_stale_cards(self):
        template = self.check(self.a, 1, 2)["preview_only"]
        self.comment(99, 2, template)
        self.assertFalse(self.check(self.b, 2, 1)["received"])
        self.comment(1, 2, template)
        row = self.comments[2][-1]
        for key, value in [
            ("updated_at", s.iso(now + 1)),
            ("html_url", "https://example.com"),
            ("body", template + " extra"),
        ]:
            old = row[key]
            row[key] = value
            self.assertFalse(self.check(self.b, 2, 1)["received"])
            row[key] = old
        self.rows[0]["body"] = "Changed offer for the next event."
        self.assertFalse(self.check(self.b, 2, 1)["received"])
        self.rows[0]["state"] = "closed"
        with self.assertRaises(ValueError):
            self.check(self.b, 2, 1)

    def test_block_unverified_same_party_and_paused(self):
        for a, b in [(1, 1), (2, 1), (1, 88)]:
            with self.assertRaises(ValueError):
                self.check(self.a, a, b)
        s.pause(self.a, True)
        with self.assertRaises(ValueError):
            s.introduction(self.a, 1, 2, lambda *a: self.fail("read while paused"), now)

    def test_three_way_cycle_distinct_owners_and_same_project(self):
        self.rows = [entry(2, need="sales"), entry(3, offer="sales", need="automation")]
        self.comments[3] = []

        def run(*cases):
            return s.discover(self.a, list(cases), True, self.feed, now)["circles"]

        circle = run(brief())[0]
        self.assertEqual(
            (circle["give_to"], circle["receive_from"]),
            (s.PUBLIC + "3", s.PUBLIC + "2"),
        )
        self.assertEqual(run(brief(offer=[]), brief(id="second", need=[])), [])
        self.rows[1]["user"]["id"] = 2
        self.assertEqual(run(brief()), [])

    def test_guests_are_discoverable_without_claiming_installation(self):
        guest = s.card(
            "project",
            "distribution",
            "I can reach retail shops.",
            "automation",
            guest=True,
        )
        self.assertEqual(
            guest["title"], "[Scout] Joined · project · distribution · automation"
        )
        self.rows[1].update(guest)
        result = s.discover(self.a, [brief()], True, self.feed, now)
        self.assertEqual(result["candidates"][0]["url"], s.PUBLIC + "2")
        for g in ("yes", None, 1):
            with self.assertRaises(ValueError):
                s.card("offer", "web", "Can test web apps", guest=g)
        with self.assertRaises(ValueError):
            s.card("installed", guest=True)

    def test_share_never_embeds_free_text(self):
        self.assertTrue(
            s.invite("games", "events")["he"].endswith("/he/#pair-games-events")
        )
        self.assertTrue(s.invite(number=4)["en"].endswith("/#card-4"))
        for args in [("games", "unknown"), (None, None, -1), ("games", "events", 2)]:
            with self.assertRaises(ValueError):
                s.invite(*args)

    def test_compare_excludes_old_ideas_prioritizes_evidence_then_network(self):
        cards = [
            trial(id="repeat", novelty="known", signal="reply"),
            trial(),
            trial(id="community", origin="network", source=s.PUBLIC + "2"),
        ]
        self.assertEqual(
            s.shortlist(self.a, cards)["recommendation"]["id"], "community"
        )
        cards[1]["signal"] = "request"
        self.assertEqual(s.shortlist(self.a, cards)["recommendation"]["id"], "store")
        self.assertEqual(s.pilot(self.a, "list"), {})
        self.assertIsNone(s.shortlist(self.a, cards[:1])["recommendation"])
        with self.assertRaises(ValueError):
            s.shortlist(self.a, [trial(origin="local")])
        with self.assertRaises(ValueError):
            s.shortlist(self.a, [trial(origin="network")])

    def step(self, old, new, confirmed=True):
        return s.pilot(
            self.a,
            "advance",
            "store",
            dict(
                evidence="Synthetic owner confirmation",
                owner_confirmed=confirmed,
                **{"from": old, "to": new},
            ),
        )

    def test_paid_requires_explicit_confirmed_evidence_separate_from_order(self):
        s.pilot(self.a, "start", payload=trial())
        for old, new, confirmed in [
            ("draft", "paid", True),
            ("draft", "sent", False),
            ("sent", "interested", True),
            ("draft", "sent", 1),
        ]:
            with self.assertRaises(ValueError):
                self.step(old, new, confirmed)
        stage = "draft"
        for to in (
            "sent",
            "interested",
            "quoted",
            "agreed",
            "delivered",
            "paid",
            "refunded",
        ):
            result = self.step(stage, to)
            self.assertEqual(result["stage"], to)
            stage = to
        self.assertEqual(len(result["history"]), 7)
        self.assertEqual(s.pilot(self.b, "list"), {})
        self.assertIsNone(s.shortlist(self.a, [trial()])["recommendation"])
        s.pilot(self.a, "forget", "store")
        self.assertEqual(s.pilot(self.a, "list"), {})

    def test_cannot_overwrite_or_advance_a_stopped_trial(self):
        s.pilot(self.a, "start", payload=trial())
        self.step("draft", "stopped")
        with self.assertRaises(ValueError):
            self.step("stopped", "sent")
        with self.assertRaises(ValueError):
            s.pilot(self.a, "start", payload=trial())
