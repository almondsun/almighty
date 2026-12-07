# Design: `web` and `library`, measured

## Context

**Goal:** Claude is the best it can be at finding things on the internet, reading them and researching across sources, in any topic the user works on (university, Colombian data, technical docs, shopping), and at using the current API of the libraries it codes against.

`web` and `library` predate [the method](../../method.md). They rested on third-party benchmarks, and `web` did not route: in a real report session Claude searched 7 times with native `WebSearch` and never used Exa. Across the 89 transcripts on the machine:

| Tool | Calls |
|---|---|
| WebFetch | 158 |
| WebSearch | 85 |
| Exa search | 54 |
| Trafilatura | 43 |
| Exa fetch | 13 |
| Context7 | 12 |
| `web` skill | 5 |

This round runs both modules through the method: a bake-off of several hundred `claude -p` sessions on the user's own kind of questions (2026-12-05 to 2026-12-07), then the user's decisions.

## How it was measured

- **Harness.** Claude Code 2.1.337, `claude-opus-5-5`, effort high.
  - Every session ran `-p --restricted` (no user settings) in `dontAsk`, with an explicit tool list.
  - Every session asserted its `init` tool set; a session whose set differed did not count.
  - The library tasks ran with project settings and Claude Code's sandbox, with `Read` denied on secrets and on the answer keys.
  - Sessions cut by a rate or usage limit were rerun, not scored.
- **Scoring.**
  - Answer keys were built from primary sources without the tools under test and reviewed by a separate Fable agent. They were revised twice after the runs (see Deviations).
  - Facts are matched by regular expression; only core facts count.
  - Errors were judged by a blind reviewer with the condition hidden.
- **Pre-registered rule.** Questions are paired against native, and native runs 3 times to measure its own noise. A tool wins only if:
  - its fact gain is larger than native's noise;
  - it is worse in no area;
  - it asserts no more errors;
  - it does not cost much more.

  Otherwise native stays.
- **Test sets** (approved by the user):
  - S, search: 24 questions, half in Spanish.
  - SH, hard search: 12 questions (fresh, Colombian, inside documents, multi-hop, long tail).
  - E, reading: 15 real pages, including a DANE PDF, MercadoLibre, a forum and a page over 100,000 characters.
  - L2, libraries: 6 post-cutoff library tasks; 6 more were pruned because Opus already knew them.
  - R, research: 3 briefs.

## Facts measured

### Search

| Condition | S facts /58 | SH facts /37 | Answers with an error (S) | $ per question (S) | s per question (S) |
|---|---|---|---|---|---|
| No tools | 10 | 1 | – | 0.17 | 44 |
| Native ×3 | 56.7 | 36.0 | 6/72 | 0.09 | 29 |
| Exa | 58 | 35 | 2/24 | 0.09 | 13 |
| Keenable | 58 | 36 | 0/24 | 0.10 | 16 |
| Parallel | 57 | – | 3/24 | 0.14 | 13 |
| You.com | 54 | – | 2/24 | 0.21 | 15 |

- Under the rule this is a tie: no tool's gain is larger than native's noise.
- Exa is 2 to 3 times faster than native (S: 13 s against 29 s; SH: 14 s against 42 s) at about the same cost.

### Reading

E: 15 pages, 90 facts.

| Reader | Facts | PDF facts | $ per page | s per page |
|---|---|---|---|---|
| Parallel `web_fetch` | 86 | 6/6 | 0.14 | 17 |
| Exa `web_fetch_exa` | 80 (cuts long pages) | 6/6 | 0.09 | 14 |
| defuddle | 76 | 0 | 0.08 | 14 |
| Native WebFetch | 72 | 0 | 0.08 | 24 |
| Trafilatura | 70 | 0 | 0.07 | 15 |

- WebFetch cannot read PDFs or XLSX: it gets the raw bytes. On SH, native reached the facts inside DANE bulletins and annexes only through press articles that quoted them.
- Trafilatura, the module's current reader, scored below WebFetch.
- Without Claude in the loop the order was Jina 85, defuddle 77, Trafilatura 71, Playwright plus Trafilatura 63 and Readability 55.

### Libraries

L2: 6 tasks ×3 runs.

| Condition | Passed |
|---|---|
| No tools | 0/18 |
| Local (Bash, reading the installed package) | 17/18 |
| Local plus web | 18/18 |
| Local plus Context7 | 18/18 |
| Local plus DeepWiki | 17/18 |

In 72 runs with tools there were 0 web searches, 2 Context7 calls, 0 DeepWiki calls and 0 LSP calls: Claude reads `node_modules` and `site-packages`.

### Research

