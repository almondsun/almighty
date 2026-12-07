# Design: `documents` module

> **Update 2026-12-07:** the synced `anthropic-skills:deep-research` is now turned off too: it cost far more than researching directly, so decision 1's reason for keeping it no longer holds. The sync itself stays on. See [the web and library design](2026-12-07-web-library-design.md).

## Context

**Goal:** Claude is the best it can be at anything with documents:
- reading PDFs: normal, scanned, long, with formulas, handwritten;
- writing and compiling LaTeX and Typst, with diagnostics while it writes;
- reading, creating and editing Word, Excel and PowerPoint files;
- converting between formats, OCR, and PDF manipulation.

Everything it needs is installed, "and more if that makes it more complete". There is one tool per job, chosen on documentary, technical and functional evidence. It is free and local.

**User decisions:**
1. **Office and PDF skills.** Anthropic's official `document-skills` plugin (marketplace `anthropics/skills`), with every dependency installed.
   - The claude.ai skill sync stays on: its `anthropic-skills:deep-research` is the one Claude starts on its own, and the `web` skill relies on it. The bundled `/deep-research` workflow starts only when the user types it.
   - The synced duplicates are turned off with `skillOverrides`: `anthropic-skills:docx`, `pdf`, `pptx`, `xlsx` and `docs`.
