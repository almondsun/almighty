---
status: accepted
date: 2026-12-07
---

# library: Context7 for current library documentation

## Context and problem statement

Claude's knowledge of libraries stops at its training cutoff. Code against a newer API should still be right.

## Considered options

1. Context7, Anthropic's official plugin, with a free account.
2. DeepWiki.
3. Nothing: Claude reads the installed package (`node_modules`, `site-packages`) or the web.

## Decision outcome

Option 1, kept by the user over a tie. With the package installed, Claude did as well without Context7, and under [the method](../method.md) a tie keeps native. The user weighed another gain: Context7 covers libraries that are not installed yet. Its server tells Claude when to call it, so no almighty skill is needed. The runs with DeepWiki available never called it, and passed 17 of 18 against 18 of 18 with Context7.

## Consequences

- Context7 needs a one-time sign-in: `/mcp` → `context7` → Authenticate.
- Its free plan allows 1,000 calls a month.
- The duplicate Context7 connector from claude.ai is off ([0003](0003-claude-settings.md)).

## Confirmation

On six post-cutoff library tasks, run and checked by executing the answer, every condition with tools passed almost always. Claude mostly read the installed package and rarely called Context7: the module does no harm, and helps when the package is not installed. Full design: [library](https://github.com/almondsun/almighty/blob/322a361/docs/superpowers/specs/2026-12-04-library-docs-design.md), [measurements](https://github.com/almondsun/almighty/blob/322a361/docs/superpowers/specs/2026-12-07-web-library-design.md).

On 2026-12-16, Context7's server told Claude to call it before any library code. In fresh sessions, Claude called it in three of four library tasks, twice each time, including one where the package was installed. The free plan's 1,000 calls a month cover about 500 such sessions; past them, the server tells Claude not to retry.
