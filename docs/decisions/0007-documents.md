---
status: accepted
date: 2026-12-05
---

# documents: read, write and convert any document

## Context and problem statement

Claude should handle any document well:
- PDFs, including scanned, long, with formulas and handwritten;
- LaTeX and Typst;
- Word, Excel and PowerPoint;
- conversion, OCR and PDF manipulation.

The tools must be free and run locally.

## Considered options

- **Reading PDFs:** native `Read`, MinerU, Docling, markitdown, OCRmyPDF.
- **Office:** the synced claude.ai skills, or Anthropic's official `document-skills` plugin.
- **LaTeX:** full TeX Live, or Tectonic.
- **MinerU:** `mineru-kit` called directly, or MinerU's official skill with its server.

## Decision outcome

- **Reading:**
  - native `Read` for short PDFs, handwriting and diagrams;
  - MinerU (`--tier basic`) for scans, formulas, tables and long PDFs;
  - a routing skill says which to use.
- **Office:** `document-skills`, with every dependency, and the synced copies turned off ([0003](0003-claude-settings.md)).
- **Writing:** full TeX Live, Typst, pandoc and LibreOffice. Claude reads the errors when it compiles.
- **OCR and PDF tools:** OCRmyPDF with Tesseract in every language, qpdf, pdftk and Poppler. Plus fonts metric-compatible with Office's.
- **MinerU's memory:**
  - processing window 4 (`MINERU_PROCESSING_WINDOW_SIZE`);
  - CPU (`MINERU_MODEL_ONNX_DEVICE`);
  - chunks of 20 pages, each under a 4 GB memory limit.

  These are conservative defaults, safe on any machine. With fewer pages per window the peak memory drops, and quality holds. Its own calibration can pick an integrated GPU, where it was slower.
- **Rejected:**
  - Docling, markitdown and Tectonic: they measured below the chosen tools.
  - MinerU's official skill: a 2.3 GB resident server, and it sends everything to MinerU, handwriting included, where `Read` is better.
  - texlab and tinymist, the LaTeX and Typst language servers. A light check of six tasks with three runs each, below the method's 10–20 since the `code` eval ([0006](0006-code.md)) had already shown how diagnostics behave: they tied with compiling alone on quality, cost and turns (every 95% interval held zero), and Claude never cited them ([eval](https://github.com/almondsun/almighty/tree/c9645aa/modules/documents/evals)).

## Consequences

- **Size:** about 10 GB installed, most of it TeX Live and its documentation.
- **MinerU's models** (about 0.8 GB) download on first use.
- **Python:** the skills run on the system Python, so `python` must be `/usr/bin/python`.
- **pdfium:** the module builds the AUR's `libpdfium`. Another pdfium provider must be removed first.
- **texlab and tinymist** were removed on 2026-12-08; a machine that had them keeps them until `omarchy pkg drop texlab tinymist`.
- **Licence:** MinerU's licence asks for a commercial licence only at very large scale.

## Confirmation

The tools were tested on real files:
- 9 PDFs with 39 facts checked against the page images;
- 24 LaTeX projects;
- a 504-page book read whole in chunks;
- Office files created and edited.

Fresh sessions then routed reading, Office and report tasks through the skill. [Full design](https://github.com/almondsun/almighty/blob/322a361/docs/superpowers/specs/2026-12-05-documents-design.md).

After texlab and tinymist left, a fresh session loads the `documents` plugin with no language servers.

Rechecked on 2026-12-09 with every almighty module installed. Fresh sessions loaded the skill to convert a PDF to Word and to make a printable PDF, and read a short PDF with native `Read`.
