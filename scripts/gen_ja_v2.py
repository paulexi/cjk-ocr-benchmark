"""Regenerate the Japanese pages (v2) from works that are public domain in both Japan and the US.

Why: v1 drew random Aozora Bunko texts, some of them first published after 1930. Those are public
domain in Japan but may still be under copyright in the United States. v2 only uses original works
(not translations) by authors who died before 1931 and whose works were therefore all published
before 1931:

  - 夏目漱石 Natsume Soseki (1867-1916)   Aozora card 000148
  - 森鴎外 Mori Ogai (1862-1922)           Aozora card 000129
  - 芥川龍之介 Akutagawa Ryunosuke (1892-1927) Aozora card 000879
  - 樋口一葉 Higuchi Ichiyo (1872-1896)    Aozora card 000064

In addition, a work is used only if its Aozora file records a first publication (初出) dated 1930
or earlier, which excludes manuscripts first published long after the author's death.

Rendering and degradation are the same as gen.py. Page ids are unchanged (jp_h_00..02, jp_v_00..02).

usage: python gen_ja_v2.py AOZORA_TEXT_DIR OUT_DIR
"""
import glob
import importlib.util
import json
import os
import random
import re
import sys

spec = importlib.util.spec_from_file_location("gen", os.path.join(os.path.dirname(__file__), "gen.py"))
gen = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gen)

AUTHORS = {"000148": "夏目漱石", "000129": "森鴎外", "000879": "芥川龍之介", "000064": "樋口一葉"}


def works(root):
    out = []
    for card, author in AUTHORS.items():
        for f in sorted(glob.glob(f"{root}/cards/{card}/**/*.txt", recursive=True)):
            try:
                t = open(f, "rb").read().decode("cp932")
            except UnicodeDecodeError:
                continue
            head = t.splitlines()[:2]
            if len(head) < 2 or head[1].strip() != author:  # originals only (no translations)
                continue
            title = head[0].strip()
            m = re.search(r"初出：[^\n]*\n[^\n]*", t.split("底本：")[-1])
            year = re.search(r"(1[89]\d\d)", m.group(0)) if m else None
            if not year or int(year.group(1)) > 1930:
                continue
            parts = re.split(r"-{20,}", t)
            body = parts[2] if len(parts) >= 3 else t
            body = body.split("底本：")[0]
            body = re.sub(r"《[^》]*》", "", body)
            body = re.sub(r"［＃[^］]*］", "", body).replace("｜", "")
            # skip lines with gaiji notes (※) or Aozora's ASCII-art repeat marks (／＼, ／″＼)
            paras = [gen.clean_text(l) for l in body.splitlines()
                     if "※" not in l and "／＼" not in l and "／″＼" not in l]
            paras = [p for p in paras if p]
            if sum(map(len, paras)) > 800:
                out.append({"author": author, "title": title, "first_published": int(year.group(1)),
                            "file": os.path.relpath(f, root), "paras": paras})
    return out


def main():
    root, out = sys.argv[1], sys.argv[2]
    os.makedirs(f"{out}/images", exist_ok=True)
    os.makedirs(f"{out}/ground_truth", exist_ok=True)
    rng = random.Random(20261128)
    pool = works(root)
    rng.shuffle(pool)
    print(len(pool), "eligible works")
    sources = []
    used = 0
    for cat, mode in (("jp_h", "h"), ("jp_v", "v")):
        for k in range(3):
            w = pool[used]
            used += 1
            fontspec = rng.choice(gen.FONTS["ja"][:2] if mode == "v" else gen.FONTS["ja"])
            size = rng.choice([22, 24, 26, 28])
            doc = w["paras"]
            start = rng.randint(0, max(0, len(doc) - 5))
            paras = doc[start:] + doc[:start]
            fn = gen.render_horizontal if mode == "h" else gen.render_vertical
            img, gt = fn(paras, fontspec, size, rng)
            pid = f"{cat}_{k:02d}"
            gen.degrade(img, rng).save(f"{out}/images/{pid}_scan.jpg", quality=95)
            open(f"{out}/ground_truth/{pid}.txt", "w", encoding="utf-8").write(gt)
            sources.append({"id": pid, "author": w["author"], "title": w["title"],
                            "first_published": w["first_published"],
                            "aozora_file": w["file"], "font": fontspec[2], "size": size})
            print(pid, w["author"], w["title"], w["first_published"], fontspec[2], size)
    json.dump(sources, open(f"{out}/ja_sources.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
