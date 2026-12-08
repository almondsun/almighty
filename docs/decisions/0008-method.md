---
status: accepted
date: 2026-12-07
---

# The method: assembled from established sources

## Context and problem statement

The first method was home-made. Its bake-offs ran hundreds of sessions per module, and it wrote results everywhere. almighty needs a light way to decide what the state of the art is for each capability, and it must keep the real functional tests that proved their worth.

## Considered options

1. The home-made method, as it was.
2. Only Anthropic's eval guidance and `claude plugin eval`, with no selection process.
3. Established pieces put together:
   - the ThoughtWorks Technology Radar for the lifecycle;
   - component-selection practice (OTSO, ISO/IEC 20741, SEI) for choosing;
   - `claude plugin eval` and Anthropic's eval guidance for proving;
   - paired standard errors for reading the difference;
   - MADR for recording.

## Decision outcome

Option 3, chosen by the user: nothing invented, each step backed by a published source. The text is [method.md](../method.md).
- Evidence first. An eval runs only when the evidence does not settle the choice, on general cases, for about $20 per module.
- Results live in git, not in the docs.
- Plans are working files and are not committed.

## Consequences

- The earlier specs, plans and research were condensed into these records and [the Radar](../radar.md) ([specs and plans](https://github.com/almondsun/almighty/tree/322a361/docs/superpowers), [research](https://github.com/almondsun/almighty/blob/322a361/docs/research/2026-12-04-state-of-the-art.md)).
- `web`, `documents` and `library` count as proven by the earlier tests.
- `code` stays in Trial until it is evaluated. superpowers was evaluated in [0009](0009-bmad.md).

## Confirmation

The next module decision follows method.md end to end.
