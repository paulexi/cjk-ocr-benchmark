# Results

Character error rate (lower is better), char-weighted per category, scanned pages.
Competitors are public OCR Actors on the Apify Store, run with their documented inputs. All of
them, including the Google Lens–based Actor, were rerun on all 20 pages on 2026-12-09 and their raw
outputs are saved in `results/` (see "Raw outputs"). The rerun reproduced the earlier numbers
(2026-11-27 for the Chinese pages, 2026-12-05 for the Japanese v2 pages): every category score is
the same to 0.1 percentage point. A page an Actor failed to process counts as 100% (noted below).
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

| Category | ours | Google Lens (zen-studio) | stfgdev | steadydata | gochujang (RapidOCR) | gochujang (tesseract, auto) | zenomastro (chi_tra+chi_sim+jpn) |
|---|---|---|---|---|---|---|---|
| Traditional Chinese, horizontal | 0.3% | **0.1%** | 1.9% | 17.3% | 1.9% | 98.1% | 1.6% |
| Simplified Chinese, horizontal | **0.1%** | **0.1%** | 1.9% | 0.2% | **0.1%** | 56.7% | 2.5% |
| Traditional Chinese, vertical | **2.3%** | 16.5% | 18.8% | 83.2% | 91.8%* | 99.3%* | 97.6% |
| Traditional Chinese, tables | **0.5%** | 1.0% | 1.7% | 19.3% | 72.5%* | 93.7%* | 77.5% |
| **All Chinese** | **0.6%** | 3.2% | 4.9% | 25.0% | 32.3%* | 86.7%* | 34.8% |

\* gochujang failed on `tw_v_01`, `tw_table_00` and `tw_table_01` in both engine modes (its
language detection tried to load Hindi or Russian models that are not installed), counted as 100%.
On the pages it processed, its RapidOCR mode scores 81.7% on `tw_v_00` and 3.4% on `tw_table_02`.

Google Lens was earlier run on only four of these pages; it now covers all ten. It is the best on
ordinary horizontal text (0.1%). On vertical text it read `tw_v_01` perfectly (0.0%, ours 3.4%)
but lost the reading order on `tw_v_00` (36.6%, ours 0.9%).

Tables: ours returns all 3 tables with the correct number of rows and columns (97.4% of cells
exact) as CSV. The CER above only measures the text; none of the Store Actors, Google Lens
included, returns a table structure.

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
`ja_modern_sources.json`). The Store Actors and Google Lens were run on them on 2026-12-09.

| Category | ours (= NDLOCR-Lite for Japanese) | NDLOCR-Lite alone | PaddleOCR-VL 1.8 | Google Lens (zen-studio) | stfgdev | steadydata | gochujang (RapidOCR) | gochujang (tesseract, auto) | zenomastro |
|---|---|---|---|---|---|---|---|---|---|
| Modern Japanese, horizontal | **0.1%** | **0.1%** | 1.1% | **0.1%** | 1.2% | 48.1% | 0.2% | 99.9% | 54.4% |
| Modern Japanese, vertical | **0.4%** | **0.4%** | **0.4%** | 3.3% | 21.9% | 85.1% | 80.7% | 97.8% | 97.2% |
| **All modern Japanese** | **0.2%** | **0.2%** | 0.7% | 1.5% | 10.6% | 64.8% | 36.7% | 98.9% | 73.8% |

Modern text is much easier than the Meiji/Taisho pages for the local engines and Google Lens.
The pattern among the Store Actors is the same as on the older pages: horizontal text is fine for
the better ones, vertical text is not (stfgdev 21.9%, the others 80–98%). Google Lens's vertical
error is mostly one page (`jpm_v_00`, 5.9%). PaddleOCR-VL's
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

## All 20 pages

| | ours | PaddleOCR-VL 1.8 | Google Lens (zen-studio) | stfgdev | NDLOCR-Lite alone | gochujang (RapidOCR) | steadydata | zenomastro | gochujang (tesseract, auto) |
|---|---|---|---|---|---|---|---|---|---|
| **All 20 pages** | **0.7%** | 0.9% | 2.4% | 7.7% | 12.2%† | 41.5%* | 51.9% | 59.2% | 89.0%* |

\* includes the four pages gochujang failed on (`jp_h_00`, `tw_v_01`, `tw_table_00`, `tw_table_01`)
at 100%.

† NDLOCR-Lite is a Japanese engine; its total is dominated by the Chinese pages (Japanese pages
0.7%, Chinese pages 27.7%).

Google Lens (zen-studio/google-lens-ocr) runs the images through Google's service; it is the
strongest of the Store Actors and close to ours on everything except vertical Traditional Chinese
and Japanese.

## Summary

- Traditional Chinese vertical text: PaddleOCR-VL 1.8 is the most accurate (0.1%); ours 2.3%;
  Google Lens 16.5% (one page perfect, the other 36.6%); the best other Store Actor (stfgdev)
  18.8%.
- Japanese: NDLOCR-Lite is the most accurate (1.0% on the older pages, vertical 0.7%; 0.2% on the
  modern pages), ahead of Google Lens (2.0% / 1.5%) and our earlier pipeline (2.5%). Our Actor
  routes Japanese pages to NDLOCR-Lite since 2026-12-06 and scores the same. stfgdev scores
  9.1% / 10.6%.
- Tables: PaddleOCR-VL 1.8 returned all three tables exactly (0.0%, HTML tables); ours 0.5% with
  97% of cells exact (CSV). None of the Store Actors returns a table structure.
- Horizontal Chinese: Google Lens 0.1%; ours 0.1–0.3%; PaddleOCR-VL 1.3–1.7%, mostly from
  skipped lines.
- Speed on CPU: ours about 5–14 s per page; PaddleOCR-VL about 60–150 s.

## Cost of the competitor runs

2026-11-27: about US$0.26 (16 pages × 4 Actors + 6 Google Lens pages).
2026-12-05: about US$0.21 (stfgdev 16 pages; 4 Actors and Google Lens on the 6 Japanese v2 pages).
2026-12-06: NDLOCR-Lite run locally, no cost.
2026-12-08: PaddleOCR-VL 1.8 run locally, no cost.
2026-12-09: modern Japanese pages, all three local engines, no cost. Rerun of all Store Actors
and Google Lens on all 20 pages: about US$0.60 (Google Lens about $0.15–0.21 for 21 single-page
runs, steadydata $0.15 in two runs, zenomastro $0.10, gochujang $0.10 for both modes, stfgdev
$0.06).

## Raw outputs

`results/` holds every engine's raw text, one JSON file per engine mapping page id to text, all
covering the same 20 pages:

- local engines: our pipeline (`ours_build-0.0.6_*.json`), NDLOCR-Lite and PaddleOCR-VL 1.8 (plus
  its original markdown in `paddleocr-vl-1.8_markdown/`);
- Store Actors, 2026-12-09: `stfgdev_*`, `steadydata_*`, `gochujang-rapidocr_*`,
  `gochujang-tesseract_*`, `zenomastro_*` and `google-lens_zen-studio_*`. The text is the Actor's
  own `text` field (`fullText` for Google Lens), unchanged; pages an Actor failed on are empty
  strings. `store-actors_2026-12-09_runs.json` lists the Apify run IDs.

Rescore with `python scripts/score_outputs.py results/<file>.json`.
The Store Actor outputs from 2026-11-27 and 2026-12-05 were scored directly and not saved; the
2026-12-09 rerun replaces them and gives the same scores.
