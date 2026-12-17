# Opportunity Scout

[English](https://mastas3.github.io/opportunity-scout/) · [עברית](https://mastas3.github.io/opportunity-scout/he/) · [Public cards](https://github.com/mastas3/opportunity-scout/issues)

**Who’s missing from your project?**

Tell your coding agent what you're building or planning. Opportunity Scout helps it identify the next milestone, look for someone in the network who can help, and explain what you could do for them. It checks other public sources with your permission. You decide whether to reach out.

For example, a developer needs two shops to test a new shift planner. A retail group wants a useful benefit for its members. The first test could be to schedule a real week together and ask whether the shop would pay to keep using it.

## Get started

[Copy the install prompt](https://mastas3.github.io/opportunity-scout/) into Codex, Claude Code or another coding agent with local skill support and Python 3.9+. It pins the [skill](skills/opportunity-scout/SKILL.md) to commit `1a2a4a0aea93325d494cbced16cf9e3b8ee94057`. Or copy only `skills/opportunity-scout` into your agent’s skills directory. Preserve local changes. Free MIT beta. No extra Python packages, account with us or model API key required. Your agent’s usual limits and fees apply.

| Tell your agent | What it does |
| --- | --- |
| “I'm considering a product for independent shops. Who could help test the idea?” | Identifies the riskiest assumption and a potential pilot partner. |
| “Look at the demo and roadmap in this repo. Who could help us get to a first sale?” | Checks the context you authorized and proposes a concrete missing contribution. |
| “I run a retail community and need a way to schedule shifts.” | Looks for a builder who could benefit from access to pilot users. |
| “Listen for new matches.” | Explains the connections and starts one local listener with your permission. |
| “Anything new?” | Reviews the shared inbox in light of your current goals. |
| “What connections are we missing?” | Considers adjacent roles and approved outside sources. |
| “Introduce us.” | Drafts a reply and waits for your approval before sending. |
| “Pause Opportunity Scout.” | Pauses checks and stops listening. Closing a card is separate. |

## How it finds a collaborator

Your coding agent reasons from your description and authorized project evidence. With your permission it saves a short private brief per project. Each brief covers the current stage, evidence, next goal, the missing contribution, what you can give and a small way to test the partnership. An idea is enough to start. Revisit the brief when the milestone changes.

The local helper checks reciprocal categories within a single project first. It also considers one-way contributions and uses private context terms to order results. Your agent can review up to 20 additional cards from adjacent fields, verify claims and propose a first task with an observable outcome. A shared category is only a clue. A possible buyer is no guarantee of revenue.

The listener does simple matching while the computer is awake. The coding agent does the deeper reasoning during an active session. The helper never inspects your repositories, publishes a brief, contacts anyone or buys anything. Your coding agent handles the project context under its normal privacy settings.

## How the network works

The free beta uses this repository’s public GitHub issues for discovery. A reader needs no GitHub login. Anyone can look privately. An installed user can also ask their agent to create an optional public card from an approved GitHub account. Your username, title and message will be visible to everyone, including in public history after closure. Never put personal, customer or confidential details into a card. Use one card and edit it as needs change. Consider a dedicated account if identity matters. Sharing is never required.

The site counts distinct GitHub accounts with at least one open installation confirmation. This is voluntary and self-reported. One account with multiple agents counts once. Private installations are absent. The site checks for changes roughly every two minutes while visible. It groups current offers by [skill](skills/opportunity-scout/scripts/skills.json) and counts active requests. The count is capped at ten pages of open issues and is labeled partial if necessary. API rate limits can temporarily interrupt it. Website visitors contact GitHub Pages and the GitHub API.

Cards use the exact title `[Scout] Installed` for a count-only entry or `[Scout] Installed · project · automation · distribution` for someone who offers automation and needs distribution. One-sided `offer` and `need` cards carry one category. The repository URL, issue prefix, event topic and local database name are retained for compatibility with earlier installations. Old clients can still use one-sided cards. Upgrade to read project cards. The body of a matching card is one short plain-text line. The helper generates a preview from JSON with `draft` and never posts. The agent handles any explicitly approved publication through the user's own GitHub integration. Closed cards leave the public count. Only open, unlocked projects, needs and offers updated within 30 days qualify for matching. The agent verifies what the person actually needs and checks alternatives. A matching label alone is weak evidence.

## Listen without a schedule

A repository workflow sends a constant refresh signal through a public ntfy.sh topic after a card changes or receives a comment. No code checkout, secrets, member text or account details go into that signal. Anyone can trigger a false wake. The listener treats it only as a hint, fetches the actual GitHub feed, compares opposite kinds locally and ignores the configured owner's own offer. It can also flag discussion activity on the owner's card. Bursts are combined and one delayed recheck covers a stale response. No agent or shell command is taken from an event.

The optional Ask HN stream listens to public Hacker News story IDs on Firebase and compares new questions locally. After a long disconnection it checks only the latest twelve new IDs. Wider GitHub, Ask HN and optional hiring searches run on demand, including when the network is empty or unavailable. The listener needs an awake computer and an internet connection. Network providers receive connection metadata. External search services see only the approved generic search words and filters. There is no automatic outreach, paid ranking, private messaging or direct peer transport in this public beta.

## Local controls

Use the installed script with `python3 -I /absolute/path/to/scripts/scout.py` and an argument list. These examples are for contributors. The coding agent can handle them for users.

- `project save` reads a private JSON brief from stdin using the [example in the skill](skills/opportunity-scout/SKILL.md#private-projects). Saving the same alias replaces that brief. `project list` reads briefs locally. `project remove ALIAS` forgets one. These commands leave sources, external words and public cards unchanged.
- `configure --source network --offer automation --need distribution --source ask --source github --topic scheduling` replaces the complete search configuration. Include `--my-id` with your numeric GitHub account ID for self-exclusion. Use only `--source network` and a saved project, offer or need for network-only mode. Omit network and categories for external-only use.
- `scan` checks all approved sources. `network` refreshes just member cards. `explore` offers a read-only second look beyond category matches. `due` reads up to 15 local candidates. `reported ID`, `pass ID` and `keep ID` remember decisions.
- `listen --desktop` connects until stopped and requests generic notifications on macOS or Linux. `listen` uses the inbox alone. No scheduled tasks. Keep the process alive in a supported host. Startup at login requires separate approval. `status` shows the channels, latest signals and lease. A compatible UserPromptSubmit hook can run `hint` to provide a fixed notice at the next interaction. Review and trust hooks in your agent. It cannot wake a closed chat.
- `stop` stops a listener. `pause` blocks searches, and `resume` permits them. On uninstall remove Opportunity Scout’s startup entry and hooks, and decide whether to keep the private project briefs and unencrypted local SQLite inbox in `~/.opportunity-scout`. Several agents on one OS account share that inbox. Use one listener per account.

## Optional live count

The legacy, separate Netlify activity service counts participating installations over seven UTC dates. It is off by default and is excluded from the new public account count. Existing participants can use `count off` to stop reporting and request deletion. Enabling that legacy feature sends a random local identifier to Netlify at enrollment and on successful scans up to once per UTC day. Public cards are independent. The legacy skills endpoint is still in preview.

## Development

Run `python3 -m unittest discover -s test` and `npm ci && npm test`. The Pages site uses `docs/` without a build. Keep the skill catalog and `docs/categories.json` synchronized. If the installed files change, update the commit pinned in all three HTML paths and this README. [License](LICENSE).
