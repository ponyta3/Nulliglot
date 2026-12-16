"""Titles of Telugu Wikisource books from the local dump: Index pages (ns of 'సూచిక:') and main-namespace root pages.
Usage: ul_ws_titles.py dump.bz2 out.tsv"""
import bz2, re, sys
src, out = sys.argv[1:3]; n = 0
with bz2.open(src, "rt", encoding="utf8") as f, open(out, "w", encoding="utf8") as o:
    t = None
    for line in f:
        m = re.search(r"<title>(.*?)</title>", line)
        if m: t = m.group(1); continue
        m = re.search(r"<ns>(\d+)</ns>", line)
        if m and t is not None:
            ns = m.group(1)
            if t.startswith("సూచిక:"): o.write("index\t" + t.split(":", 1)[1] + "\n"); n += 1
            elif ns == "0" and "/" not in t: o.write("main\t" + t + "\n"); n += 1
            t = None
print(n)
