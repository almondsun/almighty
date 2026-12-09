---
status: accepted
date: 2026-12-09
---

# data, phase 3: dashboards stay with Claude Code and the data module

## Context and problem statement

Claude should be the best at BI and dashboards too:
- new dashboards from open requests;
- changes and fixes to dashboards already built with Streamlit, Shiny, Panel or plain HTML.

A dashboard that renders can still be wrong: a filter that does not reach every number, a metric summed where it should be counted once, a date range that drops its last day. [0010](0010-data.md) covered analysis and [0011](0011-pipelines.md) pipelines; this phase decides what, if anything, the `data` module adds for dashboards.

## Considered options

1. **Claude Code with the `data` module as it stands (0010).** Its hook points Claude to the data skills, and Claude then loaded `build-dashboard` by itself on 5 of 6 open requests for a new dashboard.
2. **The module's session hook naming `data:build-dashboard`** for every new dashboard.
3. **Streamlit's official skill**, `developing-with-streamlit`, as shipped inside the `streamlit` 1.68.0 package, with the hook naming it.
4. **Posit's Shiny skills**, `shiny-for-python` and `shinywidgets`, as shipped inside `shiny` 1.9.0 and `shinywidgets` 1.0.0, with the hook naming `shiny-for-python`.
5. **[HoloViz's skills](https://github.com/holoviz-dev/holoviz-skills)** (commit 54ff53a), for Panel, with the hook naming `developing-with-holoviz`.

Rejected without an eval, on what they offer:
- **[Evidence](https://github.com/evidence-dev/evidence):** its agent, MCP server and skills come only with its hosted Studio.
- **[Observable Framework](https://github.com/observablehq/framework):** in maintenance mode; its last release, 1.13.4, is from March 2026.
- **[Rill](https://github.com/rilldata/rill):** it needs a running server and its own MCP server.

## Decision outcome

Option 1. No other option improved Claude's work, and every one cost more.

[The eval](https://github.com/almondsun/almighty/tree/febccfd/modules/data/evals) has 10 cases at Streamlit 1.68, Shiny 1.9 and Panel 1.11:
- three open requests for a new dashboard: sales KPIs with a region filter, last week's KPIs from the project's SQLite database, and a purchase funnel;
- two Streamlit apps: KPIs that ignore the filter, and a new page in a multipage app;
- two Shiny apps: a date range with an inclusive end, and broken reactivity;
- a Panel app that needs a region filter and two new KPIs;
- a static HTML report whose build double-counts;
- a non-data control.

Options 1 and 2 ran every case. Each vendor option ran the three open requests, its own framework's cases and the control.

The data hides traps that Claude has to find: a duplicated export, returns, metric definitions in the project, a week still open, internal traffic, and customers who buy in several regions.

Hidden graders opened each dashboard in a browser, or through Streamlit's `AppTest`, then set each filter as a user would and checked every requested number against the source. A blind review then compared each passing run with option 1, both on code and on screenshots. Its criteria were fixed before the runs: scope, fit, verified and report for code, and readability for screenshots. A second round of option 1 measured the review's noise.

- **Accuracy.** Option 1 passed all 10 cases in both rounds, and so did every vendor option on its own cases. The hook naming `build-dashboard` missed one case in a single run: it counted a funnel by each user's first channel, against the project's written definition. Option 1 passed that case in both rounds after loading the same skill, so the miss is not the skill's, and more runs could not have made the hook win.
- **Way of working.** No option was clearly above option 1:
  - **Within noise.** Two rounds of option 1 against each other already split 6 of 10 code pairs, and every option fell within that.
  - **Shiny's skills** added an unrequested test file in 4 of 6 runs.
  - **Answers in English** to a Spanish request: 2 of 10 runs with the hook, 1 of 6 with Shiny's skills, none of option 1's 20.
- **Cost.** Every option cost more than option 1:
  - the hook, about 8%, close to the noise between two rounds of option 1;
  - Shiny's skills, about a quarter;
  - HoloViz's skills, about half;
  - Streamlit's skill, about two thirds.

  On open requests, the vendor skills steered Claude to their own framework, at higher cost and with no gain.

## Consequences

- **Nothing new is installed.** Streamlit, Shiny and Panel go into each project's own environment, as the projects in the eval had them.
- **Loading.** Each vendor skill, named in the hook, loaded on every case of its framework and on the open requests, and never on the control.
- **Not measured:** Dash, since no case used it. It stays in Assess.

## Confirmation

Nothing was built, so there is nothing new to confirm: the module is as [0010](0010-data.md) left it.
