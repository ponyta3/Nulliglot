"""Parse the te.wikisource pages-articles dump: write Index pages (ns 106) and Page: pages (ns 104) with quality level.
Usage: parse_dump.py <dump.xml.bz2> <outdir>"""
import bz2, json, re, sys, os
import xml.etree.ElementTree as ET
src, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True)
Q = re.compile(r'<pagequality level="(\d)"')
fi = open(f"{out}/indexes.jsonl", "w", encoding="utf8"); fp = open(f"{out}/pages.jsonl", "w", encoding="utf8")
n = [0, 0]
with bz2.open(src, "rb") as f:
    for ev, el in ET.iterparse(f, events=("end",)):
        if not el.tag.endswith("}page"): continue
        g = lambda t: next((c for c in el.iter() if c.tag.endswith("}" + t)), None)
        ns = g("ns").text; title = g("title").text; tx = g("text"); text = tx.text or "" if tx is not None else ""
        if ns == "106" and g("redirect") is None:
            fi.write(json.dumps({"title": title, "text": text}, ensure_ascii=False) + "\n"); n[0] += 1
        elif ns == "104":
            m = Q.search(text)
            fp.write(json.dumps({"title": title, "q": int(m.group(1)) if m else -1, "text": text}, ensure_ascii=False) + "\n"); n[1] += 1
        el.clear()
print("indexes", n[0], "pages", n[1])
