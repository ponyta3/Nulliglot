"""Extract author pages (ns 102) from the te.wikisource dump. Usage: ws_authors_raw.py dump.bz2 out.jsonl"""
import bz2, json, sys, re
src, out = sys.argv[1:3]
n = 0
with bz2.open(src, "rt", encoding="utf8") as f, open(out, "w", encoding="utf8") as o:
    buf = None
    for line in f:
        if "<page>" in line: buf = []
        if buf is not None: buf.append(line)
        if "</page>" in line and buf is not None:
            s = "".join(buf); buf = None
            if "<ns>102</ns>" in s:
                t = re.search(r"<title>(.*?)</title>", s).group(1)
                m = re.search(r"<text[^>]*>(.*?)</text>", s, re.S)
                red = re.search(r'<redirect title="(.*?)"', s)
                o.write(json.dumps({"title": t, "redirect": red.group(1) if red else None, "text": (m.group(1) if m else "")[:6000]}, ensure_ascii=False) + "\n"); n += 1
print(n)
