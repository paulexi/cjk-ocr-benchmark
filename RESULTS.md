# Results

Character error rate (lower is better), char-weighted per category, scanned pages.
Competitors are public OCR Actors on the Apify Store, run with their documented inputs on 2026-11-27.
"ours" = RapidOCR 3.10 (PP-OCRv6 small) with reading-order handling; vertical pages are detected
automatically and routed to Tesseract vertical models with automatic language detection.

## Chinese pages (10 pages, unchanged since v1)

| Category | ours | steadydata | gochujang (RapidOCR) | gochujang (tesseract, auto) | zenomastro (chi_tra+chi_sim+jpn) |
|---|---|---|---|---|---|
| Traditional Chinese, horizontal | 0.3% | 17.3% | 1.9% | 98.1% | 1.6% |
| Simplified Chinese, horizontal | 0.1% | 0.2% | 0.1% | 56.7% | 2.5% |
| Traditional Chinese, vertical | 2.3% | 83.2% | 91.8% | 99.3% | 97.6% |
| Traditional Chinese, tables | 0.5% | 19.3% | 72.5% | 93.7% | 77.5% |
| **All Chinese** | **0.6%** | 25.0% | 32.3% | 86.7% | 34.9% |

Tables: all 3 tables come back with the correct number of rows and columns; 97.4% of cells exact.

## Japanese pages

Current pages (v2, regenerated 2026-11-27 from works public domain in Japan and the US):

| Category | ours |
|---|---|
| Japanese, horizontal | 1.9% |
| Japanese, vertical | 3.3% |

Competitor runs on the v2 Japanese pages are pending. For reference, on the replaced v1 Japanese
pages (same rendering, different texts):

| Category (v1 pages) | ours | steadydata | gochujang (RapidOCR) | gochujang (tesseract, auto) | zenomastro |
|---|---|---|---|---|---|
| Japanese, horizontal | 0.8% | 74.1% | 34.4% | 43.4% | 74.6% |
| Japanese, vertical | 2.9% | 91.1% | 87.6% | 96.7% | 98.6% |

The v2 horizontal pages include Mori Ogai in old-form kanji (爲, 隱, 奧); most of our remaining
errors there are old forms read as their modern equivalents.

## Google Lens–based Actor (zen-studio/google-lens-ocr), page subset

| Page | ours | Google Lens |
|---|---|---|
| tw_h_00 | 0.29% | 0.19% |
| cn_h_00 | 0.09% | 0.09% |
| tw_v_00 | 0.90% | 36.55% |
| tw_table_00 | 0.14% | 2.07% |
| jp_h_00 (v1 page) | 1.08% | 0.50% |
| jp_v_00 (v1 page) | 2.42% | 0.00% |

Google Lens is slightly better on ordinary horizontal text and was perfect on the v1 Japanese
vertical page; it failed on Traditional Chinese vertical text.
