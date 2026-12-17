import json
from pathlib import Path
import tempfile
import unittest

import time
from test_scout import s

now = int(time.time())


def brief(**updates):
    record = dict(
        id="shift-tool",
        stage="building",
        evidence="A scheduling prototype works in a demo.",
        goal="Get two independent shops to try a paid pilot.",
        gap="Need someone who can recruit shop owners.",
        give="Can adapt the scheduling workflow to one shop.",
        test="Try one roster with invented staff and ask for a paid repeat.",
        need=["distribution", "pilots"],
        offer=["automation"],
        terms=["roster", "shops", "משמרות"],
    )
    return {**record, **updates}


def entry(
    n,
    kind="project",
    offer="distribution",
    need="automation",
    body="I run a group for local shops. Need help with a roster.",
):
    return dict(
        number=n,
        html_url=s.PUBLIC + str(n),
        user={"id": n, "type": "User"},
        state="open",
        updated_at=s.iso(now),
        **s.card(kind, offer, body, need)
    )


class ProjectTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.db = s.database(Path(self.tmp.name))
        self.addCleanup(self.db.close)
        s.save_project(self.db, brief())
        s.configure(self.db, [], ["network"], my_id=20)

    def current(self, rows):
        s.refresh_network(self.db, lambda *a: rows, now)
        return s.inbox(self.db, "new", now)

    def test_rank_both_directions_over_one_and_ignore_self(self):
        rows = self.current(
            [
                entry(1, "need", "automation", None),
                entry(2, "offer", "distribution", None),
                entry(3, body="I can help with pilots and need workflows."),
                entry(4),
                entry(5, offer="automation", need="distribution"),
                entry(20),
            ]
        )
        self.assertEqual(
            [r["url"] for r in rows], [s.PUBLIC + str(i) for i in (4, 3, 2, 1)]
        )
        fit = rows[0]["project_fits"][0]
        self.assertEqual(fit["goal"], brief()["goal"])
        self.assertEqual(fit["their_contribution"], ["distribution"])
        self.assertEqual(fit["our_contribution"], ["automation"])
        self.assertEqual(fit["context_terms"], ["roster", "shops"])
        self.assertEqual(fit["suggested_test"], brief()["test"])

    def test_two_unrelated_projects_do_not_make_a_reciprocal_match(self):
        s.save_project(self.db, brief(stage="planned", offer=["design"]))
        s.save_project(
            self.db, brief(id="receipts", stage="live", need=["sales"], terms=[])
        )
        fits = self.current([entry(1)])[0]["project_fits"]
        self.assertEqual([f["project"] for f in fits], ["shift-tool", "receipts"])
        self.assertFalse(
            any(f["our_contribution"] and f["their_contribution"] for f in fits)
        )
        s.remove_project(self.db, "shift-tool")
        self.assertEqual(len(s.inbox(self.db, "new", now)[0]["project_fits"]), 1)
        s.remove_project(self.db, "receipts")
        self.assertEqual(s.inbox(self.db, "new", now), [])
        self.assertEqual(s.get(self.db, "projects"), {})

    def test_bilingual_context_and_changed_goal(self):
        self.assertEqual(
            self.current([entry(1, body="צריכים עזרה עם משמרות")])[0]["project_fits"][
                0
            ]["context_terms"],
            ["משמרות"],
        )
        s.save_project(self.db, brief(need=["sales"], offer=["web"]))
        self.assertEqual(s.inbox(self.db, "new", now), [])
        self.assertEqual(self.current([entry(1)]), [])
        self.assertEqual(len(self.current([entry(2, offer="sales")])), 1)

    def test_private_fields_never_become_queries_alerts_or_public_cards(self):
        calls = []
        s.configure(self.db, ["shops"], ["network", "github"])

        def read(url, params):
            calls.append((url, params))
            if url == s.NETWORK:
                return [entry(4)]
            return {
                "items": [
                    dict(
                        html_url="https://github.com/example/repo/issues/1",
                        title="Shops need a roster",
                        state="open",
                        updated_at=s.iso(now),
                    )
                ]
            }

        s.scan(self.db, read, now)
        due = s.inbox(self.db, "new", now)
        self.assertEqual(
            due[-1]["project_fits"][0]["context_terms"], ["roster", "shops"]
        )
        self.assertEqual(due[-1]["project_fits"][0]["their_contribution"], [])
        self.assertEqual(calls[0][0], s.NETWORK)
        self.assertNotIn("shops", str(calls[0]))
        hint = s.hint(self.db)
        self.assertTrue(hint)
        public = s.card(
            "project",
            "automation",
            "I can build a prototype and need a pilot.",
            "pilots",
        )
        outputs = json.dumps(
            [calls, hint, public, s.status(self.db)], ensure_ascii=False
        )
        for key in ("goal", "gap", "id", "evidence", "test", "give"):
            self.assertNotIn(brief()[key], outputs)
        self.assertNotIn("roster", outputs)
        self.assertNotIn("משמרות", outputs)
        self.assertFalse(s.hint(self.db))

    def test_reject_bad_cards_and_malformed_briefs(self):
        for changes in (
            {"stage": "past"},
            {"need": ["missing"]},
            {"id": "../secret"},
            {"terms": "abc"},
            {"extra": 1},
            {"offer": [], "need": []},
            {"test": "\nunsafe"},
        ):
            with self.assertRaises(ValueError):
                s.save_project(self.db, brief(**changes))
        for extra in (None, "bad", {}, []):
            with self.assertRaises(ValueError):
                s.card("project", "web", "Can build a prototype", extra)
        with self.assertRaises(ValueError):
            s.card("need", "web", "Need someone", "sales")
        rows = self.current(
            [
                dict(entry(1), title=s.PREFIX + " · project · web"),
                dict(entry(2), title=s.PREFIX + " · offer · distribution · automation"),
                dict(entry(3), title=s.PREFIX + " · project · distribution · invalid"),
                dict(entry(4), updated_at=s.iso(now - 31 * s.DAY)),
                dict(entry(5), body="https://bad.invalid"),
            ]
        )
        self.assertEqual(rows, [])

    def test_change_of_scope_cancels_in_flight_refresh(self):
        def read(*_):
            s.remove_project(self.db, "shift-tool")
            return [entry(1)]

        self.assertTrue(s.refresh_network(self.db, read, now)["cancelled"])
        self.assertEqual(s.inbox(self.db, "new", now), [])

    def test_cross_category_review_is_bounded_and_never_alerts(self):
        # A teacher who can reach shop owners but listed education, not distribution.
        rows = [entry(1), entry(20, offer="education", need="design")]
        rows.extend(
            entry(i, offer="education", need="design", body="I host workshops.")
            for i in range(30, 55)
        )
        rows.append(
            entry(
                55,
                offer="education",
                need="design",
                body="I teach at local shops. Need a roster template.",
            )
        )
        rows.append(
            dict(
                entry(56, offer="education", need="design"),
                updated_at=s.iso(now - 31 * s.DAY),
            )
        )
        result = s.explore(self.db, lambda *_: rows, now)
        self.assertTrue(result["partial"])
        self.assertEqual(len(result["cards"]), 20)
        self.assertEqual(result["cards"][0]["context_only"], ["shift-tool"])
        self.assertEqual(result["cards"][0]["url"], s.PUBLIC + "55")
        self.assertTrue(
            all(int(r["url"].split("/")[-1]) in range(30, 56) for r in result["cards"])
        )
        self.assertEqual(s.inbox(self.db, "new", now), [])
        self.assertEqual(s.hint(self.db), "")
        s.pause(self.db, True)
        self.assertFalse(s.explore(self.db, lambda *_: self.fail())["enabled"])

    def test_project_cards_match_in_both_directions_for_legacy_readers(self):
        s.remove_project(self.db, "shift-tool")
        for offer, need in ((["automation"], []), ([], ["distribution"])):
            s.configure(self.db, [], ["network"], offer, need)
            self.assertEqual(len(self.current([entry(3)])), 1)
        s.configure(self.db, [], ["network"], ["distribution"], ["automation"])
        self.assertEqual(len(self.current([entry(3)])), 0)

    def test_first_look_without_configuration_or_storage(self):
        db = s.database(Path(self.tmp.name) / "new-user")
        self.addCleanup(db.close)
        before = db.total_changes
        queries = []

        def read(url, params):
            queries.append((url, params))
            return [entry(7), entry(8, offer="education", need="web")]

        result = s.discover(db, [brief()], True, read, now)
        self.assertEqual(result["network"], "checked")
        self.assertTrue(result["check_own_posts"])
        self.assertEqual(result["candidates"][0]["url"], s.PUBLIC + "7")
        self.assertEqual(result["adjacent"][0]["context_only"], ["shift-tool"])
        self.assertEqual(db.total_changes, before)
        self.assertIsNone(s.get(db, "projects"))
        self.assertEqual(len(queries), 1)
        self.assertEqual(queries[0][0], s.NETWORK)
        self.assertTrue(
            set(queries[0][1])
            <= {"page", "sort", "since", "state", "direction", "per_page"}
        )
        self.assertNotIn("shift-tool", str(queries))
        self.assertNotIn("shops", str(queries))

    def test_portfolio_signals_are_not_people_or_promises(self):
        briefs = [
            brief(),
            brief(
                id="market",
                offer=["pilots"],
                need=["distribution", "design"],
                stage="live",
            ),
            brief(id="idea", stage="planned", offer=["design"], need=["sales"]),
        ]
        r = s.discover(self.db, briefs, False, lambda *_: self.fail())
        self.assertEqual(r["shared_needs"], {"distribution": ["shift-tool", "market"]})
        self.assertEqual(
            r["possible_reuse"],
            [
                {
                    "from": "market",
                    "to": "shift-tool",
                    "possible_capabilities": ["pilots"],
                }
            ],
        )
        self.assertFalse(r["candidates"])

        def unavailable(*_):
            raise OSError()

        fallback = s.discover(self.db, briefs, True, unavailable)
        self.assertEqual(fallback["network"], "unavailable")
        self.assertEqual(fallback["shared_needs"], r["shared_needs"])

    def test_discovery_respects_privacy_and_decisions(self):
        seen = self.current([entry(6)])
        s.mark(self.db, seen[0]["id"], "passed")
        result = s.discover(
            self.db, [brief()], True, lambda *_: [entry(20), entry(6)], now
        )
        self.assertFalse(result["candidates"])
        self.assertFalse(result["adjacent"])
        for data in (
            [],
            [brief(), brief()],
            [brief(budget=500)],
            {},
            [brief(id="a")] * 13,
        ):
            with self.assertRaises(ValueError):
                s.discover(self.db, data, True, lambda *_: self.fail())
        s.configure(self.db, ["demo"], ["github"])
        self.assertEqual(
            s.discover(self.db, [brief()], True, lambda *_: self.fail())["network"],
            "disabled",
        )
        s.pause(self.db, True)
        self.assertEqual(
            s.discover(self.db, [brief()], True, lambda *_: self.fail())["network"],
            "paused",
        )
