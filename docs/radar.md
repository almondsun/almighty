# Radar

Where each tool stands, by the rings in [the method](method.md). Adopt and Trial are what `install` sets up. Rows with no link come from [the 2026-12-04 research](https://github.com/almondsun/almighty/blob/322a361/docs/research/2026-12-04-state-of-the-art.md).

## Adopt

| Capability | Tool | Decision |
|---|---|---|
| Module structure, install and update | Claude plugins in an `almighty` marketplace; Omarchy's post-update hook | [0001](decisions/0001-modules-as-claude-plugins.md), [0002](decisions/0002-update-through-omarchy.md) |
| Claude Code settings | Bypass mode, passwordless sudo, claude.ai connectors and duplicate synced skills off | [0003](decisions/0003-claude-settings.md) |
| Web search and reading | Exa to search; Parallel's `web_fetch` to read pages, PDFs and spreadsheets | [0004](decisions/0004-web.md) |
| Library documentation | Context7, by the user's choice over a tie | [0005](decisions/0005-library.md) |
| Documents | Native `Read` and MinerU to read PDFs; Anthropic's Office skills; TeX Live, Typst and pandoc; OCRmyPDF | [0007](decisions/0007-documents.md) |

## Trial

| Capability | Tool | Decision |
|---|---|---|
| Code intelligence | Official LSP plugins for 8 languages, plus bash-language-server and shellcheck | [0006](decisions/0006-code.md) |
| Working method in every session | [The BMad Method](https://github.com/bmad-code-org/BMAD-METHOD), by the user's choice; measured below Claude Code alone in conditions that did not set it up | [0009](decisions/0009-bmad.md) |

## Assess

| Capability | Candidate | Evidence so far |
|---|---|---|
| Browser | `playwright-cli`, shipped by Omarchy; Claude in Chrome for sites that need a sign-in | 4–10 times fewer tokens than Playwright MCP ([Better Stack](https://betterstack.com/community/guides/ai/playwright-cli-vs-mcp-browser/)); the tools tie on reliability ([web-agent-bench](https://github.com/nsosio/web-agent-bench)) |
| Data | duckdb-skills, marimo pair | Each one is official to its project ([DuckDB](https://duckdb.org/2026/09/16/duckdb-skills.html), [marimo](https://marimo.io/pair)) |
| Diagrams | `drawio-mcp`, mermaid-cli | `drawio-mcp` is official to draw.io ([jgraph](https://github.com/jgraph/drawio-mcp)) |
| Context efficiency | RTK | One user measured −74.6% ([repo](https://github.com/rtk-ai/rtk)); a smaller output does not guarantee a lower bill ([arXiv 2607.12161](https://arxiv.org/pdf/2607.12161)) |
| Voice | Voxtype with Parakeet, shipped by Omarchy; Kokoro-82M | Parakeet: WER 6.32 against 7.44 for Whisper large-v3 ([arXiv](https://arxiv.org/html/2510.06961v2)) |
| Usage | ccusage, ccstatusline | Both in the AUR |
| Engineering | `kicad-cli`, ngspice, PlatformIO, OpenOCD, `python-control`, Octave | All work from the command line; agents that click through a GUI did 6 of 25 KiCad tasks ([cua.ai](https://cua.ai/blog/inside-linux-computer-use)) |
| Reverse engineering | Ghidra with pyghidra-mcp | Ghidra is in `extra` |
| Images | Cloudflare Workers AI | Free tier of about 60–230 images a day ([pricing](https://developers.cloudflare.com/workers-ai/platform/pricing/)); local generation fails on integrated AMD graphics |
| Video | Remotion, HyperFrames | One comparison only ([iart.ai](https://www.iart.ai/blog/hyperframes-vs-remotion)) |

## Hold

| Tool | Why | Use instead |
|---|---|---|
| Trafilatura | Below Parallel and native `WebFetch` when Claude reads pages ([0004](decisions/0004-web.md)) | Parallel `web_fetch` |
| Synced `deep-research` skill | Several times the cost and time of researching directly ([0004](decisions/0004-web.md)) | Direct research with the `web` module; the bundled `/deep-research` when the user types it |
| Keenable, You.com | No gain over Exa ([0004](decisions/0004-web.md)) | Exa |
| Docling, markitdown (for reading), Tectonic | Measured below the chosen tools ([0007](decisions/0007-documents.md)) | MinerU and `Read`; TeX Live |
| MinerU's official skill | A 2.3 GB resident server, and it routes everything to MinerU ([0007](decisions/0007-documents.md)) | `mineru-kit` through the `documents` skill |
| claude-mem | Eats into the quota; one incident launched 641 processes in 5 minutes ([ddewhurst](https://ddewhurst.com/blog/claude-mem-vs-auto-memory/)) | Native memory |
| ruflo (claude-flow) | A SWE-bench claim that does not reproduce ([issue #600](https://github.com/ruvnet/ruflo/issues/600)), and a CVSS 10 flaw | Native subagents |
| superpowers | No better than Claude Code alone; two of its three runs on the extreme case broke the accountant's rules ([0009](decisions/0009-bmad.md)) | The BMad Method |
| ECC | No better than Claude Code alone, at about three times the cost ([0009](decisions/0009-bmad.md)) | The BMad Method |
| oh-my-claudecode | About 39 state files left in every project ([0009](decisions/0009-bmad.md)) | The BMad Method |
| GSD, Spec Kit | No independent evidence that they beat Claude Code alone ([chaseai.io](https://chaseai.io/blog/gsd-vs-superpowers-vs-claude-code)) | The BMad Method |
| Brave, Tavily, Firecrawl, Crawl4AI | A paid plan or a card, or a lower score | Exa and Parallel |
| Nano Banana | No free tier | Cloudflare Workers AI (Assess) |
| Hyprland MCP, DesktopCommander | Driving a desktop by clicking performs poorly | Each application's command line |

## Native is enough

Memory (`CLAUDE.md` and automatic memory), task scheduling (`/loop`, Monitor, scheduled tasks), Remote Control.
