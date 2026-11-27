# Results — 2026-11-27

Character error rate (lower is better), char-weighted per category, 16 scanned pages.
Competitors are public OCR Actors on the Apify Store, run with their documented inputs.

| Category | ours | steadydata | gochujang (RapidOCR) | gochujang (tesseract, auto) | zenomastro (chi_tra+chi_sim+jpn) |
|---|---|---|---|---|---|
| Traditional Chinese, horizontal | 1.9% | 17.3% | 1.9% | 98.1% | 1.6% |
| Simplified Chinese, horizontal | 0.1% | 0.2% | 0.1% | 56.7% | 2.5% |
| Japanese, horizontal | 0.8% | 74.1% | 34.4% | 43.4% | 74.6% |
| Traditional Chinese, vertical | 2.3% | 83.2% | 91.8% | 99.3% | 97.6% |
| Japanese, vertical | 2.9% | 91.1% | 87.6% | 96.7% | 98.6% |
| Traditional Chinese, tables | 1.7% | 19.3% | 72.5% | 93.7% | 77.5% |
| **All** | **1.5%** | 48.0% | 42.1% | 77.9% | 55.2% |

Google Lens–based Actor (zen-studio/google-lens-ocr), 6-page subset:

| Page | ours | Google Lens |
|---|---|---|
| tw_h_00 | 0.67% | 0.19% |
| cn_h_00 | 0.09% | 0.09% |
| jp_h_00 | 1.08% | 0.50% |
| tw_v_00 | 0.90% | 36.55% |
| jp_v_00 | 2.42% | 0.00% |
| tw_table_00 | 0.69% | 2.07% |
| **Subset** | **0.82%** | 5.89% |

"ours" = RapidOCR 3.10 (PP-OCRv6 small) with reading-order handling; vertical pages are detected
automatically and routed to Tesseract vertical models with automatic language detection.
Raw per-page numbers: `results/competitors_2026-11-27.json`.
