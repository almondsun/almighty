---
name: web
description: Use when searching the internet, researching a topic online, or reading web pages. Says which tool to use for each job, among Exa, Trafilatura, WebFetch and playwright-cli.
---

# Web

Pick the tool by the job:

| Job | Tool | Why |
|---|---|---|
| Search the web, find sources | Exa: `web_search_exa` | Returns page content, not only titles; beat native search in independent benchmarks |
| Full text of a known page | `trafilatura -u <URL> --output-format markdown` (Bash) | Local, the most accurate extractor measured, and the whole text without summarizing |
| Exa's page reading | `web_fetch_exa` | When the page is already in Exa results, or Trafilatura gets an empty result |
| Quick question about one page | WebFetch | Answers from the page without loading it all into context |
| Pages that need JavaScript or a login | `playwright-cli` | A real browser |
| Research across many sources | `deep-research` skill, using Exa to search; prefer it over `exa:search` | Native research scored 0.775 vs Exa Agent's 0.584 (AIMultiple) |

When Trafilatura returns nothing (pages that render with JavaScript, anti-bot walls), use `playwright-cli` or `web_fetch_exa`.

## If Exa is missing or fails

If the Exa tools are missing (the `exa` server is not signed in) or fail for any reason (authentication, rate limit, network, server error):
1. Tell the user, and suggest signing in to the `exa` server in `/mcp`.
2. Meanwhile, continue with WebSearch to search and WebFetch or Trafilatura to read.
