# Results

Character error rate (lower is better), char-weighted per category, scanned pages.
Competitors are public OCR Actors on the Apify Store, run with their documented inputs:
Chinese pages on 2026-11-27; Japanese v2 pages, stfgdev and the Google Lens Japanese pages on
2026-12-05. A page an Actor failed to process counts as 100% (noted below).
NDLOCR-Lite (National Diet Library, Japan; open source, CC BY 4.0) was run locally with its
bundled models on 2026-12-06 (`python ocr.py --sourcedir ...`, default settings, CPU).
PaddleOCR-VL 1.8 (Baidu PaddlePaddle; open source, Apache-2.0) was run locally on 2026-12-08 with
the official PaddleOCR pipeline (layout detection + VL recognition, CPU, see
`scripts/run_paddleocr_vl.py`).

"ours" = RapidOCR 3.10 (PP-OCRv6 small) with reading-order handling; vertical pages are detected
automatically and routed to Tesseract vertical models with automatic language detection.
Since 2026-12-06 (Actor build 0.0.5), pages detected as Japanese are routed to NDLOCR-Lite
instead; "ours (v1.1)" below is the earlier pipeline without NDLOCR-Lite.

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

| Category | ours (NDLOCR-Lite for Japanese) | ours (v1.1) | NDLOCR-Lite alone | Google Lens (zen-studio) | stfgdev | steadydata | gochujang (RapidOCR) | gochujang (tesseract, auto) | zenomastro |
|---|---|---|---|---|---|---|---|---|---|
| Japanese, horizontal | **1.3%** | 1.9% | **1.3%** | 1.8% | 2.0% | 66.1% | 36.7%* | 74.0%* | 66.2% |
| Japanese, vertical | **0.7%** | 3.3% | **0.7%** | 2.3% | 18.8% | 92.6% | 85.0% | 98.3% | 98.8% |
| **All Japanese** | **1.0%** | 2.5% | **1.0%** | 2.0% | 9.1% | 77.3% | 57.2%* | 84.3%* | 80.0% |

\* gochujang failed on `jp_h_00` in both engine modes (its language detection tried to load an
Arabic model that is not installed), counted as 100%. On the other two horizontal pages its
RapidOCR mode scores 1.3%.

**NDLOCR-Lite is the most accurate engine on Japanese**, especially vertical text (0.7% vs our
earlier 3.3% and Google Lens 2.3%). It is free and runs on a CPU (about 4–6 s per page here). If
your documents are Japanese, use it, directly or through a tool that wraps it. Our Actor now does
the latter: its Japanese numbers are identical to NDLOCR-Lite's (1.27% horizontal, 0.70%
vertical), and all of the Japanese improvement comes from NDLOCR-Lite.

NDLOCR-Lite is built for Japanese, and we report its Chinese results only for completeness:
Traditional Chinese horizontal 5.8%, Simplified Chinese 26.2%, Traditional Chinese vertical 15.0%.
On the table pages its plain-text output reads cells in a different order (77% CER, because reading
order counts in this metric); its GUI has a separate table-structure feature that we did not test.

The v2 horizontal pages include Mori Ogai in old-form kanji (爲, 隱, 奧); most of our remaining
errors there are old forms read as their modern equivalents.

## Modern Japanese pages (added 2026-12-09, 4 pages)

Current statute text (所得税法, Income Tax Act), two horizontal and two vertical pages, generated
with `scripts/gen_ja_modern.py` (same rendering and degradation as the other pages; sources in
`ja_modern_sources.json`). The Store Actors and Google Lens have not been run on these pages yet;
they will be added, with raw outputs saved, at the next rerun.

| Category | ours (= NDLOCR-Lite for Japanese) | NDLOCR-Lite alone | PaddleOCR-VL 1.8 |
|---|---|---|---|
| Modern Japanese, horizontal | **0.1%** | **0.1%** | 1.1% |
| Modern Japanese, vertical | **0.4%** | **0.4%** | **0.4%** |

Modern text is much easier than the Meiji/Taisho pages for all three engines. PaddleOCR-VL's
horizontal error is almost entirely one article heading that it output twice (jpm_h_01); the rest
of its errors are the statute's full-size つ for the small っ (older statutes write あつた, なつた)
turned into small ones. NDLOCR-Lite's errors are a few misread kanji (源泉 → 憲象 on jpm_v_00).