2. **Python.** The user removes the global mise Python (Omarchy's `omarchy-remove-dev-env python`), so `python` is the system one. The skills' Python libraries come from pacman and the AUR. This is a one-time step on this machine, not something `install` does.
3. **Reading.** An almighty skill says which tool to use for each job, like the `web` skill. MinerU runs as `mineru-kit parse`, with no server.
   - MinerU's official skill is not used. It needs a resident server (about 2.3 GB, with no idle stop), it tells Claude to prefer MinerU for everything, including handwriting where native reading is better, and it is distributed with `npx skills`, outside the plugin system.
4. **Scope.** Everything document-related that was removed on 2026-12-04, and more:
   - full TeX Live with every language, its documentation and biber;
   - Tesseract in every language;
   - CJK fonts and fonts metric-compatible with Office's.
5. **MinerU memory.** Processing window 4, chunks of 20 pages, and a 4 GB memory limit on each chunk.

## Facts checked

All measured on this machine with the user's own files, in a throwaway directory.

### Reading PDFs

The test set was 9 real PDFs (4 scans, one of them handwritten; 3 with formulas; 1 report; a 20-page book), with 39 facts taken from the page images.

| Tool | Facts | Notes |
|---|---|---|
| Native `Read` | all | The reference, handwriting included. About 1,500 image tokens per page; at most 20 pages per call. |
| MinerU 4.3 `basic` | 32/39 | Scans 18/24, handwriting 1/6; clean LaTeX formulas. About 9k tokens for the 20-page book against about 60k for native reading. |
| Docling | 24/39 | Formulas only in a mode that takes 1–5 min per page. |
| markitdown | 10/39 | Does not read scans. |
| OCRmyPDF | 11/24 on scans | A different job: it makes a PDF searchable. |

### MinerU memory

- **The process window drives peak memory.** The window is `MINERU_PROCESSING_WINDOW_SIZE`, default 64.
  - With the default it passed 4 GB on pages 1–64 of a 504-page book and was cut.
  - With 8 it peaked at 3.82 GB; with 4, at 3.54 GB.
  - On the dense pages 49–64: 4.04 / 3.39 / 3.21 / 2.99 GB with windows 16 / 8 / 4 / 2.
- **The peak also grows with the pages in one call:** 1.43 GB for 8 pages and 3.54 GB for 64, both with window 4.
- **`MINERU_MALLOC_TRIM=1` does not help:** 3.83 against 3.82 GB.
- **Window 4 keeps quality:** 32/39 again, and the 20-page book peaks at 2.69 GB instead of 3.67 GB.
- **The whole 504-page book, window 4, chunks of 20:** 26 calls, all exit 0, 504/504 pages. Typical peak 3.0–3.2 GB, highest 3.76 GB (pages 281–300). 35.6 min in total (4.2 s per page); the slowest chunk took 197 s.
- **`--tier basic` must be explicit.** For PDFs `mineru-kit` defaults to `standard`, which downloads a 1.2 GB GGUF VLM and is slower.
- **`-f zip`** writes `markdown.md` with images as files under `images/`. The plain markdown output inlines base64 images: 152 KB against 10 KB for the same 8 pages.
- **Device and models.** A fresh config calibrates and picks the CPU by itself. The basic models (about 0.8 GB) download to `~/.mineru/models` on first use.
- **Python.** MinerU needs Python `>=3.11,<3.15`; upstream installs it with `uv tool install --python 3.12 "mineru>=4.0,<5"`.
- **Licence:** "MinerU Open Source License", which is Apache 2.0 plus a separate commercial licence above 100M monthly users or USD 20M monthly revenue, and attribution when offering MinerU as an online service.

### LaTeX, Typst and conversion

- **27 of the user's LaTeX projects.** 3 cannot compile anywhere: their own figures or logo files are missing.

| Distribution | Compiled | Notes |
|---|---|---|
| TeX Live 2026, full | 24/24 | Three need the URW fonts in `gsfonts` (Nimbus). |
| Tectonic 0.17 | 20/24 | XeTeX only; a LuaTeX primitive, biber and the Nimbus fonts fail. Rejected. |

- **Typst 0.15.1** compiles a document with maths in 0.18 s. The user has no `.typ` files yet.
- **Language servers.** texlab and tinymist pass their diagnostics to Claude Code through inline `lspServers`, one edit late. `claude-plugins-official` has no LaTeX or Typst LSP plugin.
- **pandoc** runs the user's `generar.py` (HTML to LaTeX with a Lua filter, then XeLaTeX): 19/19 pages. Word to Markdown: pandoc and markitdown tie, tables and equations included. `soffice` turns a `.docx` into a PDF in 2.4 s.

### Office skills

| Setup | Result |
|---|---|
| Synced copies only | "Write me a report" (no format named) goes to the synced `docs` skill, which is meant for cloud documents. |
| Synced copies and the plugin, no overrides | Both are offered and Claude picks the synced `anthropic-skills:docx`. |
| Plugin plus the five overrides | The five synced skills disappear and `anthropic-skills:deep-research` stays. Checked with `--settings` and with a project `.claude/settings.json`. The report comes out as a local `.docx` and `.pdf`. Editing a `.pptx` (notes and a table), editing an `.xlsx` (62 formulas and a chart, original sheets intact) and tracked changes with a comment all work. |
| Sync off | Claude no longer starts `deep-research` for a research question. This is why the sync stays on. |

- **`skillOverrides` is undocumented for synced skills.** The docs say plugin skills are not affected; synced ones are, in Claude Code 2.1.337.

### Dependencies

- **Python, mandatory:**
  - from extra: defusedxml, lxml, openpyxl, pandas, Pillow, pypdf, reportlab;
  - from the AUR: python-pptx, pdf2image, and pdfplumber with its chain `python-pypdfium2` and `libpdfium` (built from source with gn, ninja and clang);
  - optional: pytesseract.
- **Python on PATH.** The skills call bare `python`. With a global mise Python first on `PATH`, pacman's libraries are invisible to them.
- **markitdown** is called only as a CLI, by the xlsx skill. It needs Python `<3.15` (onnxruntime), and the AUR package is stale.
- **npm.** The skills `require()` docx, pptxgenjs, react, react-dom, react-icons and sharp from scripts in any directory, and the pdf skill's reference uses pdf-lib and pdfjs-dist. No Arch packages exist for them.
  - `npm install -g` does not make `require()` find them.
  - Node searches `~/.node_modules` by itself: installed with `--global --prefix ~/.local` behind a `~/.node_modules` link, all 8 resolve from `/tmp`, and `pptx/scripts/apply_theme.js` runs.
  - ESM `import` finds none of them, whatever the path.
- **Command-line tools:** `soffice`, pandoc, poppler, qpdf, zip, ImageMagick, tesseract; pdftk is optional ("if available").
- **Fonts.** Calibri and Cambria fall back to Liberation, which is not metric-compatible; Carlito and Caladea are. Courier New resolves to JetBrainsMono through Omarchy's fontconfig.
- **The removed mise Python.** `~/.local/share/uv/tools/trafilatura` (the `web` module) runs on it and needs reinstalling once it is gone.

## Approaches

| # | Approach | Status |
|---|---|---|
| 1 | Plugin `document-skills` plus `skillOverrides` on the synced copies; an almighty routing skill; MinerU through `mineru-kit` | **Chosen by the user** |
| 2 | Synced skills only, turning off just `docs` | Rejected: pptx still points at slide artifacts, and the configuration would not come from almighty |
| 3 | Sync off, plugin only | Rejected: Claude loses `deep-research` |
| 4 | MinerU's official skill with its server | Rejected: 2.3 GB resident, and it routes everything to MinerU |
| 5 | Docling, or Tectonic | Rejected by the measurements above |

## Design

### 1. `install`: two list features and package batching

- **`uv-tools` lines take options.** A line is `<tool spec> [uv tool install options...]`.
  - `uv_add` splits the line into words and passes them to `uv tool install`.
  - `uv_has` takes the first word, strips extras and version (`markitdown[xlsx,xls]` gives `markitdown`, `mineru>=4.0,<5` gives `mineru`) and looks for that name in `uv tool list`.
- **New list `npm-packages`:** one Node library name per line, installed after `uv-tools`.
  - `npm_add` creates `~/.local/lib/node_modules`, links `~/.node_modules` to it if that path does not exist, and runs `npm install --global --prefix "$HOME/.local" -- <name>`.
  - `npm_has` checks for `~/.node_modules/<name>/package.json`. If `~/.node_modules` is something else the user owns, the check fails and the library is reported in `Failed:` rather than ignored.
  - No sudo, nothing under `/usr`, and it works in any program, not only in Claude Code.
- **Packages in one transaction.** For `packages` only, the missing items go to a single `omarchy pkg add a b c`. If that fails, they are tried one at a time, and the ones that still fail are recorded.
  - The module needs about 190 packages; one transaction each would also rerun the TeX hooks every time.
  - AUR stays one at a time, because its order matters (`libpdfium` before `python-pypdfium2`).
- **Builder's call:** the `<item>: already installed.` message keeps the whole line, as for the other lists.
- **Batch limit:** a package that cannot be installed in one transaction, for example one that conflicts with an installed alternative (`libreoffice-still`), makes every update fall back to one transaction per missing package. The failure is still reported by name.
- **AUR builds** run with `/usr/bin` first on `PATH`: their PKGBUILDs call bare `python`, which must be the system one.
- **A foreign `~/.node_modules`** (anything that is not the link to `~/.local/lib/node_modules`) is never written to: install says why, and reports each library in `Failed:`.

### 2. Module `modules/documents/`

- **`plugin.json`:**
  - name `documents`, no version;
  - `lspServers.texlab`: command `texlab`, `.tex` mapped to `latex` and `.bib` to `bibtex`;
  - `lspServers.tinymist`: command `tinymist`, args `["lsp"]`, `.typ` mapped to `typst`.
- **`packages`,** grouped with comments:
  - **TeX:** `texlive-meta`; all 17 `texlive-lang*`; `texlive-doc`; `biber`; `texlab`; `dvisvgm`; `perl-yaml-tiny` and `perl-file-homedir` (latexindent); `python-pygments` (minted); `inkscape` (the `svg` package); `ghostscript`.
  - **Typst:** `typst`, `tinymist`.
  - **Conversion and PDF:** `pandoc-cli`, `libreoffice-fresh`, `poppler`, `qpdf`, `pdftk`, `imagemagick`, `zip`, `unzip`, `nodejs`, `npm`.
  - **OCR:** `tesseract`, `unpaper`, `pngquant`, and every member of the `tesseract-data` group (128).
  - **Fonts:** `noto-fonts-cjk`, `gsfonts`, `ttf-carlito`, `ttf-caladea`, `ttf-liberation`.
  - **Python for the skills:** `python`, `python-defusedxml`, `python-lxml`, `python-openpyxl`, `python-pandas`, `python-numpy`, `python-pillow`, `python-pypdf`, `python-pdfminer`, `python-reportlab`, `python-pytesseract`, `python-xlsxwriter`, `python-matplotlib`, and `python-docx` (added after the real-machine checks).
- **`aur-packages`,** in order: `python-pptx`, `python-pdf2image`, `libpdfium`, `python-pypdfium2`, `python-pdfplumber`, `jbig2enc`.
- **`uv-tools`:**
  - `mineru>=4.0,<5 --python 3.12`;
  - `markitdown[xlsx,xls] --python 3.12`;
  - `ocrmypdf --python 3.12`.
  - The uv-managed Python 3.12 also survives Arch's next Python release.
- **`npm-packages`:** `docx`, `pptxgenjs`, `react`, `react-dom`, `react-icons`, `sharp`, `pdf-lib`, `pdfjs-dist`.
- **`plugins`:** `document-skills anthropics/skills`.
- **`skills/documents/SKILL.md`:**
  - **Description:** use it first for any work with documents; it says which tool fits each job. It must win reading tasks over `document-skills:pdf`.
  - **Table Job | Tool | Why**, with the numbers above:
    - short PDFs (20 pages per call), handwriting, diagrams: `Read`;
    - scans, formulas, tables, long PDFs: MinerU;
    - Word, Excel, PowerPoint, PDF forms and creation: `document-skills`;
    - LaTeX: `latexmk` with the project's engine, plus `texdoc`;
    - Typst: `typst compile`;
    - conversion: `pandoc`, and `soffice --headless --convert-to` for Office to PDF;
    - scan to searchable PDF: `ocrmypdf -l spa+eng`;
    - split, merge, rotate, encrypt: `qpdf`; `pdftk` for forms and bookmarks.
  - **MinerU commands:**
    - `pdfinfo` gives the page count;
    - one call per chunk of 20 pages, with the Bash call's `timeout` at 600000 (the default 2 minutes would move a dense chunk to the background): `systemd-run --user --scope -q -p MemoryMax=4G -p MemorySwapMax=0 mineru-kit parse <pdf> -p <a-b> --tier basic -f zip -o <dir>/<n>.zip`, then unzip and read `markdown.md`;
    - image names carry the page number minus 1, over the whole PDF;
    - outputs go beside the work, never under `/tmp` (it is a RAM disk);
    - the first run downloads about 0.8 GB of models.
  - **LaTeX engine:** keep the project's (a `% !TEX program` line; `fontspec` means LuaLaTeX or XeLaTeX; otherwise pdfLaTeX). Never Tectonic.
  - **If something is missing or fails:**
    - exit 137 means the memory limit was hit: halve the chunk, and fall back to `Read` in 20-page calls;
    - a Python import fails: check `command -v python`, use `/usr/bin/python`, or `uv run --with <lib>`;
    - `require()` fails or a script uses `import`: `npm install <pkg>` in the working directory;
    - tell the user, and suggest running almighty's `install`.

### 3. `claude/settings.json`

- **`skillOverrides`:** `anthropic-skills:docx`, `anthropic-skills:pdf`, `anthropic-skills:pptx`, `anthropic-skills:xlsx` and `anthropic-skills:docs`, each set to `"off"`.
- **`env`:** `"MINERU_PROCESSING_WINDOW_SIZE": "4"` and `"MINERU_MODEL_ONNX_DEVICE": "cpu"` (added after the real-machine checks). They hold even when the skill is not loaded.
- The merge is recursive, so a user's own `skillOverrides` and `env` keys stay.
- Turning the module off does not revert these keys, like the other settings.

### 4. Documentation

- **README:**
  - the list types gain `npm-packages` and the uv options;
  - a settings bullet on `skillOverrides`;
  - the **documents** bullet: what it installs, about 9 GB for TeX Live and its documentation, the first-use model download, MinerU's licence, and that `python` must be the system one.
- **`docs/research/2026-12-04-state-of-the-art.md`:**
  - the Documents and Document generation bullets point here;
  - the catalog row becomes "MinerU + native Read + Office skills + TeX Live/Typst/pandoc";
  - markitdown stays in the Discarded row, with a note that it is installed only as a dependency of the xlsx skill.
- **`docs/superpowers/specs/2026-12-04-library-docs-design.md`:** the note about this module no longer names Docling and Typst.

## Out of scope

- `graphviz`, which belongs to a future diagrams module.
- Changing Omarchy's fontconfig for Courier New.
- Pinning the `web` module's trafilatura to `--python 3.12`; it is a follow-up now that lines take options.
- Updating the npm libraries; npm does not update them by itself. The skills' APIs are stable.

## Tests

- **`test-manifests`:**
  - `documents` is a required module;
  - every `packages` line of every module is a real package (`pacman -Slq`);
  - the texlab and tinymist servers;
  - the `document-skills anthropics/skills` line;
  - `tesseract-data-*` equals `pacman -Sgq tesseract-data`;
  - `texlive-meta` and the 17 `texlive-lang*`;
  - each `uv-tools` line of the module names `--python`, and `npm-packages` holds bare names;
  - the five overrides are `off`, no override touches `deep-research`, `env.MINERU_PROCESSING_WINDOW_SIZE` is `"4"` and `env.MINERU_MODEL_ONNX_DEVICE` is `"cpu"`;
  - the skill's frontmatter, its tools (`mineru-kit`, `--tier basic`, `MemoryMax`, `Read`, `document-skills`, `latexmk`, `typst`, `pandoc`, `ocrmypdf`, `qpdf`), a "missing" section, and no `tectonic`.
- **`test-install`:**
  - **Strip:** the copy drops `documents`' `uv-tools` and `npm-packages`. `/tmp` is a RAM disk, and MinerU alone is 700 MB.
  - **`edge` module:**
    - `uv-tools` gains a small tool with a version and `--python /usr/bin/python3`, before `trafilatura`; its `pyvenv.cfg` must show `/usr/bin`;
    - `npm-packages` has `ms`; `~/.node_modules` must be a link, and `require("ms")` must work from `/`.
  - **First run:** `documents@almighty` and `document-skills@anthropic-agent-skills` are installed and enabled; the merged settings carry the overrides and the window.
  - **Update run:** `already installed.` for each of these.
  - **`broken` module:**
    - two packages named `almighty-test-*`, which the `omarchy` shim refuses;
    - the shim log shows one batched call, then one call each;
    - both names are in `Failed:`.
- **`test-shellcheck`:** passes.

## Verification on the real machine

1. **Remove the mise Python.**
   - First, list what runs on it: `pyvenv.cfg` files under `~/.local/share/uv/tools`, `~/uni` and `~/self` that name `mise/installs/python`.
   - Then run `omarchy-remove-dev-env python`, and check that `command -v python` is `/usr/bin/python`.
   - Reinstall `trafilatura` and fetch one page with it.
2. **Run `install`.** Record its duration and the `Failed:` line.
3. **Functional checks,** in an ordinary directory (not `/tmp`):

   | Area | Pass |
   |---|---|
   | LaTeX | 24/24 projects with the system `latexmk` |
   | pandoc | `generar.py` gives 19/19 pages |
   | Typst | A PDF is produced |
   | Language servers | texlab and tinymist diagnostics reach a `claude -p` session |
   | MinerU | At least 32/39 on the sample. The 504-page book in chunks from a `claude -p` session that uses the skill. "Lee este PDF escaneado" goes to the `documents` skill, not to `document-skills:pdf`. |
   | Skills offered | `document-skills:*` present; the five synced ones absent; `anthropic-skills:deep-research` present |
   | Office | "Escríbeme un informe" gives a local `.docx`; the pptx edit, the xlsx edit and tracked changes all pass |
   | Node | `require('docx')` and `require('pptxgenjs')` work from `/tmp` |
   | Python | The skills' imports all work |
   | Other tools | `markitdown` reads an `.xlsx`; `ocrmypdf -l spa` makes a scan searchable; `tesseract --list-langs` gives 128 or more |
   | Fonts | `fc-match Calibri` gives Carlito and `fc-match Cambria` gives Caladea; record what renders Courier New |

4. **Idempotence.** A second `install` prints only `already installed.`, and the three test scripts print `OK`.

## Results on the real machine (2026-12-05)

1. **mise Python.**
   - Only trafilatura's venv ran on it, and that Python had nothing installed but pip.
   - After `omarchy-remove-dev-env python`, `python` is `/usr/bin/python` 3.14.
   - trafilatura, reinstalled, fetches a page.
2. **`install`.**
   - 977 s.
   - The 188 packages went in one transaction.
   - `Failed: python-pypdfium2 python-pdfplumber`: pypdfium2's build parses the system pdfium's pkg-config version as integers, and `libpdfium-nojs` versions itself `8127.r4.<hash>`.
   - **Fix:** the AUR's `libpdfium` (Chromium's stable pdfium, `158.0.8127.107`, built with clang) instead. With it, pypdfium2 loads `158.0.8127.107@system-ctypes`, and pdfplumber opens PDFs.
   - The AUR builds leave their make and check dependencies (gn, python-build, python-installer, python-pytest) and `-debug` packages (Arch's makepkg has `debug` in `OPTIONS`) installed; they were removed by hand. This affects every `aur-packages` list, not only this module.
3. **Functional checks:**

   | Area | Result |
   |---|---|
   | LaTeX | 24/24 compilable projects, same page counts as the originals. The other 3 of the 27 roots lack figures or a logo in the source tree, as in the bake-off. |
   | pandoc | The three `generar.py` give the original page counts (24, 20, 19) with pandoc 3.11 |
   | Typst | A PDF is produced |
   | Language servers | texlab (`Expecting a curly bracket`) and tinymist (`expected expression`) diagnostics reach a `claude -p` session |
   | MinerU | 32/39 on the sample, all under the memory limit. The first run downloaded 835 MB of models to `~/.mineru`. |
   | MinerU: the book | A `claude -p` session using the skill did the 504-page book in 26 chunks, all with `timeout: 600000` and in the foreground: 504/504 pages, no failure, 46 min, $0.76 |
   | MinerU: routing | "Lee este PDF escaneado" went to `documents:documents`, then `mineru-kit` with the skill's exact command, then `Read` to check |
   | Skills offered | `document-skills:{docx,pdf,pptx,xlsx}` and `documents:documents` present; the five synced ones absent; `anthropic-skills:deep-research` present (Claude Code 2.1.337) |
   | Office | The report came as a local `.docx` and a 2-page `.pdf`. The tracked change (an insertion and a deletion by "Claude") and the comment "Revisar la cifra" are in the file, which keeps every original part. The `.pptx` has 3 slides, and the `.xlsx` has `=AVERAGE(B4:B9)`. |
   | Node | The 8 libraries load with `require()` from `/tmp` |
   | Python | Every import of the four skills works with `/usr/bin/python` |
   | Other tools | `markitdown` reads an `.xlsx`; `ocrmypdf -l spa` makes a scan searchable; `tesseract --list-langs` gives 129; `texdoc -lI` lists and exits |
   | Fonts | Calibri renders as Carlito and Cambria as Caladea. Courier New renders as JetBrainsMono Nerd Font, from Omarchy's fontconfig. |

4. **Findings fixed after the checks:**
   - **MinerU picked the integrated GPU.** Its calibration compares a short ONNX run on the CPU and on WebGPU, and picks the GPU at or below 80%. On this machine the ratio is on the edge: 0.802 in the bake-off, so CPU, and 0.717 today, so GPU. On the GPU, the formula model made pages 281-300 of the book take 473 s instead of 192 s on the CPU, with the same output. `MINERU_MODEL_ONNX_DEVICE=cpu` in `claude/settings.json` overrides MinerU's own config (`~/.mineru/config.yaml`, which keeps `onnx_device: gpu`) in Claude Code sessions; `mineru-kit` run from a plain shell still uses the GPU.
   - **Another pdfium provider blocks the fix.** `pacman -Q libpdfium` is true when `libpdfium-nojs` or a `pdfium-binaries` package provides it, so `install` skips `libpdfium` and pypdfium2 fails as before; the two packages also share files. Install keeps resolving provides (an exact-name check would fight users' deliberate alternatives, such as an LTS `nodejs`), and the README says to remove the other provider first. This machine had `libpdfium-nojs` removed by hand.
   - **`python-docx` is added.** When Claude writes Word files outside the `docx` skill, it reaches for `python-docx`; without it, it fetched it with `uv run --with`.
5. **Idempotence.**
   - A second `install` gave only `already installed.` (235 lines), exit 0, in 16 s.
   - `test-manifests`, `test-shellcheck` and `test-install` print `OK`.
