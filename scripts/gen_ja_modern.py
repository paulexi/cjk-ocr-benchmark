"""Generate modern Japanese pages (jpm_h_00..01 horizontal, jpm_v_00..01 vertical) from current statute text.

Why: the v2 Japanese pages are Meiji/Taisho literature only. These pages use a current statute,
the Income Tax Act (所得税法, 昭和四十年法律第三十三号, revision in force from 2026-08-12), so the
benchmark also covers modern Japanese typesetting and vocabulary.

Source: e-Gov 法令検索 (Digital Agency, https://laws.e-gov.go.jp/law/340AC0000000033), via the
text export published by okamyuji/egov-law-sync (GitHub release
law-340AC0000000033-20260923T124159Z, laws-text.zip, MIT tooling). Statutes are not subject to
copyright in Japan (Copyright Act Art. 13); e-Gov content is also offered under the Public Data
License 1.0 (attribution: e-Gov 法令検索, デジタル庁).

Rendering and degradation are the same as gen.py.

usage: python gen_ja_modern.py LAW_MARKDOWN OUT_DIR
"""
import importlib.util
import json
import os
import random
import re
import sys

spec = importlib.util.spec_from_file_location("gen", os.path.join(os.path.dirname(__file__), "gen.py"))
gen = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gen)


def articles(md):
    """Yield (article heading, [paragraphs]) for each 条 in the law markdown."""
    body = md.split("\n---\n", 1)[-1]
    body = re.split(r"^## 附則", body, maxsplit=1, flags=re.M)[0]  # main provisions only
    out, cur = [], None
    for line in body.splitlines():
        if line.startswith("#### "):
            cur = [line[5:].strip(), []]
            out.append(cur)
        elif line.startswith("#"):
            cur = None
        elif cur is not None and line.strip():
            text = re.sub(r"^\s*-\s+", "", line).strip()
            text = gen.clean_text(text)
            if text:
                cur[1].append(text)
    return [(h, p) for h, p in out if p]


def main():
    src, out = sys.argv[1], sys.argv[2]
    os.makedirs(f"{out}/images", exist_ok=True)
    os.makedirs(f"{out}/ground_truth", exist_ok=True)
    rng = random.Random(20261209)
    arts = articles(open(src, encoding="utf-8").read())
    print(len(arts), "articles")
    sources = []
    starts = rng.sample(range(len(arts) - 40), 4)
    for (cat, mode, k), start in zip((("jpm_h", "h", 0), ("jpm_h", "h", 1),
                                      ("jpm_v", "v", 0), ("jpm_v", "v", 1)), starts):
        paras = []
        for head, ps in arts[start:start + 40]:
            paras.append(gen.clean_text(head))
            paras.extend(ps)
        fontspec = rng.choice(gen.FONTS["ja"][:2] if mode == "v" else gen.FONTS["ja"])
        size = rng.choice([22, 24, 26, 28])
        fn = gen.render_horizontal if mode == "h" else gen.render_vertical
        img, gt = fn(paras, fontspec, size, rng)
        pid = f"{cat}_{k:02d}"
        gen.degrade(img, rng).save(f"{out}/images/{pid}_scan.jpg", quality=95)
        open(f"{out}/ground_truth/{pid}.txt", "w", encoding="utf-8").write(gt)
        sources.append({"id": pid, "law": "所得税法", "law_id": "340AC0000000033",
                        "revision_id": "340AC0000000033_20260812_508AC0000000064",
                        "first_article": arts[start][0], "font": fontspec[2], "size": size})
        print(pid, arts[start][0], fontspec[2], size, len(gt))
    json.dump(sources, open(f"{out}/ja_modern_sources.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
