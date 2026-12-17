import importlib.util
from pathlib import Path
import json
import tempfile
import time
import unittest
from unittest.mock import patch

path = Path(__file__).resolve().parents[1] / "skills/opportunity-scout/scripts/scout.py"
spec = importlib.util.spec_from_file_location("scout", path)
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
now = 1780000000


def sample(endpoint, params):
    if endpoint == s.GH:
        item = dict(
            html_url="https://github.com/example/project/issues/27",
            title="Need subtitles",
            state="open",
            updated_at=s.iso(now),
        )
        return {
            "items": [
                item,
                dict(item, html_url="https://other.test/issues/2"),
                dict(item, state="closed"),
                dict(item, pull_request={"link": "x"}),
            ]
        }
    hn = dict(
        objectID="102",
        title="Ask HN: Who is hiring? (May)",
        author="whoishiring",
        created_at=s.iso(now),
    )
    if params["tags"].startswith("story,"):
        return {"hits": [hn]}
    if params["tags"] == "ask_hn":
        return {
            "hits": [
                dict(hn, objectID="104", title="Ask HN: subtitles for classes?"),
                dict(
                    hn,
                    objectID="105",
                    title="Ask HN: subtitles?",
                    created_at=s.iso(now - 40 * s.DAY),
                ),
                dict(hn, objectID="101", title="Tell HN: subtitles tutorial"),
            ]
        }
    row = dict(
        hn,
        objectID="103",
        story_id=102,
        parent_id=102,
        comment_text="Media team | subtitles",
    )
    return {"hits": [row, dict(row, objectID="666", parent_id=103)]}


