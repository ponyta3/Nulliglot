"""Mine the converter/OCR disagreement sites for systematic patterns (used on the dev split while repairing tables).
Usage: python -I patterns.py <test_dir> <cmp.json> [family] [topN]
Prints unmapped byte codes by frequency and the most frequent character-level differences with examples and raw codes."""
import json, sys, collections, difflib, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from textcmp import toks, PUA, TE
tdir, f = sys.argv[1:3]; fam = sys.argv[3] if len(sys.argv) > 3 else None; N = int(sys.argv[4]) if len(sys.argv) > 4 else 40
d = json.load(open(f)); pages = {}; unm = collections.Counter(); pat = collections.Counter(); ex = collections.defaultdict(list)
for s in d["sites"]:
    if fam and s["fam"] != fam: continue
    k = (s["key"], s["page"])
    if k not in pages: pages[k] = json.load(open(f"{tdir}/{s['key']}/p{s['page']:04d}.json"))
    l = pages[k]["lines"][s["line"]]
    for ch in s["conv"]:
        if "" <= ch <= "": unm[ord(ch) - 0xE000] += 1
    a, b = s["conv"], s["ocr"]
    if len(a.split()) != 1 or len(b.split()) != 1: pat[("<multi>", "")] += 0; continue
    raw = next((w["raw"] for w in l["words"] if toks(w["t"]) and a in toks(w["t"])), None)
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag == "equal": continue
        key = (a[i1:i2], b[j1:j2]); pat[key] += 1
        if len(ex[key]) < 3: ex[key].append((a, b, s["key"], raw))
print("unmapped codes (code: uses in disagreement sites):", unm.most_common(40))
for (x, y), n in pat.most_common(N):
    if n == 0: continue
    print(f"{n:4}  conv[{x}] -> ocr[{y}]   e.g. " + " | ".join(f"{a} ~ {b} ({k}) {r}" for a, b, k, r in ex[(x, y)][:2]))
