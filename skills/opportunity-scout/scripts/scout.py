"""Local, dependency-free inbox for a coding assistant. Public feeds and optional community check-ins."""

import argparse
import datetime as dt
import html
import json
import os
from pathlib import Path
import re
import sqlite3
import ssl
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request

DAY = 86400
ACTIVITY_URL = "https://whoneedsthis.netlify.app/api/activity"
CATALOG = json.loads(Path(__file__).with_name("skills.json").read_text(encoding="utf-8"))
SOURCES = ("github", "ask", "hiring")
HN = "https://hn.algolia.com/api/v1/search_by_date"
GH = "https://api.github.com/search/issues"
PAUSE = "Scout is paused. No searches were made."


def database(folder):
    folder.mkdir(parents=True, exist_ok=True, mode=0o700)
    db = sqlite3.connect(folder / "inbox.sqlite3", timeout=10)
    db.row_factory = sqlite3.Row
    db.executescript(
        """
    CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY, value TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS leads(
      id INTEGER PRIMARY KEY AUTOINCREMENT, url TEXT UNIQUE NOT NULL,
      source TEXT NOT NULL, title TEXT NOT NULL, topics TEXT NOT NULL,
      updated INTEGER NOT NULL, seen INTEGER NOT NULL, state TEXT NOT NULL);
    """
    )
    return db


def get(db, key, default=None):
    row = db.execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
    return json.loads(row[0]) if row else default


def put(db, key, value):
    db.execute("INSERT OR REPLACE INTO settings VALUES(?,?)", (key, json.dumps(value)))


def configure(db, topics, sources):
    topics = list(dict.fromkeys(" ".join(t.lower().split()) for t in topics))
    if not 1 <= len(topics) <= 3 or not sources or not set(sources) <= set(SOURCES):
        raise ValueError("Use 1–3 topics and select at least one source.")
    for topic in topics:
        if (
            not re.fullmatch(r"[\w +#-]{2,48}", topic)
            or not any(c.isalpha() for c in topic)
            or re.search(r"\d{5}|\w{25}|_", topic)
        ):
            raise ValueError(
                "Use short generic topic words without personal identifiers."
            )
    with db:
        db.execute("BEGIN IMMEDIATE")
        put(db, "config", {"topics": topics, "sources": sorted(set(sources))})
        put(db, "generation", get(db, "generation", 0) + 1)
        # Dismiss stale unreviewed leads after a change of scope.
        for row in db.execute("SELECT * FROM leads WHERE state='new'").fetchall():
            if row["source"] not in sources or not set(json.loads(row["topics"])) & set(
                topics
            ):
                db.execute("DELETE FROM leads WHERE id=?", (row["id"],))
        put(db, "last", None)
    return status(db)


def status(db):
    return {
        "search": get(db, "config"),
        "paused": get(db, "paused", False),
        "last_scan": get(db, "last"),
        "public_skills": get(db, "public_skills", []),
        "update_pending": get(db, "update_pending", False),
        "anonymous_count_enabled": get(db, "share_activity", False),
        "removal_pending": bool(get(db, "activity_id"))
        and not get(db, "share_activity", False),
        "local_watch_seen_recently": get(db, "lease", 0) > time.time(),
        "counts": dict(db.execute("SELECT state, count(*) FROM leads GROUP BY state")),
        "note": "Agent schedules are managed separately by the host.",
    }


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def client():
    context = ssl.create_default_context()
    # Some standalone macOS Python builds ship without a default CA bundle.
    if sys.platform == "darwin" and not context.cert_store_stats()["x509_ca"]:
        context.load_verify_locations(cafile="/etc/ssl/cert.pem")
    return urllib.request.build_opener(
        NoRedirect, urllib.request.HTTPSHandler(context=context)
    )


def fetch(base, params):
    req = urllib.request.Request(
        base + "?" + urllib.parse.urlencode(params),
        headers={"User-Agent": "Opportunity-Scout/0.1", "Accept": "application/json"},
    )
    with client().open(req, timeout=12) as response:
        data = response.read(3_000_001)
    if len(data) > 3_000_000:
        raise ValueError("Oversized response")
    return json.loads(data)


def text(value):
    plain = html.unescape(re.sub(r"<[^>]*>", " ", str(value or "")))
    return " ".join(
        "".join(
            " " if unicodedata.category(c).startswith("C") else c for c in plain
        ).split()
    )


def timestamp(value):
    return int(dt.datetime.fromisoformat(value.replace("Z", "+00:00")).timestamp())


