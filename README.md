# CJK OCR Benchmark (scanned pages)

A small, reproducible benchmark for OCR of Traditional Chinese, Simplified Chinese and Japanese
documents, including vertical text and tables. Every page is rendered from known text, so the
ground truth is exact (no manual transcription).

## Headline results

On the 10 Chinese pages, Apify Store OCR Actors score 4.9–87% character error rate; the
open-source pipeline in this repo scores **0.6%**. The gap is largest on vertical Traditional
Chinese (18.8–99% vs 2.3%; Google Lens 36.6% on the tested page). On the 6 Japanese pages,
the National Diet Library's open-source NDLOCR-Lite is the most accurate (1.0%; vertical 0.7%),
ahead of Google Lens (2.0%) and our earlier pipeline (2.5%); the other Store Actors score 9–84%.
Since 2026-12-06 our pipeline sends Japanese pages to NDLOCR-Lite and scores the same 1.0%.
Baidu's open-source PaddleOCR-VL 1.8, a vision-language model, is the most accurate on Traditional
Chinese vertical text (0.1%) and tables (all cells exact), but it skipped whole lines on two
horizontal pages and takes 60–150 s per page on a CPU; over all 16 pages it scores 0.9% against
our 0.8%. Full tables and every engine's raw output we can reproduce are in
[`RESULTS.md`](RESULTS.md) and `results/`.

## Try the pipeline

The pipeline is packaged as an Apify Actor, so you can run it on your own scans or PDFs without
installing anything:
[CJK Document OCR — Vertical Text & Tables](https://apify.com/domiq/cjk-document-ocr)
(pay per page; files are processed inside the run and never sent to a third-party OCR service).
A ready-made example runs two of the vertical pages from this benchmark:
[examples](https://apify.com/domiq/cjk-document-ocr/examples).
Disclosure: the Actor is published by the maintainers of this benchmark.

## Contents

- `images/` — 16 degraded "scanned" pages (JPEG), one per test case:
  Traditional Chinese horizontal (3), Simplified Chinese horizontal (2), Japanese horizontal (3),
  Traditional Chinese vertical (2), Japanese vertical (3), Traditional Chinese tables (3).
- `ground_truth/` — exact text for each page (lines; table cells separated by tabs;
  vertical columns listed right-to-left).
- `scripts/` — `gen.py` (generate pages), `run.py` (run engines, score CER), `summary.py`,
  `score_outputs.py` (score any engine's output: a JSON file mapping page id to text),
  `run_paddleocr_vl.py` and `md_to_text.py` (PaddleOCR-VL run and markdown-to-text conversion).
- `results/` — raw outputs of the engines we ran ourselves.

## Metric

Character error rate (CER) after NFKC normalization with all whitespace removed:
`edit_distance(prediction, truth) / len(truth)`. Reading order matters.

## Text sources (public domain / not copyrightable)

- Taiwan laws via [kong0107/mojLawSplitJSON](https://github.com/kong0107/mojLawSplitJSON)
  (statutes are excluded from copyright under Taiwan Copyright Act Art. 9)
- PRC laws via [LawRefBook/laws](https://github.com/LawRefBook/laws)
  (laws are excluded from copyright under PRC Copyright Law Art. 5)
- Japanese: original works by Natsume Soseki (d. 1916), Mori Ogai (d. 1922), Akutagawa Ryunosuke
  (d. 1927) and Higuchi Ichiyo (d. 1896), each first published in 1930 or earlier, via
  [aozorahack/aozorabunko_text](https://github.com/aozorahack/aozorabunko_text) (Aozora Bunko).
  These are public domain in both Japan and the United States. Per-page sources (author, title,
  year of first publication, Aozora file) are listed in `ja_sources.json`.

Table cells are synthetic (random fragments of the Taiwan law text plus random numbers and dates).

## Changelog

- **2026-12-08 — PaddleOCR-VL 1.8 added; raw outputs published.** Run locally on all 16 pages
  (`scripts/run_paddleocr_vl.py`). Raw outputs for our pipeline, NDLOCR-Lite and PaddleOCR-VL are
  now in `results/`.

- **2026-12-06 — NDLOCR-Lite added.** Run locally on all 16 pages; best on Japanese.
  The Actor linked above now routes Japanese pages to NDLOCR-Lite (build 0.0.6) and scores the
  same 1.0% on the Japanese pages; Chinese results are unchanged.

- **2026-12-05 — Competitor reruns.** Added stfgdev/image-pdf-ocr (all 16 pages) and reran the
  other Actors and Google Lens on the Japanese v2 pages. The v1 Japanese results were removed
  from `RESULTS.md`.

- **2026-11-27 — Japanese pages v2.** The six Japanese pages were regenerated
  (`scripts/gen_ja_v2.py`, same rendering and degradation as `scripts/gen.py`). The v1 pages
  drew random Aozora Bunko texts, some first published after 1930: public domain in Japan, but
  possibly still under copyright in the United States. v2 uses only works that are public
  domain in both. Chinese pages are unchanged. Results measured on v1 Japanese pages are marked
  as such in `RESULTS.md`.

## Rendering

Fonts: Noto Sans/Serif CJK, WenQuanYi Zen Hei, IPAGothic, 22–28 px on an A4 page at 150 dpi.
Degradation: rotation ±1.8°, downsampling to ~85–110 dpi, blur, uneven lighting, noise,
JPEG quality 30–55.

## Limitations

Few font families; no handwriting, stamps, colored backgrounds or multi-column layouts.
Real documents are harder.

## License

- Code (`scripts/`): MIT — see `LICENSE`.
- Benchmark data (`images/`, `ground_truth/`): CC0 1.0 — see `LICENSE-DATA`. CC0 covers our own
  contribution (rendering, degradation, ground-truth files); the underlying texts are public
  domain or excluded from copyright as described under "Text sources".
