# State of the art: capabilities for Claude Code on Omarchy (2026-12-04)

This document summarizes two research efforts done with the `deep-research` skill. Stars were counted with `gh api` and packages were checked with `pacman -Si` and the AUR on the date indicated.

The question was the same for each capability: **what is the best upstream tool that has proven to boost Claude Code at it**. Popularity counts as a signal; evidence, as the filter. The native option competes too: if it is clearly better, the capability needs no module.

**Constraints:**
- zero cost apart from the Claude subscription;
- local first, although free cloud services are accepted;
- reference machine: Ryzen 3 5300U, 10 GB of RAM and integrated AMD graphics, no CUDA.

## Method, context, memory and code

- **Method frameworks:**
  - No independent test shows that Superpowers, ECC, Spec Kit, GSD or BMAD write better code than Claude Code alone ([Wider Group](https://wider-group.com/blog/which-claude-code-framework)).
  - In head-to-head comparisons, Superpowers was the cheapest and fastest:
    - in one test, 40 s and $0.33 versus 217 s for BMAD and 473 s for Spec Kit;
    - in another, GSD spent about 6 times more tokens ([chaseai.io](https://chaseai.io/blog/gsd-vs-superpowers-vs-claude-code)).
  - Superpowers is 15 skills and a hook that adds about 800 tokens at session start.
  - Two frameworks should not be stacked.
- **Orchestration:**
  - ruflo (claude-flow) reported an 84.8% SWE-bench score that is not reproducible ([issue #600](https://github.com/ruvnet/ruflo/issues/600)) and had a CVSS 10 security flaw.
  - `ralph-loop` is an official plugin.
- **Context efficiency:**
  - RTK (89k stars) compresses command output; one user measured −74.6% ([repo](https://github.com/rtk-ai/rtk)).
  - context-mode (35k) keeps it out of the context.
  - The best-documented levers are native ones, such as tool search ([survey](https://docs.jaan.to/docs/research/token-optimization-free-local-open-source-tools/)).
  - Reducing output does not guarantee a lower bill ([arXiv 2607.12161](https://arxiv.org/pdf/2607.12161)).
- **Memory:**
  - Native memory (`CLAUDE.md` + automatic memory) is free and local.
  - claude-mem (122k stars) eats into the quota and has had incidents; in one, 641 processes were launched in 5 minutes ([ddewhurst](https://ddewhurst.com/blog/claude-mem-vs-auto-memory/)).
- **Code:**
  - The official LSP plugins give diagnostics after every edit ([docs](https://code.claude.com/docs/en/plugins/code-intelligence)).
  - Serena and codegraph have contradictory evidence ([dev.to](https://dev.to/mkarytka/62-fewer-tokens-not-in-my-code-reviewer-testing-codegraph-three-ways-pg7)).
- **Library documentation:** Context7 is in the official marketplace; its free plan is 1,000 calls per month ([plans](https://context7.com/plans)).

## Web, browser and research

- **Search:**
  - Exa ranked first on [OpenBenchmarks](https://openbenchmarks.com/web-search-for-coding-agents/best-web-search-mcp-for-claude-code) (83.0).
  - On the [Vals Web Search Index](https://vals.ai/benchmarks/web_search) it beats native search: 48.45 versus 46.94 with Fable 5.
  - The research claimed its hosted MCP works without a key; with a free key it gives $10 of credit per month ([pricing](https://exa.ai/pricing)). In Claude Code the plugin needs a sign-in with a free Exa account (checked 2026-12-04).
  - Native search returns only titles and URLs.
- **Page text extraction** ([robertz.co](https://robertz.co/knowledge/computer-science/ai-llm-engineering/web-scraper-extraction-quality/)):

  | Extractor | F1 |
  |---|---|
  | Trafilatura | 0.955 |
  | Crawl4AI | 0.790 |
  | Firecrawl | 0.785 |

- **Deep research:** Claude Code scored 0.775 versus 0.584 for Exa Agent ([AIMultiple](https://aimultiple.com/ai-deep-research)). Here Claude Code wins, with the `deep-research` skill. That skill is not built into Claude Code: it comes synced from the claude.ai account, and with the sync off Claude does not start it.
  - **Tested 2026-12-07** ([spec](../superpowers/specs/2026-12-07-web-library-design.md)): researching directly with Exa scored as well as the bundled `/deep-research` at about an eighth of the cost, and the synced skill cost $27–38 a run against $1.3–5.5 for direct research with Exa and Parallel. The synced skill is now off.
- **Browser:**
  - The tools tie on reliability ([web-agent-bench](https://github.com/nsosio/web-agent-bench)).
  - `playwright-cli` spends 4 to 10 times fewer tokens than Playwright MCP ([Better Stack](https://betterstack.com/community/guides/ai/playwright-cli-vs-mcp-browser/)) and already ships in the Omarchy repo.
  - Claude in Chrome is useful for sites with a signed-in session ([docs](https://code.claude.com/docs/en/chrome)).

## Content and multimedia

- **Documents:** superseded by functional tests on the user's own files (`docs/superpowers/specs/2026-12-05-documents-design.md`).
  - Reading: native `Read` is the reference, handwriting included. MinerU 4 (`basic`, on CPU) got 32 of 39 facts, Docling 24 and markitdown 10.
  - Office: Anthropic's official skills.
- **Document generation:** the same tests chose full TeX Live (it compiled 24 of 24 of the user's projects, Tectonic 20), with Typst and pandoc beside it. Typst is a different job, not a replacement.
- **Data and diagrams:**
  - duckdb-skills ([DuckDB](https://duckdb.org/2026/09/16/duckdb-skills.html)) and marimo pair ([marimo](https://marimo.io/pair)) are official to each project.
  - The same goes for `drawio-mcp` ([jgraph](https://github.com/jgraph/drawio-mcp)).
- **Images:**
  - Nano Banana no longer has a free plan ([AI Studio](https://aistudio.google.com/docs/pricing)).
  - Cloudflare Workers AI gives 10,000 neurons per day, about 60-230 images with flux-schnell ([pricing](https://developers.cloudflare.com/workers-ai/platform/pricing/)).
  - Locally, the integrated AMD graphics fail.
- **Video:** Remotion was faster and HyperFrames gave better quality, in a single test ([iart.ai](https://www.iart.ai/blog/hyperframes-vs-remotion)).
- **Voice:**
  - Parakeet has a WER of 6.32 versus 7.44 for Whisper large-v3 and is much faster ([arXiv](https://arxiv.org/html/2510.06961v2)). Voxtype, which already ships with Omarchy, supports it.
  - Kokoro-82M is the best voice that runs on CPU.

## System, automation and engineering

- **Security:**
  - In bypass mode, a command that fails inside the sandbox is retried outside without asking ([sandboxing](https://code.claude.com/docs/en/sandboxing.md)).
  - The documentation recommends bypass only in isolated environments ([permission modes](https://code.claude.com/docs/en/permission-modes.md)).
  - The sandbox reduces permission prompts by 84% ([Anthropic](https://www.anthropic.com/engineering/claude-code-sandboxing)).
- **Remote control and task scheduling:**
  - Remote Control and push notifications are native ([docs](https://code.claude.com/docs/en/remote-control.md)).
  - So are `/loop`, Monitor and cloud scheduled tasks.
- **Usage:** ccusage (20k stars, in the AUR) and ccstatusline.
- **Desktop:**
  - There is no official computer use on Linux.
  - Agents that click through the interface perform poorly: 6 of 25 KiCad tasks ([cua.ai](https://cua.ai/blog/inside-linux-computer-use)).
  - Each application's command line is preferable.
- **Reverse engineering:** Ghidra 12.2 is in `extra`, with pyghidra-mcp to use it headless and GhidraMCP for the graphical interface.
- **Engineering:** `kicad-cli` (ERC and DRC in JSON), ngspice, PlatformIO, OpenOCD and `python-control` work from the command line. KiCAD-MCP-Server is optional.
- **Local models:** there is no evidence that they help Claude Code. On the reference machine, 2 to 4B models run at about 30 tokens/s ([dev.to](https://dev.to/gde/gemma-4-e2b-on-a-laptops-integrated-radeon-gpu-with-llamacpp-vulkan-and-a-speculative-drafter-nif)).

## Resulting catalog

**This catalog is a list of hypotheses.** Its evidence is documentary: benchmarks and docs. The Documents row first read "Docling + Office skills + Typst/pandoc". Tests on the user's own files replaced Docling with MinerU plus native `Read`, and Typst as the main engine with full TeX Live, with Typst kept beside it; the row now shows that tested result. From now on every row goes through [the method](../method.md) before it becomes a module. Of the modules built so far, `documents`, `web` and `library` did; `code` predates it and rests on documentary and technical evidence. For `web`, tests replaced Trafilatura with Parallel's reader and kept Exa.

| Group | Capabilities |
|---|---|
| **Default** | Method (superpowers); Web (Exa + Parallel); Browser (`playwright-cli`); Documents (MinerU + native Read + Office skills + TeX Live/Typst/pandoc); Data (duckdb-skills + marimo pair); Diagrams (drawio-mcp + mermaid-cli); Code (LSP); Library (Context7); Context (RTK, on trial); Voice (Voxtype/Parakeet + Kokoro); Usage (ccusage + ccstatusline); Engineering (`kicad-cli`, ngspice, PlatformIO, OpenOCD, `python-control`, Octave) |
| **On demand** | Video, slides, advanced web design, images (Cloudflare), reverse engineering, KiCAD-MCP, Ollama, CLI-Anything |
| **Native is enough** | Memory, task scheduling, remote control; deep research is done directly with the Web module (the synced skill is off; the bundled `/deep-research` stays for when the user types it) |
| **Discarded** | claude-mem, ruflo, ECC/GSD/BMAD/spec-kit, markitdown (installed only as a dependency of the xlsx skill), Firecrawl/Crawl4AI, Brave, Nano Banana, Hyprland MCP, DesktopCommander |
