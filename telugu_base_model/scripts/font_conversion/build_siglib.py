"""Build legacy2uni/siglib/siglib.json: glyph outline signature -> legacy byte code, per typeface and encoding family, learnt from
every embedded font of the test PDFs that still has glyph names. Used to read subsets that kept neither ToUnicode nor names.
Usage: python -I build_siglib.py <data_dir>"""
import json, os, re, sys, collections, warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
warnings.filterwarnings("ignore")
import pymupdf
from legacy2uni.extract import FontIndex, page_glyphs
from legacy2uni.pipeline import Converter
from legacy2uni.sigs import sig
pymupdf.TOOLS.mupdf_display_errors(False)
D = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); ts = json.load(open(f"{D}/test/testset.json"))
lib = collections.defaultdict(lambda: collections.defaultdict(dict))
def face(n): return re.sub(r"[,\-]?(Italic|Regular)$", "", n.replace(" ", ""))
for key, m in sorted(ts.items()):
    if not m.get("legacy_pages"): continue
    doc = pymupdf.open(m["pdf"]); conv = Converter(); fidx = FontIndex(doc)
    for p in range(0, len(doc), max(1, len(doc) // 30)):
        try: spans = page_glyphs(doc, p, fidx)
        except Exception: continue
        for sp in spans: conv.family(key, sp)
    for (k, font, xref), fam in conv.cache.items():
        t = fidx.tabs.get(xref); T = conv.T.get(fam)
        if not t or T is None or T.enc != "mac_roman": continue
        for gid, g in t["glyphs"].items():
            if g[2] == g[4] and g[3] == g[5]: continue
            c = T.code(None, g[0])
            if c is not None:
                L = lib[face(font)][fam].setdefault(",".join(map(str, sig(g))), [])
                if c not in L: L.append(c)
out = {f: {fam: v for fam, v in d.items()} for f, d in lib.items()}
json.dump(out, open(f"{HERE}/legacy2uni/siglib/siglib.json", "w"))
print({f: {fam: len(v) for fam, v in d.items()} for f, d in out.items()})
