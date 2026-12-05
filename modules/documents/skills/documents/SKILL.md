---
name: documents
description: Use first for any work with documents - reading PDFs (scanned, long, with formulas, tables or handwriting), writing or compiling LaTeX and Typst, Word/Excel/PowerPoint files, converting between formats, OCR, and splitting, merging or filling PDFs. Says which tool fits each job, and how to read long PDFs without running out of memory.
---

# Documents

Pick the tool by the job:

| Job | Tool | Why |
|---|---|---|
| Read a short PDF (up to 20 pages per call), handwriting, hand-drawn diagrams, figures | `Read` (with `pages`) | Read everything right in tests, handwriting included; about 1,500 tokens per page |
| Read scans, formulas, tables, or long PDFs | MinerU: `mineru-kit parse`, in chunks (below) | 32 of 39 facts on real scans and slides, formulas as clean LaTeX, about 6 times fewer tokens than `Read`; weak on handwriting |
| Create or edit Word, Excel or PowerPoint; create PDFs or fill PDF forms | The `document-skills` skills: `docx`, `xlsx`, `pptx`, `pdf` | Anthropic's official procedures; their Python and Node libraries are installed |
| Write or compile LaTeX | `latexmk` with the project's engine (below); `texdoc` for package manuals | Full TeX Live, every language and biber |
| Write Typst | `typst compile` | Fast; good for new documents |
| Convert between markup formats (Markdown, HTML, LaTeX, Word, ODT, EPUB, Typst) | `pandoc` | The reference converter |
| Office file to PDF, or between Office formats | `soffice --headless --convert-to pdf file.docx` | LibreOffice renders Office files faithfully |
| Make a scan searchable (text layer in the PDF) | `ocrmypdf -l spa+eng in.pdf out.pdf` | Keeps the PDF; Tesseract has every language installed |
| Split, merge, rotate, encrypt or decrypt PDFs | `qpdf` | Lossless and fast |
| Edit bookmarks or metadata, burst or stamp PDFs | `pdftk` | |
| Plain text or images from a PDF | `pdftotext -layout`, `pdftoppm -png -r 150`, `pdfimages` | Poppler |
| Quick look at a spreadsheet | `markitdown file.xlsx` | |

## Reading a PDF

1. Count the pages: `pdfinfo file.pdf | grep Pages`.
2. Short, handwritten or drawn: use `Read`. For everything else use MinerU, one chunk of 20 pages per Bash call, with the call's `timeout` set to `600000`:
   ```bash
   out=<a directory beside the work>/<name>-mineru; mkdir -p "$out"
   systemd-run --user --scope -q -p MemoryMax=4G -p MemorySwapMax=0 \
     mineru-kit parse file.pdf -p 1-20 --tier basic -f zip -o "$out/001-020.zip"
   unzip -oq "$out/001-020.zip" -d "$out/001-020"
   ```
3. Read `$out/001-020/markdown.md`. Formulas are LaTeX and tables are HTML. Images are files under `images/`, named `page_<n>_...`, where `n` is the page number minus 1, counted over the whole PDF. `Read` an image when a figure matters.
4. Continue with `-p 21-40`, and so on. On a page MinerU garbles, such as handwriting or a hand-drawn diagram, `Read` that page.

Rules:
- **Always pass `--tier basic`.** Without it, PDFs get `standard`, which downloads a 1.2 GB model and is slower.
- **Always pass `-f zip`.** Plain markdown output inlines every image as base64, about 15 times more text.
- **Stay in the foreground, one chunk per call, with `timeout: 600000`.** A dense chunk of 20 pages takes up to about 3.5 minutes, and the first run also downloads the models. With the default 2-minute timeout the call moves to the background, and Claude Code stops background jobs when memory runs low. Never start a second chunk while one is running.
- **Never write under `/tmp`.** It is a RAM disk.
- **Leave `MINERU_PROCESSING_WINDOW_SIZE` at 4 and `MINERU_MODEL_ONNX_DEVICE` at `cpu`,** as almighty's settings set them. With the default window of 64, MinerU needs more than 4 GB. On an integrated GPU its formula model runs about 2.4 times slower than on the CPU.
- **The first run downloads about 0.8 GB of models** to `~/.mineru/models`.

## LaTeX

- **Keep the project's engine:**
  - a `% !TEX program = ...` line names it;
  - `fontspec` or `unicode-math` means LuaLaTeX, or XeLaTeX if the project's last PDF says `xdvipdfmx` (`pdfinfo old.pdf | grep Producer`);
  - otherwise pdfLaTeX.
- **Compile:** `latexmk -lualatex -interaction=nonstopmode -halt-on-error main.tex`, or `-xelatex` or `-pdf`. latexmk runs biber and the extra passes by itself. The full log is `main.log`.
- **Package manuals:** `texdoc -lI <package>` lists the manuals' paths without opening a viewer; read that PDF.
- **Diagnostics:** texlab reports errors after each edit, sometimes one edit late.

## Typst

- **Compile:** `typst compile main.typ`, or `typst watch` while iterating.
- **Fonts:** `typst fonts` lists the ones it can use.
- **Diagnostics:** tinymist reports errors after each edit.

## Office files

- **Use the `document-skills` skills.** Their Python libraries import with the system `python`.
- **Node libraries** (docx, pptxgenjs, react, react-dom, react-icons, sharp, pdf-lib, pdfjs-dist) load with `require()` from any directory. An ESM `import` does not find them: use `require()`, a `.cjs` file, or a local `npm install`.

## If a tool is missing or fails

- **MinerU exits with 137:** the memory limit stopped it. Retry that range in halves. If a range of 5 pages still fails, `Read` those pages.
- **`mineru-kit`, `latexmk`, `typst`, `pandoc` or `ocrmypdf` is missing:** tell the user and suggest running `~/.local/share/almighty/install`. Meanwhile, read PDFs with `Read` in 20-page calls.
- **A Python import fails:**
  - check `command -v python`; it must be `/usr/bin/python`;
  - if another Python shadows it, run the script with `/usr/bin/python`;
  - for one missing library, use `uv run --with <library> python script.py`.
- **A `require()` fails, or a script uses `import`:** run `npm install <package>` in the working directory.
