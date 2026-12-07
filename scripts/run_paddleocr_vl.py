"""Run PaddleOCR-VL (official PaddleOCR pipeline: layout detection + VL recognition) on the pages.

usage: PVL_CONFIG=scripts/paddleocr_vl_1.8_cpu.yaml python scripts/run_paddleocr_vl.py images OUT_DIR PAGE_ID...
Tested with paddlepaddle 3.3.1, paddleocr 3.8.0, torch 2.15, transformers 5.26 on a 2-vCPU machine.
paddleocr_vl_1.8_cpu.yaml is the stock PaddleOCR-VL-1.8 pipeline config with the VL model run
through the transformers engine in bfloat16 (the default paddle engine loads float32 weights on
CPU and needed more than 6 GB of memory). Orientation, unwarping and chart parsing off (defaults
of the official online demo). Writes one markdown file per page; scripts/md_to_text.py turns them
into the JSON that scripts/score_outputs.py scores.
"""
import os, sys, time, json
os.environ.setdefault("PADDLE_PDX_MODEL_SOURCE", "huggingface")
from paddleocr import PaddleOCRVL
if os.environ.get("PVL_BF16"):
    import paddlex.inference.models.doc_vlm.predictor as _p
    _p.is_bfloat16_available = lambda device: True
img_dir, out_dir = sys.argv[1], sys.argv[2]
pages = sys.argv[3:]
cfg = os.environ.get("PVL_CONFIG")
kw = dict(use_doc_orientation_classify=False, use_doc_unwarping=False, use_chart_recognition=False)
pipe = PaddleOCRVL(paddlex_config=cfg, **kw) if cfg else PaddleOCRVL(pipeline_version="v1.8", **kw)
for p in pages:
    dst = os.path.join(out_dir, p + ".md")
    if os.path.exists(dst): continue
    t = time.time()
    res = pipe.predict(os.path.join(img_dir, p + "_scan.jpg"))
    md = "\n\n".join(r.markdown["markdown_texts"] if isinstance(r.markdown, dict) else str(r.markdown) for r in res)
    open(dst, "w").write(md)
    print(p, round(time.time() - t, 1), "s", len(md), flush=True)
print("ALL DONE", flush=True)
