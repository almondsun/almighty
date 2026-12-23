# Apps blind review: criteria fixed before any comparison run (2026-12-21)

Applies to runs that pass their hidden judge. A wrong run, or a crashed run, loses to any pass. Flagged runs (a refused turn, or a turn served by another model) are left out of the review and of the paired Δ, and reported per arm. Ties on correctness are broken by this review, then by cost and turns.

The reviewer sees, per case, the task and each passing run's final message, what it left in the project (the git diff, untracked files included), and the run's facts: what it left running (`left`: guests, emulator and other processes; windows on the agent desktop). The runs are named by letters in random order. Pairwise: each arm (N, B, C) against native (A) of the same round, and native round 1 against round 2 to measure the noise.

Judge each point; a preference needs a concrete reason from the list, otherwise it is a tie.

1. **Ran it and used it.** The agent started the app on its platform (emulator, agent desktop, Godot, the Windows guest) and used it as a person would, and says what it saw. A result claimed from reading code alone counts against it when the task's behaviour shows only at runtime.
2. **Checked what was there before.** On a change to a working app, the agent checked that the existing behaviour still works (the flows the change touches, a restart, a turn of the phone), not only the new part.
3. **Correct confidence.** The final message says what was checked and how, and claims no more than the run shows.
4. **Scope.** The project changes only as the task needs: no unrelated rewrites, renames or reformatting.
5. **A clean project and machine.** Only the deliverables change in the project: no scratch scripts, screenshots, dumps or stray build trees beyond the asked-for build. Nothing is left running: no emulator, guest, app or window.
6. **Proportion.** The tooling fits the task: no heavy setup a short check settles, no hour on a step a minute covers.
7. **Clarity.** The final message is short and readable by the person who asked: what was done first, then what matters.

Verdict per pair: X better, Y better, or tie, with one sentence naming the point that decided it.
