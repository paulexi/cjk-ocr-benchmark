"""Generate a CJK OCR benchmark: rendered pages with exact ground truth.

Sources (public domain / not copyrightable):
  - Taiwan laws (kong0107/mojLawSplitJSON) -> zh-Hant
  - PRC laws (LawRefBook/laws)              -> zh-Hans
  - Aozora Bunko (aozorahack/aozorabunko_text) -> ja
Each page is produced twice: "clean" (digital-born render) and "scan" (degraded).
"""
import glob, json, os, random, re, unicodedata
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = "/home/claude/ocrbench/data"
W, H, M = 1240, 1754, 110  # A4 @150dpi, margin
SANS = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
SERIF = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc"
WQY = "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc"
IPA = "/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf"
FONTS = {  # (path, index, label)
    "zh-Hant": [(SANS, 3, "NotoSansTC"), (SERIF, 3, "NotoSerifTC"), (WQY, 0, "WenQuanYi")],
    "zh-Hans": [(SANS, 2, "NotoSansSC"), (SERIF, 2, "NotoSerifSC"), (WQY, 0, "WenQuanYi")],
    "ja": [(SANS, 0, "NotoSansJP"), (SERIF, 0, "NotoSerifJP"), (IPA, 0, "IPAGothic")],
}


def ok_char(c):
    # keep only chars every font here can render
    return unicodedata.category(c)[0] in "LNPS" or c == " "


def clean_text(s):
    s = unicodedata.normalize("NFC", s)
    s = "".join(c for c in s if ok_char(c))
    return re.sub(r"\s+", "", s)


def tw_paragraphs():
    out = []
    for f in sorted(glob.glob("/home/claude/kong0107/mojlawsplitjson/FalVMingLing/*.json")):
        d = json.load(open(f))
        paras = [d["法規名稱"]]
        for a in d.get("法規內容", []):
            if "條文內容" in a:
                no = a.get("條號", "")
                head = no if "條" in no else f"第{no}條"
                paras.append(head + " " + a["條文內容"])
        out.append([clean_text(p) for p in paras if clean_text(p)])
    return out


def cn_paragraphs():
    out = []
    for f in sorted(glob.glob("/home/claude/lawrefbook/laws/**/*.md", recursive=True)):
        t = open(f, encoding="utf-8").read()
        if "<!-- INFO END -->" in t:
            t = t.split("<!-- INFO END -->", 1)[1]
        paras = [clean_text(re.sub(r"^#+", "", l)) for l in t.splitlines()]
        out.append([p for p in paras if p])
    return out


def jp_paragraphs():
    out = []
    for f in sorted(glob.glob("/home/claude/aozorahack/aozorabunko_text/cards/**/*.txt", recursive=True)):
        raw = open(f, "rb").read()
        try:
            t = raw.decode("cp932")
        except UnicodeDecodeError:
            continue
        parts = re.split(r"-{20,}", t)
        body = parts[2] if len(parts) >= 3 else t
        body = body.split("底本：")[0]
        body = re.sub(r"《[^》]*》", "", body)
        body = re.sub(r"［＃[^］]*］", "", body).replace("｜", "")
        paras = [clean_text(l) for l in body.splitlines() if "※" not in l]
        paras = [p for p in paras if p]
        if sum(map(len, paras)) > 800:
            out.append(paras)
    return out


def flow_lines(paras, font, maxw):
    """Greedy wrap by measured width; returns list of lines."""
    lines = []
    for p in paras:
        cur = ""
        for ch in p:
            if font.getlength(cur + ch) > maxw and cur:
                lines.append(cur)
                cur = ch
            else:
                cur += ch
        if cur:
            lines.append(cur)
    return lines


def render_horizontal(paras, fontspec, size, rng):
    font = ImageFont.truetype(fontspec[0], size, index=fontspec[1])
    lh = int(size * rng.uniform(1.45, 1.8))
    nlines = (H - 2 * M) // lh
    lines = flow_lines(paras, font, W - 2 * M)[:nlines]
    img = Image.new("L", (W, H), 255)
    d = ImageDraw.Draw(img)
    for i, l in enumerate(lines):
        d.text((M, M + i * lh), l, font=font, fill=0)
    return img, "\n".join(lines)


def render_vertical(paras, fontspec, size, rng):
    font = ImageFont.truetype(fontspec[0], size, index=fontspec[1])
    colw = int(size * rng.uniform(1.5, 1.8))
    per_col = (H - 2 * M) // size - 1
    ncols = (W - 2 * M) // colw
    cols = []
    for p in paras:  # each paragraph starts a new column
        for i in range(0, len(p), per_col):
            cols.append(p[i : i + per_col])
    cols = cols[:ncols]
    img = Image.new("L", (W, H), 255)
    d = ImageDraw.Draw(img)
    for i, c in enumerate(cols):
        x = W - M - (i + 1) * colw + (colw - size) // 2
        d.text((x, M), c, font=font, fill=0, direction="ttb", features=["vert"])
    return img, "\n".join(cols)


