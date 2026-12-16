"""Glyph-level text extraction from a PDF page, independent of any legacy-font mapping.

page_glyphs(doc, page, ftabs) -> list of spans; each span = dict(font, xref, size, glyphs=[G...]) in content-stream order,
  G = dict(u=unicode int from ToUnicode/glyph name (65533 if none), gid, gn=glyph name or None, x=origin x, y=baseline y,
           adv=advance in pt, ix0, ix1 = ink x-range in pt (from the embedded outline), iy0, iy1 = ink y-range (page coords)).
layout(spans, page_rect) -> fragments (one per visual line piece) in reading order, each with block/para/line indices.

Invisible text (render mode 3: hidden OCR layers), rotated text and zero-size text are dropped."""
import re, math
import pymupdf
from .fontglyphs import font_tables

def _base(n): return n.split("+", 1)[1] if re.match(r"^[A-Z]{6}\+", n) else n

_SIGLIB = None
def _siglib():
    global _SIGLIB
    if _SIGLIB is None:
        import json, os
        f = os.path.join(os.path.dirname(os.path.abspath(__file__)), "siglib", "siglib.json")
        raw = json.load(open(f)) if os.path.exists(f) else {}
        _SIGLIB = {face: {fam: {tuple(int(x) for x in k.split(",")): (c if isinstance(c, list) else [c]) for k, c in d.items()} for fam, d in fams.items()} for face, fams in raw.items()}
    return _SIGLIB

class FontIndex:
    """Embedded-font glyph tables for a document, resolved lazily per font xref."""
    def __init__(self, doc): self.doc = doc; self.tabs = {}; self.pagemap = {}; self.force = set()

    def recover(self, xref, fname, gl=None, size=10):
        """For a subset without ToUnicode and without glyph names: identify each glyph by its outline (siglib/siglib.json).
        Returns (family, {gid: [byte codes]}) or (None, {}).  Several codes = glyphs that share one outline (ra / sunna circle).
        When the outlines fit more than one encoding of the typeface, self.scorer (set by the pipeline) picks the one that reads as Telugu."""
        tab = self.tabs.get(xref)
        if tab is None: return None, {}
        if "rec" in tab: return tab["rec"]
        from .sigs import sig, close
        face = re.sub(r"[,\-]?(Italic|Regular)$", "", _base(fname).replace(" ", "")); lib = _siglib().get(face, {})
        inked = [(gid, g) for gid, g in tab["glyphs"].items() if not (g[2] == g[4] and g[3] == g[5])]; cands = []
        for fam, L in lib.items():
            m = {}
            for gid, g in inked:
                s_ = sig(g)
                if s_ in L: m[gid] = L[s_]; continue
                c = [v for k, v in L.items() if close(k, s_)]
                if len(c) == 1: m[gid] = c[0]
            if inked and len(m) >= 0.6 * len(inked): cands.append((len(m), fam, m))
        cands.sort(key=lambda c: -c[0])
        if len(cands) > 1 and gl and getattr(self, "scorer", None):
            acc = tab.setdefault("rec_gl", []); acc += gl; gl = acc
            if len(gl) < 40:                                            # too little text to choose: follow the sister fonts, decide later
                fams = [t["rec"][0] for t in self.tabs.values() if t.get("rec") and t["rec"][0]]
                pick = next((c for c in cands if fams and c[1] == max(set(fams), key=fams.count)), cands[0])
                return pick[1], pick[2]
            sc = []
            for n, fam, m in cands:
                tmp = []
                for g in gl:
                    g2 = dict(g)
                    if g2["gid"] in m and g2["u"] not in (32, 160):
                        try: g2["u"] = ord(bytes([m[g2["gid"]][0]]).decode("mac_roman")); g2["alt"] = m[g2["gid"]][1:]
                        except Exception: pass
                    tmp.append(g2)
                sc.append((self.scorer(tmp, size, fam), n, fam, m))
            sc.sort(key=lambda c: (-c[0], -c[1])); cands = [c[1:] for c in sc]
        tab["rec"] = (cands[0][1], cands[0][2]) if cands else (None, {})
        return tab["rec"]

    def page_fonts(self, pno):
        if pno in self.pagemap: return self.pagemap[pno]
        m = {}
        for f in self.doc[pno].get_fonts(full=True):
            xref, ext, typ, name = f[0], f[1], f[2], f[3]
            if xref not in self.tabs:
                self.tabs.update(font_tables(self.doc, [xref]))
                self.tabs.setdefault(xref, dict(name=name, ext=ext, glyphs={}, cmap={}))
                self.tabs[xref]["type"] = typ
            for key in {_base(name), name, name.replace(" ", "")}: m.setdefault(key, []).append(xref)
        self.pagemap[pno] = m; return m
    def resolve(self, pno, fname, chars):
        """xref of the font called fname on this page; with several candidates take the one whose glyph ids fit."""
        m = self.page_fonts(pno); c = m.get(fname) or m.get(_base(fname)) or []
        if not c:
            c = [x for k, v in m.items() for x in v if fname in k or k in fname]
        c = list(dict.fromkeys(c))
        if not c: return None
        if len(c) == 1: return c[0]
        best = None; bs = -1
        for x in c:
            g = self.tabs[x]["glyphs"]; s = sum(1 for ch in chars[:60] if ch[1] in g and g[ch[1]][2] != g[ch[1]][4])
            if s > bs: bs, best = s, x
        return best

