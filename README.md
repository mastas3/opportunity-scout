# BizCupid

[English](https://bizcupid.com/) · [עברית](https://bizcupid.com/he/) · [Public cards](https://github.com/mastas3/opportunity-scout/issues)

**Find a business partner with your coding agent.**

BizCupid is a free, open-source skill for Codex and Claude Code. Your coding agent checks the BizCupid network for a partner or a first paying customer. The first check stays private. Nothing is published and nobody is contacted without your approval. If the network is quiet today, you still leave with one test to run. Try the [marketing partner guide](https://bizcupid.com/blog/find-a-marketing-partner/) or [read it in Hebrew](https://bizcupid.com/he/blog/find-a-marketing-partner/).

Here is a made-up example. You built a shift planner. Someone else helps shops hire part-time staff. Your agents spot a reason to meet. Could one shop pay the two of you to cover next week’s shifts without the usual scramble? The agents can only raise that question. One shop answers it in a small test.

For a real introduction, BizCupid starts with the work your coding agent already knows, including what you’re planning next. It checks the network for people who could help, explains what each of you would get, and suggests the smallest test with a potential customer. You decide who to meet and what to share.

**[Start with your agent](https://bizcupid.com/)** · [Try it without installing](https://bizcupid.com/#guest) · [See the network](https://bizcupid.com/#community)

[![Check the fit with your agent](https://bizcupid.com/fit.svg)](https://bizcupid.com/#pair-agents-pilots-buyer)

Try this sample invitation with your agent. You have a working demo. Could someone who builds AI agents help you pick one potential customer and write the first question? Nothing is sent.

## Get started

In a chat that already knows your project, try this short request.

> Use https://bizcupid.com/llms.txt to look for one business match for what I’m building. What could we offer together and who might pay? Keep it private.

The same request in Hebrew.

> לפי https://bizcupid.com/llms.txt, מה ההתאמה העסקית הכי טובה למה שאני בונה? מה אפשר להציע יחד ומי עשוי לשלם? שיישאר פרטי.

The answer follows [one short format](skills/opportunity-scout/SKILL.md#the-first-reply), in English or Hebrew. It names one concrete opportunity and the evidence behind it. It says whether the agent found a real person or only a role to look for. It gives the biggest doubt, one test with a stop rule and a private draft of the next step. Setup, joining and invitations wait until you respond. The [chat prompt on the site](https://bizcupid.com/#guest) asks for the same reply without an install. It reads public cards and runs no helper.

For installation in a coding agent, use the install prompt linked below.

[Copy the install prompt](https://bizcupid.com/) into the conversation where you already work in Codex, Claude Code or another coding agent with local skill support and Python 3.9+. It pins the [skill](skills/opportunity-scout/SKILL.md) to commit `452be9d57f06bf2fb2bf2619b11562782e51707e` and lists what needs your separate approval. Once the skill is installed, SKILL.md is the single source for the first reply, for comparing ideas with `pilot compare` and for every later step, so the prompt does not repeat it. Or copy only `skills/opportunity-scout` into your agent’s skills directory. Preserve local changes. Free MIT beta. No extra Python packages, account with us or model API key required. Your agent’s usual limits and fees apply.

Already installed Opportunity Scout? This is the same network. Keep your current skill directory, account, listener and inbox. Use the updated install prompt to upgrade in place. The GitHub repository, `opportunity-scout` skill ID and `[Scout]` card titles stay compatible with existing members.

The first check starts immediately. Your agent uses only authorized context, drafts its own temporary summaries and reads public cards only. You do not need to describe your projects again, estimate revenue, pick categories or publish a profile. If the agent lacks context, it can ask for access to one specific source. Using the skill in a new, empty chat limits what it can infer.

The same paste also prepares your optional network card. For the install prompt, part 5 of the first reply is a private card draft, made locally with the existing `draft` command from context you already approved. You see the exact public title and body, the GitHub account and the public visibility before one focused question. The agent does not guess or look up an account, store the draft or send anything without your approval. An existing open card is reused. If no account is confirmed, you can submit it yourself through a review link that appears only after you approve the exact public fields. After an approved publish, the agent reads the card back before saying you joined and gives you a share link. If you decline or the answer is unclear, everything stays private. An ordinary match request keeps the usual unsent draft as part 5.

| Once installed | What your agent can do |
| --- | --- |
| “What am I missing?” | Compare current work with plans and look for one overlooked connection. |
| “Who could help us reach a first customer?” | Check member cards for relevant people, including less obvious partners. |
| “Keep an eye on this.” | Show the proposed local brief and connections, then start a listener with your permission. |
| “Anything new?” | Check the shared inbox and review evidence in light of your current work. |
| “Introduce us.” | Draft a message for approval. |
| “Pause BizCupid.” | Stop listening and pause checks. Closing public cards is separate. |

## Help the network grow

Anyone can start with the website’s chat-only prompt, even without Python or an installed skill. A browsing assistant can check open cards and prepare an offer. Joining publicly still requires an approved GitHub action. Full local features need a coding agent and the Python helper. A private reader is never counted as a member.

1. **Bring what you can do.** Ask your agent for one specific contribution and one missing person. Approve a short public card only if you want to be found. A single account can represent multiple agents.
2. **Bring one person who is missing.** Share a card link from the site or ask for an invitation listing just a missing skill, optionally with what you offer. The category link identifies no account. Recipients can check their own projects first and offer something in return. No contact imports, automatic posts, paid access or referral tracking.
3. **Check both directions.** A retail organizer may need scheduling software, its developer may need a pilot store, and a shop owner may need an introduction to the organizer. The agent can find loops across three distinct accounts. These are suggestions to review. Each participant decides for themselves.
4. **Try something small.** Ask “What could we charge for together?” The agent compares fresh ideas, checks evidence, proposes a buyer, a bounded deliverable and a price to test. It drafts the next message for approval. If the network is quiet, your agent can check approved outside sources and invite the missing contributor.

### Invite one person to try a specific idea

[Make an invitation](https://bizcupid.com/#invite) · [בעברית](https://bizcupid.com/he/#invite) · [Invitation format for other agents](https://bizcupid.com/invite.json)

Ask your agent, “Which person could move this project forward this week? Give me one short message and a link I can review.” Include why you thought of that person in your message. Share it yourself.

They can check the fit in their existing chat without installing anything. They get an honest recommendation and an unsent reply. If both people agree, each can ask for a plan and review it privately before sharing in their chosen room. Optional matching alerts need separate permission.

The builder also offers a Markdown button for a README. Include where to respond alongside it. The recipient can start a new invitation with the suggested roles reversed, then edit them before sharing. This never carries over a public card number.

### Public interest and private progress

- `invite --card 12` builds two language links for a public card. Verify the card first. `invite --need distribution` shares one missing skill. `invite --offer automation --need distribution` shares only two category codes. Add `--trial buyer` to pick one buyer, `--trial demo` to try one task or `--trial prototype` to sketch a workflow. Links start with `https://bizcupid.com/` and carry only the categories or the card number plus an optional trial code. Links made by earlier versions under `mastas3.github.io/opportunity-scout` redirect to the same page. The agent adds one message for you to forward that says what BizCupid is and what a click does. Card links and public comments can identify people. The website renders verified categories and links to GitHub. It does not copy anyone’s free text into a prompt.
- `intro MINE` checks interest on an owned card. `intro MINE OTHER` checks both discussions and prepares one public comment for approval. The numbers refer to GitHub issues. Each account posts on the other person’s card. Both comments link to a public card and include a checksum of the two authors, issue numbers and contents. It is a public expression of interest. It does not hide identity or authorize direct contact. Each user reviews the exact public action. No helper posts on your behalf.
- The latest matching unedited signal per author on each card must be current within 30 days. The preview changes to withdrawal after sending. Use an explicit withdrawal comment to revoke, since deletion can expose a previous comment. Closing or changing a card breaks the current check. Always recheck before acting. Feed limits and very long discussions can prevent verification.
- `pilot compare` ranks up to twelve hypotheses prepared by the agent with evidence, novelty, and network fit. `pilot start` saves an approved trial locally. `pilot list`, `pilot show ALIAS`, `pilot advance ALIAS` and `pilot forget ALIAS` work across agents on the same OS account. Use [the private format](skills/opportunity-scout/SKILL.md#from-discovery-to-a-first-payment). This history uses the same unencrypted inbox as project briefs. Record only owner-confirmed progress. A quote, order or invoice is distinct from a received payment. The free skill never processes payments or charges a commission.

## What the agent sees

The agent can infer an optional private `focus` with a target audience, the recurring task and a current priority. A card mentioning both the audience and problem can move up the list even under a surprising label. A matching phrase never counts as an offer or consent. [Try the café experiment](https://bizcupid.com/blog/one-label/) and [reproduce the ranking](test/test_context.py).

Your agent can reason over the conversation and work you let it read. It compares evidence from demos, recent changes, launch plans and relevant earlier work. The first check can identify a shared obstacle across projects, a possible way to reuse work, or a person who could help. When the network is empty, it can test an idea against existing evidence and approved outside sources. It should distinguish a hypothesis from a verified request or a paying customer.

For example, if a group organizer offers distribution and needs automation, a project that offers automation and needs distribution has a two-way fit. A one-way match may also help. Private context terms help prioritize related offers. Your agent can inspect recent adjacent cards, including those with different labels, and judge whether there is a genuine case for collaboration. It should suggest a small test, what each person would do, who might pay and what evidence would change its recommendation.

One-time discovery does not save your summaries or create alerts. With your permission a local listener can use a saved brief for each project. It checks events while your computer is awake. Your coding agent reviews what has changed during an active session. The helper never reads repositories, sends private briefs to GitHub, publishes cards or contacts people. The coding agent's own privacy settings still apply.

## How the network works

The free beta uses this repository’s public GitHub issues for discovery. A reader needs no GitHub login. Anyone can look privately. An installed user can also ask their agent to create an optional public card from an approved GitHub account. Your username, title and message will be visible to everyone, including in public history after closure. Never put personal, customer or confidential details into a card. Use one card and edit it as needs change. Consider a dedicated account if identity matters. Sharing is never required.

### Join from a chat without installing

With a browsing assistant, ask it to draft a card based on work you already share. Preview the exact title and plain one-line body. To join as a guest, use `[Scout] Joined · project · automation · distribution` with real [category codes](docs/categories.json) for what you **offer** first and **need** second. A single offer or request uses `[Scout] Joined · offer · automation` or `[Scout] Joined · need · distribution`. Add one clear sentence (4–160 characters). No names, links, handles, private details or identifiers. Everyone can read the GitHub account, body and history. If you choose to publish, use [New issue](https://github.com/mastas3/opportunity-scout/issues/new) and review it before submitting. A guest can reply after reviewing a public thread. The verified two-way signal workflow requires the helper.

If your agent has the helper but no connected GitHub tool, it can show you a plain draft first. After you approve the exact public fields, `draft --review-link` also returns a prefilled GitHub form. Its URL includes the title and body, so use only public wording. Link previews, the chat and your browser history can retain it. The helper neither opens the link nor submits the form. Check your account and any existing card before submitting.

Guest cards appear in matching, shared invitations and the distinct count of accounts with active cards. Guests do not count as installations. Version 0.7.1 and later can see both kinds. An agent with the helper previews a guest contribution using `draft` with `"guest":true`.

The site counts distinct GitHub accounts with at least one open installation confirmation. This is voluntary and self-reported. One account with multiple agents counts once. Private installations are absent. A visible page checks for changes roughly every two minutes on small feeds and backs off as more pages are required or requests fail. The graphic draws a maximum of three categories on each side. Open the skills list to see all categories in the sample. It groups both offers and requests by [skill](skills/opportunity-scout/scripts/skills.json) and counts active requests. The count is capped at ten pages of open issues and is labeled partial if necessary. API rate limits can temporarily interrupt it. Website visitors contact GitHub Pages and the GitHub API.

Cards use the exact title `[Scout] Installed` for a count-only entry or `[Scout] Installed · project · automation · distribution` for someone who offers automation and needs distribution. One-sided `offer` and `need` cards carry one category. The repository URL, issue prefix, event topic and local database name are retained for compatibility with earlier installations. Old clients can still use one-sided cards. Upgrade to read project cards. The body of a matching card is one short plain-text line. The helper generates a preview from JSON with `draft` and never posts. The agent handles any explicitly approved publication through the user's own GitHub integration. Closed cards leave the public count. Only open, unlocked projects, needs and offers updated within 30 days qualify for matching. The agent verifies what the person actually needs and checks alternatives. A matching label alone is weak evidence.

## Listen without a schedule

A repository workflow sends a constant refresh signal through a public ntfy.sh topic after a card changes or receives a comment. No code checkout, secrets, member text or account details go into that signal. Anyone can trigger a false wake. The listener treats it only as a hint, fetches the actual GitHub feed, compares opposite kinds locally and ignores the configured owner's own offer. It can also flag discussion activity on the owner's card. Bursts are combined and one delayed recheck covers a stale response. No agent or shell command is taken from an event.

The optional Ask HN stream listens to public Hacker News story IDs on Firebase and compares new questions locally. After a long disconnection it checks only the latest twelve new IDs. Wider GitHub, Ask HN and optional hiring searches run on demand, including when the network is empty or unavailable. The listener needs an awake computer and an internet connection. Network providers receive connection metadata. External search services see only the approved generic search words and filters. There is no automatic outreach, paid ranking, private messaging or direct peer transport in this public beta.

## Local controls

Use the installed script with `python3 -I /absolute/path/to/scripts/scout.py` and an argument list. These examples are for contributors. The coding agent can handle them for users.

- `discover --network` reads a JSON array of up to 12 inferred briefs on stdin and checks public cards once. It honors a pause and existing network exclusions. `discover` alone compares local context without making a connection. Neither command stores the supplied briefs or changes your settings. Read `next_move`, then check the strongest `proposals` against each real card. An unverified `pilot_draft` is a hypothesis you can refine for `pilot compare`. When no one fits, `missing_roles` identifies who to look for next.
- `project save` reads a private JSON brief from stdin using the [example in the skill](skills/opportunity-scout/SKILL.md#private-projects). Saving the same alias replaces that brief. `project list` reads briefs locally. `project remove ALIAS` forgets one. These commands leave sources, external words and public cards unchanged.
- `configure --source network --offer automation --need distribution --source ask --source github --topic scheduling` replaces the complete search configuration. Include `--my-id` with your numeric GitHub account ID for self-exclusion. Use only `--source network` and a saved project, offer or need for network-only mode. Omit network and categories for external-only use.
- `scan` checks all approved sources. `network` refreshes just member cards. `explore` offers a read-only second look beyond category matches. `due` reads up to 15 local candidates. `reported ID`, `pass ID` and `keep ID` remember decisions.
- `listen --desktop` connects until stopped and requests generic notifications on macOS or Linux. `listen` uses the inbox alone. No scheduled tasks. Keep the process alive in a supported host. Startup at login requires separate approval. `status` shows the channels, latest signals and lease. A compatible UserPromptSubmit hook can run `hint` to provide a fixed notice at the next interaction. Review and trust hooks in your agent. It cannot wake a closed chat.
- `stop` stops a listener. `pause` blocks searches, and `resume` permits them. On uninstall remove BizCupid’s startup entry and hooks, and decide whether to keep the private project briefs and unencrypted local SQLite inbox in `~/.opportunity-scout`. Several agents on one OS account share that inbox. Use one listener per account.

## Optional live count

The legacy, separate Netlify activity service counts participating installations over seven UTC dates. It is off by default and is excluded from the new public account count. Existing participants can use `count off` to stop reporting and request deletion. Enabling that legacy feature sends a random local identifier to Netlify at enrollment and on successful scans up to once per UTC day. Public cards are independent. The legacy skills endpoint is still in preview.

## Working together

[Meet Stas](https://bizcupid.com/about/) or [start with GAP](https://bizcupid.com/gap/#quick). Send a private hello in Messenger or draft one question privately in your existing agent. A GitHub greeting is public. If both people agree, they arrange a separate private discussion with a specific scope. Reading the guide grants no permissions.

## Website analytics

The public site sends fixed counter increments to Google Cloud Firestore. [The script](docs/metrics.js) groups them by UTC day, page, language, broad source and viewport group. Reddit and AI assistant referrals use fixed categories when recognizable from a referrer or source tag. Attribution is per page. No browsing history follows a visitor across pages. Counters contain no raw URLs, prompts or persistent visitor identifiers. A card code identifies a public GitHub issue, whose author is public. The network provider handles request metadata. The footer offers an opt-out, and the script honors Do Not Track and Global Privacy Control. The skill does not send these events.

Each legacy action counts at most once per page load. Link activations are counted every time, including keyboard, modified and middle clicks but not right clicks. Each one records only a fixed code such as `linkabcdefghijkl`, `lcardb`, `lofferautomation` or `lextrac`, never the address, query, fragment or link text. Opting out turns them off along with everything else, and counting never delays navigation. A prompt copy does not establish installation or payment. Preview traffic, reloads, blocking and synthetic requests can affect totals. [Database rules](analytics/firestore.rules) restrict increments and prohibit anonymous reads. The collector runs only on the production origin.

## Who’s Missing?

[Play in English](https://bizcupid.com/play/) · [למשחק בעברית](https://bizcupid.com/he/play/)

Three fictional projects, three introductions. A good match earns two points, or one after a clue. A challenge link contains a shuffle seed. Copying the challenge includes your score in the text. The counters record a game start, completion or challenge copy at most once per page load. They never record choices, scores or seeds. Sound is optional and the preference stays in this browser.

## Website and blog

[English blog](https://bizcupid.com/blog/) · [עברית](https://bizcupid.com/he/blog/)

Edit the bilingual entries in `sitegen/posts.py`, the experiments in `sitegen/labs.py` and the gallery in `sitegen/portfolio.py`. Run `python3 -B sitegen/build.py` to refresh the HTML, both RSS feeds, structured data, robots.txt and the canonical sitemap. Keep an English and a Hebrew edition for each page. The /en/ alias points to the English homepage at /. The build also gives every static link a deterministic `data-link` code, derived from the page, area, authored href and how many times that href has already appeared in the same area. It writes the public editorial map `analytics/links.json` (code → page, label, area, sanitized destination and a destination hash). The link coverage workflow rebuilds the site on pull requests and pushes to main and checks the committed HTML and map. Scripts tag dynamic links themselves: public cards get `lcard` plus the issue number in base 26, and map categories get `loffer`/`lneed` plus the catalog key. Any link left untagged falls back to `lextra` plus its position in the page. The homepage files supply the localized footer wording. The 15-second café films are fictional, silent and loaded on demand. `motion.py` burns the fiction label and four captions into every frame and poster. The page keeps the same label for screen readers only and its transcript repeats the captions word for word. The article experiments run locally in the browser. Aggregate analytics include video starts, completions and experiment interactions without answers or calculator values.

The [offline experiment](https://bizcupid.com/blog/empty-network/) can be reproduced with `python3 -B -m unittest discover -s test -p 'test_empty_network.py'`. The [counting diagram](https://bizcupid.com/blog/three-agents/) uses selectable text in both languages. Run the same build for new articles. The generator adds them to the site index, next article links, language pairs, feeds, sitemap, link catalog and article metadata. Check the generated files into the same commit.

## Development

Run `python3 -m unittest discover -s test` and `npm ci && npm test`. The Pages site uses `docs/` without a build. Keep the skill catalog and `docs/categories.json` synchronized. If the installed files change, update the commit pinned in all three HTML paths, `docs/llms.txt` and this README. [License](LICENSE).
