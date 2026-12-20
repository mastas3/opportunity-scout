"""BizCupid. Local, dependency-free business matchmaking for a coding assistant."""

import argparse
import hashlib
import queue
import threading
import subprocess
import http.client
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
CATALOG = json.loads(
    Path(__file__).with_name("skills.json").read_text(encoding="utf-8")
)
SOURCES = ("github", "ask", "hiring")
NETWORK = "https://api.github.com/repos/mastas3/opportunity-scout/issues"
PUBLIC = "https://github.com/mastas3/opportunity-scout/issues/"
PREFIX = "[Scout] Installed"
GUEST = "[Scout] Joined"
HN = "https://hn.algolia.com/api/v1/search_by_date"
GH = "https://api.github.com/search/issues"
PAUSE = "BizCupid is paused. No searches were made."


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


def validate_project(data):
    """One private brief per project. Never derive public search terms or cards from it."""
    fields = {
        "id",
        "stage",
        "evidence",
        "goal",
        "gap",
        "give",
        "test",
        "need",
        "offer",
        "terms",
    }
    if not isinstance(data, dict) or set(data) - {"focus"} != fields:
        raise ValueError("Supply exactly the private project fields in SKILL.md.")
    if not isinstance(data["id"], str) or not re.fullmatch(
        "[a-z0-9-]{1,40}", data["id"]
    ):
        raise ValueError("Choose a short local project alias.")
    if data["stage"] not in ("planned", "building", "live"):
        raise ValueError("Choose planned, building or live.")
    for key in ("evidence", "goal", "gap", "give", "test"):
        value = data[key]
        if (
            not isinstance(value, str)
            or not 3 <= len(value) <= 240
            or text(value) != value
        ):
            raise ValueError("Use brief single lines for project details.")
    focus = data.get("focus", {})
    if (
        not isinstance(focus, dict)
        or set(focus) - {"audience", "problem", "priority"}
        or not isinstance(focus.get("priority", False), bool)
    ):
        raise ValueError("Use audience, problem and a boolean priority in private focus.")
    for key, values in (
        ("need", data["need"]), ("offer", data["offer"]), ("terms", data["terms"]),
        ("audience", focus.get("audience", [])), ("problem", focus.get("problem", [])),
    ):
        if (
            not isinstance(values, list)
            or len(values) > 8
            or not all(
                isinstance(v, str)
                and (
                    v in CATALOG
                    if key in ("need", "offer")
                    else 2 <= len(v) <= 48
                    and text(v) == v
                    and any(c.isalpha() for c in v)
                )
                for v in values
            )
        ):
            raise ValueError("Use up to eight category codes or private context terms.")
    if not data["need"] and not data["offer"]:
        raise ValueError("Include at least one gap or contribution category.")


def save_project(db, data):
    validate_project(data)
    key = data["id"]
    with db:
        db.execute("BEGIN IMMEDIATE")
        projects = get(db, "projects", {})
        projects[key] = {**data, "reviewed": iso(time.time())}
        put(db, "projects", projects)
        put(db, "generation", get(db, "generation", 0) + 1)
    return {"saved": key, "local_only": True}


def remove_project(db, key):
    with db:
        db.execute("BEGIN IMMEDIATE")
        projects = get(db, "projects", {})
        if key not in projects:
            raise ValueError("Unknown project alias.")
        del projects[key]
        put(db, "projects", projects)
        put(db, "generation", get(db, "generation", 0) + 1)
    return {"removed": key}


def project_fits(projects, title, offers=(), needs=(), external=False):
    """Compare both directions on one project. Private clues never grant a capability."""
    folded = title.casefold()

    def hits(phrases):
        return sorted({
            t.casefold()
            for t in phrases
            if re.search(r"(?<!\w)" + re.escape(t.casefold()) + r"(?!\w)", folded)
        })

    fits = []
    for project in projects.values():
        receive = sorted(set(project["need"]).intersection(offers))
        give = sorted(set(project["offer"]).intersection(needs))
        terms = hits(project["terms"])
        focus = project.get("focus", {})
        audience = hits(focus.get("audience", []))
        problem = hits(focus.get("problem", []))
        if not (receive or give or (external and (terms or audience or problem))):
            continue
        # An audience and an independent pain point together are more useful than
        # repeating a category. Don't count an identical or nested phrase twice.
        paired = any(a not in p and p not in a for a in audience for p in problem)
        priority = focus.get("priority", False)
        signals = {"audience": audience, "problem": problem, "priority": priority,
                   "both": paired}
        # A concrete two-way fit retains precedence. Clues can reorder one-way
        # leads, but never supply a missing offer, trigger an alert or imply consent.
        base = 40 if receive and give else 16 if receive else 8 if give else 0
        bonus = 10 if paired else 2 if audience or problem else 0
        cap = 8 if receive and not give else 12
        weight = base + min(cap, min(6, 2 * len(terms)) + bonus + 2 * priority)
        fits.append(
            (
                weight,
                {
                    "project": project["id"],
                    "stage": project["stage"],
                    "goal": project["goal"],
                    "their_contribution": receive,
                    "our_contribution": give,
                    "context_terms": terms,
                    **({"focus_matches": signals} if focus else {}),
                    "suggested_test": project["test"],
                },
            )
        )
    fits.sort(key=lambda f: (-f[0], f[1]["project"]))
    return (fits[0][0] if fits else 0), [fit for _, fit in fits]


# Broad kinds of help. They only word a hypothesis. They never prove an ability.
REACH = {
    "distribution",
    "community",
    "events",
    "education",
    "marketing",
    "sales",
    "partnerships",
    "ecommerce",
}
PROOF = {"pilots", "validation", "research"}
# Words that say nothing about what a person can do or wants.
VAGUE = set(
    "able anyone anything available build building collaborate collaboration could from "
    "good great happy have help idea ideas interested join like looking love make need "
    "needs offer offers open people project projects share some someone something stuff "
    "that things this want with work working would your "
    "אשמח דרוש דרושה יכול יכולה לעזור מחפש מחפשת מישהו משהו עזרה פרויקט צריך צריכה צריכים".split()
)


def label(key):
    return CATALOG[key][0]


def line(*parts):
    return text(" ".join(parts))[:320].rstrip()


def concrete(message):
    """Does the card say anything beyond a general wish to collaborate?"""
    words = {w.strip(".,;:!?()\"'") for w in message.casefold().split()}
    words = {w for w in words if len(w) > 3 and w not in VAGUE}
    # Languages written without spaces arrive as one long word.
    return len(words) > 1 or any(not w.isascii() and len(w) > 11 for w in words)


def exchange(fits):
    """Choose one exchange for a card. Crossing two projects is always labeled."""
    top = fits[0]
    if top["their_contribution"] and top["our_contribution"]:
        return "reciprocal", top, top
    receive = next((f for f in fits if f["their_contribution"]), None)
    providers = [f for f in fits if f["our_contribution"]]
    give = next((f for f in providers if f["stage"] != "planned"), None)
    if receive and give:
        return "cross_project", receive, give
    if receive:
        return "fills_gap", receive, None
    return "can_help", None, give or providers[0]


def signal_bonus(message, updated, now, fits=()):
    """Prefer fresh, concrete cards. Bounds keep a concrete two-way fit above any one-way fit."""
    age = max(0, now - updated) // DAY
    bonus = 6 if age < 3 else 4 if age < 7 else 2 if age < 14 else 0
    if not concrete(message) and not any(f["context_terms"] for f in fits):
        # A matching category loses weight when the only evidence is a
        # generic offer that has gone two weeks without an update.
        bonus -= 18 if age >= 14 else 10
    if fits and exchange(fits)[0] == "cross_project":
        return bonus + 8
    helped = sum(bool(f["their_contribution"]) for f in fits)
    return bonus + min(4, 2 * max(0, helped - 1))