def page_glyphs(doc, pno, fidx):
    page = doc[pno]; spans = []; seen = {}; ndup = 0
    if page.rotation:
        try: page.remove_rotation()          # in memory only: coordinates then match what is displayed
        except Exception: pass
    PW, PH = page.rect.width, page.rect.height
    for sp in page.get_texttrace():
        if sp.get("type") == 3 or sp["size"] < 3: continue
        d = sp.get("dir", (1, 0))
        if abs(d[1]) > 0.02 or d[0] < 0.9: continue
        if sp.get("opacity", 1) < 0.05: continue
        xref = fidx.resolve(pno, sp["font"], sp["chars"]); tab = fidx.tabs.get(xref, {}) if xref else {}
        G = tab.get("glyphs", {}); size = sp["size"]; k = size / 1000.0; gl = []; hint = None; rec = {}
        vis = [c for c in sp["chars"] if c[0] not in (32, 160)]
        if len(vis) >= 3 and all(c[0] == 46 for c in vis) and (len(vis) >= 6 or min(b[2][0] - a[2][0] for a, b in zip(vis, vis[1:])) > 1.2 * size):
            continue                                              # rows of dots: leaders / decorative grids
        forced = xref in fidx.force            # ToUnicode present but useless: read the glyphs by outline instead
        need_rec = bool(xref and G and (forced or sum(1 for c in sp["chars"] if c[0] == 0xFFFD) > 0.5 * len(sp["chars"])))
        for (u, gid, org, bb) in sp["chars"]:
            if not (-2 <= org[0] <= PW + 2 and -2 <= org[1] <= PH + 2): continue      # outside the visible page (crop box)
            g = G.get(gid)
            adv = bb[2] - bb[0]
            if g and (g[2] != g[4] or g[3] != g[5]):
                ix0, ix1 = org[0] + g[2] * k, org[0] + g[4] * k; iy0, iy1 = org[1] - g[5] * k, org[1] - g[3] * k; ink = True
            else:
                ix0, ix1 = org[0], org[0] + adv; iy0, iy1 = org[1] - 0.7 * size, org[1] + 0.15 * size; ink = bool(g is None)
            gl.append(dict(u=u, gid=gid, gn=g[0] if g else None, x=org[0], y=org[1], adv=adv, ix0=ix0, ix1=ix1, iy0=iy0, iy1=iy1, ink=ink))
        if need_rec:
            hint, rec = fidx.recover(xref, sp["font"], gl, size)
            for g in gl:
                if g["u"] != 0xFFFD and not forced: continue
                if forced and g["u"] in (32, 160): continue
                if g["gid"] in rec:
                    try: g["u"] = ord(bytes([rec[g["gid"]][0]]).decode("mac_roman")); g["gn"] = None
                    except Exception: pass
                    if len(rec[g["gid"]]) > 1: g["alt"] = rec[g["gid"]][1:]
                elif rec and g["ix1"] - g["ix0"] == g["adv"] and not G.get(g["gid"], (0, 0, 0, 0, 1, 1))[2:6] != (0, 0, 0, 0) and g["adv"] > 0.15 * size: g["u"] = 32
        if not gl: continue
        # fake bold: the same glyph drawn again within about a point of an earlier copy -> keep the first copy only
        keep = []
        for g in gl:
            k = (xref, g["gid"], round(g["y"] / 1.5)); hit = False
            for x in seen.get(k, ()):
                if abs(x - g["x"]) < 1.3: hit = True; break
            if not hit:
                k2 = (xref, g["gid"], round(g["y"] / 1.5) + (1 if (g["y"] / 1.5) % 1 >= 0.5 else -1))
                for x in seen.get(k2, ()):
                    if abs(x - g["x"]) < 1.3: hit = True; break
            if hit and g["u"] not in (32, 160): ndup += 1; continue
            seen.setdefault(k, []).append(g["x"]); keep.append(g)
        if keep: spans.append(dict(font=_base(sp["font"]), xref=xref, size=size, glyphs=keep, color=sp.get("color"), hint=hint))
    return spans

