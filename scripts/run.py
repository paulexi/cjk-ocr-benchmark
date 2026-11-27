"""Run OCR engines over the benchmark and score CER.

usage: python run.py ENGINE [ids-substring]
ENGINE: rapid | tess
Writes results/<engine>/<page>_<variant>.txt and results/<engine>.jsonl
"""
import json, os, subprocess, sys, time, unicodedata
from rapidfuzz.distance import Levenshtein

BASE = "/home/claude/ocrbench"
TESS_LANG = {"zh-Hant": "chi_tra", "zh-Hans": "chi_sim", "ja": "jpn"}


def norm(s):
    s = unicodedata.normalize("NFKC", s)
    return "".join(c for c in s if not c.isspace())


def is_punct(c):
    return unicodedata.category(c)[0] in "PSZ"


def scores(pred, gt):
    p, g = norm(pred), norm(gt)
    cer = Levenshtein.distance(p, g) / max(1, len(g))
    pn = "".join(c for c in p if not is_punct(c))
    gn = "".join(c for c in g if not is_punct(c))
    cer_np = Levenshtein.distance(pn, gn) / max(1, len(gn))
    # order-independent: multiset char error (insertions+deletions+subs as bag diff)
    from collections import Counter
    cp, cg = Counter(gn), Counter(pn)
    bag = (sum((cp - cg).values()) + sum((cg - cp).values())) / 2 / max(1, len(gn))
    return {"cer": round(cer, 4), "cer_np": round(cer_np, 4), "bag": round(bag, 4)}


_rapid = None


def rapid_ocr(path, mode_hint=None):
    global _rapid
    if _rapid is None:
        from rapidocr import RapidOCR
        _rapid = RapidOCR(params={"Global.log_level": "error"})
    r = _rapid(path)
    if r.boxes is None:
        return ""
    items = []
    for box, txt in zip(r.boxes, r.txts):
        xs, ys = [p[0] for p in box], [p[1] for p in box]
        items.append((min(xs), min(ys), max(xs), max(ys), txt))
    # orientation: vertical if most boxes are tall
    tall = sum(1 for x0, y0, x1, y1, _ in items if (y1 - y0) > 1.5 * (x1 - x0))
    vertical = tall > len(items) / 2
    if vertical:
        # columns right->left, then top->bottom; group by x-center
        items.sort(key=lambda t: (-(t[0] + t[2]) / 2))
        cols, cur, last = [], [], None
        for it in items:
            cx = (it[0] + it[2]) / 2
            w = it[2] - it[0]
            if last is not None and abs(cx - last) > 0.6 * w:
                cols.append(cur)
                cur = []
            cur.append(it)
            last = cx
        if cur:
            cols.append(cur)
        return "\n".join("".join(t[4] for t in sorted(c, key=lambda t: t[1])) for c in cols)
    # horizontal: rows top->bottom grouped by y-center, then left->right
    items.sort(key=lambda t: (t[1] + t[3]) / 2)
    rows, cur, last = [], [], None
    for it in items:
        cy = (it[1] + it[3]) / 2
        h = it[3] - it[1]
        if last is not None and abs(cy - last) > 0.5 * h:
            rows.append(cur)
            cur = []
        cur.append(it)
        last = cy
    if cur:
        rows.append(cur)
    return "\n".join("\t".join(t[4] for t in sorted(r, key=lambda t: t[0])) for r in rows)


def tess_ocr(path, lang, mode, psm="3"):
    l = TESS_LANG[lang]
    if mode == "v":
        l, psm = {"ja": "jpn_vert", "zh-Hant": "chi_tra_vert", "zh-Hans": "chi_sim_vert"}[lang], "5"
    env = dict(os.environ, TESSDATA_PREFIX="/home/claude/tessdata_extra")
    out = subprocess.run(["tesseract", path, "-", "-l", l, "--psm", psm],
                         capture_output=True, text=True, env=env).stdout
    return out


def detect_lang(text):
    import opencc
    kana = sum(1 for c in text if "\u3040" <= c <= "\u30ff")
    han = sum(1 for c in text if "\u4e00" <= c <= "\u9fff")
    if kana > 0.05 * max(1, han + kana):
        return "ja"
    s = opencc.OpenCC("t2s").convert(text)
    diff = sum(1 for a, b in zip(text, s) if a != b)
    return "zh-Hant" if diff > 0.02 * max(1, han) else "zh-Hans"


def hybrid_ocr(path):
    """Ours v2: PP-OCRv6 for horizontal/tables; auto-route vertical pages to tesseract *_vert."""
    txt = rapid_ocr(path)
    r = _rapid(path)
    boxes = r.boxes if r.boxes is not None else []
    tall = sum(1 for b in boxes if (max(p[1] for p in b) - min(p[1] for p in b)) > 1.5 * (max(p[0] for p in b) - min(p[0] for p in b)))
    if len(boxes) and tall > len(boxes) / 2:
        lang = detect_lang(txt)
        l = {"ja": "jpn_vert", "zh-Hant": "chi_tra_vert", "zh-Hans": "chi_sim_vert"}[lang]
        env = dict(os.environ, TESSDATA_PREFIX="/home/claude/tessdata_extra")
        return subprocess.run(["tesseract", path, "-", "-l", l, "--psm", "5"],
                              capture_output=True, text=True, env=env).stdout
    return txt


def main():
    eng = sys.argv[1]
    filt = sys.argv[2] if len(sys.argv) > 2 else ""
    meta = json.load(open(f"{BASE}/data/meta.json"))
    os.makedirs(f"{BASE}/results/{eng}", exist_ok=True)
    out = open(f"{BASE}/results/{eng}.jsonl", "a")
    for m in meta:
        if filt not in m["id"]:
            continue
        gt = open(f"{BASE}/data/gt/{m['id']}.txt").read()
        for var in ("clean", "scan"):
            img = f"{BASE}/data/img/{m['id']}_{var}.png"
            t0 = time.time()
            pred = (rapid_ocr(img) if eng == "rapid" else hybrid_ocr(img) if eng == "hybrid" else
                    tess_ocr(img, m["lang"], m["mode"], "6" if eng == "tess6" else "3"))
            dt = time.time() - t0
            open(f"{BASE}/results/{eng}/{m['id']}_{var}.txt", "w").write(pred)
            rec = {"id": m["id"], "cat": m["cat"], "var": var, "sec": round(dt, 2), **scores(pred, gt)}
            out.write(json.dumps(rec) + "\n")
            out.flush()
            print(rec, flush=True)


if __name__ == "__main__":
    main()