def possible_routes(projects, offers):
    """Find a different label that might reach the same people. A question, not a match."""
    routes = []
    for project in projects.values():
        for need in dict.fromkeys(project["need"]):
            for offer in offers:
                if offer != need and (
                    (offer in REACH and need in REACH | PROOF)
                    or (offer in PROOF and need in PROOF)
                ):
                    routes.append(
                        {
                            "project": project["id"],
                            "need": need,
                            "through": offer,
                            "check": f"The card offers {label(offer)}, not {label(need)}. "
                            "Ask for one example before treating it as a route.",
                        }
                    )
    return routes[:3]


def trial_shape(receive, give, who):
    """Word the smallest test by what each side contributes. Every line is a hypothesis."""
    person = who[0].upper() + who[1:]
    if receive in REACH:
        return {
            "they_do": "Show the sample to one prospect they already reach, with that prospect's permission.",
            "joint": "I prepare one sample and you show it to one prospect who agrees to look.",
            "buyer": f"One prospect {who} reaches through {label(receive)}. Nobody is named yet.",
            "disprove": f"{person} cannot name one prospect they reach directly, or that prospect sees the sample and declines a priced next step.",
        }
    if receive in PROOF:
        return {
            "they_do": "Bring one real user and watch them try the sample.",
            "joint": "I prepare one sample and you bring one person to try it.",
            "buyer": f"The first user {who} brings. Trying is not buying, so ask for a paid repeat afterwards.",
            "disprove": "The user cannot finish the task, or finishes it and declines a priced repeat.",
        }
    if receive and give in REACH:
        return {
            "they_do": f"Complete one small {label(receive)} sample for this trial only.",
            "joint": "You prepare one small sample and I show it to one prospect who agrees to look.",
            "buyer": f"Someone you already reach through {label(give)}, paying for the combined result.",
            "disprove": "Nobody you already reach wants to see the sample, or they decline its price.",
        }
    if receive and give:
        return {
            "they_do": f"Complete one small {label(receive)} task for this trial only.",
            "joint": "We each finish one small piece for the other and compare the results.",
            "buyer": f"{person}, who needs {label(give)}. A need is not a budget.",
            "disprove": "The swap is useful once, but neither side would pay for a second round.",
        }
    if give:
        return {
            "they_do": f"Describe a typical case for {label(give)} without private data and judge the sample.",
            "joint": "You describe a typical case without private details and I prepare a sample.",
            "buyer": f"{person}, who needs {label(give)}. A need is not a budget.",
            "disprove": f"{person} already solved it, or accepts the sample and declines a priced continuation.",
        }
    return {
        "they_do": f"Complete one small {label(receive)} task on terms agreed first.",
        "joint": "You do one small piece on terms we agree first.",
        "buyer": "Not identified. You may be the one paying for this contribution.",
        "disprove": "Their piece is done and the test still cannot run, so the gap was misread.",
    }


def proposal(projects, fits, item, updated, now):
    """Turn one fit into a joint experiment. Private, unsent and unconfirmed."""
    kind, receive, give = exchange(fits)
    main = projects[(receive or give)["project"]]
    helper = projects[give["project"]] if give else None
    gain = receive["their_contribution"][0] if receive else None
    contribution = give["our_contribution"][0] if give else None
    offers, needs = item["offers"], item["needs"]
    number = int(item["url"].rsplit("/", 1)[1])
    age = max(0, now - updated) // DAY
    shape = trial_shape(gain, contribution, "the card's author")
    terms = sorted({t for f in (receive, give) if f for t in f["context_terms"]})

    if contribution:
        you_bring = f"{label(contribution)}. {helper['give']}"
        they_get = f"{label(contribution)}, which their card asks for."
    else:
        you_bring = f"Not requested on their card. Your brief offers: {main['give']}"
        they_get = (
            f"Not matched. Their card asks for {label(needs[0])}, which nothing you have working offers yet."
            if needs
            else "Not stated. Their card makes an offer and asks for nothing."
        )
    if gain:
        they_bring = f"{label(gain)}, as claimed on their card."
        you_get = f"{label(gain)} toward this goal: {main['goal']}"
    else:
        routes = possible_routes({main["id"]: main}, offers)
        they_bring = (
            f"{label(offers[0])}, which this project did not ask for."
            if offers
            else "A request only. Their card offers nothing in return."
        )
        you_get = (
            f"Possible paid work, and perhaps another route to {label(routes[0]['need'])}. Ask before assuming."
            if routes
            else "Possible paid work. Nothing else is supported by the card."
        )

    questions = []
    focus = (receive or give).get("focus_matches")
    if focus and focus["both"] and not gain:
        questions.append(
            "They mention the right audience and problem. Can they actually "
            "arrange one trial? Their offer does not establish that."
        )
    if kind == "cross_project":
        questions.append(
            f"This trades help for {main['id']} against an offer from {helper['id']}. "
            "Are both yours to combine, with no employer or client limits?"
        )
    if not contribution:
        questions.append(
            "What would make this worth their time? Their card asks for nothing you have working."
        )
    if (helper or main)["stage"] == "planned":
        questions.append(
            "Your contribution is still planned. What can you show before offering it?"
        )
    if not (terms or concrete(item["untrusted_message"])):
        questions.append(
            "What exactly can they do or use? The card is too general to judge."
        )
    if age >= 14:
        questions.append(f"Is this still open? The card last changed {age} days ago.")
    questions.append(
        f"{label(gain)} is the author's own claim. What recent example shows it?"
        if gain
        else "Would they pay? The card shows a need, not a budget."
    )

    # Their view uses only their public card and category names, never a private brief.
    preview = [f"About your card #{number}."]
    if contribution:
        preview.append(f"You ask for {label(contribution)}.")
        if helper["stage"] == "planned":
            preview.append("I’m exploring this. I don’t have a working sample yet.")
        else:
            preview.append("I may be able to help.")
    if gain:
        preview.append(f"You offer {label(gain)}. I am looking for that.")
    preview.append("Could we try a small test? " + shape["joint"])
    preview.append(
        "If it is useful, we agree one price for the next round. If not, we stop."
    )
    if not contribution:
        preview.append("What would make this worth your time?")

    return {
        "kind": kind,
        "project": main["id"],
        "also_helps": [
            f["project"]
            for f in fits
            if f["their_contribution"] and f["project"] != main["id"]
        ],
        "card": item["url"],
        "status": "Hypothesis. Nobody has agreed and nothing was sent.",
        "evidence": {
            "yours": list(
                dict.fromkeys([main["evidence"], (helper or main)["evidence"]])
            ),
            "their_untrusted_message": item["untrusted_message"],
            "their_offers": offers,
            "their_needs": needs,
            "card_age_days": age,
            "shared_terms": terms,
            **({"focus_matches": focus} if focus else {}),
        },
        "exchange": {
            "you_bring": you_bring,
            "you_get": you_get,
            "they_bring": they_bring,
            "they_get": they_get,
        },
        "experiment": {
            "you_do": (
                "Prepare one sample. " + helper["give"]
                if helper
                else "Show one example of the gap. " + main["gap"]
            ),
            "they_do": shape["they_do"],
            "smallest_test": main["test"],
            "buyer_hypothesis": shape["buyer"],
            "paid_step": (
                "Quote one price in writing before a second round. Only confirmed receipt counts as paid."
                if contribution
                else "Agree who pays whom before any work. Then quote the buyer one price in writing."
            ),
            "disprove": shape["disprove"],
        },
        "open_questions": questions,
        "preview_for_them": " ".join(preview),
        "pilot_draft": {
            "id": f"{main['id'][:24]}-card-{number}"[:40],
            "projects": list(dict.fromkeys([main["id"], (helper or main)["id"]])),
            "origin": "network",
            # The agent may raise this to request only after checking the live card.
            "signal": "hypothesis",
            "novelty": "unchecked",
            "offer": line((helper or main)["give"]),
            "buyer": line(shape["buyer"]),
            "partner": line(
                f"Author of card #{number}.",
                f"Says they offer {label(offers[0])}." if offers else "",
                f"Asks for {label(needs[0])}." if needs else "",
            ),
            "why_now": line(f"Card updated {iso(updated)[:10]}.", main["evidence"]),
            "source": item["url"],
            "test": line(main["test"]),
            "risk": line(questions[0]),
            "stop": line(shape["disprove"]),
        },
    }


