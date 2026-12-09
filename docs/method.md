# How a tool gets into almighty

What almighty is for is in [the README](../README.md). This method decides what "state of the art" means for each capability. Nothing in it is new: each step follows an established, published source, adapted to the lightest form that still gives an answer.

## 1. Lifecycle: the Radar

Every tool sits in one ring of [the Radar](radar.md), after the [Technology Radar](https://www.thoughtworks.com/insights/blog/build-your-own-technology-radar) by ThoughtWorks:

| Ring | Meaning |
|---|---|
| **Adopt** | In almighty, proven on real tasks. |
| **Trial** | Installed, still being proven. |
| **Assess** | A candidate worth exploring. |
| **Hold** | Rejected; the Radar says what to use instead. |

## 2. Choose

Component selection methods, from OTSO onwards, share one process: prepare, evaluate, select ([Classifying and consolidating software component selection methods](http://www.es.mdu.se/pdf_publications/1158.pdf); [ISO/IEC 20741](https://www.iso.org/standard/68955.html)).

- **Criteria.** Turn the capability into measurable criteria: what it must do, plus how that is measured ([SEI, COTS evaluation](https://insights.sei.cmu.edu/documents/717/2004_005_001_14252.pdf)). A criterion is kept only if it is assessable, tells the candidates apart, does not overlap another one, and matters.
- **Candidates and evidence.** Gather documentary evidence: independent benchmarks, the tool's docs and licence, and who maintains it. Keep only candidates that meet the README's principles. Claude Code's native option is always a candidate.
- **Gap analysis.** For each candidate, compare what the criteria ask with what it gives. Do this instead of weighted scoring, which costs effort out of proportion to what it tells.

When the evidence settles the choice, go to step 4.

## 3. Prove

When the evidence does not settle it, measure with [`claude plugin eval`](https://code.claude.com/docs/en/plugin-evals), following Anthropic's [Demystifying evals for AI agents](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) and [Writing effective tools for agents](https://www.anthropic.com/research/writing-tools-for-agents). When it cannot express the task (effort, plan mode, several turns), a harness of the decision's own does the same job, and leaves the repo for git history once the decision is recorded.

- **Cases.** About 10–20 general, realistic tasks that anyone would ask, within the budget. Include cases that should use the module and cases that should not.
- **Graders.** Check the outcome, not the path, and prefer deterministic graders.
- **Runs.** One run per case, with and without the module; 3 runs on the cases where the two disagree. Δ, the difference between the two, is what the module adds over native Claude Code.
- **Budget.** Agreed with the user before any spend.
- **Transcripts.** Read them: a failure must be the agent's, not the grader's.
- **Way of working.** A blind reviewer compares each run's response and what it left in the project, against criteria fixed before the runs.
- **Reading Δ.** It counts only when its 95% interval, Δ ± 1.96 × the paired standard error, leaves out zero ([Adding error bars to evals](https://arxiv.org/abs/2411.00640)).

## 4. Decide

The user decides, with the evidence in front of them. Quality comes first: an option that measures worse than native is out. Among the rest, the one that works most professionally and cleanly wins, native included; a tie keeps native. A choice against the evidence enters as Trial, and its record says so.

## 5. Record

One [MADR](https://adr.github.io/madr/) per decision, in [`decisions/`](decisions/): the context, the options considered, the outcome and why, and how it was confirmed. Result tables stay out: git holds the detail.

## 6. Build and confirm

- **Build** with the working method on [the Radar](radar.md). The design becomes the MADR. The plan and other working files stay off `main` (step 7).
- **Confirm** on a real machine:
  - `install` runs twice, and the second run changes nothing;
  - fresh `claude -p` sessions show that the capability works and that Claude reaches for it on its own, including inside a larger task; a subagent gets the right tools when Claude briefs it;
  - the three tests in `tests/` pass.

## 7. Merge

Working files may live on the working branch, never in `main`'s tree: the plan, research, an eval harness and its results, BMad's `_bmad/` and `_bmad-output/`, anything kept only for a migration. Before merging into `main`:

1. A read-only subagent reviews `git diff main...` against the README's principles and this method, and names what only served reaching the decision.
2. What it names leaves in one commit. When it is worth a link, push the branch first, and the MADR links it at the commit before that one.
3. What the work left outside the clone (eval homes, caches, scratch folders) is deleted, each path checked first.
4. Merge with `git merge --no-ff`, never a squash, so the linked commit stays in `main`'s history. Push, and leave the clone on `main`: `update` only pulls there.