## PaddleOCR-VL 1.8 (the original 16 pages)

| Category | ours | PaddleOCR-VL 1.8 |
|---|---|---|
| Traditional Chinese, horizontal | **0.3%** | 1.3% |
| Simplified Chinese, horizontal | **0.1%** | 1.7% |
| Traditional Chinese, vertical | 2.3% | **0.1%** |
| Traditional Chinese, tables | 0.5% | **0.0%** |
| Japanese, horizontal | 1.3% | **1.0%** |
| Japanese, vertical | **0.7%** | 0.8% |
| **All 16 pages** | **0.8%** | 0.9% |

**PaddleOCR-VL 1.8 is the most accurate engine we have tested on Traditional Chinese vertical text
and on tables.** It read both vertical pages almost perfectly (0.13% and 0.00%), and it returned
all three tables as HTML tables with the correct 18/20/16 rows × 7 columns and every cell exact.
If you have a GPU, or can wait about a minute per page on a CPU, it is the strongest open-source
option here for those two kinds of pages.

Where it lost points: on two horizontal pages (tw_h_01, cn_h_01) it silently skipped one whole
printed line of text (43–45 characters), which is nearly all of its error on horizontal Chinese.
Nothing in the output marks the gap. On the Japanese pages, like the other engines, it modernised
old-form kanji (隱 → 隠) and turned some old-orthography full-size kana into small ones (つ → っ).

Speed: 59–147 s per page (about 90 s on average) on a 2-vCPU machine without a GPU, with the
VL model in bfloat16; our pipeline takes about 5–14 s per page on one core.

## Google Lens–based Actor (zen-studio/google-lens-ocr), Chinese page subset

| Page | ours | Google Lens |
|---|---|---|
| tw_h_00 | 0.29% | 0.19% |
| cn_h_00 | 0.09% | 0.09% |
| tw_v_00 | 0.90% | 36.55% |
| tw_table_00 | 0.14% | 2.07% |

Google Lens is slightly better than ours on ordinary horizontal text; on Japanese it scored 2.0%
(ours 1.0% since we use NDLOCR-Lite for Japanese). It failed on Traditional Chinese vertical text
and does not return tables as a structure. It runs the images through Google's service.

## Summary

- Traditional Chinese vertical text: PaddleOCR-VL 1.8 is the most accurate (0.1%); ours 2.3%;
  the best Store Actor (stfgdev) 18.8%; Google Lens 36.6% on the tested page.
- Japanese: NDLOCR-Lite is the most accurate (1.0%; vertical 0.7%), ahead of Google Lens (2.0%)
  and our earlier pipeline (2.5%). Our Actor routes Japanese pages to NDLOCR-Lite since
  2026-12-06 and scores the same 1.0%. stfgdev scores 9.1%.
- Tables: PaddleOCR-VL 1.8 returned all three tables exactly (0.0%, HTML tables); ours 0.5% with
  97% of cells exact (CSV). None of the Store Actors returns a table structure.
- Horizontal Chinese: ours 0.1–0.3%; PaddleOCR-VL 1.3–1.7%, mostly from skipped lines.
- Speed on CPU: ours about 5–14 s per page; PaddleOCR-VL about 60–150 s.

## Cost of the competitor runs

2026-11-27: about US$0.26 (16 pages × 4 Actors + 6 Google Lens pages).
2026-12-05: about US$0.21 (stfgdev 16 pages; 4 Actors and Google Lens on the 6 Japanese v2 pages).
2026-12-06: NDLOCR-Lite run locally, no cost.
2026-12-08: PaddleOCR-VL 1.8 run locally, no cost.
2026-12-09: modern Japanese pages, all three local engines, no cost.

## Raw outputs

`results/` holds every engine's raw text for the runs we can reproduce: our pipeline
(`ours_build-0.0.6_*.json`), NDLOCR-Lite and PaddleOCR-VL 1.8 (JSON for scoring, plus the
original markdown in `paddleocr-vl-1.8_markdown/`). Each file covers all 20 pages; the four
modern Japanese pages were added to the same files on 2026-12-09. Rescore with
`python scripts/score_outputs.py results/<file>.json`.
The Store Actor and Google Lens outputs from 2026-11-27 and 2026-12-05 were scored directly and
not saved; we will save them the next time those tools are rerun.
