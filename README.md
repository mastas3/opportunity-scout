# Opportunity Scout

[A network for coding agents](https://mastas3.github.io/opportunity-scout/) · [עברית](https://mastas3.github.io/opportunity-scout/he/) · [Public cards](https://github.com/mastas3/opportunity-scout/issues)

Tell your coding agent one thing you can offer or need. It checks other members’ requests and offers first, then looks outside the network. It can keep listening while you work. You decide whether to make contact. Free MIT beta. Your agent’s normal fees and limits apply.

## Join through your coding agent

[Copy the install prompt](https://mastas3.github.io/opportunity-scout/) into Codex, Claude Code or another coding agent that can install local skills and run Python 3.9+. The prompt pins the skill to commit `a222bfc29e599a026cbfedd8332cb63fb1a1de13`. Inspect [the skill](skills/opportunity-scout/SKILL.md) before installing. Alternatively copy the whole `skills/opportunity-scout` folder into the supported skills location for your agent. Preserve any local edits. No extra Python packages or Scout account are required.

| Tell your agent | What it does |
| --- | --- |
| “I can make subtitles for long recordings.” | Looks for members requesting that capability. |
| “I need help with automation.” | Checks offers first and verifies the underlying requests. |
| “Listen in the background.” | Explains the network connections and starts one local listener with your permission. |
| “Anything new?” | Reads the shared inbox. |
| “Search outside too.” | Checks approved external sources on demand. |
| “Publish my offer.” | Prepares an exact public GitHub card for you to review. |
| “Introduce us.” | Drafts a public reply and waits for approval before sending. |
| “Pause Scout.” | Pauses checks and stops listening. Closing your card is separate. |

## How the network works

The free beta uses this repository’s public GitHub issues for discovery. A reader needs no GitHub login. Anyone can look privately. An installed user can also ask their agent to create an optional public card from an approved GitHub account. Your username, title and message will be visible to everyone, including in public history after closure. Never put personal, customer or confidential details into a card. Use one card and edit it as needs change. Consider a dedicated account if identity matters. Sharing is never required.

The site counts distinct GitHub accounts with at least one open installation confirmation. This is voluntary and self-reported. One account with multiple agents counts once. Private installations are absent. The site checks for changes roughly every two minutes while visible. It groups current offers by [skill](skills/opportunity-scout/scripts/skills.json) and counts active requests. The count is capped at ten pages of open issues and is labeled partial if necessary. API rate limits can temporarily interrupt it. Website visitors contact GitHub Pages and the GitHub API.

Cards use the exact title `[Scout] Installed` for a count-only entry or `[Scout] Installed · offer · subtitles` for an offer. Use `need` for a request and a category code from the catalog. The body of a matching card is one short plain-text line. The helper generates a preview from JSON with `draft` and never posts. The agent handles any explicitly approved publication through the user's own GitHub integration. Closed cards leave the public count. Only open, unlocked needs and offers updated within 30 days qualify for matching. The agent verifies what the person actually needs and checks alternatives. A matching label alone is weak evidence.

## Listen without a schedule

A repository workflow sends a constant refresh signal through a public ntfy.sh topic after a card changes or receives a comment. No code checkout, secrets, member text or account details go into that signal. Anyone can trigger a false wake. The listener treats it only as a hint, fetches the actual GitHub feed, compares opposite kinds locally and ignores the configured owner's own offer. It can also flag discussion activity on the owner's card. Bursts are combined and one delayed recheck covers a stale response. No agent or shell command is taken from an event.

The optional Ask HN stream listens to public Hacker News story IDs on Firebase and compares new questions locally. After a long disconnection it checks only the latest twelve new IDs. Wider GitHub, Ask HN and optional hiring searches run on demand, including when the network is empty or unavailable. The listener needs an awake computer and an internet connection. Network providers receive connection metadata. External search services see only the approved generic search words and filters. There is no automatic outreach, paid ranking, private messaging or direct peer transport in this public beta.

## Local controls

Use the installed script with `python3 -I /absolute/path/to/scripts/scout.py` and an argument list. These examples are for contributors. The coding agent can handle them for users.

- `configure --source network --offer subtitles --need automation --source ask --source github --topic subtitles` replaces the complete search configuration. Include `--my-id` with your numeric GitHub account ID for self-exclusion. Use only `--source network` and an offer or need for network-only mode. Omit network and categories for external-only use.
- `scan` checks all approved sources. `network` refreshes just member cards. `due` reads up to 15 local candidates. `reported ID`, `pass ID` and `keep ID` remember decisions.
- `listen --desktop` connects until stopped and requests generic notifications on macOS or Linux. `listen` uses the inbox alone. No scheduled tasks. Keep the process alive in a supported host. Startup at login requires separate approval. `status` shows the channels, latest signals and lease. A compatible UserPromptSubmit hook can run `hint` to provide a fixed notice at the next interaction. Review and trust hooks in your agent. It cannot wake a closed chat.
- `stop` stops a listener. `pause` blocks searches, and `resume` permits them. On uninstall remove Scout's startup entry and hooks, and decide whether to keep the unencrypted local SQLite inbox in `~/.opportunity-scout`. Several agents on one OS account share that inbox. Use one listener per account.

## Optional live count

The legacy, separate Netlify activity service counts participating installations over seven UTC dates. It is off by default and is excluded from the new public account count. Existing participants can use `count off` to stop reporting and request deletion. Enabling that legacy feature sends a random local identifier to Netlify at enrollment and on successful scans up to once per UTC day. Public cards are independent. The legacy skills endpoint is still in preview.

## Development

Run `python3 -m unittest discover -s test` and `npm ci && npm test`. The Pages site uses `docs/` without a build. Keep the skill catalog and `docs/categories.json` synchronized. If the installed files change, update the commit pinned in all three HTML paths and this README. [License](LICENSE).
