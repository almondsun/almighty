# The working-method eval

Compares ways of working with Claude Code, from Claude Code alone to full frameworks, on realistic requests ([decision](../../docs/decisions/0009-bmad.md)). `claude plugin eval` cannot express effort, plan mode or a conversation over several turns, so this eval has its own harness.

Each run happens in a throwaway home under `$ALMIGHTY_EVAL` (default `~/.cache/almighty-eval`), with Claude Code's sandbox on. The token is read from `$ALMIGHTY_EVAL_TOKEN` (default `~/.config/almighty-eval/token`). The sandbox covers Bash only: plugin hooks and MCP servers run outside it. The harness needs `jq`, `bwrap`, `npx`, `pandoc`, `pdftotext` and `soffice`.

- `prepare`: fetches each framework at its pinned release and sets it up inside bubblewrap.
- `run <arm> <case> [n]`: one run. `ALMIGHTY_EVAL_CAP` caps the dollars per turn (default 6; `shop` used 15). A simulated user who knows the case's brief answers the agent, and reveals only what it is asked. Arms: A, Claude Code alone; B, at `xhigh` effort; C, the short method in `arms/method`; D, superpowers; E, ECC; F, the BMad Method; G, oh-my-claudecode.
- `grade [run ...]`: the case's hidden check, artifact counts, and a blind judge's score.
- `summarize [case ...]`: each arm against A, with 95% intervals.
- `blind [case]` and `review`: a blind review of every run of a case by Fable 5.2. The key from anonymous folder to run stays outside the bundle.

The judge and the reviewer see the entry commands and the frameworks' names redacted, though a framework can still show through its own style; the operator sees only a copy of the program.

The cases are `shop`, an extreme request in two phases and the only one that told the arms apart; and `notes` and `recur`, everyday work in plan mode under a project's conventions. Seven more ran and were dropped, since they barely told the arms apart: they are in git history. Each case has:
- `case.json`, with its phases, prompts and plan mode;
- `fixture/`, the user's folder;
- `brief.md`, what the user really wants;
- `rubric.md`, for the judge;
- `check`;
- often `hidden/` files the agent never sees.

`shop` is checked by a blind operator (`acceptance.py`), which uses the delivered program as its owner would. The operator reports what the program shows. `hidden/expected.py` computes the expected values, and the comparison is deterministic.
