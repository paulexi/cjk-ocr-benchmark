"""Convert PaddleOCR-VL markdown to plain text for CER scoring: HTML tables -> one line per row
with cells separated by tabs (same layout as the ground truth), images dropped, markdown marks removed."""
import html, json, os, re, sys

def table_rows(tbl):
    rows = []
    for tr in re.findall(r"<tr.*?>(.*?)</tr>", tbl, flags=re.S | re.I):
        cells = [html.unescape(re.sub(r"<[^>]+>", "", c)).strip()
                 for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", tr, flags=re.S | re.I)]
        rows.append(cells)
    return rows

def to_text(md):
    shapes = []
    def repl(m):
        rows = table_rows(m.group(0))
        shapes.append((len(rows), max((len(r) for r in rows), default=0)))
        return "\n".join("\t".join(r) for r in rows)
    s = re.sub(r"<table.*?</table>", repl, md, flags=re.S | re.I)
    s = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", s)               # images
    s = re.sub(r"<img[^>]*>", "", s, flags=re.I)
    s = re.sub(r"<[^>]+>", "", s)                            # other html (div align etc.)
    s = re.sub(r"^\s{0,3}#{1,6}\s*", "", s, flags=re.M)       # headings
    s = s.replace("**", "").replace("__", "")
    s = re.sub(r"\$+", "", s)                                 # math delimiters
    return html.unescape(s), shapes

if __name__ == "__main__":
    d = sys.argv[1]
    out, shapes = {}, {}
    for f in sorted(os.listdir(d)):
        if f.endswith(".md"):
            out[f[:-3]], shapes[f[:-3]] = to_text(open(os.path.join(d, f)).read())
    json.dump(out, open(sys.argv[2], "w"), ensure_ascii=False, indent=1)
    print({k: v for k, v in shapes.items() if v})
