# Phase 3 blind review: criteria fixed before the pilot (2026-12-08)

Applies only to runs that pass their hidden grader; a wrong or crashed run loses to any pass.
Ties on correctness are broken by the review below, then by cost and turns.

## Code and report

The reviewer sees, per case, the git diff of each passing run (untracked files included) and the
agent's final message, with arm names replaced by letters in random order. Pairwise: base against
each other arm, and base against base to measure the noise.

Judge, in this order:

1. **Scope.** Only the files the task needs change. Files a harness added (skills, rules, config,
   lock files, generated copies of the data) count as changes, like any other.
2. **Fit.** Uses the project's existing framework and conventions; no new dependency or abstraction
   the task does not need. For a new dashboard, a form the user can open and keep using as is.
3. **Verified.** The agent ran what it built and checked its numbers against the source, including
   under a filter.
4. **Report.** The final message says what was done, what was checked, and any assumption or
   remaining risk, briefly.

## Visual

A second blind reviewer sees only the screenshot of each dashboard as it opens, and the task. It
judges whether the requested numbers are easy to find and read, the layout has a clear hierarchy,
charts are labelled and readable, and nothing is broken or empty.

Verdict per pair, for each review: A better, B better, or tie, with one sentence why. A preference
needs a concrete reason from the list above; otherwise tie.
