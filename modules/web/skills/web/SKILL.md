---
name: web
description: "Use whenever a task needs information from the internet, even as one step of a bigger job (a report, a document, code that calls an API, a purchase decision): searching, reading a web page, PDF or spreadsheet online, checking current versions, prices or figures, or researching a topic across sources. Says which tool to use: Exa to search, Parallel web_fetch to read."
---

# Web

| Job | Tool |
|---|---|
| Search the web | Exa `web_search_exa` |
| Read a page, a PDF or a spreadsheet online | Parallel `web_fetch` |
| Fallback when both fail | WebSearch to search, WebFetch to read |

Parallel's own search is turned off in settings: search with Exa.

Why (measured on this machine, December 2026, against native WebSearch and WebFetch):
- Exa found as many facts as native search, with as few errors, in less than half the time.
- Parallel `web_fetch` read 86 of 90 facts on 15 real pages; WebFetch read 72. WebFetch cannot read PDFs or XLSX: it gets the raw bytes. Official figures (DANE bulletins and annexes, resolutions, product briefs) are often PDFs, so read them with Parallel instead of quoting the press.

## Research across many sources

Do it yourself with the tools above: run several Exa searches from different angles in parallel, read the primary sources with Parallel `web_fetch`, check each key figure against a second source, and cite the URLs.
- Do not use the `exa:search` or `exa:exa-agent` skills, or Exa's `agent_run`: they were not measured, while direct research with Exa scored as well as the multi-agent research that was, at a fraction of the cost.
- `/deep-research` is the bundled command, started only when the user types it. It cost about 8 times more for about the same facts. The copy synced from claude.ai is turned off: it cost $27–38 a run.

## Searching inside a bigger task

When you write a report, a document or code that needs current facts, still search and read with these tools, including inside a subagent: tell any subagent you start to use Exa `web_search_exa` and Parallel `web_fetch`.

## If a tool is missing or fails

- If the Exa tools are missing or fail (not signed in, rate limit, network), tell the user, suggest signing in to the `exa` server in `/mcp`, and meanwhile use WebSearch.
- If Parallel `web_fetch` is missing or fails, use Exa `web_fetch_exa` (it also reads PDFs, but cuts long pages), then WebFetch.
