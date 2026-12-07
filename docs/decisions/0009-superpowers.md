---
status: trial
date: 2026-12-04
---

# superpowers as the working method in every session

## Context and problem statement

Claude Code works better with a method: think before building, plan, test first, and review. Several frameworks offer one.

## Considered options

1. [superpowers](https://github.com/obra/superpowers), from Anthropic's official marketplace.
2. ECC, GSD, BMAD or Spec Kit.
3. None: Claude Code alone.

## Decision outcome

Option 1, kept on in every session by the user.
- No independent test shows that any of these frameworks beats Claude Code alone ([Wider Group](https://wider-group.com/blog/which-claude-code-framework)).
- In head-to-head comparisons, superpowers was the cheapest and fastest ([chaseai.io](https://chaseai.io/blog/gsd-vs-superpowers-vs-claude-code)).
- Two frameworks should not be stacked.

**Trial:** it is not yet proven against option 3, and less still on work that is not software.

## Consequences

Its hook adds about 800 tokens at the start of every session.

## Confirmation

Next: a `claude plugin eval` with and without it, on general tasks, software and other kinds.