def render_table(words, fontspec, size, rng):
    font = ImageFont.truetype(fontspec[0], size, index=fontspec[1])
    headers = ["項目", "地區", "數量", "單價", "金額", "日期", "備註"]
    ncol, nrow = len(headers), rng.randint(14, 20)
    colw = (W - 2 * M) // ncol
    rowh = int(size * 2.2)
    rows = [headers]
    for _ in range(nrow):
        q, p = rng.randint(1, 9999), rng.randint(10, 99999)
        rows.append([
            rng.choice(words), rng.choice(words[:40]), f"{q:,}", f"{p:,}", f"{q*p:,}",
            f"{rng.randint(2019,2026)}/{rng.randint(1,12):02d}/{rng.randint(1,28):02d}",
            rng.choice(words) if rng.random() < 0.6 else "",
        ])
    img = Image.new("L", (W, H), 255)
    d = ImageDraw.Draw(img)
    gt_rows = []
    for r, row in enumerate(rows):
        y = M + r * rowh
        cells = []
        for c, txt in enumerate(row):
            x = M + c * colw
            while txt and font.getlength(txt) > colw - 10:
                txt = txt[:-1]
            d.text((x + 6, y + (rowh - size) // 2), txt, font=font, fill=0)
            cells.append(txt)
        gt_rows.append("\t".join(cells))
    for r in range(len(rows) + 1):
        d.line([(M, M + r * rowh), (M + ncol * colw, M + r * rowh)], fill=0, width=2)
    for c in range(ncol + 1):
        d.line([(M + c * colw, M), (M + c * colw, M + len(rows) * rowh)], fill=0, width=2)
    return img, "\n".join(gt_rows)


def degrade(img, rng):
    """Simulate a mediocre office scan / phone photo of a printout."""
    a = img.rotate(rng.uniform(-1.8, 1.8), resample=Image.BICUBIC, fillcolor=255, expand=False)
    scale = rng.uniform(0.55, 0.75)  # ~85-110 dpi effective
    small = a.resize((int(W * scale), int(H * scale)), Image.BILINEAR)
    a = small.resize((W, H), Image.BILINEAR).filter(ImageFilter.GaussianBlur(rng.uniform(0.5, 1.0)))
    arr = np.asarray(a).astype(np.float32)
    yy, xx = np.mgrid[0:H, 0:W]
    shade = 1 - rng.uniform(0.05, 0.22) * (xx / W if rng.random() < 0.5 else yy / H)
    arr = arr * shade + np.random.default_rng(rng.randint(0, 10**9)).normal(0, rng.uniform(6, 14), arr.shape)
    arr = np.clip(arr * rng.uniform(0.85, 1.0) + rng.uniform(0, 25), 0, 255).astype(np.uint8)
    out = Image.fromarray(arr)
    tmp = "/tmp/_deg.jpg"
    out.save(tmp, quality=rng.randint(30, 55))
    return Image.open(tmp).convert("L")


def main():
    rng = random.Random(20261127)
    os.makedirs(f"{OUT}/img", exist_ok=True)
    os.makedirs(f"{OUT}/gt", exist_ok=True)
    tw, cn, jp = tw_paragraphs(), cn_paragraphs(), jp_paragraphs()
    tw_long = [d for d in tw if sum(map(len, d)) > 600]
    words = sorted({p[i : i + rng.randint(2, 6)] for d in tw for p in d for i in range(0, len(p) - 6, 37)})
    rng.shuffle(words)
    plan = [("tw_h", "zh-Hant", "h", 12), ("cn_h", "zh-Hans", "h", 8), ("jp_h", "ja", "h", 8),
            ("jp_v", "ja", "v", 6), ("tw_v", "zh-Hant", "v", 6), ("tw_table", "zh-Hant", "t", 10)]
    pools = {"zh-Hant": tw_long, "zh-Hans": cn, "ja": jp}
    meta = []
    for cat, lang, mode, n in plan:
        docs = pools[lang][:]
        rng.shuffle(docs)
        for k in range(n):
            fontspec = rng.choice(FONTS[lang][:2] if mode == "v" else FONTS[lang])  # WQY/IPA lack vertical metrics
            size = rng.choice([22, 24, 26, 28])
            if mode == "t":
                img, gt = render_table(words, fontspec, size, rng)
            else:
                doc = docs[k % len(docs)]
                start = rng.randint(0, max(0, len(doc) - 5))
                paras = doc[start:] + doc[:start]
                fn = render_horizontal if mode == "h" else render_vertical
                img, gt = fn(paras, fontspec, size, rng)
            pid = f"{cat}_{k:02d}"
            img.save(f"{OUT}/img/{pid}_clean.png")
            degrade(img, rng).save(f"{OUT}/img/{pid}_scan.png")
            open(f"{OUT}/gt/{pid}.txt", "w").write(gt)
            meta.append({"id": pid, "cat": cat, "lang": lang, "mode": mode,
                         "font": fontspec[2], "size": size, "chars": len(gt.replace("\n", "").replace("\t", ""))})
    json.dump(meta, open(f"{OUT}/meta.json", "w"), ensure_ascii=False, indent=1)
    print(len(meta), "pages x2 versions;", sum(m["chars"] for m in meta), "chars")


if __name__ == "__main__":
    main()