R1 and R2 are scored on facts; R3 against a blind 15-item rubric.

| Method | R1 /20 | R2 /19 | R3 /15 | Errors in R1 and R2 | $ per run | Minutes |
|---|---|---|---|---|---|---|
| Direct, native | 15, 14 | 19, 19 | 11–12 | 2 in 5 | ~1.1 | 3.5–4.5 |
| Direct, Exa | 18 | 18 | 12.5 | 1 in 2 | ~1 | 2–2.5 |
| `/deep-research`, native | 13, 13 | 15, 17 | 10, 11 | 1 in 4 | 8–10 | 10 |
| `/deep-research`, Exa | 15 | 19 | 12 | 0 in 2 | 9–13 | 7 |

- The bundled `/deep-research` workflow starts only when the user types it.
- With Exa installed, Claude picks Exa's own `exa:search` skill over it.

### Routing

Experiment 6 ran the draft module with the user's real settings. It used 5 prompts, two variants (the skill alone, and the skill plus `permissions.deny` on `WebSearch` and `WebFetch`) and 3 runs each.

| Prompt | `web` skill started | Tools used | Correct |
|---|---|---|---|
| A figure inside a DANE PDF | 6/6 | Exa and Parallel, 6/6 | 6/6 |
| A Word and PDF report on inflation | 6/6 (old skill: 1/3) | Exa and Parallel | – |
| The same question through a subagent | – | Skill variant: Parallel, one WebFetch. Deny variant: `curl` only. | Skill 3/3, deny 1/3 |
| A Python script for the TRM API | 1/6 | `curl`, then Exa or Parallel | 6/6 |
| A research brief | 2/6; the synced `deep-research` 4/6 (skill variant 3/3) | Direct: Exa and Parallel. `deep-research`'s subagents: Parallel `web_search`. | – |

- **The synced `anthropic-skills:deep-research` takes over research.**
  - It comes from the claude.ai account and Claude starts it on its own, before the `web` skill.
  - It cost $27–38 and 18–22 minutes per run (skill variant), against $1.3–5.5 and 2–6 minutes for the two runs that researched directly with Exa and Parallel.
  - Its quality was not measured.
- **Parallel's server instructions** say "Use web_search first for most factual, current-information, research … questions". That is why subagents, which do not see the `web` skill, searched with Parallel instead of Exa.
- **The deny variant gained nothing.** Across all 30 runs native `WebSearch` was never called. `WebFetch` was called 4 times, all inside subagents (2 of them under `deep-research`). In the deny variant 2 of the 3 subagents gave up, but that is confounded: every subagent tried `curl` first, and the bake-off's sandbox blocks it; the real machine has no sandbox.
- No run used `exa:search`, `exa:exa-agent` or `agent_run`. Outside `deep-research`, Parallel `web_search` was called once (the code prompt).
- Two sessions were cut by the usage limit after they had routed. Their routing is kept; they were not rerun.

