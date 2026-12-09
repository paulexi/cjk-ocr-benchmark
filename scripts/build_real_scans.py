"""Build real-scan benchmark pages: crop native scan, convert to JPEG, clean Wikisource wikitext."""
import json, re, sys
from PIL import Image
R = '/home/claude/ext/realscan/'
PUNCT = set('，。、；：？！「」『』（）《》〈〉“”‘’…—·,.;:?!()')
PAGES = {
 # id: (native image, wikitext title, crop fractions x0,y0,x1,y1, scale, strip_punct)
 'rs_tw_h_00':  ('nat/ind3-000.png', 'Page:ROC2003-06-01行政院原住民族委員會公報1.pdf/3', (0, 0, 1, 0.93), 1.0, False),
 'rs_tw_vh_00': ('nat/gaz5-000.png', 'Page:ROC1912-01-29臨時政府公報01.pdf/5', (0, 0, 1, 0.91), 1.0, True),
 'rs_tw_vh_01': ('nat/gaz6-000.png', 'Page:ROC1912-01-29臨時政府公報01.pdf/6', (0, 0, 1, 0.91), 1.0, True),
 'rs_tw_vc_00': ('nat/zz20.pnm', 'Page:Sibu Congkan0099-司馬光-資治通鑑-80-01.djvu/20', (0, 0, 1, 1), 0.5, False),
 'rs_tw_vc_01': ('nat/zz21.pnm', 'Page:Sibu Congkan0099-司馬光-資治通鑑-80-01.djvu/21', (0.07, 0, 1, 1), 0.5, False),
 'rs_jp_v_00':  ('nat/bsd40-000.png', 'Page:Bushido.pdf/40', (0, 0, 1, 0.90), 0.5, False),
 'rs_jp_v_01':  ('nat/bsd41-000.png', 'Page:Bushido.pdf/41', (0, 0, 1, 0.90), 0.5, False),
}

def tmpl(m):
    parts = m.group(1).split('|')
    name, args = parts[0].strip(), parts[1:]
    if name in ('SKchar',): return args[-1]
    if name in ('參', '!', 'x-larger', 'larger', 'right', 'center', 'lsp', '漏字', 'hin'):
        args = [a for a in args if not re.fullmatch(r'[\d.]+em', a)]
        return args[0] if args else ''
    return ''  # layout templates: Vtext2Start, SKQS footer, nopt, ...

def clean(t, strip_punct):
    t = re.sub(r'<noinclude>.*?</noinclude>', '', t, flags=re.S)
    t = re.sub(r'-\{(.*?)\}-', r'\1', t)
    t = re.sub(r'<section[^>]*/>', '\n', t)
    t = re.sub(r'^=+\s*(.*?)\s*=+\s*$', r'\1', t, flags=re.M)
    for _ in range(5):
        t = re.sub(r'\{\{([^{}]*)\}\}', tmpl, t)
    t = re.sub(r'<br\s*/?>', '\n', t)
    out = []
    for line in t.split('\n'):
        s = line.strip()
        if s.startswith(('{|', '|-', '|}')): continue
        if s.startswith('|'):
            s = re.sub(r'^\|\s*style="[^"]*"\s*\|', '', s)
            s = s.lstrip('|')
            s = s.replace('||', '\n')
        out.append(s)
    t = '\n'.join(out)
    t = t.replace('　', '')
    if strip_punct:
        t = ''.join(c for c in t if c not in PUNCT)
    t = re.sub(r'\n{2,}', '\n', t).strip('\n') + '\n'
    return t

wt = json.load(open(R + 'wikitext.json'))
meta = {}
for pid, (img, title, (x0, y0, x1, y1), sc, sp) in PAGES.items():
    im = Image.open(R + img).convert('L')
    W, H = im.size
    im = im.crop((int(x0 * W), int(y0 * H), int(x1 * W), int(y1 * H)))
    if sc != 1.0:
        im = im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS)
    im.save(R + f'out/images/{pid}_scan.jpg', quality=90)
    open(R + f'out/ground_truth/{pid}.txt', 'w', encoding='utf-8').write(clean(wt[title]['text'], sp))
    meta[pid] = {'wiki': wt[title]['wiki'], 'page': title, 'revid': wt[title]['revid'],
                 'quality': wt[title]['q'], 'size': im.size}
    print(pid, im.size, wt[title]['q'])
json.dump(meta, open(R + 'out/meta.json', 'w'), ensure_ascii=False, indent=1)