class Tests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.db = s.database(Path(folder.name))
        self.addCleanup(self.db.close)
        s.configure(self.db, ["SUBTITLES"], s.SOURCES)

    def test_open_needs_only(self):
        report = s.scan(self.db, sample, now)
        self.assertEqual((report["completed"], report["new"]), (3, 3))
        self.assertEqual(
            {x["source"] for x in s.inbox(self.db, "new", now)}, set(s.SOURCES)
        )

    def test_repeat_and_decisions(self):
        s.scan(self.db, sample, now)
        for row, state in zip(
            s.inbox(self.db, "new", now), ["passed", "saved", "shown"]
        ):
            s.mark(self.db, row["id"], state)
        self.assertEqual(s.scan(self.db, sample, now + 1)["new"], 0)
        self.assertEqual(s.inbox(self.db, "new", now + 1), [])
        for state in ["passed", "saved", "shown"]:
            self.assertEqual(len(s.inbox(self.db, state, now + 1)), 1)

    def test_partial_coverage(self):
        def partial(url, params):
            if url == s.GH:
                raise OSError("unavailable")
            return sample(url, params)

        report = s.scan(self.db, partial, now)
        self.assertEqual(report["completed"], 2)
        self.assertTrue(report["warnings"])
        self.assertEqual(len(s.inbox(self.db, "new", now)), 2)

    def test_stop_and_resume(self):
        s.pause(self.db, True)
        self.assertTrue(s.scan(self.db, lambda *_: self.fail(), now)["paused"])
        s.pause(self.db, False)
        self.assertEqual(s.scan(self.db, sample, now)["completed"], 3)

    def test_mid_scan_pause(self):
        def pause(url, params):
            s.pause(self.db, True)
            return sample(url, params)

        self.assertTrue(s.scan(self.db, pause, now)["cancelled"])
        self.assertEqual(s.inbox(self.db, "new", now), [])

    def test_configuration(self):
        for query in (
            "person@example.org",
            "https://example.test",
            "name/notes",
            "a\x00b",
            "repo:example",
        ):
            with self.assertRaises(ValueError):
                s.configure(self.db, [query], ["github"])
        calls = []

        def capture(url, params):
            calls.append((url, params))
            return sample(url, params)

        s.configure(self.db, ["subtitles"], ["github"])
        s.scan(self.db, capture, now)
        self.assertEqual(len(calls), 1)
        self.assertEqual(calls[0][0], s.GH)
        self.assertIn('"subtitles" in:title', calls[0][1]["q"])

    def test_hidden_if_not_found_again_or_stale(self):
        s.scan(self.db, sample, now)
        self.assertEqual(s.inbox(self.db, "new", now + 3 * s.DAY), [])
        s.scan(self.db, lambda *_: {"items": [], "hits": []}, now + 1)
        self.assertEqual(s.inbox(self.db, "new", now + 1), [])

    def test_watch_stops(self):
        with patch.object(s, "scan") as call, patch.object(
            time, "sleep", lambda _: s.pause(self.db, True)
        ):
            s.watch(self.db, 24)
        self.assertEqual(call.call_count, 1)
        self.assertFalse(s.status(self.db)["local_watch_seen_recently"])

    def test_concurrent_watch(self):
        with self.db:
            s.put(self.db, "lease", time.time() + 25)
        with self.assertRaises(ValueError):
            s.watch(self.db, 24)

    def test_reconfigure_preserves_saved_only(self):
        s.scan(self.db, sample, now)
        row = s.inbox(self.db, "new", now)[0]
        s.mark(self.db, row["id"], "saved")
        s.configure(self.db, ["accessibility"], ["ask"])
        self.assertEqual(s.inbox(self.db, "new", now), [])
        self.assertEqual(len(s.inbox(self.db, "saved", now)), 1)

    def test_optional_counter(self):
        sent = []

        def record(i, m):
            sent.append((i, m))

        s.count_activity(self.db, now=now, send=record)
        self.assertEqual(sent, [])
        s.count_activity(self.db, "on", now, record)
        s.count_activity(self.db, now=now, send=record)
        self.assertEqual(len(sent), 1)
        self.assertRegex(sent[0][0], r"^[a-f0-9]{64}$")
        s.count_activity(self.db, now=now + s.DAY, send=record)
        self.assertEqual(sent[0], sent[1])
        s.pause(self.db, True)
        s.count_activity(self.db, now=now + 2 * s.DAY, send=record)
        self.assertEqual(len(sent), 2)
        s.count_activity(self.db, "off", now, record)
        self.assertEqual(sent[2], (sent[0][0], "DELETE"))
        self.assertIsNone(s.get(self.db, "activity_id"))
        self.assertFalse(s.status(self.db)["anonymous_count_enabled"])

    def test_board_readiness(self):
        with patch.object(s, "client") as client:
            read = client.return_value.open.return_value.__enter__.return_value.read
            read.return_value = b'{"count":0}'
            self.assertFalse(s.board_available())
            read.return_value = b'{"count":0,"skills":[]}'
            self.assertTrue(s.board_available())
            client.return_value.open.side_effect = OSError()
            self.assertFalse(s.board_available())
        self.assertFalse(s.status(self.db)["anonymous_count_enabled"])

    def test_community_categories(self):
        sent = []
        def record(*args):
            sent.append(args)
        self.assertEqual(s.count_activity(self.db, "on", now, record, []), "off")
        for invalid in [["unknown"], ["data"] * 2, ["sales", "web", "data", "agents"]]:
            with self.assertRaises(ValueError):
                s.count_activity(self.db, "on", now, record, invalid)
        self.assertEqual(sent, [])
        s.count_activity(self.db, "on", now, record, ["web", "audio"])
        self.assertEqual(sent[0][1:], ("POST", ["audio", "web"]))
        s.count_activity(self.db, now=now, send=record)
        self.assertEqual(len(sent), 1)
        s.count_activity(self.db, now=now+s.DAY, send=record)
        self.assertEqual(sent[1], sent[0])
        def offline(*args):
            raise OSError()
        s.count_activity(self.db, "on", now+s.DAY, offline, [])
        self.assertTrue(s.status(self.db)["update_pending"])
        s.count_activity(self.db, now=now+s.DAY, send=record)
        self.assertEqual(sent[-1][1:], ("POST",))
        self.assertFalse(s.status(self.db)["update_pending"])
        s.count_activity(self.db, "on", now, record, ["web"])
        s.count_activity(self.db, "off", now, record)
        self.assertEqual(sent[-1][1:], ("DELETE",))
        self.assertEqual(s.status(self.db)["public_skills"], [])
        s.count_activity(self.db, "on", now, record)
        self.assertEqual(sent[-1][1:], ("POST",))

    def test_offline_removal(self):
        def fails(*args):
            raise OSError()

        s.count_activity(self.db, "on", now, fails)
        s.count_activity(self.db, "off", now, fails)
        self.assertTrue(s.status(self.db)["removal_pending"])
        s.count_activity(self.db, now=now + s.DAY, send=lambda *_: self.fail())
        self.assertFalse(s.status(self.db)["anonymous_count_enabled"])


if __name__ == "__main__":
    unittest.main()