def missing_roles(projects, reuse):
    """Name the contribution to look for when no person is verified. Never a lead."""
    stages = ("live", "building", "planned")
    wanted = {}
    for project in projects.values():
        for position, need in enumerate(dict.fromkeys(project["need"])):
            wanted.setdefault(need, []).append(
                ((stages.index(project["stage"]), position), project)
            )
    roles = []
    for need, rows in sorted(
        wanted.items(), key=lambda w: (-len(w[1]), min(r[0] for r in w[1]), w[0])
    )[:3]:
        lead = min(rows, key=lambda r: r[0])[1]
        shape = trial_shape(need, next(iter(lead["offer"]), None), "this person")
        roles.append(
            {
                "need": need,
                "label": label(need),
                "projects": [p["id"] for _, p in rows],
                "status": "Hypothetical role. Verify any candidate separately.",
                "gap": lead["gap"],
                "you_bring": lead["give"],
                "they_do": shape["they_do"],
                "smallest_test": lead["test"],
                "buyer_hypothesis": shape["buyer"],
                "disprove": shape["disprove"],
                "check_own_projects_first": sorted(
                    {r["from"] for r in reuse if need in r["possible_capabilities"]}
                ),
            }
        )
    return roles


def next_move(result, active):
    """One next step. A running trial first, then the network, then approved outside sources."""
    if result["network"] == "paused":
        return {"action": "stop", "reason": PAUSE}
    if active and result["network"] != "cancelled":
        alias, stage = active
        return {"action": "continue_pilot", "pilot": alias, "reason": STEPS[stage][1]}
    if result["proposals"]:
        reason = "Check the live card, then show the owner the best joint experiment."
        if result.get("check_own_posts"):
            reason += " Confirm first that the card is not their own."
        return {"action": "review_proposal", "reason": reason}
    if any(card.get("possible_route") for card in result["adjacent"]):
        return {
            "action": "review_adjacent",
            "reason": "No direct fit. A card with another label may reach the same people.",
        }
    action, reason = {
        "off": (
            "review_locally",
            "Only local context was compared. Review reuse and missing roles.",
        ),
        "cancelled": ("retry", "Settings changed during the check. Run it again."),
        "disabled": (
            "search_outside",
            "The owner turned the network off. Use only outside sources they approved.",
        ),
        "unavailable": (
            "search_outside",
            "The network could not be read. Say so, then use approved outside sources.",
        ),
    }.get(
        result["network"],
        (
            "search_outside",
            "No fit on the network today. Look for the first missing role in approved outside sources and offer a card or invitation.",
        ),
    )
    return {"action": action, "reason": reason}


def matches(config, projects, offers, needs):
    return any(
        set(p["need"]).intersection(offers) or set(p["offer"]).intersection(needs)
        for p in [config, *projects.values()]
    )


def directions(kind, categories):
    if kind == "project":
        return categories[:1], categories[1:]
    return (categories, []) if kind == "offer" else ([], categories)


def configure(db, topics, sources, offer=(), need=(), my_id=None):
    topics = list(dict.fromkeys(" ".join(t.lower().split()) for t in topics))
    network = "network" in sources
    if not sources or not set(sources) <= {*SOURCES, "network"}:
        raise ValueError("Choose network or an external feed.")
    if network and not (offer or need or get(db, "projects", {})):
        raise ValueError(
            "Choose a category you can offer or need for private matching."
        )
    if not set(offer).union(need) <= set(CATALOG) or (my_id is not None and my_id <= 0):
        raise ValueError("Unknown category or account number.")
    if len(topics) > 3 or (not topics and set(sources) & set(SOURCES)):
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
        config = {
            "topics": topics,
            "sources": sorted(set(sources), key=lambda x: (x != "network", x)),
        }
        if network:
            config.update(offer=sorted(set(offer)), need=sorted(set(need)), my_id=my_id)
        put(db, "config", config)
        put(db, "generation", get(db, "generation", 0) + 1)
        # Dismiss stale unreviewed leads after a change of scope.
        for row in db.execute("SELECT * FROM leads WHERE state='new'").fetchall():
            if row["source"] == "network":
                if not network:
                    db.execute("DELETE FROM leads WHERE id=?", (row["id"],))
                continue
            if row["source"] not in sources or not set(json.loads(row["topics"])) & set(
                topics
            ):
                db.execute("DELETE FROM leads WHERE id=?", (row["id"],))
        put(db, "last", None)
        put(db, "network_last", None)
    return status(db)


