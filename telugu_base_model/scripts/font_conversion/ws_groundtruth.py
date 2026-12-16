"""Typed ground truth from Telugu Wikisource for test PDFs that are transcribed there (Page:<file>.pdf/<n>, n = 1-based PDF page).
Usage: python -I ws_groundtruth.py <dump.xml.bz2> <pilot_scripts_dir> <test_dir>
Writes <test_dir>/<key>/pNNNN.gt.txt (cleaned wikitext) + pNNNN.gt.json {"level": proofread level} for every page found,
for ALL pages of the files (so more than the 4 test pages can be scored)."""
import bz2, json, re, sys, os, html
sys.path.insert(0, sys.argv[2])
from textnorm import clean_wiki
dump, tdir = sys.argv[1], sys.argv[3]
ts = json.load(open(f"{tdir}/testset.json"))
want = {}
for key, m in ts.items():
    if m.get("host") == "commons.wikimedia.org" and m.get("file"): want[m["file"].replace("_", " ")] = key
print(want)
buf = []; inpage = False; found = {}
for line in bz2.open(dump, "rt", encoding="utf8", errors="replace"):
    if "<page>" in line: inpage = True; buf = []
    if inpage: buf.append(line)
    if "</page>" in line and inpage:
        inpage = False; page = "".join(buf); m = re.search(r"<title>([^<]*)</title>", page)
        if not m: continue
        t = html.unescape(m.group(1)); mm = re.match(r"^[^:]+:(.+\.pdf)/(\d+)$", t)
        if not mm or mm.group(1) not in want: continue
        key = want[mm.group(1)]; n = int(mm.group(2)) - 1
        tx = re.search(r"<text[^>]*>(.*?)</text>", page, re.S)
        if not tx: continue
        raw = html.unescape(tx.group(1)); lv = re.search(r'pagequality level="(\d)"', raw)
        os.makedirs(f"{tdir}/{key}/gt", exist_ok=True)
        open(f"{tdir}/{key}/gt/p{n:04d}.gt.txt", "w", encoding="utf8").write(clean_wiki(raw))
        found.setdefault(key, {})[n] = int(lv.group(1)) if lv else -1
for key, d in found.items():
    json.dump(d, open(f"{tdir}/{key}/gt/levels.json", "w")); import collections
    print(key, len(d), "pages; levels", dict(collections.Counter(d.values())))
