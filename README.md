# CJK OCR Benchmark (scanned pages)

A small, reproducible benchmark for OCR of Traditional Chinese, Simplified Chinese and Japanese
documents, including vertical text and tables. Every page is rendered from known text, so the
ground truth is exact (no manual transcription).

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
- Aozora Bunko public-domain works via [aozorahack/aozorabunko_text](https://github.com/aozorahack/aozorabunko_text)

Table cells are synthetic (random fragments of the Taiwan law text plus random numbers and dates).

## Rendering

Fonts: Noto Sans/Serif CJK, WenQuanYi Zen Hei, IPAGothic, 22–28 px on an A4 page at 150 dpi.
Degradation: rotation ±1.8°, downsampling to ~85–110 dpi, blur, uneven lighting, noise,
JPEG quality 30–55.

## Limitations

Few font families; no handwriting, stamps, colored backgrounds or multi-column layouts.
Real documents are harder.

## License

- Code (`scripts/`): MIT — see `LICENSE`.
- Benchmark data (`images/`, `ground_truth/`): CC0 1.0 — see `LICENSE-DATA`.
