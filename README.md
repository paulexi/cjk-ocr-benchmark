# CJK OCR Benchmark (scanned pages)

A small, reproducible benchmark for OCR of Traditional Chinese, Simplified Chinese and Japanese
documents, including vertical text and tables. Every page is rendered from known text, so the
ground truth is exact (no manual transcription).

## Headline results

On the 10 Chinese pages, Apify Store OCR Actors score 25–87% character error rate; the open-source
pipeline in this repo scores **0.6%**. The gap is largest on vertical Traditional Chinese (83–99%
vs 2.3%) and on tables (19–94% vs 0.5%). Full tables, including Japanese and a Google Lens
comparison, are in [`RESULTS.md`](RESULTS.md).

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
- `scripts/` — `gen.py` (generate pages), `run.py` (run engines, score CER), `summary.py`.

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
