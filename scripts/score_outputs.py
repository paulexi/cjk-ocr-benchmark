"""Score OCR outputs collected from Apify Actor runs.

usage: python scripts/score_outputs.py OUTPUTS.json [OUTPUTS.json ...]
Each OUTPUTS.json maps page id (e.g. "jp_v_00") to the engine's text for that page.
Prints character error rate per page and char-weighted per category (same metric as run.py:
NFKC, all whitespace removed, Levenshtein distance / ground-truth length).
"""
import json, os, sys, unicodedata
from collections import defaultdict
from rapidfuzz.distance import Levenshtein

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def norm(s):
    s = unicodedata.normalize("NFKC", s or "")
    return "".join(c for c in s if not c.isspace())


def cat(page_id):
    return page_id.rsplit("_", 1)[0]


def main():
    for path in sys.argv[1:]:
        out = json.load(open(path))
        agg = defaultdict(lambda: [0, 0])
        print(f"== {os.path.basename(path)}")
        for pid in sorted(out):
            g = norm(open(os.path.join(ROOT, "ground_truth", f"{pid}.txt"), encoding="utf-8").read())
            d = Levenshtein.distance(norm(out[pid]), g)
            print(f"  {pid:12s} {100 * d / len(g):6.2f}%")
            for k in (cat(pid), "ALL"):
                agg[k][0] += d
                agg[k][1] += len(g)
        for k, (d, n) in sorted(agg.items()):
            print(f"  [{k}] {100 * d / n:.1f}%")


if __name__ == "__main__":
    main()