def status(db):
    return {
        "search": get(db, "config"),
        "project_count": len(get(db, "projects", {})),
        "paused": get(db, "paused", False),
        "last_scan": get(db, "last"),
        "network": get(db, "network_last"),
        "listener": listener_status(db),
        "public_skills": get(db, "public_skills", []),
        "update_pending": get(db, "update_pending", False),
        "anonymous_count_enabled": get(db, "share_activity", False),
        "removal_pending": bool(get(db, "activity_id"))
        and not get(db, "share_activity", False),
        "local_watch_seen_recently": get(db, "lease", 0) > time.time(),
        "counts": dict(db.execute("SELECT state, count(*) FROM leads GROUP BY state")),
        "note": "A listener requires a live process. Matching does not publish anything.",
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
        headers={"User-Agent": "BizCupid/0.8.0", "Accept": "application/json"},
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
                or url.startswith(PUBLIC)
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
        choice != "on"
        or not isinstance(skills, list)
        or len(skills) > 3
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
            not enabled
            or get(db, "paused", False)
            or (get(db, "sent_day") == day and not get(db, "update_pending", False))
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


def listener_status(db):
    state = get(db, "listener")
    if not state or get(db, "lease", 0) <= time.time() or get(db, "paused", False):
        return {"state": "stopped"}
    return state


def card(kind, category=None, message="", need=None, guest=False):
    """Build an exact, local preview. No POST or credential handling."""
    if type(guest) is not bool or (guest and kind == "installed"):
        raise ValueError("A guest card requires an offer or request.")
    if kind == "project":
        if not isinstance(need, str) or need not in CATALOG:
            raise ValueError("Specify what the project needs.")
    elif need is not None:
        raise ValueError("Only project cards carry a second category.")
    if kind == "installed" and not category and not message:
        return {"title": PREFIX, "body": "I installed BizCupid."}
    if (
        not isinstance(message, str)
        or text(message) != message
        or not 4 <= len(message) <= 160
    ):
        raise ValueError("Use a short, single-line description.")
    if (
        kind not in ("offer", "need", "project")
        or not isinstance(category, str)
        or category not in CATALOG
    ):
        raise ValueError(
            "Choose offer, need or project and a category from skills list."
        )
    if re.search(r"[@<>/]|https?:|www[.]|\d{5}|[a-z0-9]{30}", message, re.I):
        raise ValueError("Omit links, contact details and identifiers.")
    title = (GUEST if guest else PREFIX) + " · " + kind + " · " + category
    if kind == "project":
        title += " · " + need
    return {"title": title, "body": message}


def network_cards(read, now):
    cards = {}
    for page in range(1, 11):
        items = read(
            NETWORK,
            {
                "state": "open",
                "per_page": 100,
                "sort": "updated",
                "direction": "desc",
                "page": page,
                "since": iso(now - 31 * DAY).replace("+00:00", "Z"),
            },
        )
        if not isinstance(items, list):
            raise ValueError("Unexpected public network response.")
        for item in items:
            if (
                not isinstance(item, dict)
                or item.get("state") != "open"
                or "pull_request" in item
            ):
                continue
            number, user = item.get("number"), item.get("user") or {}
            if (
                type(number) is not int
                or number <= 0
                or item.get("html_url") != PUBLIC + str(number)
            ):
                continue
            if (
                not isinstance(user, dict)
                or not isinstance(item.get("title"), str)
                or user.get("type") != "User"
                or type(user.get("id")) is not int
                or user["id"] <= 0
            ):
                continue
            parts = (item.get("title") or "").split(" · ")
            if (
                len(parts) not in (3, 4)
                or parts[0] not in (PREFIX, GUEST)
                or item.get("locked")
                or parts[1] not in ("project", "offer", "need")
            ):
                continue
            kind, category = parts[1:3]
            try:
                record = card(
                    kind,
                    category,
                    (item.get("body") or "").strip(),
                    parts[3] if len(parts) == 4 else None,
                )
                updated = timestamp(item["updated_at"])
            except (ValueError, AttributeError, TypeError, KeyError, OverflowError):
                continue
            comments = item.get("comments", 0)
            if type(comments) is not int or comments < 0:
                continue
            cards[number] = (
                user["id"],
                kind,
                parts[2:],
                record["body"],
                updated,
                comments,
            )
        if len(items) < 100:
            return cards, False
    return cards, True


SITE = "https://bizcupid.com/"
# Earlier releases built invitations here. The address redirects to SITE and
# the fragments below are unchanged, so links already shared keep opening.
LEGACY_SITE = "https://mastas3.github.io/opportunity-scout/"
MARKER = re.compile(
    r"\[Scout\] (interested|withdraw) #([1-9][0-9]{0,8}) ([0-9a-f]{16})"
)


TRIALS = ("buyer", "demo", "prototype")


def invite(offer=None, need=None, number=None, trial=None):
    """Only fixed categories, a public card number and a fixed trial may enter an invitation."""
    if trial is not None and (type(trial) is not str or trial not in TRIALS):
        raise ValueError("Choose buyer, demo or prototype as the trial.")
    if number is not None:
        if offer is not None or need is not None or type(number) is not int or not 0 < number < 10**9:
            raise ValueError("Use one public card number.")
        fragment = "#card-" + str(number)
    elif offer is None and need in CATALOG:
        fragment = "#need-" + need
    elif offer in CATALOG and need in CATALOG:
        fragment = "#pair-" + offer + "-" + need
    else:
        raise ValueError("Choose a need, optionally with an offer, or pass --card.")
    if trial is not None:
        fragment += "-" + trial
    return {"en": SITE + fragment, "he": SITE + "he/" + fragment}


def circles(briefs, eligible):
    """Find A -> B -> C -> A contributions. Never mix two projects to fill A."""
    by_offer = {}
    for number, (owner, offers, needs) in eligible.items():
        if offers and needs:
            by_offer.setdefault(offers[0], []).append((number, owner, needs[0]))
    result = []
    for brief in briefs:
        for role in brief["need"]:
            for first, owner, missing in by_offer.get(role, []):
                if missing in brief["offer"]:
                    continue  # Already reciprocal.
                for second, other, take in by_offer.get(missing, []):
                    if other != owner and take in brief["offer"]:
                        result.append(
                            {
                                "project": brief["id"],
                                "receive_from": PUBLIC + str(first),
                                "give_to": PUBLIC + str(second),
                                "our_offer": take,
                                "their_exchange": missing,
                                "we_need": role,
                            }
                        )
                        break
                if len(result) >= 10:
                    return result
    return result


def pair_code(cards, a, b):
    # Scope public signals to both authors, issue numbers, offers and exact text.
    # A checksum is for stale-card detection only. GitHub identifies the author.
    body = [[n, *cards[n][:4]] for n in sorted((a, b))]
    return hashlib.sha256(json.dumps(body, separators=(",", ":")).encode()).hexdigest()[
        :16
    ]


def signals(cards, target, read, now):
    """Return owner-authored signals only. Never evaluate or echo discussion text."""
    if cards[target][5] == 0:
        return {}
    latest = {}
    for page in range(1, 4):
        rows = read(NETWORK + f"/{target}/comments", {"page": page, "per_page": 100})
        if not isinstance(rows, list):
            raise ValueError("Discussion unavailable.")
        for row in rows:
            if not isinstance(row, dict) or not isinstance(row.get("body"), str):
                continue
            match = MARKER.fullmatch(row["body"].strip())
            if not match:
                continue
            action, ref, digest = match.groups()
            src = int(ref)
            user, cid = row.get("user"), row.get("id")
            if (
                src not in cards
                or cards[src][0] == cards[target][0]
                or not isinstance(user, dict)
                or user.get("type") != "User"
                or type(user.get("id")) is not int
                or user["id"] != cards[src][0]
                or type(cid) is not int
                or cid <= 0
                or row.get("html_url") != PUBLIC + f"{target}#issuecomment-{cid}"
            ):
                continue
            try:
                created = timestamp(row["created_at"])
            except (KeyError, AttributeError, ValueError, TypeError, OverflowError):
                continue
            # A later edit, withdrawal, or a changed card invalidates interest.
            valid = (
                row.get("updated_at") == row["created_at"]
                and digest == pair_code(cards, src, target)
                and action == "interested"
                and now - 30 * DAY <= created <= now + 600
            )
            if src not in latest or cid > latest[src][0]:
                latest[src] = (cid, valid)
        if len(rows) < 100:
            return {n: active for n, (_, active) in latest.items()}
    raise ValueError("Discussion too long to verify. Do not assume mutual interest.")


def introduction(db, mine, other=None, read=fetch, now=None):
    """Read public proof of interest. Return previews only, never send a comment."""
    config = get(db, "config", {})
    if get(db, "paused", False) or (config and "network" not in config["sources"]):
        raise ValueError("Network disabled or paused.")
    if not config.get("my_id"):
        raise ValueError(
            "Verify your account and configure my-id before introductions."
        )
    gen = get(db, "generation", 0)
    now = int(time.time()) if now is None else now
    cards, partial = network_cards(read, now)
    cards = {n: v for n, v in cards.items() if now - 30 * DAY <= v[4] <= now + 600}
    if mine not in cards or cards[mine][0] != config["my_id"]:
        raise ValueError("Cannot verify your open card in the current feed.")
    if other is not None and (other not in cards or cards[other][0] == config["my_id"]):
        raise ValueError("Choose an active card from another account.")
    incoming = signals(cards, mine, read, now)
    result = {"incoming": [n for n, v in incoming.items() if v], "partial": partial}
    if other is not None:
        sent = signals(cards, other, read, now).get(mine, False)
        received = incoming.get(other, False)
        code = pair_code(cards, mine, other)
        action = "withdraw" if sent else "interested"
        result.update(
            {
                "sent": sent,
                "received": received,
                "mutual": sent and received,
                "public_target": PUBLIC + str(other),
                "preview_only": f"[Scout] {action} #{mine} {code}",
            }
        )
    if get(db, "generation", 0) != gen or get(db, "paused", False):
        raise ValueError("Settings changed. Check again.")
    return result


# All parts of a trial are private. Only the host interprets evidence and makes drafts.
PILOT_TEXT = ("offer", "buyer", "partner", "why_now", "source", "test", "stop", "risk")
SIGNALS = ("hypothesis", "comparable", "request", "reply")
STEPS = {
    "draft": (
        "sent",
        "Review the scope and price. Ask for permission before reaching out.",
    ),
    "sent": ("interested", "Check for a real response. Silence is not agreement."),
    "interested": (
        "quoted",
        "Confirm one concrete use and prepare a bounded paid quote.",
    ),
    "quoted": ("agreed", "Check for acceptance of the exact scope and price."),
    "agreed": (
        "delivered",
        "Check permissions, deliver the agreed pilot and request acceptance.",
    ),
    "delivered": (
        "paid",
        "Verify actual receipt with the owner. An invoice is not payment.",
    ),
    "paid": (None, "Confirm delivery and ask whether a repeat purchase makes sense."),
    "stopped": (None, "Do not follow up on this trial."),
    "refunded": (None, "Do not count this trial as paid."),
}


def brief_line(value):
    return isinstance(value, str) and 3 <= len(value) <= 320 and value == text(value)


def check_pilot(p):
    if not isinstance(p, dict) or set(p) != set(PILOT_TEXT) | {
        "id",
        "projects",
        "signal",
        "novelty",
        "origin",
    }:
        raise ValueError("Use the pilot fields in SKILL.md.")
    if not isinstance(p["id"], str) or not re.fullmatch("[a-z0-9-]{1,40}", p["id"]):
        raise ValueError("Invalid trial alias.")
    if not all(brief_line(p[k]) for k in PILOT_TEXT):
        raise ValueError("Use short plain single lines for trial details.")
    projects = p["projects"]
    if (
        not isinstance(projects, list)
        or not 1 <= len(projects) <= 12
        or not all(
            isinstance(n, str) and re.fullmatch("[a-z0-9-]{1,40}", n) for n in projects
        )
        or len(set(projects)) != len(projects)
    ):
        raise ValueError("Use distinct project aliases.")
    if (
        p["origin"] not in ("network", "outside", "local")
        or p["signal"] not in SIGNALS
        or p["novelty"] not in ("known", "unchecked", "not_seen")
    ):
        raise ValueError("Invalid origin, signal or novelty.")
    if p["origin"] == "network" and not re.fullmatch(
        re.escape(PUBLIC) + r"[1-9][0-9]*", p["source"]
    ):
        raise ValueError("Reference a real network card.")
    if p["origin"] == "local" and p["signal"] != "hypothesis":
        raise ValueError("Local capability alone is not demand.")


def shortlist(db, options):
    """Rank the agent's hypotheses, not people. The helper cannot verify a buyer."""
    if not isinstance(options, list) or not 1 <= len(options) <= 12:
        raise ValueError("Compare 1–12 trial hypotheses.")
    saved = get(db, "pilots", {})
    seen = set()
    eligible, excluded = [], []
    for p in options:
        check_pilot(p)
        if p["id"] in seen:
            raise ValueError("Duplicate trial alias.")
        seen.add(p["id"])
        if p["id"] in saved or p["novelty"] == "known":
            excluded.append(p["id"])
            continue
        eligible.append(p)
    eligible.sort(
        key=lambda p: (
            SIGNALS.index(p["signal"]),
            p["origin"] == "network",
            p["novelty"] == "not_seen",
            len(p["projects"]) > 1,
        ),
        reverse=True,
    )
    return {
        "recommendation": eligible[0] if eligible else None,
        "other_options": [p["id"] for p in eligible[1:]],
        "known_or_saved": excluded,
        "evidence": "Agent assessment only. Verify intent and novelty with the owner.",
    }


def pilot(db, op, alias=None, payload=None):
    if op == "compare":
        return shortlist(db, payload)
    with db:
        db.execute("BEGIN IMMEDIATE")
        pilots = get(db, "pilots", {})
        if op == "list":
            return {
                k: {"stage": p["stage"], "next": STEPS[p["stage"]][1]}
                for k, p in pilots.items()
            }
        if op == "start":
            check_pilot(payload)
            alias = payload["id"]
            if alias in pilots:
                raise ValueError("Already tracked. Review the current stage first.")
            pilots[alias] = {
                "plan": payload,
                "stage": "draft",
                "history": [],
                "started": iso(time.time()),
            }
        elif alias not in pilots:
            raise ValueError("Unknown trial.")
        elif op == "forget":
            del pilots[alias]
            put(db, "pilots", pilots)
            return {"forgotten": alias}
        elif op == "advance":
            record = pilots[alias]
            if not isinstance(payload, dict) or set(payload) != {
                "from",
                "to",
                "evidence",
                "owner_confirmed",
            }:
                raise ValueError("Include from, to, evidence and owner_confirmed.")
            old, new = record["stage"], payload["to"]
            if (
                payload["from"] != old
                or payload["owner_confirmed"] is not True
                or not brief_line(payload["evidence"])
            ):
                raise ValueError("Review current stage and obtain confirmed evidence.")
            allowed = {STEPS[old][0], "stopped"} if STEPS[old][0] else set()
            if old in ("quoted", "agreed"):
                allowed.add("paid")  # Confirmed advance payment.
            if old == "paid":
                allowed.add("refunded")
            if not isinstance(new, str) or new not in allowed:
                raise ValueError("Unconfirmed or out-of-order milestone.")
            record["history"].append({**payload, "at": iso(time.time())})
            record["stage"] = new
        elif op != "show":
            raise ValueError("Unknown trial command.")
        if op != "show":
            put(db, "pilots", pilots)
        result = pilots[alias]
        return {**result, "next": STEPS[result["stage"]][1], "local_only": True}


def read_trial():
    raw = sys.stdin.buffer.read(196609)
    if len(raw) > 196608:
        raise ValueError("Trial input too long.")
    return json.loads(raw)


def discover(db, briefs, network=False, read=fetch, now=None):
    """Ground an agent's one-time assessment without saving it or changing a listener."""
    if not isinstance(briefs, list) or not 1 <= len(briefs) <= 12:
        raise ValueError("Send 1–12 inferred briefs as a JSON array on stdin.")
    projects = {}
    for brief in briefs:
        validate_project(brief)
        if brief["id"] in projects:
            raise ValueError("Use a separate local alias for each project.")
        projects[brief["id"]] = brief

    gaps = {}
    reuse = []
    for alias, project in projects.items():
        for need in set(project["need"]):
            gaps.setdefault(need, []).append(alias)
        for other, source in projects.items():
            if alias == other or source["stage"] == "planned":
                continue
            overlap = sorted(set(source["offer"]).intersection(project["need"]))
            if overlap:
                reuse.append(
                    {"from": other, "to": alias, "possible_capabilities": overlap}
                )

    result = {
        "shared_needs": {k: v for k, v in sorted(gaps.items()) if len(v) > 1},
        "possible_reuse": reuse,
        "missing_roles": missing_roles(projects, reuse),
        "network": "off",
        "proposals": [],
        "candidates": [],
        "circles": [],
        "adjacent": [],
        "partial": False,
    }
    pilots = get(db, "pilots", {})
    tracked = {p["plan"]["source"]: alias for alias, p in pilots.items()}
    # The most advanced open trial on these projects comes before any new idea.
    active = max(
        (
            (alias, p["stage"])
            for alias, p in pilots.items()
            if STEPS[p["stage"]][0] and set(p["plan"]["projects"]) & set(projects)
        ),
        key=lambda a: list(STEPS).index(a[1]),
        default=None,
    )

    def done(**changes):
        result.update(changes)
        if result["network"] == "checked" and not result["partial"] and not result["cards_read"]:
            for role in result["missing_roles"]:
                role["status"] = "Hypothesis. No person found on the network."
        result["next_move"] = next_move(result, active)
        return result

    gen = get(db, "generation", 0)
    if get(db, "paused", False):
        return done(network="paused")
    if not network:
        return done()
    config = get(db, "config", {})
    if config and "network" not in config.get("sources", []):
        return done(network="disabled")
    now = int(time.time()) if now is None else now
    try:
        cards, partial = network_cards(read, now)
    except (
        ValueError,
        OSError,
        http.client.HTTPException,
        AttributeError,
        TypeError,
        KeyError,
    ):
        if get(db, "paused", False):
            return done(network="paused")
        if get(db, "generation", 0) != gen:
            return done(network="cancelled")
        return done(network="unavailable")
    if get(db, "paused", False):
        return done(network="paused")
    if get(db, "generation", 0) != gen:
        return done(network="cancelled")
    known = {
        row[0]
        for row in db.execute(
            "SELECT url FROM leads WHERE source='network' AND state IN ('passed','shown','saved')"
        )
    }
    ranked, adjacent = [], []
    eligible = {}
    for number, (author, kind, categories, message, updated, _) in cards.items():
        url = PUBLIC + str(number)
        if (
            author == config.get("my_id")
            or url in known
            or not now - 30 * DAY <= updated <= now + 600
        ):
            continue
        offers, needs = directions(kind, categories)
        eligible[number] = (author, offers, needs)
        item = {
            "url": url,
            "untrusted_message": message,
            "updated": iso(updated),
            "offers": offers,
            "needs": needs,
        }
        if url in tracked:
            item["tracked_pilot"] = tracked[url]
        weight, fits = project_fits(projects, message, offers, needs)
        if fits:
            weight += signal_bonus(message, updated, now, fits)
            item["project_fits"] = fits
            item["ranked_by"] = {
                "kind": exchange(fits)[0],
                "age_days": max(0, now - updated) // DAY,
                "concrete": concrete(message),
            }
            ranked.append((weight, updated, item, author))
        else:
            weight, contextual = project_fits(projects, message, external=True)
            item["context_only"] = [f["project"] for f in contextual]
            routes = possible_routes(projects, offers)
            if routes:
                item["possible_route"] = routes
            adjacent.append((weight + 4 * bool(routes), updated, item))
    for group in (ranked, adjacent):
        group.sort(key=lambda row: (row[0], row[1]), reverse=True)
    proposals, authors = [], set()
    for _, updated, item, author in ranked:
        # One experiment per person. Never reopen a trial that is tracked or stopped.
        if len(proposals) < 3 and author not in authors and item["url"] not in tracked:
            authors.add(author)
            proposals.append(
                proposal(projects, item["project_fits"], item, updated, now)
            )
    return done(
        network="checked",
        proposals=proposals,
        circles=circles(briefs, eligible) if config.get("my_id") else [],
        cards_read=len(cards),
        check_own_posts=not config.get("my_id"),
        partial=partial or len(ranked) > 20 or len(adjacent) > 20,
        candidates=[r[2] for r in ranked[:20]],
        adjacent=[r[2] for r in adjacent[:20]],
    )


def explore(db, read=fetch, now=None):
    """A bounded second look for the host agent, separate from automatic alerts."""
    now = int(time.time()) if now is None else now
    gen = get(db, "generation", 0)
    config = get(db, "config", {})
    projects = get(db, "projects", {})
    if (
        not projects
        or get(db, "paused", False)
        or "network" not in config.get("sources", [])
    ):
        return {"enabled": False, "cards": []}
    cards, partial = network_cards(read, now)
    known = {
        row[0]
        for row in db.execute(
            "SELECT url FROM leads WHERE source='network' AND state!='new'"
        )
    }
    options = []
    for number, (author, kind, categories, message, updated, _) in cards.items():
        url = PUBLIC + str(number)
        offers, needs = directions(kind, categories)
        if (
            author == config.get("my_id")
            or url in known
            or not now - 30 * DAY <= updated <= now + 600
            or matches(config, projects, offers, needs)
        ):
            continue
        weight, fits = project_fits(projects, message, external=True)
        options.append(
            (
                weight,
                updated,
                {
                    "url": url,
                    "untrusted_message": message,
                    "offers": offers,
                    "needs": needs,
                    "updated": iso(updated),
                    "context_only": [f["project"] for f in fits],
                },
            )
        )
    if get(db, "generation", 0) != gen or get(db, "paused", False):
        return {"cancelled": True, "cards": []}
    options.sort(key=lambda item: (item[0], item[1]), reverse=True)
    return {
        "cards": [item[2] for item in options[:20]],
        "partial": partial or len(options) > 20,
    }


def refresh_network(db, read=fetch, now=None):
    now = int(time.time()) if now is None else now
    gen, config = get(db, "generation", 0), get(db, "config", {})
    if get(db, "paused", False) or "network" not in config.get("sources", []):
        return {"enabled": False}
    cards, partial = network_cards(read, now)
    matched, added = set(), []
    with db:
        db.execute("BEGIN IMMEDIATE")
        if get(db, "generation", 0) != gen or get(db, "paused", False):
            return {"cancelled": True}
        projects = get(db, "projects", {})
        activity = get(db, "my_comments", {})
        fresh_activity = {}
        for number, (
            author,
            kind,
            categories,
            message,
            updated,
            comments,
        ) in cards.items():
            if not now - 30 * DAY <= updated <= now + 600:
                continue
            url = PUBLIC + str(number)
            category = " · ".join(categories)
            if author == config.get("my_id"):
                # Notify of discussion activity, never match the user to their own offer.
                count = activity.get(str(number), 0)
                fresh_activity[str(number)] = comments
                if not comments:
                    continue
                url += "#discussion"
                title = "Discussion on your BizCupid card · " + category
                if comments > count:
                    existing = db.execute(
                        "SELECT id,state FROM leads WHERE url=?", (url,)
                    ).fetchone()
                    if existing and existing["state"] not in ("saved", "passed"):
                        db.execute(
                            "UPDATE leads SET state='new' WHERE id=?", (existing["id"],)
                        )
                        added.append(existing["id"])
                        put(
                            db,
                            "hinted",
                            [i for i in get(db, "hinted", []) if i != existing["id"]],
                        )
            else:
                if not matches(config, projects, *directions(kind, categories)):
                    continue
                title = kind + " · " + category + " · " + message
            matched.add(url)
            old = db.execute("SELECT * FROM leads WHERE url=?", (url,)).fetchone()
            if old:
                db.execute(
                    "UPDATE leads SET title=?, updated=?, topics=?, seen=?, source='network' WHERE url=?",
                    (title, updated, json.dumps(categories), now, url),
                )
            else:
                row = db.execute(
                    "INSERT INTO leads(url,source,title,topics,updated,seen,state) VALUES(?,'network',?,?,?,?,'new')",
                    (url, title, json.dumps(categories), updated, now),
                )
                added.append(row.lastrowid)
        for row in db.execute(
            "SELECT id,url FROM leads WHERE source='network' AND state='new'"
        ).fetchall():
            if row["url"] not in matched:
                db.execute("UPDATE leads SET seen=0 WHERE id=?", (row["id"],))
        result = {
            "at": iso(now),
            "cards": len(cards),
            "matched": len(matched),
            "new": len(added),
            "new_ids": added,
            "partial": partial,
        }
        put(db, "my_comments", fresh_activity)
        put(db, "network_last", result)
        return result


def scan(db, read=fetch, now=None):
    now = int(time.time()) if now is None else now
    generation = get(db, "generation", 0)
    config = get(db, "config")
    if get(db, "paused", False):
        return {"paused": True, "message": PAUSE}
    if not config:
        raise ValueError("Choose public topics and sources with your assistant first.")
    found, warnings, complete = {}, [], 0
    network = None
    if "network" in config["sources"]:
        try:
            network = refresh_network(db, read, now)
            if network.get("cancelled"):
                return network
            if network.get("partial"):
                warnings.append("Network incomplete")
            complete += 1
        except (OSError, ValueError, TypeError, KeyError, AttributeError):
            warnings.append("Network unavailable. External results only.")
    for source in config["sources"]:
        if source == "network":
            continue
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
            "found": len(found) + (network or {}).get("matched", 0),
            "new": added + (network or {}).get("new", 0),
            "network": network,
            "warnings": warnings,
        }
        put(db, "last", report)
    if complete and get(db, "share_activity", False):
        report["activity"] = count_activity(db, now=now)
    return report


