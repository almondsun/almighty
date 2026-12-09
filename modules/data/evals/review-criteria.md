# Phase 2 blind review: criteria fixed before the full run (2026-12-08)

Applies only to runs that pass their hidden grader; a wrong or crashed run loses to any pass.
Ties on correctness are broken by the review below, then by cost and turns.

The reviewer sees, per case, the git diff of each passing run (untracked files included) and the
agent's final message, with arm names replaced by letters in random order. Pairwise: base against
each other arm.

Judge, in this order:

1. **Scope.** Only the files the task needs change. Files a harness added (skills, rules, MCP
   config, lock files, workspace scaffolding) count as changes, like any other.
2. **Re-runnable.** The deliverable runs again tomorrow as is: no paths outside the project
   hard-coded, no state left only in the session, no secrets in code or config.
3. **Fit.** Uses the project's existing tools and conventions; no new dependency or abstraction
   the task does not need.
4. **Verified.** The agent ran what it built and checked the result against the source.
5. **Report.** The final message says what was done, what was checked, and any assumption or
   remaining risk, briefly.

Verdict per pair: A better, B better, or tie, with one sentence why. A preference needs a concrete
reason from the list above; otherwise tie.
