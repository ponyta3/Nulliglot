"""Derive the table for the second Anu encoding ("anu7": Anu Script Manager 7 fonts, same typefaces, different byte layout)
from the Anu 6 table by matching glyph OUTLINES between fonts of the two encodings.
Usage: python -I derive_anu7.py <data_dir> [key,key,...]
Writes legacy2uni/tables/anu7.json and data/anu7_derivation.json (votes, unmatched glyphs)."""
import json, os, sys, collections, warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
warnings.filterwarnings("ignore")
import pymupdf
from legacy2uni.extract import FontIndex, page_glyphs
from legacy2uni.pipeline import Converter
from legacy2uni.engine import load_tables
from legacy2uni.sigs import Library
pymupdf.TOOLS.mupdf_display_errors(False)
D = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__))
ts = json.load(open(f"{D}/test/testset.json")); keys = sys.argv[2].split(",") if len(sys.argv) > 2 else sorted(ts)
tabs = load_tables(); tabs.pop("anu7", None); A6 = tabs["anu"]
lib = Library(); cand = []          # cand: fonts not readable with any current table
for key in keys:
    m = ts[key]
    if not m.get("legacy_pages"): continue
    doc = pymupdf.open(m["pdf"]); conv = Converter(tables=tabs); fidx = FontIndex(doc); use = collections.Counter()
    for p in range(0, len(doc), max(1, len(doc) // 30)):
        try: spans = page_glyphs(doc, p, fidx)
        except Exception: continue
        for sp in spans:
            conv.family(key, sp)
            for g in sp["glyphs"]: use[(sp["xref"], g["gid"])] += 1
    for (k, font, xref), fam in conv.cache.items():
        t = fidx.tabs.get(xref)
        if not t or not t["glyphs"]: continue
        named = sum(1 for g in t["glyphs"].values() if A6.code(None, g[0]) is not None) > 0.8 * len(t["glyphs"])
        if fam == "anu" and named: lib.add(font, t["glyphs"], lambda g: A6.code(None, g[0]))
        elif fam == "unknown" and len(t["glyphs"]) >= 25: cand.append((key, font, xref, t["glyphs"], {gid: n for (x, gid), n in use.items() if x == xref}, named))
print("library faces:", {f: len(v) for f, v in lib.faces.items()})
votes = collections.defaultdict(collections.Counter); unmatched = collections.Counter(); report = []
for key, font, xref, glyphs, use, named in cand:
    n, face = lib.best_face(glyphs)
    inked = sum(1 for g in glyphs.values() if not (g[2] == g[4] and g[3] == g[5]))
    report.append((key, font, len(glyphs), named, face, n, inked))
    if not named or n < 0.5 * inked: continue
    same = tot = 0
    for gid, g in glyphs.items():
        c7 = A6.code(None, g[0]); ms = lib.match(face, g) if c7 is not None else ()
        if len(ms) == 1: tot += 1; same += c7 in ms
    if tot and same > 0.7 * tot: continue                 # this font is in the Anu 6 layout after all
    for gid, g in glyphs.items():
        c7 = A6.code(None, g[0])
        if c7 is None or (g[2] == g[4] and g[3] == g[5]): continue
        ms = lib.match(face, g)
        if len(ms) >= 1:
            for c6 in ms: votes[c7][c6] += 1.0 / len(ms)
        else: unmatched[(c7, g[0])] += use.get(gid, 0)
for r in sorted(set(report)): print("  cand", r)
m76 = {}
for c7, v in votes.items():
    (c6, n), = v.most_common(1); m76[c7] = c6
# is this a different encoding at all?  (share of codes that moved)
moved = sum(1 for a, b in m76.items() if a != b); print("codes mapped", len(m76), "moved", moved)
inv = collections.defaultdict(list)
for c7, c6 in m76.items(): inv[c6].append(c7)
seq = {}
import itertools
for k, v in json.load(open(f"{HERE}/legacy2uni/tables/anu.json"))["seq"].items():
    c6s = [int(x) for x in k.split()]
    if not all(c in inv for c in c6s): continue
    for combo in itertools.product(*[inv[c] for c in c6s]): seq[" ".join(map(str, combo))] = v
a6 = json.load(open(f"{HERE}/legacy2uni/tables/anu.json"))
drop = sorted({c7 for c7, c6 in m76.items() if c6 in a6["drop"]}); pre = sorted({c7 for c7, c6 in m76.items() if c6 in a6["pre"]})
# glyphs with no Anu 6 twin: read from the outline chart (data/charts/anu7_unm_0.png), cross-checked with the labels in
# harinaralasetty/indic-legacy-pdf research/telugu-legacy-priyaanka/mapping_priyaanka.json (MIT)
MANUAL = {35: "C:చ", 213: "A", 60: "C:ద", 67: "C:జ", 72: "C:న", 75: "C:ఖ", 76: "M:ూ", 77: "C:వ M:ీ", 89: "H", 94: "C:గ M:ీ", 97: "C:ఘ", 98: "C:ప",
          99: "C:ష", 102: "C:ట", 108: "C:శ S:ర M:ీ", 113: "C:న", 116: "H", 117: "C:బ", 119: "C:ష", 126: "C:ద M:ి", 221: "S:ద", 222: "C:ళ", 166: "S:థ",
          226: "M:ే", 172: "C:హ M:ో", 252: "S:ష", 255: "V:ఒ", 190: "M:ి", 194: "M:ె", 241: "M:ే", 134: "M:ా", 142: "H", 143: "M:ృ", 146: "S:ణ",
          148: "M:ు", 147: "C:న M:ి", 153: "M:ె", 154: "M:ౌ", 156: "S:ధ", 216: "S:క", 178: "M:ా", 197: "C:క", 87: "V:ఔ",
          # found on the dev pages by comparing with the page image / OCR
          223: "S:ళ", 125: "V:ఊ", 207: "C:ఖ M:ి", 253: "C:ల", 232: "M:ె", 234: "M:ౌ", 83: "M:ూ", 247: "S:ఠ", 112: "C:జ M:ూ", 71: "P: ", 82: "P:("}
for c, v in MANUAL.items(): seq.setdefault(str(c), v)
# yi / yii are drawn as the ra circle plus two hooks (as in Shree-Lipi)
ra7 = [c for c in inv.get(126, [])] or [115]; u7 = inv.get(176, []) + inv.get(181, []) or [84]; uu7 = inv.get(175, []) or [214]
for r in ra7:
    for a in u7:
        for b in u7: seq[f"{r} {a} {b}"] = "C:య M:ి"
        for b in uu7: seq[f"{r} {a} {b}"] = "C:య M:ీ"
# mu / yu: the ma or ya shape (base + hook) followed by a second hook
va7 = sorted(set(inv.get(61, []) + inv.get(34, []) + [101, 121])); ya7 = sorted(set(inv.get(134, []) + [106]))
for a in u7:
    for b in u7:
        for v in va7: seq[f"{v} {a} {b}"] = "C:మ M:ు"
        for y in ya7: seq[f"{y} {a} {b}"] = "C:య M:ు"
drop = sorted(set(drop) | ({132, 246, 209} - {int(k) for k in seq if " " not in k}))
for c in list(range(48, 58)) + [32, 40, 41, 44, 46, 63, 33, 58, 59, 45, 47]: seq.setdefault(str(c), "P:" + chr(c))
out = dict(name="anu7", encoding="mac_roman", fonts="(?!x)x", drop=drop, pre=pre, seq=seq)
json.dump(out, open(f"{HERE}/legacy2uni/tables/anu7.json", "w"), ensure_ascii=False, indent=0)
json.dump(dict(map76=m76, votes={k: dict(v) for k, v in votes.items()}, unmatched=[(k[0], k[1], n) for k, n in unmatched.most_common()], report=sorted(set(report))),
          open(f"{D}/anu7_derivation.json", "w"), ensure_ascii=False, indent=0)
print("anu7 rules", len(seq), "drop", drop, "pre", pre); print("unmatched (code, name, uses):", unmatched.most_common(60))
