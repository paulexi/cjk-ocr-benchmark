# Results

Character error rate (lower is better), char-weighted per category, scanned pages.
Competitors are public OCR Actors on the Apify Store, run with their documented inputs:
Chinese pages on 2026-11-27; Japanese v2 pages, stfgdev and the Google Lens Japanese pages on
2026-12-05. A page an Actor failed to process counts as 100% (noted below).
NDLOCR-Lite (National Diet Library, Japan; open source, CC BY 4.0) was run locally with its
bundled models on 2026-12-06 (`python ocr.py --sourcedir ...`, default settings, CPU).

"ours" = RapidOCR 3.10 (PP-OCRv6 small) with reading-order handling; vertical pages are detected
automatically and routed to Tesseract vertical models with automatic language detection.

## Chinese pages (10 pages)

| Category | ours | stfgdev | steadydata | gochujang (RapidOCR) | gochujang (tesseract, auto) | zenomastro (chi_tra+chi_sim+jpn) |
|---|---|---|---|---|---|---|
| Traditional Chinese, horizontal | 0.3% | 1.9% | 17.3% | 1.9% | 98.1% | 1.6% |
| Simplified Chinese, horizontal | 0.1% | 1.9% | 0.2% | 0.1% | 56.7% | 2.5% |
| Traditional Chinese, vertical | 2.3% | 18.8% | 83.2% | 91.8% | 99.3% | 97.6% |
| Traditional Chinese, tables | 0.5% | 1.7% | 19.3% | 72.5% | 93.7% | 77.5% |
| **All Chinese** | **0.6%** | 4.9% | 25.0% | 32.3% | 86.7% | 34.9% |

Tables: ours returns all 3 tables with the correct number of rows and columns (97.4% of cells
exact) as CSV. The CER above only measures the text; stfgdev returns plain text without a table
structure.

## Japanese pages (v2, 6 pages)

| Category | ours | NDLOCR-Lite | Google Lens (zen-studio) | stfgdev | steadydata | gochujang (RapidOCR) | gochujang (tesseract, auto) | zenomastro |
|---|---|---|---|---|---|---|---|---|
| Japanese, horizontal | 1.9% | **1.3%** | 1.8% | 2.0% | 66.1% | 36.7%* | 74.0%* | 66.2% |
| Japanese, vertical | 3.3% | **0.7%** | 2.3% | 18.8% | 92.6% | 85.0% | 98.3% | 98.8% |
| **All Japanese** | 2.5% | **1.0%** | 2.0% | 9.1% | 77.3% | 57.2%* | 84.3%* | 80.0% |

\* gochujang failed on `jp_h_00` in both engine modes (its language detection tried to load an
Arabic model that is not installed), counted as 100%. On the other two horizontal pages its
RapidOCR mode scores 1.3%.

**NDLOCR-Lite is the most accurate engine on Japanese**, especially vertical text (0.7% vs ours
3.3% and Google Lens 2.3%). It is free and runs on a CPU (about 4–6 s per page here). If your
documents are Japanese, use it.

NDLOCR-Lite is built for Japanese, and we report its Chinese results only for completeness:
Traditional Chinese horizontal 5.8%, Simplified Chinese 26.2%, Traditional Chinese vertical 15.0%.
On the table pages its plain-text output reads cells in a different order (77% CER, because reading
order counts in this metric); its GUI has a separate table-structure feature that we did not test.

The v2 horizontal pages include Mori Ogai in old-form kanji (爲, 隱, 奧); most of our remaining
errors there are old forms read as their modern equivalents.

## Google Lens–based Actor (zen-studio/google-lens-ocr), Chinese page subset

| Page | ours | Google Lens |
|---|---|---|
| tw_h_00 | 0.29% | 0.19% |
| cn_h_00 | 0.09% | 0.09% |
| tw_v_00 | 0.90% | 36.55% |
| tw_table_00 | 0.14% | 2.07% |

Google Lens is slightly better than ours on ordinary horizontal text and on Japanese (both
horizontal and vertical); it failed on Traditional Chinese vertical text and does not return
tables as a structure. It runs the images through Google's service.

## Summary

- Traditional Chinese vertical text: ours 2.3%; the best competitor (stfgdev) 18.8%; Google Lens
  36.6% on the tested page.
- Japanese: NDLOCR-Lite is the most accurate (1.0%; vertical 0.7%), then Google Lens (2.0%) and
  ours (2.5%); stfgdev matches us on horizontal pages but not on vertical ones (18.8% vs 3.3%).
- Tables: only ours returns rows and columns (CSV).

## Cost of the competitor runs

2026-11-27: about US$0.26 (16 pages × 4 Actors + 6 Google Lens pages).
2026-12-05: about US$0.21 (stfgdev 16 pages; 4 Actors and Google Lens on the 6 Japanese v2 pages).
2026-12-06: NDLOCR-Lite run locally, no cost.
