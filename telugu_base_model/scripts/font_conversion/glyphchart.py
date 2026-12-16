"""Render a labelled chart of the glyphs of one embedded font (to read the shapes and build/verify a mapping).
Usage: python -I glyphchart.py file.pdf <font-name-substring> out_prefix [cols]
Label under each glyph: legacy byte code(s) (from cmap or glyph name) / glyph name / advance. A red tick marks the origin,
a blue tick the advance, so marks that hang back over the previous glyph (ink left of origin) are visible."""
import io, sys, warnings
warnings.filterwarnings("ignore")
import pymupdf
from fontTools.ttLib import TTFont
from fontTools.cffLib import CFFFontSet
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.agl import toUnicode
pymupdf.TOOLS.mupdf_display_errors(False)

def name2byte(gn, enc="mac_roman"):
    try:
        u = toUnicode(gn)
        if len(u) == 1:
            if ord(u) < 128: return ord(u)
            return u.encode(enc)[0]
    except Exception: pass
    return None

def load(doc, sub):
    for i in range(len(doc)):
        for f in doc[i].get_fonts():
            if sub.lower() in f[3].lower():
                name, ext, typ, buf = doc.extract_font(f[0])
                if buf: return f[0], name, ext, buf
    raise SystemExit("font not found")

if __name__ == "__main__":
    doc = pymupdf.open(sys.argv[1]); xref, name, ext, buf = load(doc, sys.argv[2]); out = sys.argv[3]
    cols = int(sys.argv[4]) if len(sys.argv) > 4 and sys.argv[4].isdigit() else 16
    items = []
    if ext == "cff":
        c = CFFFontSet(); c.decompile(io.BytesIO(buf), None); top = c[0]; cs = top.CharStrings
        for gid, gn in enumerate(top.charset):
            pen = SVGPathPen(None); cs[gn].draw(pen)
            items.append((gid, gn, [name2byte(gn)], getattr(cs[gn], "width", 0), pen.getCommands()))
        upm = 1000
    else:
        t = TTFont(io.BytesIO(buf)); gs = t.getGlyphSet(); upm = t["head"].unitsPerEm; rev = {}
        if "cmap" in t:
            for tb in t["cmap"].tables:
                for code, gn in tb.cmap.items(): rev.setdefault(gn, set()).add((tb.platformID, code))
        print("cmap tables", [(tb.platformID, tb.platEncID, len(tb.cmap)) for tb in t["cmap"].tables] if "cmap" in t else None)
        for gid, gn in enumerate(t.getGlyphOrder()):
            pen = SVGPathPen(gs); gs[gn].draw(pen)
            codes = sorted({c & 0xFF if c >= 0xF000 else c for p, c in rev.get(gn, [])})
            items.append((gid, gn, codes or [name2byte(gn)], t["hmtx"].metrics[gn][0], pen.getCommands()))
    items = [it for it in items if it[4]]
    only = [a for a in sys.argv if a.startswith("codes=")]
    if only:
        want = {int(x) for x in only[0][6:].split(",")}; items = [it for it in items if set(c for c in it[2] if c is not None) & want]
    per = cols * 8; cw, ch = 150, 170; sc = 90 / upm
    for k in range(0, len(items), per):
        part = items[k:k + per]; rows = (len(part) + cols - 1) // cols
        svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{cols*cw}" height="{rows*ch}"><rect width="100%" height="100%" fill="white"/>']
        for n, (gid, gn, codes, adv, path) in enumerate(part):
            x0 = (n % cols) * cw + 60; y0 = (n // cols) * ch + 95
            svg.append(f'<rect x="{(n%cols)*cw}" y="{(n//cols)*ch}" width="{cw}" height="{ch}" fill="none" stroke="#bbb"/>')
            svg.append(f'<line x1="{x0}" y1="{y0-70}" x2="{x0}" y2="{y0+30}" stroke="red" stroke-width="0.7"/>')
            svg.append(f'<line x1="{x0+adv*sc}" y1="{y0-70}" x2="{x0+adv*sc}" y2="{y0+30}" stroke="blue" stroke-width="0.7"/>')
            svg.append(f'<path transform="translate({x0},{y0}) scale({sc},{-sc})" d="{path}" fill="black"/>')
            lab = ",".join(str(c) for c in codes if c is not None)
            svg.append(f'<text x="{(n%cols)*cw+4}" y="{(n//cols)*ch+ch-22}" font-family="Helvetica" font-size="15" fill="#c00">{lab}</text>')
            svg.append(f'<text x="{(n%cols)*cw+4}" y="{(n//cols)*ch+ch-6}" font-family="Helvetica" font-size="11">{gn[:14]} g{gid} a{round(adv*1000/upm)}</text>')
        svg.append("</svg>")
        d = pymupdf.open(stream="\n".join(svg).encode(), filetype="svg")
        pix = d[0].get_pixmap(dpi=72); fn = f"{out}_{k//per}.png"; pix.save(fn); print(fn, pix.width, pix.height, len(part), "glyphs")
