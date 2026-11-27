"""Summarize CER by engine x category x variant (char-weighted)."""
import json, sys
from collections import defaultdict

BASE = "/home/claude/ocrbench"
meta = {m["id"]: m for m in json.load(open(f"{BASE}/data/meta.json"))}
engines = sys.argv[1:] or ["rapid", "tess"]
agg = defaultdict(lambda: [0.0, 0.0, 0.0, 0])  # err chars, total chars, secs, n
for e in engines:
    for line in open(f"{BASE}/results/{e}.jsonl"):
        r = json.loads(line)
        n = meta[r["id"]]["chars"]
        for key in [(e, r["cat"], r["var"]), (e, "ALL", r["var"]), (e, r["cat"], "both")]:
            a = agg[key]
            a[0] += r["cer"] * n
            a[1] += n
            a[2] += r["sec"]
            a[3] += 1
cats = ["tw_h", "cn_h", "jp_h", "tw_v", "jp_v", "tw_table", "ALL"]
print(f"{'category':10s} {'var':6s} " + " ".join(f"{e:>14s}" for e in engines))
for c in cats:
    for v in ("clean", "scan"):
        row = []
        for e in engines:
            a = agg.get((e, c, v))
            row.append(f"{100*a[0]/a[1]:6.2f}% {a[2]/a[3]:4.1f}s" if a else "-")
        print(f"{c:10s} {v:6s} " + " ".join(f"{x:>14s}" for x in row))
