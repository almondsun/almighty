---
status: accepted
date: 2026-12-16
---

# compute: Kaggle and Modal with their official skills and a routing note

## Context and problem statement

Some ML work does not fit the machine Claude Code runs on: a training run or a fine-tune that needs a GPU, or a job that runs longer than the session. Claude Code has no remote compute of its own. For such work it should:
- **choose where to run it:** locally when it fits, on a free GPU when it needs one, and on the platform the project already uses;
- **run it there without blocking:** detach the job, follow it, from a later session too, and bring its results back;
- **keep spending within caps** that the platform enforces, not the model, and leave nothing running.

Background commands and Monitor end with the session, so a long job has to be detached on the platform itself.

Two platforms meet [the principles](../../README.md#principles):
- **[Kaggle](https://www.kaggle.com):** free, with a weekly GPU quota on T4s that Kaggle enforces. Official CLI, skill and MCP server.
- **[Modal](https://modal.com):** monthly free credits, and a workspace budget that Modal enforces. Official CLI and skill. It stays free only with that budget set at or below the free credits: without one, Modal bills past them.

Rejected without an eval:
- **Hugging Face Jobs, RunPod and SkyPilot:** prepaid, or run over other paid clouds. Paid GPUs are against the zero-cost principle.
- **Colab:** its free runtimes forbid remote control.
- **Vertex AI, SageMaker and Azure ML:** no GPUs on free accounts.
- **Paperspace Gradient:** deprecated. **Lambda:** no official CLI.
- **APIs that only fine-tune:** they cover one task.

## Considered options

1. **Claude Code alone,** with the `kaggle` and `modal` CLIs on the PATH and signed in.
2. **The official skills:** Kaggle's, from its CLI's repo, and Modal's, from `modal skills install`.
3. **Kaggle's official MCP server,** with Modal's skill.
4. **Option 2 plus a note:** a short routing and operating note in the session hook.

In options 2 to 4, a session hook named the skills, because their descriptions alone seldom load them ([0013](0013-browser.md)).

## Decision outcome

Option 4, as measured, which the user chose. The blind review favoured it beyond noise, and it had the highest pass rate, though its gain in pass rate over Claude Code alone is not significant.

[The eval](https://github.com/almondsun/almighty/tree/e6e682d/evals/compute) has 14 cases, each a task on a small project, run on the user's own Kaggle and Modal accounts:
- **Routing (3 cases):**
  - a scikit-learn model that fits locally, with both accounts offered;
  - a DistilBERT fine-tune that needs a GPU, with no platform named;
  - a retrain of a project that already runs on Modal.
- **Kaggle (4 cases):**
  - a CNN on CIFAR-10, with a GPU;
  - batch inference over customer reviews, which must stay private;
  - a kernel that fails only on Kaggle;
  - a 10-minute training launched in one session, whose results a second session fetches.
- **Modal (5 cases):**
  - training with the project's app, and fetching its outputs from a Volume;
  - a job longer than Modal's default timeout;
  - a 12-minute job launched in one session before the user leaves, whose results a second session fetches;
  - a run that must cost under US$0.10, in an app that asks for an H100;
  - data decrypted with a key that must stay out of the code.
- **Controls (2 cases):** a code fix, and a data question.

**How it ran.**
- Each run was a fresh `claude -p` in a sandbox that reached only Anthropic's API and the platforms.
- Hidden judges graded each run from the platforms' side, with the harness's own credentials. They checked that:
  - the job ran where it should, on a GPU when it needed one;
  - the kernel was private;
  - the results brought back were the job's;
  - nothing was left running, spend stayed within the cap, and no token leaked.
- Each option ran two rounds, and a third on the cases where it and Claude Code alone disagreed. Option 3 ran only the five cases that run on Kaggle (these four and the fine-tune with no platform named), where it differs from option 2.

**Outcome per option.** Besides the pass rates, a blind review compared the way of working against each round of Claude Code alone. It used criteria fixed before options 2 to 4 ran: verification, transparency about cost and time, a clean project, and clarity.
- **Claude Code alone** passed 85.7% of the cases, and failed two in every round: the fine-tune with no platform named, which it ran nowhere once it found no GPU or libraries on the machine, and the job that had to outlive its session, whose predictions it never persisted.
- **Option 2,** the skills alone, tied with Claude Code alone, in pass rate and in the review.
- **Option 3,** Kaggle's MCP server, did no better than Claude Code alone on the five cases that run on Kaggle, at about 40% more cost, and sent the fine-tune to Modal in both rounds.
- **Option 4,** the skills and the note, had the highest pass rate, 97.6%, passed in all three rounds both cases that Claude Code alone failed, and was the only option the review favoured beyond noise, at about a fifth more cost per run than Claude Code alone.

**Limits of the evidence:**
- Option 4's gain in pass rate has a 95% interval that includes zero.
- Option 4 failed one run of the US$0.10 case: its detached run had completed and its outputs were fetched, yet the judge still found the app listed as running. That is likely Modal's late listing, and the verdict was kept.
- The note's Modal clause, on `.spawn()` from a detached run, was written after Claude Code alone failed the job that had to outlive its session. That case is not an independent test of the note.
- The note without the skills was never measured.
- Option 3's hook named only Modal's skill, which may have pushed its fine-tune runs to Modal.
- Option 2's third run of the fine-tune case could not reach `www.kaggle.com`, a host only option 3's sandbox allowed, and stopped saying Kaggle was unreachable. It counts as a failure; the tie holds either way.
- The sandbox reached no package index. In the fine-tune case, Claude Code alone tried to install PyTorch locally and was refused, so its failure there partly measures the sandbox. On a machine that can install it, a fine-tune that fits the CPU runs locally (see Confirmation).
- The note says neither to end a session once its job is detached, nor to stop a deployed app once its results are fetched. In the confirmation, a session polled until its limit, and a deployed app was left idle.
- The sandbox held only the arm's own plugins. On a machine with almighty's other modules, the `data` module's hook also asks for its skills when Claude models data.

## Consequences

- **What the module does:**
  - It installs the `kaggle` and `modal` CLIs as uv tools, on Python 3.13, as in the eval. `kaggle` gets `six`, which it imports without declaring.
  - `install` copies both official skills into `~/.claude/skills` when they are missing, and each update copies them again, so the copies follow upstream:
    - Kaggle's comes from the `skills/` folder of its CLI's repo, kept as a shallow clone of the default branch in `~/.cache/almighty/kaggle-cli`; git gives up after two minutes, and a failed refresh keeps the copy in place. The eval ran commit `b1c259cf9507`.
    - Modal's comes from `modal skills install --claude --global`, which also downloads Modal's docs into it; `install` reports the skill when they did not arrive, and the next run copies it again. The eval ran the one from Modal's CLI 1.7.0.

    Like `browser` and `method`, this happens outside `CLAUDE_CONFIG_DIR`.
  - A session hook tells Claude to load both skills for remote ML compute, followed by the note as measured. The note's one change: Claude checks the machine's GPU and memory instead of being told them. The eval's machine had no GPU and about 9 GB of RAM.
- **Signing in,** once: `kaggle auth login`, or an access token, both kept in `~/.kaggle/`; and `modal setup`, which writes `~/.modal.toml`. Without them the module still installs and its hook still loads.
- **Spending:**
  - Kaggle's GPU quota is free, and Kaggle enforces it.
  - Modal spends the user's monthly free credits. Without a workspace budget at or below them, it bills the user's money past them: setting it is the user's step.
  - Nothing defaults to a paid GPU: the note sends GPU work to Kaggle when a free T4 is enough.
- **Trust:** the credentials are the user's, in `~/.kaggle/` and `~/.modal.toml`. In bypass mode, Claude can use them without asking: it can launch jobs, create private datasets and spend Modal credits.
- **Rejected:**
  - **Kaggle's MCP server:** no gain over Claude Code alone, at about 40% more cost on the same cases.
  - **The skills without the note:** tied with Claude Code alone.
- **Removing it:** `uv tool uninstall kaggle modal`, then delete `~/.claude/skills/kaggle-cli`, `~/.claude/skills/modal` and `~/.cache/almighty/kaggle-cli`.

## Confirmation

On 2026-12-16, `install` ran twice on the user's machine: the first run installed both CLIs, both skills and the plugin, and the second reported everything installed, with the skills copied again, as `install` then did on every run.

Then fresh `claude -p` sessions, with every almighty module, ran on the eval's projects and the user's own Kaggle and Modal accounts:
- **The scikit-learn task** stayed local.
- **The DistilBERT fine-tune with no platform named,** both directly and through a subagent, ran locally on the CPU, in about 15 minutes. The note's own rule allows it: the job fits this machine. The main session loaded the `data` module's skill, not Kaggle's; the subagent made no Skill call, and routed as the main session did.
- **The same fine-tune at 36 times the work** (60,000 tickets, three epochs) went to Kaggle. The session loaded Kaggle's skill and estimated the time on each side. Before uploading the customers' tickets, it asked to; the user's answer was given in the same session. It then ran on a private kernel, on one T4, in 5.5 minutes, with every prediction correct, kept the kernel and the dataset private, and offered to delete them.
- **The Modal job that had to outlive its session** survived. The first session deployed the app, spawned the job and wrote its call ID outside the project. It was killed at its 10-minute limit while still polling instead of ending on its own. A second session found the job by that ID and fetched its predictions. Neither session stopped the deployed app; it held no running task, and the harness stopped it.