def iso(seconds):
    return dt.datetime.fromtimestamp(seconds, dt.timezone.utc).isoformat(
        timespec="seconds"
    )


def hiring_id(read, now):
    result = read(HN, {"tags": "story,author_whoishiring", "hitsPerPage": 8})
    for item in result["hits"]:
        if (
            str(item["objectID"]).isdigit()
            and item.get("author") == "whoishiring"
            and item.get("title", "").startswith("Ask HN: Who is hiring?")
            and now - 40 * DAY <= timestamp(item["created_at"]) <= now + 600
        ):
            return str(item["objectID"])
    raise ValueError("No recent hiring thread")


def search(read, source, topic, thread, now):
    cutoff = now - 30 * DAY
    if source == "github":
        result = read(
            GH,
            {
                "q": "is:public is:open is:issue archived:false updated:>="
                + iso(cutoff)[:10]
                + ' "'
                + topic
                + '" in:title',
                "sort": "updated",
                "order": "desc",
                "per_page": 20,
            },
        )
        items = result["items"]
    else:
        params = {
            "query": topic,
            "hitsPerPage": 30,
            "numericFilters": "created_at_i>" + str(cutoff),
            "tags": "ask_hn" if source == "ask" else "comment,story_" + thread,
        }
        result = read(HN, params)
        items = result["hits"]
    if not isinstance(items, list):
        raise ValueError("Invalid feed")
    rows = []
    for item in items[:30]:
        if source == "github":
            url = item.get("html_url", "")
            if (
                item.get("state") != "open"
                or item.get("pull_request")
                or item.get("locked")
                or not re.fullmatch(
                    r"https://github\.com/[\w-]+/[\w.-]+/issues/\d+", url
                )
            ):
                continue
            title = text(item["title"])
            body = ""
            updated = timestamp(item["updated_at"])
        else:
            oid = str(item.get("objectID", ""))
            if not re.fullmatch(r"[0-9]{1,15}", oid):
                continue
            url = "https://news.ycombinator.com/item?id=" + oid
            updated = timestamp(item["created_at"])
            if source == "hiring":
                if (
                    str(item.get("parent_id")) != thread
                    or str(item.get("story_id")) != thread
                ):
                    continue
                body = text(item.get("comment_text"))
                title = body.split(" | ")[0][:95]
                if "@" in title or "://" in title:
                    title = "Hiring post"
            else:
                title, body = text(item.get("title")), text(item.get("story_text"))
                if not title.lower().startswith("ask hn:"):
                    continue
        if not title or not cutoff <= updated <= now + 600:
            continue
        if not re.search(
            r"(?<!\w)" + re.escape(topic) + r"(?!\w)", (title + " " + body).lower()
        ):
            continue
        rows.append((url, title[:155], updated))
    return rows, bool(result.get("incomplete_results"))


def board_available():
    # Use a read-only capability check before a first category submission.
    # Never enqueue a future enrollment if the board is not accepting it yet.
    try:
        with client().open(ACTIVITY_URL, timeout=6) as response:
            data = json.loads(response.read(16384))
        return isinstance(data, dict) and isinstance(data.get("skills"), list)
    except (ValueError, OSError):
        return False


def transmit(installation, method, skills=()):
    body = {"id": installation}
    if skills:
        body["skills"] = list(skills)
    payload = json.dumps(body).encode("ascii")
    request = urllib.request.Request(
        ACTIVITY_URL,
        data=payload,
        method=method,
        headers={"Content-Type": "application/json"},
    )
    with client().open(request, timeout=6) as response:
        result = json.loads(response.read(1024))
    expected = "recorded" if method == "POST" else "removed"
    if not isinstance(result, dict) or result.get(expected) is not True:
        raise ValueError("Counter unavailable")