def gutters(fr):
    """Column gutters: x-bands that (almost) no line has ink in, although many lines have ink just left and just right of them.
    Coverage is counted per glyph, so a line that one text run draws across both columns still shows its gap."""
    if len(fr) < 12: return []
    sz = sorted(f["size"] for f in fr)[len(fr) // 2]
    x0 = min(f["x0"] for f in fr); x1 = max(f["x1"] for f in fr); n = int(x1 - x0) + 3; cov = [0] * n
    spans_ = []
    for f in fr:
        gs = [g for r in f["runs"] for g in r["glyphs"] if g["u"] not in (32, 160)]
        if len(gs) < 4: continue
        line = [0] * n
        for g in gs:
            a_ = min(g["ix0"], g["x"]); b_ = max(g["ix1"], g["x"] + g["adv"])
            for x in range(max(0, int(a_ - x0)), min(n, int(b_ - x0) + 1)): line[x] = 1
        # close gaps narrower than a wide word space inside the line
        for x in range(n): cov[x] += line[x]
        spans_.append((min(g["x"] for g in gs), max(g["x"] + g["adv"] for g in gs), line))
    tot = max(cov) if cov else 0; out = []; a = None
    if tot < 8: return []
    for x in range(n):
        low = cov[x] <= max(2, 0.08 * tot)
        if low and a is None: a = x
        if (not low or x == n - 1) and a is not None:
            b = x
            if b - a >= 0.4 * sz and a > 0.1 * n and b < 0.9 * n:
                left = sum(1 for (l0, l1, ln) in spans_ if any(ln[max(0, a - int(3 * sz)):a])); right = sum(1 for (l0, l1, ln) in spans_ if any(ln[b:b + int(3 * sz)]))
                if min(left, right) >= 8: out.append((x0 + a, x0 + b))
            a = None
    return out

def split_at_gutters(fr, gut):
    """Cut first-pass fragments where a gutter lies between two consecutive glyphs."""
    if not gut: return fr
    out = []
    for f in fr:
        r = f["runs"][0]; cur = []; end = None
        for g in r["glyphs"]:
            if cur and end is not None and any(end <= b_ + 1 and g["x"] >= a_ - 1 and g["x"] > end and (a_ + b_) / 2 > end - 1 and (a_ + b_) / 2 < g["x"] + 1 for a_, b_ in gut):
                out.append(cur); cur = []; end = None
            cur.append(g)
            if g["u"] not in (32, 160): e = g["x"] + g["adv"]; end = e if end is None else max(end, e)
        if cur: out.append(cur)
        for k in range(len(out)):
            if isinstance(out[k], list):
                gs = out[k]; vis = [g for g in gs if g["u"] not in (32, 160)] or gs
                out[k] = dict(y=f["y"], x0=min(g["x"] for g in vis), x1=max(g["x"] + g["adv"] for g in vis), size=f["size"], runs=[dict(r, glyphs=gs)])
    return out

def fragments(spans, gap_split=1.6):
    """Cut spans into line fragments: consecutive glyphs on one baseline without a large horizontal jump.
    Neighbouring fragments on the same baseline that almost touch (font change inside a line) are merged."""
    fr = []
    for sp in spans:
        cur = None
        for g in sp["glyphs"]:
            new = cur is None or abs(g["y"] - cur["y"]) > 0.25 * sp["size"] or g["x"] < cur["xe"] - 1.2 * sp["size"] or g["x"] - cur["xe"] > gap_split * sp["size"]
            if new:
                cur = dict(y=g["y"], xe=g["x"], runs=[dict(font=sp["font"], xref=sp["xref"], size=sp["size"], glyphs=[], hint=sp.get("hint"))]); fr.append(cur)
            cur["runs"][0]["glyphs"].append(g); cur["xe"] = max(cur["xe"], g["x"] + g["adv"])
    for f in fr:
        gs = f["runs"][0]["glyphs"]; f["x0"] = min(g["x"] for g in gs); f["x1"] = f.pop("xe"); f["size"] = f["runs"][0]["size"]
    gut = gutters(fr); fr = split_at_gutters(fr, gut)
    # merge along a baseline
    fr.sort(key=lambda f: (round(f["y"] / 2), f["x0"])); out = []
    byline = []
    for f in sorted(fr, key=lambda f: f["y"]):
        for L in reversed(byline[-6:]):
            if abs(L["y"] - f["y"]) <= 0.22 * max(L["size"], f["size"]): L["parts"].append(f); break
        else: byline.append(dict(y=f["y"], size=f["size"], parts=[f]))
    for L in byline:
        parts = sorted(L["parts"], key=lambda f: f["x0"]); cur = None
        for f in parts:
            if cur is not None and f["x0"] - cur["x1"] <= 1.0 * max(cur["size"], f["size"]) and not any(cur["x1"] - 1 <= (a + b) / 2 <= f["x0"] + 1 for a, b in gut):
                cur["runs"] += f["runs"]; cur["x1"] = max(cur["x1"], f["x1"]); cur["size"] = max(cur["size"], f["size"])
            else:
                cur = dict(y=f["y"], x0=f["x0"], x1=f["x1"], size=f["size"], runs=list(f["runs"])); out.append(cur)
    for f in out:
        gs = [g for r in f["runs"] for g in r["glyphs"]]
        vis = [g for g in gs if g["u"] != 32] or gs
        f["bbox"] = [min(g["ix0"] for g in vis), min(g["iy0"] for g in vis), max(max(g["ix1"], g["x"] + g["adv"]) for g in vis), max(g["iy1"] for g in vis)]
        n = sum(len(r["glyphs"]) for r in f["runs"]); big = max(f["runs"], key=lambda r: len(r["glyphs"]))
        f["size"] = big["size"]; f["n"] = n
    return out

def xycut(fr, page_w, page_h, min_vgap=None):
    """Reading order by recursive XY-cut on fragment boxes: split at the widest empty vertical band (columns) when
    no full-width horizontal band separates the region first."""
    order = []
    def cut(idx, depth=0):
        if len(idx) <= 1 or depth > 12: order.extend(sorted(idx, key=lambda i: (fr[i]["y"], fr[i]["x0"]))); return
        sz = sorted(fr[i]["size"] for i in idx)[len(idx) // 2]
        # horizontal bands (gaps in y)
        ys = sorted((fr[i]["bbox"][1], fr[i]["bbox"][3]) for i in idx); gaps = []; e = ys[0][1]
        for a, b in ys[1:]:
            if a - e > 0: gaps.append((a - e, e, a))
            e = max(e, b)
        xs = sorted((fr[i]["x0"], fr[i]["x1"]) for i in idx); vg = []; e = xs[0][1]
        for a, b in xs[1:]:
            if a - e > 0: vg.append((a - e, e, a))
            e = max(e, b)
        vbest = max(vg) if vg else None; hbest = max(gaps) if gaps else None
        nl = len({round(fr[i]["y"] / (0.6 * sz)) for i in idx})
        vthr = (0.4 if nl >= 6 else 1.5) * sz          # word gaps never line up over many lines; a gap that does is a gutter
        if vbest and vbest[0] >= vthr:
            # a vertical gutter exists over the whole region -> columns left to right
            mid = (vbest[1] + vbest[2]) / 2
            cut([i for i in idx if (fr[i]["x0"] + fr[i]["x1"]) / 2 < mid], depth + 1); cut([i for i in idx if (fr[i]["x0"] + fr[i]["x1"]) / 2 >= mid], depth + 1); return
        if hbest and hbest[0] >= 0.35 * sz:
            # try each horizontal band from the largest: accept a split if a side then has a vertical gutter, else just order by y
            for gsz, a, b in sorted(gaps, reverse=True)[:8]:
                mid = (a + b) / 2; top = [i for i in idx if (fr[i]["bbox"][1] + fr[i]["bbox"][3]) / 2 < mid]; bot = [i for i in idx if i not in set(top)]
                if not top or not bot: continue
                def has_gutter(sub):
                    if len(sub) < 6: return False
                    xs = sorted((fr[i]["x0"], fr[i]["x1"]) for i in sub); e = xs[0][1]; m = 0
                    for x0, x1 in xs[1:]:
                        m = max(m, x0 - e); e = max(e, x1)
                    return m >= (0.4 if len({round(fr[i]["y"] / (0.6 * sz)) for i in sub}) >= 6 else 1.5) * sz
                if has_gutter(top) or has_gutter(bot): cut(top, depth + 1); cut(bot, depth + 1); return
        order.extend(sorted(idx, key=lambda i: (round(fr[i]["y"], 1), fr[i]["x0"])))
    cut(list(range(len(fr))))
    return [fr[i] for i in order]
