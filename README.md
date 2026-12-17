# Opportunity Scout

[לניסיון בעברית](https://mastas3.github.io/opportunity-scout/) · [English](https://mastas3.github.io/opportunity-scout/en/)

**[Try Opportunity Scout →](https://mastas3.github.io/opportunity-scout/en/)**

Tell your coding agent about one problem you solved. It looks for people who need something similar and brings one promising lead back to the conversation. You decide whether to explore it or draft a reply.

Free, MIT-licensed beta. No Scout account, hosted dashboard or shared directory of people. Your assistant's usage limits and fees still apply.

## Start in your usual agent

[Copy the setup request](https://mastas3.github.io/opportunity-scout/en/) or paste the following into a coding agent with Git and local skill support.

> Set up Opportunity Scout in this coding agent for my user only. Get https://github.com/mastas3/opportunity-scout at commit 59bf82b2b9142d97553f0a53c96efb5168bdbc75. Verify the checkout, review skills/opportunity-scout, then install just that folder as a personal skill using this agent’s supported location. Preserve any existing install. No elevated permissions, plugins or API keys. If you cannot install, use the instructions in this chat and explain the limits.
>
> Read SKILL.md and ask me about one problem I solved. Find one unexpected use and show the evidence. Offer to watch related opportunities in the background. Show me the public search words, sources and schedule before enabling it. Bring the best fit back here. Don’t read my other files, contact anyone or spend money. Ask separately before sharing any community skills or joining the public count.

For a one-time check, use **Copy the prompt** on the English page. Your assistant can use its own web search. Without browsing, suggestions are hypotheses.

## What to say next

| You say | The agent's job |
| --- | --- |
| “I automated subtitles for a podcast. Who else might need that?” | Check a real request and alternatives. Explain what you can reuse. |
| “Watch this for me every morning.” | Confirm public search terms, feeds and time. Check that the schedule actually exists. |
| “Anything for me?” | Show one fresh fit with a source, uncertainties and a small test. |
| “Save that” or “Pass” | Record your decision in the local inbox. |
| “Introduce me” | Draft a relevant reply privately. Show you the recipient, exact words and channel before any outreach. |
| “Pause Scout” | Pause lookups and disable the host schedule. |

## How it works

The assistant handles the conversation and checks the original sources. A Python 3.9+ standard-library helper collects links from recent [GitHub issues](https://docs.github.com/en/rest/search/search), [Ask HN](https://news.ycombinator.com/ask) questions and optional [Who is hiring](https://news.ycombinator.com/submitted?id=whoishiring) posts via [HN Search](https://hn.algolia.com/api). These feeds favor technical work. The agent can explore other fields through its own search. A public discussion alone provides no evidence of payment or permission to contact someone.

The helper looks for 1–3 approved phrases in the last 30 days. It samples up to 20 open issues and 30 results per Hacker News search before filtering. It checks top-level hiring replies only. Rate limits and incomplete feeds are possible. Results are candidates until the assistant verifies them. Your assistant can draft an introduction through the original channel or a short question you can forward to a trusted peer. You stay in charge of sending.

**Background mode is optional.** A host with scheduled agent tasks can run the check and notify you in the agent. On other hosts a persistent process can fill the inbox while running, ready for the next conversation. If neither is available, ask for a check on demand. Closing a local process stops it. Installation alone starts nothing. This beta has no automatic outreach, built-in peer relay, cross-device sync or commercial guarantees.

## Data and control

By default, the helper sends only generic search terms and query filters to the selected public feeds via unauthenticated requests. Feeds see connection metadata. Keep confidential information out of topics and chats. The helper stores topics, lead numbers, public titles, links, timestamps and decisions in a local SQLite file at `~/.opportunity-scout/inbox.sqlite3`. Assistants with access to the same OS account can share that file. Choose one agent to review leads to avoid duplicate alerts. The database is unencrypted. Host chats, tools and schedules have their own retention policies.

To stop, ask your agent to pause Scout and check that scheduled tasks are disabled. To uninstall, stop the watch, remove only the skill folder and choose whether to retain the inbox. Removing the inbox erases prior decisions.

## Optional live count

**Beta status, 17 December 2026.** The public website shows the participating installation count. The skills breakdown is being tested on a separate Netlify preview. Your agent can only add categories when the production service supports them. The helper leaves consent unchanged if that service is unavailable.

The page refreshes every minute while visible. It counts distinct **participating installations** seen today or in the preceding six UTC days. A single person may have several installs. Using the prompt, visiting the page, downloading a ZIP or installing the skill does not enroll anyone. The figure is self-reported, does not identify unique humans and excludes older versions without the feature.

During setup, your agent can suggest up to three [categories](skills/opportunity-scout/scripts/skills.json) based on the example you give. Choose the exact categories or skip the offer. Sharing also opts into the total. The board shows counts per category, including single contributions. It has no public profiles. A skill may be recognizable in a small group. These are self-reported capabilities. A listing makes no promise of availability. One installation can contribute to several categories.

Say “Share transcription and translation”, “Change my categories to web development”, “Remove my categories but keep counting”, or “Stop counting and remove my entry”. To opt in to the total alone, tell your agent “Count this installation.” The helper sends a random local identifier and any approved categories to the activity endpoint when enabled or changed, then at most once per UTC day after successful scans. Netlify receives standard connection metadata. The function stores a one-way digest of the identifier, the UTC day and any approved codes in Netlify Blobs. The request contains no project names, queries, findings or account information. A daily task clears expired entries. Ask your agent to stop counting to disable reports and request deletion. If offline, retry removal when connected. Monitoring works independently of the counter.

For direct use, `skills list` shows all choices. `skills share subtitles translation` replaces the shared list, `skills clear` withdraws categories only, and `count off` removes participation. These are subcommands of the installed Python helper. During an update, copy the entire skill directory including the category file.

## For contributors

[Read the skill](skills/opportunity-scout/SKILL.md) and [inspect the helper](skills/opportunity-scout/scripts/scout.py). You can also copy the `skills/opportunity-scout` directory to your agent's personal skills folder manually. Never overwrite an existing skill without reviewing local changes. There are no runtime packages to install.

Run `python3 -m unittest discover -s test` for offline tests with fictional data. The landing pages in `docs` need no build. The live activity API and expiry job run on Netlify. For their tests run `npm ci` and `npm test`. Local code under `skills` does not depend on npm. [License](LICENSE).