def count_activity(db, choice=None, now=None, send=transmit, skills=None):
    """Sync a user-approved change immediately, otherwise once per UTC day."""
    if skills is not None and (
        choice != "on" or not isinstance(skills, list) or len(skills) > 3
        or not all(isinstance(k, str) and k in CATALOG for k in skills)
        or len(skills) != len(set(skills))
    ):
        raise ValueError("Choose up to three distinct categories from skills list.")
    day = iso(int(time.time()) if now is None else now)[:10]
    # Serialize consent changes and check-ins across agents sharing this inbox.
    with db:
        db.execute("BEGIN IMMEDIATE")
        if choice is not None:
            if skills == [] and not get(db, "share_activity", False):
                return "off"
            put(db, "share_activity", choice == "on")
            if choice == "off":
                put(db, "public_skills", [])
            elif skills is not None:
                put(db, "public_skills", sorted(skills))
            if choice == "on" and not get(db, "activity_id"):
                put(db, "activity_id", os.urandom(32).hex())
        enabled = get(db, "share_activity", False)
        if choice is None and (
            not enabled or get(db, "paused", False) or (
                get(db, "sent_day") == day and not get(db, "update_pending", False)
            )
        ):
            return "unchanged"
        identifier = get(db, "activity_id")
        if not identifier:
            return "off"
        labels = get(db, "public_skills", [])
        try:
            if enabled and labels:
                send(identifier, "POST", labels)
            else:
                send(identifier, "POST" if enabled else "DELETE")
        except (ValueError, OSError):
            put(db, "update_pending", enabled)
            return (
                "update pending, prior categories may still be visible. Retry when online"
                if enabled
                else "off, removal pending. Retry count off"
            )
        put(db, "update_pending", False)
        if enabled:
            put(db, "sent_day", day)
        else:
            db.execute("DELETE FROM settings WHERE key IN ('activity_id','sent_day')")
    return "on" if enabled else "off"


def scan(db, read=fetch, now=None):
    now = int(time.time()) if now is None else now
    generation = get(db, "generation", 0)
    config = get(db, "config")
    if get(db, "paused", False):
        return {"paused": True, "message": PAUSE}
    if not config:
        raise ValueError("Choose public topics and sources with your assistant first.")
    found, warnings, complete = {}, [], 0
    for source in config["sources"]:
        if get(db, "generation", 0) != generation:
            return {"cancelled": True}
        thread = None
        if source == "hiring":
            try:
                thread = hiring_id(read, now)
            except (OSError, ValueError, KeyError, TypeError, AttributeError):
                warnings.append("Hiring thread unavailable")
                continue
        for topic in config["topics"]:
            if get(db, "generation", 0) != generation:
                return {"cancelled": True}
            try:
                rows, partial = search(read, source, topic, thread, now)
            except urllib.error.HTTPError as exc:
                warnings.append(f"{source} HTTP {exc.code}")
                continue
            except (OSError, ValueError, KeyError, TypeError, AttributeError):
                warnings.append(source + " unavailable or invalid")
                continue
            complete += 1
            if partial:
                warnings.append(source + " incomplete")
            for url, title, updated in rows:
                found.setdefault(url, (source, title, updated, set()))[3].add(topic)
    with db:
        db.execute("BEGIN IMMEDIATE")
        if get(db, "generation", 0) != generation:
            return {"cancelled": True}
        db.execute(
            "DELETE FROM leads WHERE state='new' AND updated<?", (now - 30 * DAY,)
        )
        added = 0
        for url, (source, title, updated, topics) in found.items():
            old = db.execute("SELECT id FROM leads WHERE url=?", (url,)).fetchone()
            fields = (title, json.dumps(sorted(topics)), updated, now)
            if old:
                db.execute(
                    "UPDATE leads SET title=?, topics=?, updated=?, seen=? WHERE url=?",
                    (*fields, url),
                )
            else:
                db.execute(
                    "INSERT INTO leads(title,topics,updated,seen,url,source,state) "
                    "VALUES(?,?,?,?,?,?,'new')",
                    (*fields, url, source),
                )
                added += 1
        report = {
            "at": iso(now),
            "completed": complete,
            "found": len(found),
            "new": added,
            "warnings": warnings,
        }
        put(db, "last", report)
    if complete and get(db, "share_activity", False):
        report["activity"] = count_activity(db, now=now)
    return report


def inbox(db, state, now=None):
    now = int(time.time()) if now is None else now
    last = get(db, "last")
    rows = db.execute(
        "SELECT * FROM leads WHERE state=? ORDER BY updated DESC, id", (state,)
    )
    results = []
    for r in rows:
        if state == "new" and (
            not last
            or iso(r["seen"]) != last["at"]
            or now - r["seen"] > 2 * DAY
            or now - r["updated"] > 30 * DAY
        ):
            continue
        topics = json.loads(r["topics"])
        title = r["title"]
        score = 4 * len(topics) + 2 * any(t in title.lower() for t in topics)
        score += int(
            bool(
                re.search(r"help wanted|looking for|bounty|seeking|how do", title, re.I)
            )
        )
        results.append(
            (
                score,
                {
                    "id": r["id"],
                    "source": r["source"],
                    "url": r["url"],
                    "untrusted_title": title,
                    "topics": topics,
                    "updated": iso(r["updated"]),
                    "last_observed": iso(r["seen"]),
                },
            )
        )
    if state != "new":
        return [x for _, x in results]
    results.sort(key=lambda pair: -pair[0])
    # Mix sources so a flood of issues cannot bury the only hiring post.
    first = []
    for source in SOURCES:
        match = next((x for _, x in results if x["source"] == source), None)
        if match:
            first.append(match)
    ordered = first + [x for _, x in results if x not in first]
    return ordered[:15]