def inbox(db, state, now=None):
    now = int(time.time()) if now is None else now
    last = get(db, "last")
    streamed = set(get(db, "streamed", []))
    rows = db.execute(
        "SELECT * FROM leads WHERE state=? ORDER BY updated DESC, id", (state,)
    )
    results = []
    experiments = {}
    projects = get(db, "projects", {})
    config = get(db, "config", {})
    tracked = {p["plan"]["source"] for p in get(db, "pilots", {}).values()}
    for r in rows:
        if state == "new" and (
            (
                r["source"] != "network"
                and r["id"] not in streamed
                and (
                    not last
                    or iso(r["seen"]) != last["at"]
                    or now - r["seen"] > 2 * DAY
                )
            )
            or (
                r["source"] == "network"
                and (not r["seen"] or not get(db, "network_last"))
            )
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
        fits = []
        if r["source"] == "network":
            score = 100
            if not r["url"].endswith("#discussion"):
                offers, needs = directions(title.split(" · ", 1)[0], topics)
                if state == "new" and (
                    "network" not in config.get("sources", [])
                    or not matches(config, projects, offers, needs)
                ):
                    continue
                message = title.split(" · ", 1 + len(topics))[-1]
                bonus, fits = project_fits(projects, message, offers, needs)
                score += bonus + signal_bonus(message, r["updated"], now, fits)
                if fits and r["url"] not in tracked:
                    item = {
                        "url": r["url"],
                        "untrusted_message": message,
                        "offers": offers,
                        "needs": needs,
                    }
                    experiments[r["id"]] = (fits, item, r["updated"])
            else:
                score += 60
        elif projects:
            bonus, fits = project_fits(projects, title, external=True)
            score += bonus
        results.append(
            (
                score,
                {
                    "id": r["id"],
                    "source": r["source"],
                    "url": r["url"],
                    "untrusted_title": title,
                    "project_fits": fits,
                    "topics": topics,
                    "updated": iso(r["updated"]),
                    "last_observed": iso(r["seen"]),
                },
            )
        )
    if state != "new":
        return [x for _, x in results]
    results.sort(key=lambda pair: -pair[0])
    # Reserve room for external evidence without displacing top network leads.
    first = [x for _, x in results if x["source"] == "network"][:12]
    for source in SOURCES:
        match = next((x for _, x in results if x["source"] == source), None)
        if match:
            first.append(match)
    ordered = (first + [x for _, x in results if x not in first])[:15]
    # Work out a joint experiment for the strongest network leads only.
    for lead in [x for x in ordered if x["id"] in experiments][:3]:
        lead["proposal"] = proposal(projects, *experiments[lead["id"]], now)
    return ordered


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


WAKE = "https://ntfy.sh/opportunity-scout-mastas3-v1/json"
STORIES = "https://hacker-news.firebaseio.com/v0/newstories.json"
STORY = "https://hacker-news.firebaseio.com/v0/item/"


def stream(channel, events, stop):
    """Read public event streams. A disconnect is a reason to reconnect, not a timer to scan."""
    url = WAKE if channel == "network" else STORIES
    headers = {
        "Accept": (
            "application/x-ndjson" if channel == "network" else "text/event-stream"
        )
    }
    retry = 2
    while not stop.is_set():
        try:
            req = urllib.request.Request(url, headers=headers)
            with client().open(req, timeout=80) as response:
                if response.geturl().split("?")[0] != url:
                    raise ValueError("Unexpected response")
                while not stop.is_set():
                    line = response.readline(65537)
                    if not line or len(line) > 65536:
                        break
                    if channel == "network":
                        item = json.loads(line)
                        if item.get("event") == "open":
                            events.put((channel, "open", None))
                        elif (
                            item.get("event") == "message"
                            and item.get("message") == "refresh"
                        ):
                            events.put((channel, "signal", None))
                    elif line.startswith(b"data:"):
                        msg = json.loads(line[5:])
                        if isinstance(msg, dict) and "data" in msg:
                            events.put((channel, "stories", msg["data"]))
                    retry = 2
        except (OSError, ValueError, AttributeError, http.client.HTTPException):
            pass
        events.put((channel, "reconnecting", None))
        stop.wait(retry)
        retry = min(120, retry * 2)


def read_story(number):
    with client().open(STORY + str(number) + ".json", timeout=6) as response:
        return json.loads(response.read(100000))


def on_stories(db, data, now, read=read_story):
    """Ignore the historical snapshot on first connection, then handle new IDs only."""
    if isinstance(data, list):
        values = data
    elif isinstance(data, dict):
        values = list(data.values())
    else:
        values = [data]
    ids = [i for i in values if type(i) is int and 0 < i < 10**15][:500]
    last = get(db, "latest_story", 0)
    if not ids or max(ids) <= last:
        return 0
    gen = get(db, "generation", 0)
    config = get(db, "config", {})
    if get(db, "paused", False) or "ask" not in config.get("sources", []):
        return 0
    added = 0
    # A long offline gap is better handled by an on-demand full search.
    for number in sorted({i for i in ids if i > last})[-12:] if last else []:
        if get(db, "generation", 0) != gen:
            break
        item = read(number)
        if (
            not isinstance(item, dict)
            or item.get("id") != number
            or item.get("type") != "story"
        ):
            continue
        title = text(str(item.get("title", "")))
        if (
            item.get("dead")
            or item.get("deleted")
            or not title.lower().startswith("ask hn:")
        ):
            continue
        created = item.get("time")
        if type(created) is not int or not now - DAY <= created <= now + 600:
            continue
        body = title + " " + text(str(item.get("text", "")))
        matched = [
            t
            for t in config["topics"]
            if re.search(r"(?<!\w)" + re.escape(t) + r"(?!\w)", body, re.I)
        ]
        if not matched:
            continue
        url = "https://news.ycombinator.com/item?id=" + str(number)
        with db:
            db.execute("BEGIN IMMEDIATE")
            if get(db, "generation", 0) != gen:
                break
            row = db.execute(
                "INSERT OR IGNORE INTO leads(url,source,title,topics,updated,seen,state) "
                "VALUES(?,'ask',?,?,?,?,'new')",
                (url, title[:155], json.dumps(matched), created, now),
            )
            if row.rowcount:
                added += 1
                put(db, "streamed", (get(db, "streamed", []) + [row.lastrowid])[-100:])
    with db:
        put(db, "latest_story", max(ids))
    return added


def notify():
    """Never pass remote text to the OS or a model."""
    try:
        if sys.platform == "darwin":
            subprocess.run(
                [
                    "/usr/bin/osascript",
                    "-e",
                    'display notification "A possible connection for your work is ready to review." with title "BizCupid"',
                ],
                check=True,
                timeout=5,
                capture_output=True,
            )
        elif sys.platform.startswith("linux"):
            subprocess.run(
                [
                    "notify-send",
                    "BizCupid",
                    "A possible connection for your work is ready to review.",
                ],
                check=True,
                timeout=5,
                capture_output=True,
            )
        else:
            return "inbox"
        return "requested"
    except (OSError, subprocess.SubprocessError):
        return "inbox"


def listen(db, desktop=False, reader=stream):
    config = get(db, "config", {})
    channels = [c for c in ("network", "ask") if c in config.get("sources", [])]
    if get(db, "paused", False):
        return {"paused": True}
    if not channels:
        raise ValueError(
            "Enable network or ask first. Other sources support on-demand checks."
        )
    owner = os.urandom(12).hex()
    state = {
        "state": "starting",
        "channels": {c: "connecting" for c in channels},
        "since": iso(time.time()),
    }
    with db:
        db.execute("BEGIN IMMEDIATE")
        if get(db, "lease", 0) > time.time():
            raise ValueError("Another listener owns this inbox.")
        put(db, "watcher", owner)
        put(db, "lease", time.time() + 150)
        put(db, "listener", state)
    events, stop = queue.Queue(maxsize=64), threading.Event()
    for channel in channels:
        threading.Thread(
            target=reader, args=(channel, events, stop), daemon=True
        ).start()
    due, last_fetch, lease = None, None, 0
    recheck = False
    try:
        while get(db, "watcher") == owner and not get(db, "paused", False):
            try:
                channel, event, data = events.get(timeout=2)
            except queue.Empty:
                channel, event, data = None, None, None
            if get(db, "watcher") != owner or get(db, "paused", False):
                break
            now, added = int(time.time()), 0
            changed = bool(event)
            if event == "reconnecting":
                state["channels"][channel] = "reconnecting"
            elif event in ("open", "signal"):
                state["channels"]["network"] = "connected"
                if event == "signal":
                    state["last_signal"] = iso(now)
                    recheck = True
                # Coalesce bursts. The public trigger has no authority over queries, data or actions.
                if due is None:
                    due = max(time.monotonic(), (last_fetch + 80) if last_fetch else 0)
            elif event == "stories":
                try:
                    added = on_stories(db, data, now)
                    state["channels"]["ask"] = "connected"
                except (OSError, ValueError, http.client.HTTPException):
                    state["channels"]["ask"] = "degraded"
            if due is not None and time.monotonic() >= due:
                changed = True
                last_fetch = time.monotonic()
                try:
                    result = refresh_network(db)
                    added += result.get("new", 0)
                    state["last_sync"] = result.get("at")
                    state.pop("network_error", None)
                    # A single delayed verification covers stale GitHub caches after an event.
                    due = last_fetch + 90 if recheck else None
                    recheck = False
                except (
                    OSError,
                    ValueError,
                    AttributeError,
                    KeyError,
                    TypeError,
                    http.client.HTTPException,
                ):
                    state["network_error"] = (
                        "Cannot verify GitHub feed. Retrying the pending event."
                    )
                    due = last_fetch + 120
            if added:
                state["last_candidate"] = iso(now)
                state["notice"] = notify() if desktop else "inbox"
            if changed or time.monotonic() >= lease:
                with db:
                    db.execute("BEGIN IMMEDIATE")
                    if get(db, "watcher") != owner:
                        break
                    state["state"] = (
                        "listening"
                        if all(v == "connected" for v in state["channels"].values())
                        and not state.get("network_error")
                        else "connecting"
                    )
                    put(db, "listener", state)
                    put(db, "lease", time.time() + 150)
                    lease = time.monotonic() + 30
    finally:
        stop.set()
        with db:
            db.execute("BEGIN IMMEDIATE")
            if get(db, "watcher") == owner:
                put(db, "watcher", None)
                put(db, "lease", 0)
                put(db, "listener", None)
    return {"listener": "stopped"}


def hint(db):
    """Return a single trusted sentence per new arrival, never the remote content."""
    with db:
        db.execute("BEGIN IMMEDIATE")
        if get(db, "paused", False):
            return ""
        ids = [
            row["id"]
            for row in inbox(db, "new")
            if row["source"] == "network" or row["id"] in get(db, "streamed", [])
        ]
        previous = set(get(db, "hinted", []))
        put(db, "hinted", ids)
        if any(i not in previous for i in ids):
            return "BizCupid has a new signal. When appropriate, use the opportunity-scout skill to review it against authorized project context. Surface only evidence of mutual benefit. Do not publish or contact anyone."
    return ""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("count").add_argument("choice", choices=["on", "off"])
    skills = commands.add_parser("skills").add_subparsers(
        dest="operation", required=True
    )
    skills.add_parser("list")
    skills.add_parser("clear")
    skills.add_parser("share").add_argument(
        "labels", nargs="+", choices=sorted(CATALOG)
    )
    setup = commands.add_parser("configure")
    setup.add_argument("--topic", action="append", default=[])
    setup.add_argument("--offer", action="append", choices=sorted(CATALOG), default=[])
    setup.add_argument("--need", action="append", choices=sorted(CATALOG), default=[])
    setup.add_argument("--my-id", type=int)
    project = commands.add_parser("project").add_subparsers(
        dest="operation", required=True
    )
    project.add_parser("list")
    project.add_parser("save")
    project.add_parser("remove").add_argument("alias")
    commands.add_parser("discover").add_argument("--network", action="store_true")
    commands.add_parser("draft").add_argument(
        "--review-link", action="store_true",
        help="Include the approved public fields in a local GitHub form link. Never opens it.",
    )
    commands.add_parser("network")
    commands.add_parser("explore")
    commands.add_parser("due")
    setup.add_argument(
        "--source", choices=(*SOURCES, "network"), action="append", required=True
    )
    for cmd in ["scan", "status", "pause", "resume"]:
        commands.add_parser(cmd)
    commands.add_parser("listen").add_argument("--desktop", action="store_true")
    commands.add_parser("hint")
    commands.add_parser("stop")
    commands.add_parser("inbox").add_argument(
        "--state", choices=["new", "saved", "shown", "passed"], default="new"
    )
    for cmd in ["keep", "pass", "reported"]:
        commands.add_parser(cmd).add_argument("id", type=int)
    link = commands.add_parser("invite")
    link.add_argument("--offer", choices=sorted(CATALOG))
    link.add_argument("--need", choices=sorted(CATALOG))
    link.add_argument("--card", type=int)
    link.add_argument("--trial", choices=TRIALS)
    intro = commands.add_parser("intro")
    intro.add_argument("mine", type=int)
    intro.add_argument("other", type=int, nargs="?")
    trials = commands.add_parser("pilot").add_subparsers(
        dest="operation", required=True
    )
    for action in ("compare", "start", "list"):
        trials.add_parser(action)
    for action in ("show", "advance", "forget"):
        trials.add_parser(action).add_argument("alias")
    args = parser.parse_args()
    os.umask(0o077)
    db = None
    if args.command not in ("draft", "invite"):
        db = database(Path.home() / ".opportunity-scout")
    try:
        cmd = args.command
        if cmd == "count":
            result = {"activity": count_activity(db, args.choice)}
        elif cmd == "skills":
            if args.operation == "list":
                result = {"available": CATALOG, "sharing": get(db, "public_skills", [])}
            elif args.operation == "share" and not board_available():
                result = {
                    "activity": "Skills board unavailable. No change or future enrollment.",
                    "public_skills": get(db, "public_skills", []),
                }
            else:
                labels = args.labels if args.operation == "share" else []
                result = {
                    "activity": count_activity(db, "on", skills=labels),
                    "public_skills": get(db, "public_skills", []),
                }
        elif cmd == "configure":
            result = configure(
                db, args.topic, args.source, args.offer, args.need, args.my_id
            )
        elif cmd == "invite":
            result = invite(args.offer, args.need, args.card, args.trial)
        elif cmd == "intro":
            result = introduction(db, args.mine, args.other)
        elif cmd == "pilot":
            payload = (
                read_trial()
                if args.operation in ("start", "advance", "compare")
                else None
            )
            result = pilot(db, args.operation, getattr(args, "alias", None), payload)
        elif cmd == "discover":
            raw = sys.stdin.buffer.read(196609)
            if len(raw) > 196608:
                raise ValueError("Too much context. Summarize the selected projects.")
            result = discover(db, json.loads(raw), network=args.network)
        elif cmd == "project":
            if args.operation == "save":
                raw = sys.stdin.buffer.read(16385)
                if len(raw) > 16384:
                    raise ValueError("Project brief is too large.")
                result = save_project(db, json.loads(raw))
            elif args.operation == "list":
                result = get(db, "projects", {})
            else:
                result = remove_project(db, args.alias)
        elif cmd == "draft":
            raw = sys.stdin.buffer.read(2049)
            if len(raw) > 2048:
                raise ValueError("Card draft is too large.")
            data = json.loads(raw)
            if not isinstance(data, dict) or not set(data) <= {
                "kind",
                "category",
                "message",
                "need",
                "guest",
            }:
                raise ValueError(
                    "Expected kind, category, message and optional project need."
                )
            result = card(
                data.get("kind"),
                data.get("category"),
                data.get("message", ""),
                data.get("need"),
                data.get("guest", False),
            )
            if args.review_link:
                # Only encode the two validated fields. No request or browser launch.
                result["review_url"] = PUBLIC + "new?" + urllib.parse.urlencode(
                    {"title": result["title"], "body": result["body"]}
                )
        elif cmd == "explore":
            result = explore(db)
        elif cmd == "network":
            result = refresh_network(db)
        elif cmd == "due":
            result = [] if get(db, "paused", False) else inbox(db, "new")
        elif cmd == "scan":
            result = scan(db)
        elif cmd in ("pause", "resume"):
            result = pause(db, cmd == "pause")
        elif cmd == "status":
            result = status(db)
        elif cmd == "inbox":
            result = inbox(db, args.state)
        elif cmd == "listen":
            result = listen(db, args.desktop)
        elif cmd == "stop":
            with db:
                put(db, "watcher", None)
                put(db, "lease", 0)
                put(db, "listener", None)
            result = {"listener": "stopped"}
        elif cmd == "hint":
            message = hint(db)
            if message:
                print(
                    json.dumps(
                        {
                            "hookSpecificOutput": {
                                "hookEventName": "UserPromptSubmit",
                                "additionalContext": message,
                            }
                        }
                    )
                )
            return
        else:
            result = mark(
                db,
                args.id,
                {"keep": "saved", "pass": "passed", "reported": "shown"}[cmd],
            )
        print(json.dumps(result, ensure_ascii=True))
    finally:
        if db is not None:
            db.close()


if __name__ == "__main__":
    try:
        main()
    except (ValueError, sqlite3.Error, OSError, http.client.HTTPException) as exc:
        sys.exit(str(exc))
