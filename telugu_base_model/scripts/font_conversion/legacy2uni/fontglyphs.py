"""Glyph table of every embedded font in a PDF: gid -> glyph name, advance, ink bounds (font units scaled to 1000/em).
Used to (a) recover the legacy byte code of a glyph from its PostScript name when ToUnicode is missing and
(b) learn from the outlines whether a zero-advance mark sits over the PRECEDING or the FOLLOWING base glyph.
Importable: font_tables(doc) -> {xref: {"name":..., "ext":..., "glyphs": {gid: (gname, adv, xmin, ymin, xmax, ymax, n_contours, area)}, "cmap": {code: gid}}}"""
import io, sys, json, warnings
warnings.filterwarnings("ignore")
import pymupdf
from fontTools.ttLib import TTFont
from fontTools.cffLib import CFFFontSet
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.areaPen import AreaPen
from fontTools.pens.recordingPen import RecordingPen
import logging; logging.getLogger("fontTools").setLevel(logging.ERROR)

def _cff(buf):
    c = CFFFontSet(); c.decompile(io.BytesIO(buf), None); top = c[0]
    cs = top.CharStrings; order = top.charset; out = {}
    fm = getattr(top, "FontMatrix", [0.001, 0, 0, 0.001, 0, 0]); sc = fm[0] * 1000
    for gid, gn in enumerate(order):
        try:
            t2 = cs[gn]; rec = RecordingPen(); t2.draw(rec); pen = BoundsPen(None); rec.replay(pen); b = pen.bounds
            ap = AreaPen(None); rec.replay(ap); nc = sum(1 for op, _ in rec.value if op == "moveTo")
            adv = getattr(t2, "width", 0)
            out[gid] = (gn, round(adv * sc), *( [round(v * sc) for v in b] if b else [0, 0, 0, 0]), nc, round(abs(ap.value) * sc * sc))
        except Exception:
            out[gid] = (gn, 0, 0, 0, 0, 0)
    enc = {}
    try:
        e = top.Encoding
        if not isinstance(e, str):
            for code, gn in enumerate(e):
                if gn != ".notdef": enc[code] = order.index(gn)
    except Exception: pass
    return out, enc

def _ttf(buf):
    t = TTFont(io.BytesIO(buf), lazy=True, fontNumber=0); order = t.getGlyphOrder(); out = {}
    upm = t["head"].unitsPerEm; sc = 1000 / upm
    gs = t.getGlyphSet(); hmtx = t["hmtx"].metrics if "hmtx" in t else {}
    for gid, gn in enumerate(order):
        try:
            rec = RecordingPen(); gs[gn].draw(rec); pen = BoundsPen(gs); rec.replay(pen); b = pen.bounds
            ap = AreaPen(gs); rec.replay(ap); nc = sum(1 for op, _ in rec.value if op == "moveTo")
            out[gid] = (gn, round(hmtx.get(gn, (0, 0))[0] * sc), *([round(v * sc) for v in b] if b else [0, 0, 0, 0]), nc, round(abs(ap.value) * sc * sc))
        except Exception:
            out[gid] = (gn, 0, 0, 0, 0, 0)
    cm = {}
    if "cmap" in t:
        for tb in sorted(t["cmap"].tables, key=lambda x: (x.platformID != 3, x.platEncID)):
            for code, gn in tb.cmap.items():
                try: cm.setdefault(code, t.getGlyphID(gn))
                except Exception: pass
    return out, cm

def font_tables(doc, xrefs=None):
    res = {}
    if xrefs is None:
        xrefs = set()
        for i in range(len(doc)):
            for f in doc[i].get_fonts(): xrefs.add(f[0])
    for x in xrefs:
        try: name, ext, typ, buf = doc.extract_font(x)
        except Exception: continue
        if not buf: continue
        try:
            g, cm = _cff(buf) if ext == "cff" else _ttf(buf)
        except Exception as e:
            res[x] = dict(name=name, ext=ext, glyphs={}, cmap={}, err=str(e)); continue
        res[x] = dict(name=name, ext=ext, glyphs=g, cmap=cm)
    return res

if __name__ == "__main__":
    doc = pymupdf.open(sys.argv[1]); pg = [int(a) for a in sys.argv[2:]] or range(min(len(doc), 8))
    xs = {f[0] for i in pg for f in doc[i].get_fonts()}
    for x, t in font_tables(doc, xs).items():
        print("==", x, t["name"], t["ext"], len(t["glyphs"]), "glyphs", t.get("err", ""), "cmap", len(t["cmap"]))
        for gid, v in list(t["glyphs"].items())[:400]: print("  ", gid, v)