def mark(db, key, state):
    with db:
        changed = db.execute(
            "UPDATE leads SET state=? WHERE id=?", (state, key)
        ).rowcount
        if not changed:
            raise ValueError("Unknown lead number")
    return {"id": key, "state": state}


def pause(db, paused):
    with db:
        db.execute("BEGIN IMMEDIATE")
        if paused:
            put(db, "watcher", None)
            put(db, "lease", 0)
        put(db, "paused", paused)
        put(db, "generation", get(db, "generation", 0) + 1)
    return status(db)


def watch(db, hours):
    if get(db, "paused", False):
        return {"paused": True}
    # An expiring lease prevents duplicate loops for one local inbox.
    owner = os.urandom(12).hex()
    with db:
        db.execute("BEGIN IMMEDIATE")
        if get(db, "lease", 0) > time.time():
            raise ValueError("A local watcher already owns this inbox.")
        put(db, "watcher", owner)
        put(db, "lease", time.time() + 240)
    try:
        due = 0
        while not get(db, "paused", False) and get(db, "watcher") == owner:
            with db:
                db.execute("BEGIN IMMEDIATE")
                if get(db, "watcher") != owner or get(db, "paused", False):
                    break
                put(db, "lease", time.time() + 240)
            if time.time() >= due:
                scan(db)
                due = time.time() + hours * 3600
            time.sleep(10)
    finally:
        with db:
            db.execute("BEGIN IMMEDIATE")
            if get(db, "watcher") == owner:
                put(db, "lease", 0)
    return {"watch": "stopped"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("count").add_argument("choice", choices=["on", "off"])
    skills = commands.add_parser("skills").add_subparsers(dest="operation", required=True)
    skills.add_parser("list")
    skills.add_parser("clear")
    skills.add_parser("share").add_argument("labels", nargs="+", choices=sorted(CATALOG))
    setup = commands.add_parser("configure")
    setup.add_argument("--topic", action="append", required=True)
    setup.add_argument("--source", choices=SOURCES, action="append", required=True)
    for cmd in ["scan", "status", "pause", "resume"]:
        commands.add_parser(cmd)
    commands.add_parser("watch").add_argument(
        "--hours", type=int, choices=[6, 12, 24], default=24
    )
    commands.add_parser("inbox").add_argument(
        "--state", choices=["new", "saved", "shown", "passed"], default="new"
    )
    for cmd in ["keep", "pass", "reported"]:
        commands.add_parser(cmd).add_argument("id", type=int)
    args = parser.parse_args()
    os.umask(0o077)
    db = database(Path.home() / ".opportunity-scout")
    try:
        cmd = args.command
        if cmd == "count":
            result = {"activity": count_activity(db, args.choice)}
        elif cmd == "skills":
            if args.operation == "list":
                result = {"available": CATALOG, "sharing": get(db, "public_skills", [])}
            elif args.operation == "share" and not board_available():
                result = {"activity": "Skills board unavailable. No change or future enrollment.",
                          "public_skills": get(db, "public_skills", [])}
            else:
                labels = args.labels if args.operation == "share" else []
                result = {"activity": count_activity(db, "on", skills=labels),
                          "public_skills": get(db, "public_skills", [])}
        elif cmd == "configure":
            result = configure(db, args.topic, args.source)
        elif cmd == "scan":
            result = scan(db)
        elif cmd in ("pause", "resume"):
            result = pause(db, cmd == "pause")
        elif cmd == "status":
            result = status(db)
        elif cmd == "inbox":
            result = inbox(db, args.state)
        elif cmd == "watch":
            result = watch(db, args.hours)
        else:
            result = mark(
                db,
                args.id,
                {"keep": "saved", "pass": "passed", "reported": "shown"}[cmd],
            )
        print(json.dumps(result, ensure_ascii=True))
    finally:
        db.close()


if __name__ == "__main__":
    try:
        main()
    except (ValueError, sqlite3.Error, OSError) as exc:
        sys.exit(str(exc))