**Confirmation with the chosen settings** (the synced `deep-research` off, Parallel's `web_search` and `send_feedback` denied; 2026-12-07):

| Prompt | Result |
|---|---|
| Research brief ×3 | `web` skill 3/3; 11–14 Exa searches and 3–7 Parallel reads each; no `deep-research`, no Exa skill, no `WebSearch`. $4.9–5.5 and 6–7 minutes per run. |
| Subagent question ×3 | 3/3 correct. Each subagent tried `curl`, then used `WebFetch`, once also Parallel. |

The `init` offered only `mcp__plugin_web_parallel__web_fetch` from Parallel, and the bundled `deep-research`, which only the user can start, but not the synced one.

### Parallel's server

- `https://search.parallel.ai/mcp`, over HTTP, with no account and no key. It connected in every session.
- It offers `web_search`, `web_fetch` and `send_feedback`.
- Its instructions (read 2026-12-07) ask Claude:
  - to use `web_search` first;
  - to offer `send_feedback` when a tool fails, sending only if the user agrees.

  Nothing else in them steers Claude.
- Use is subject to Parallel's customer terms and privacy policy. Parallel sees every URL Claude reads through it.

## Deviations from the approved plan

- **Keys changed after the runs.** v1 → v2 fixed regular expressions that missed correct answers, which raised every condition and removed a bias against concise answers. v3 updated U6 after the 2027 fees were published, which favoured the tools that found them. E's ranking did not change under v2.
- **S had no fixed reader.** Each search tool read pages with its own fetch.
- **The planned half-and-half confirmation on S** was replaced by the hard set SH, by the user's decision, because S saturated.
- **E ran once**, with no error review. **R ran 1–2 times per cell.**
- **Some R reports began with notes on their tools**, which leaks the condition to the blind reviewer.
- **Exa failed to connect at start** in 3 sessions (T6, U2, HU3). They were rerun.
- **The synced `deep-research` was not in R,** because `--restricted` does not load synced skills. It showed up only in experiment 6.
- **Two experiment 6 sessions were cut** by the usage limit after they had routed.

## User decisions (2026-12-07, with the tables above)

1. **Search: keep Exa**, for its speed. Under the rule it ties with native, and a tie would keep native; the user weighed that.
2. **Reading: add Parallel `web_fetch`**, as a keyless MCP server declared by the `web` plugin.
3. **Libraries: leave `library` and Context7 as they are.**
4. **Turn off the synced `deep-research`** with `skillOverrides`, for its cost and time. This reverses the documents spec, which kept it on.

## Approaches

| # | Approach | Outcome |
|---|---|---|
| 1 | Exa to search, Parallel to read, the synced `deep-research` off, Parallel's search denied, a rewritten skill | **Chosen** |
| 2 | Native search and reading, as the rule's tie-break says | Rejected by the user: Exa is 2 to 3 times faster; native cannot read PDFs |
| 3 | Deny `WebSearch` and `WebFetch` so Claude must use the module | Rejected: no routing gain, and it removes the fallback |
| 4 | Keenable or You.com for search | Rejected: Keenable ties and is slower; You.com finds fewer facts and costs more |
| 5 | Keep Trafilatura, or add defuddle or Jina, for reading | Rejected: Trafilatura and defuddle score below Parallel inside Claude; Jina was not run inside Claude and is very verbose (92k characters where the others give 4k) |
| 6 | Replace Context7 with DeepWiki, or drop it | Not taken: the user keeps `library` unchanged; neither tool was used in L2 |

## Design

### 1. Module `modules/web/`

- **`.claude-plugin/plugin.json`:**
  ```json
  {
    "name": "web",
    "description": "Web search and reading: Exa to search, Parallel to read pages, PDFs and spreadsheets",
    "mcpServers": { "parallel": { "type": "http", "url": "https://search.parallel.ai/mcp" } }
  }
  ```
  No headers and no key. Its tools are `mcp__plugin_web_parallel__*`.
- **`plugins`:** unchanged (`exa anthropics/claude-plugins-official`).
- **`uv-tools`:** removed. Trafilatura leaves the module.
- **`skills/web/SKILL.md`:** rewritten from the draft that experiment 6 tested.
  - The description fires on any task that needs the internet, including a step of a bigger job.
  - A tool table: Exa `web_search_exa` to search; Parallel `web_fetch` to read pages, PDFs and XLSX; WebSearch and WebFetch as the fallback.
  - The measured reasons.
  - Research done directly: parallel Exa searches, primary sources read with Parallel, a second source for each key figure. Not `exa:search`, `exa:exa-agent` or `agent_run`; `/deep-research` only when the user types it.
  - Subagents must be told to use Exa and Parallel.
  - What to do when a tool is missing or fails.
  - `playwright-cli` leaves the guidance: Omarchy installs it, and in the bake-off headless Playwright met captchas and failed two shops, scoring 63/90 with Trafilatura.

### 2. `claude/settings.json`

- **`skillOverrides`:** `"anthropic-skills:deep-research": "off"`, next to the five Office ones.
- **`permissions.deny`:** `mcp__plugin_web_parallel__web_search` and `mcp__plugin_web_parallel__send_feedback`.
  - This is my call: it enforces decision 1 against Parallel's own instructions, and keeps reports to Parallel out.
  - Deny rules hold in bypass mode. Checked: with them, only `mcp__plugin_web_parallel__web_fetch` reaches the session.
  - `install` merges with jq's `*`, which replaces arrays: a user's own `permissions.deny` would be lost. `install` changes to append almighty's permission rules to the user's (`allow`, `ask` and `deny`), without duplicates.

### 3. `library`

Unchanged. Its spec gets a results section with the L2 numbers.

### 4. Documentation

- **README:**
  - the `web` bullet: Exa and Parallel, with Parallel's privacy note;
  - the settings bullets: the synced `deep-research` off, and the two deny rules.
- **The research catalog** (`docs/research/2026-12-04-state-of-the-art.md`):
  - the Web row and the deep-research claim become the tested result;
  - `web` and `library` are marked as having gone through the method.
- **Earlier specs:** `2026-12-04-modules-and-web-design.md` and `2026-12-05-documents-design.md` get a dated note pointing here for what changed: Trafilatura out, and the synced `deep-research` off.
- **`docs/method.md`:**
  - the general goal for every module;
  - step 3 gains the harness rules that made this bake-off trustworthy: no user settings, an explicit tool list, the `init` assertion, secrets denied, and limit-cut sessions rerun rather than scored;
  - step 5 gains the check that found the synced `deep-research`: run the routing prompts with the user's real settings.

## Out of scope

- **Removing Trafilatura from this machine.** `install` does not uninstall `uv` tools. In Phase 4, `uv tool uninstall trafilatura` runs once by hand, after asking the user.
- **Browser automation** (`playwright-cli`). It is a catalog row of its own.
- **Exa's own skills** (`exa:search`, `exa:exa-agent`). They are plugin skills, which `skillOverrides` does not reach. The `web` skill steers away from them; with `deep-research` off, research picked none of them in the confirmation run.

## Tests

- **`tests/test-manifests`:**
  - `web`'s `mcpServers.parallel` is `type` `http` at `https://search.parallel.ai/mcp`, with no `headers`, and it is the only server;
  - `modules/web/uv-tools` does not exist;
  - `skillOverrides["anthropic-skills:deep-research"] == "off"` (the old check that it is not overridden is inverted);
  - `permissions.deny` holds both Parallel rules and not `WebSearch` or `WebFetch`;
  - the skill names `web_search_exa`, `web_fetch`, `WebSearch` and `WebFetch`, covers a missing tool and subagents, and names neither `trafilatura` nor `playwright-cli`.
- **`tests/test-install`:**
  - Trafilatura is no longer expected from `web`. The `edge` fixture still installs it as its sample `uv` tool, so it is reported once, not twice.
  - The merged settings carry the new override and the deny rules.
  - A user's own `permissions.deny` rule survives the merge, and a second `install` does not duplicate almighty's rules.

## Verification on the real machine

1. **Install.**
   - `web@almighty` is enabled.
   - `~/.claude/settings.json` has the override and both deny rules.
   - Trafilatura is uninstalled by hand, after asking.
2. **Fresh `claude -p` sessions with the real settings:**
   - the `init` shows `mcp__plugin_web_parallel__web_fetch`, not Parallel's `web_search` or `send_feedback`, and no `anthropic-skills:deep-research`;
   - a DANE PDF question is answered through Exa and Parallel;
   - the Word and PDF report starts the `web` skill;
   - a subagent question is answered, and any web tool it uses is Exa, Parallel or the fallback;
   - a research brief is done directly, with Exa and Parallel, at a cost near direct research.
3. **Idempotence.** A second `install` changes nothing; `test-manifests`, `test-shellcheck` and `test-install` print `OK`.
4. **Cleanup.** The bake-off directory, `uv` caches from `uv run --with`, Playwright profiles and the scratchpad.

## Results on the real machine (2026-12-07)

1. **`install`.**
   - Exit 0.
   - `~/.claude/settings.json` gained only the two deny rules, appended next to `defaultMode`, and the `deep-research` override.
   - `web@almighty` is enabled.
   - `uv tool uninstall trafilatura` ran by hand, with the user's go-ahead.
2. **A fresh session** offers from Parallel only `mcp__plugin_web_parallel__web_fetch`. The skills include `web:web` and the bundled `deep-research`, without the synced one. `exa`, `parallel` and `context7` are connected.
3. **Functional checks** (`claude -p`, the user's real settings, bypass mode):

   | Prompt | Route | Result | $ | Time |
   |---|---|---|---|---|
   | DANE IPP PDF | `web:web` → Exa → Parallel `web_fetch` | −0.46 % monthly, 5.30 % annual: correct | 0.35 | 19 s |
   | Word and PDF report | `documents`, then `web:web`; 6 Exa searches, 2 Parallel reads | A 3-page `.docx` and `.pdf` | 2.39 | 4 min |
   | Subagent question | The subagent read nodejs.org's index with `curl` (no sandbox here) | v26.14.0, 30 November 2026: correct | 0.32 | 19 s |
   | Research brief | `web:web`; 14 Exa searches, 2 Parallel reads, 1 Exa read; no `deep-research` | A sourced Markdown report | 3.22 | 4 min |

   No session called `WebSearch`, `WebFetch` or Parallel's search.
4. **Idempotence.**
   - A second `install` left the settings byte-identical and reported only `already installed` / `Already active`.
   - `test-manifests`, `test-shellcheck` and `test-install` print `OK`.
5. **Defects found and fixed before the merge:**
   - `install`'s merge would have replaced a user's permission rules, and the `settings.expected` comparison in `test-install` read the JSON as a glob pattern.
   - The review found a stale marketplace description, non-list permission values that would abort `install`, and claims in the skill and docs that went beyond the measurements.
