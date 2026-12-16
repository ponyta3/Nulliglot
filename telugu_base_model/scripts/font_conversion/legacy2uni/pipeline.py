"""PDF page -> ordered text lines (legacy fonts converted, other fonts passed through) -> paragraphs."""
import re, unicodedata, collections
import pymupdf
from .extract import FontIndex, page_glyphs, fragments, xycut
from .engine import load_tables, convert_word, post, attach_dir

TEL = re.compile(r"[ఀ-౿]")
LATIN_FONT = re.compile(r"(?i)(times|arial|helvet|courier|calibri|cambria|verdana|tahoma|georgia|garamond|palatino|bookman|book ?antiqua|century|symbol|"
                        r"wingding|dingb|zapf|minion|myriad|kabel|franklin|gill|futura|optima|univers|trebuchet|segoe|aptos|consolas|lucida|andika|gabriola|ebrima|mstt)")
UNI_FONT = re.compile(r"(?i)(gautami|mandali|ramabhadra|ntr|pothana|vemana|lohit|noto|nirmala|vani|suravaram|peddana|timmana|gidugu|ramaraja|ponnala|"
                      r"mallanna|dhurjati|ravi ?prakash|annamayya|sree ?krushnadevaraya|tenali|suranna|lakki|chathura|syamala|tl-tt)")

class Converter:
    """Decides, per document font, how its glyphs must be read; the decision uses all glyphs of that font seen so far."""
    def __init__(self, tables=None, forced=None): self.T = tables or load_tables(); self.ev = {}; self.forced = forced or {}; self.want_rec = set()

    def scorer(self, glyphs, size, fam):
        return self.score(dict(glyphs=glyphs, size=size), self.T[fam]) if fam in self.T else 0.0

    @property
    def cache(self): return {k: v["fam"] for k, v in self.ev.items()}

    def family(self, doc_id, run):
        """'uni' (already Unicode), 'latin', a table name, or 'unknown' (legacy-looking font with no workable table)."""
        key = (doc_id, run["font"], run["xref"])
        if run.get("hint") in self.T:                      # glyphs identified by outline: the library already fixed the encoding
            self.ev.setdefault(key, dict(gl=[], fam=run["hint"], n=0, final=True, scores={})); return run["hint"]
        st = self.ev.setdefault(key, dict(gl=[], fam=None, n=0, final=False, scores={}))
        if st["final"]: return st["fam"]
        if len(st["gl"]) < 5000: st["gl"] += run["glyphs"]
        n = len(st["gl"])
        if st["fam"] is None or n >= 1.4 * st["n"]:
            st["fam"], st["scores"] = self._decide(run["font"], st["gl"], run["size"]); st["n"] = n
            if n >= 40 and run["xref"] and (st["fam"] == "unknown" or (st["scores"] and max(st["scores"].values()) < 0.6)): self.want_rec.add((run["xref"], run["font"]))
            if n >= 2500: st["final"] = True
        return st["fam"]

    def _decide(self, font, gl, size):
        if font in self.forced: return self.forced[font], {}
        us = [g["u"] for g in gl if g["u"] not in (32, 160)]
        if not us: return "latin", {}
        if sum(1 for u in us if 0x0C00 <= u <= 0x0C7F) > 0.5 * len(us): return "uni", {}
        if sum(1 for u in us if 0x0600 <= u <= 0x06FF or 0xFB50 <= u <= 0xFEFF) > 0.5 * len(us): return "uni", {}
        named = [t.name for t in self.T.values() if t.fonts.search(font)]
        if not named and (LATIN_FONT.search(font) or UNI_FONT.search(font)): return "latin", {}
        hi = sum(1 for u in us if (u >= 128 and not (0x2010 <= u <= 0x201F)) or u == 0xFFFD) / len(us)
        if len(us) < 6:
            if len(named) >= 1 and hi > 0: return named[0], {}
            return ("latin" if hi == 0 else "unknown"), {}
        if not named and hi < 0.06: return "latin", {}
        run = dict(glyphs=gl, size=size); sc = {t.name: self.score(run, t) for t in self.T.values()}
        order = sorted(sc.items(), key=lambda kv: -kv[1]); best = order[0]; second = order[1][1] if len(order) > 1 else 0
        if named and best[1] == 0: return named[0], sc              # nothing scorable (a font used only for marks / digits)
        if best[1] >= 0.60 and best[1] - second >= 0.15: return best[0], sc
        for nm in named:
            if sc[nm] >= 0.5 and sc[nm] >= best[1] - 0.1: return nm, sc
        if best[1] >= 0.80: return best[0], sc
        return "unknown", sc

    def score(self, run, t):
        """Share of well-formed Telugu words when the glyphs are read with table t (unmapped codes count as failures)."""
        from .validity import token_ok
        words = split_words(run["glyphs"], run["size"]); ok = n = 0
        step = max(1, len(words) // 500)
        for w in words[::step]:
            s = post(convert_word([(t.code(g["u"], g["gn"]), g) for g in w], run["size"], t))
            if not TEL.search(s):
                if re.search(r"[\ue000-\uf8ff\ufffd]", s): n += 1
                continue
            n += 1; ok += token_ok(s)
        return ok / n if n >= 4 else 0.0

def split_words(glyphs, size, thr=0.30, why=None):
    """Words of a glyph run: split at space glyphs and at clear horizontal gaps. why (list) receives 's' / 'g' per word:
    whether the word was opened by a space glyph or only by a gap."""
    words = []; cur = []; end = None; reason = "s"
    for g in glyphs:
        if g["u"] in (32, 160, 0x3000) or (g["gn"] == "space"):
            if cur:
                words.append(cur); cur = []
            reason = "s"; end = None; continue
        if cur and end is not None and ((g["x"] - end > thr * size and g["ix0"] - end > 0.12 * size) or g["x"] < end - 3 * size):
            words.append(cur); cur = []; reason = "g"
        if not cur and why is not None: why.append(reason)
        cur.append(g); e = g["x"] + g["adv"]; end = e if end is None else max(end, e)
    if cur: words.append(cur)
    return words

def line_text(conv, doc_id, frag):
    """Convert one line fragment. Returns (text, [word dicts with bbox, text, family, raw codes]).
    Consecutive runs read with the same table form ONE glyph stream: a word often takes single glyphs from a sister font."""
    items = []; groups = []
    for r in frag["runs"]:
        fam = conv.family(doc_id, r)
        if groups and groups[-1]["fam"] == fam and fam in conv.T and r["glyphs"] and groups[-1]["glyphs"] and \
           abs(r["size"] - groups[-1]["size"]) < 0.25 * r["size"]:
            groups[-1]["glyphs"] += r["glyphs"]
        else: groups.append(dict(fam=fam, font=r["font"], size=r["size"], glyphs=list(r["glyphs"])))
    for gi, r in enumerate(groups):
        fam = r["fam"]; t = conv.T.get(fam); why = []; ws = split_words(r["glyphs"], r["size"], why=why)
        if t is not None:                       # a mark typed before its base cannot end a word: undo a split made by a kerning gap
            merged = []
            for w, rs in zip(ws, why):
                if merged:
                    lg = merged[-1][-1]; lc = t.code(lg["u"], lg["gn"])
                    if rs == "s" and not (lc is not None and t.is_mark(lc) and lc not in t.drop and attach_dir(lg, r["size"], lc, t) > 0):
                        merged.append(w); continue
                    if lc is not None and t.is_mark(lc) and lc not in t.drop and attach_dir(lg, r["size"], lc, t) > 0 and w[0]["x"] - (lg["x"] + lg["adv"]) < 1.2 * r["size"]:
                        merged[-1] = merged[-1] + w; continue
                    fg = w[0]; fc = t.code(fg["u"], fg["gn"])           # ... and a mark that belongs to the previous base cannot start one
                    if fc is not None and fc not in t.drop and t.is_mark(fc) and t.kind.get(fc) != "X" and attach_dir(fg, r["size"], fc, t) < 0 and \
                       fg["x"] - max(g["x"] + g["adv"] for g in merged[-1]) < 0.9 * r["size"] and t.code(lg["u"], lg["gn"]) not in (None,) and t.kind.get(lc) != "P":
                        merged[-1] = merged[-1] + w; continue
                merged.append(w)
            ws = merged
        for w in ws:
            if t is not None:
                codes = [(t.code(g["u"], g["gn"]), g) for g in w]
                s = post(convert_word(codes, r["size"], t)); raw = [c for c, _ in codes]
            else:
                s = "".join(chr(g["u"]) for g in w); raw = None
                if fam == "unknown": s = "".join(chr(0xE000 + (g["u"] & 0xFF)) if not (g["u"] < 128 and chr(g["u"]).isdigit()) else chr(g["u"]) for g in w)
            x0 = min(min(g["ix0"], g["x"]) for g in w); x1 = max(max(g["ix1"], g["x"] + g["adv"]) for g in w)
            items.append(dict(t=s, fam=fam, x0=x0, x1=x1, raw=raw, font=r["font"], y0=min(g["iy0"] for g in w), y1=max(g["iy1"] for g in w), gi=gi,
                              xa=w[0]["x"], xb=max(g["x"] + g["adv"] for g in w)))
    items.sort(key=lambda w: w["x0"])
    # glue pieces that touch (a word continued in another font run, e.g. trailing punctuation set in a Latin font)
    out = []
    for w in items:
        if out and w["gi"] != out[-1]["gi"] and w["xa"] - out[-1]["xb"] < 0.12 * frag["size"]:      # only across font runs: inside a run the word split stands
            out[-1]["t"] += w["t"]; out[-1]["x1"] = max(out[-1]["x1"], w["x1"]); out[-1]["fams"].add(w["fam"]); out[-1]["gi"] = w["gi"]; out[-1]["xb"] = max(out[-1]["xb"], w["xb"])
            out[-1]["y0"] = min(out[-1]["y0"], w["y0"]); out[-1]["y1"] = max(out[-1]["y1"], w["y1"])
            if w["raw"]: out[-1]["raw"] = (out[-1]["raw"] or []) + w["raw"]
        else:
            w = dict(w); w["fams"] = {w["fam"]}; out.append(w)
    return " ".join(w["t"] for w in out), out

def convert_page(conv, doc, pno, fidx, doc_id=None, _retry=True):
    fidx.scorer = conv.scorer
    page = doc[pno]; spans = page_glyphs(doc, pno, fidx)
    if _retry and conv.want_rec:
        pass
    fr = fragments(spans)
    fr = xycut(fr, page.rect.width, page.rect.height); lines = []
    for f in fr:
        text, words = line_text(conv, doc_id or id(doc), f)
        if not text.strip(): continue
        fams = collections.Counter()
        for w in words:
            for fm in w["fams"]: fams[fm] += len(w["t"])
        lines.append(dict(bbox=[round(v, 2) for v in f["bbox"]], y=round(f["y"], 2), size=round(f["size"], 2), text=text, fam=fams.most_common(1)[0][0],
                          fams=dict(fams), fonts=sorted({r["font"] for r in f["runs"]}),
                          words=[dict(t=w["t"], x0=round(w["x0"], 2), x1=round(w["x1"], 2), y0=round(w["y0"], 2), y1=round(w["y1"], 2), raw=w["raw"], fam=w["fam"]) for w in words]))
    if _retry:
        new = False
        for xref, font in list(conv.want_rec):
            conv.want_rec.discard((xref, font))
            if xref in fidx.force: continue
            tab = fidx.tabs.get(xref, {}); tab.pop("rec", None)
            fam, rec = fidx.recover(xref, font, list(conv.ev.get((doc_id or id(doc), font, xref), {}).get("gl", [])) or None)
            if fam:                                   # outlines identify this font: redo the page reading it by outline
                fidx.force.add(xref); conv.ev.pop((doc_id or id(doc), font, xref), None); new = True
        if new: return convert_page(conv, doc, pno, fidx, doc_id, _retry=False)
    return dict(page=pno, width=page.rect.width, height=page.rect.height, lines=lines)

PAGENUM = re.compile(r"^[\W_]*(\d{1,4}|[ivxlc]{1,6})[\W_]*$", re.I)

def mark_roles(pg):
    """Flag running headers / footers / page numbers (role 'hf'); everything else is 'body'."""
    H = pg["height"]; L = pg["lines"]
    if not L: return
    sizes = sorted(l["size"] for l in L); med = sizes[len(sizes) // 2]
    ys = sorted(l["y"] for l in L)
    for l in L:
        yc = (l["bbox"][1] + l["bbox"][3]) / 2; t = l["text"].strip(); l["role"] = "body"
        if not re.search(r"\w", t): l["role"] = "deco"; continue          # dot leaders, rules, bullets
        edge = yc < 0.075 * H or yc > 0.925 * H
        near = yc < 0.11 * H or yc > 0.89 * H
        if PAGENUM.match(t) and (near or len(t) <= 4): l["role"] = "hf"
        elif edge and len(t) < 90: l["role"] = "hf"
    # isolated first/last short line far from the body block
    body = [l for l in L if l["role"] == "body"]
    if len(body) > 6:
        by = sorted(body, key=lambda l: l["y"])
        for cand, nxt in ((by[0], by[1]), (by[-1], by[-2])):
            if abs(cand["y"] - nxt["y"]) > 2.6 * med and len(cand["text"]) < 70 and (cand["y"] < 0.13 * H or cand["y"] > 0.87 * H): cand["role"] = "hf"

def paragraphs(pg):
    """Join body lines into paragraphs: a line-end hyphen joins the word; a new paragraph starts after a vertical gap,
    an indent, a short previous line or a jump back up the page (next column)."""
    mark_roles(pg); L = [l for l in pg["lines"] if l["role"] == "body"]; paras = []; cur = None
    if not L: return []
    pitch = []
    for a, b in zip(L, L[1:]):
        d = b["y"] - a["y"]
        if 0 < d < 3 * a["size"]: pitch.append(d)
    pitch = sorted(pitch)[len(pitch) // 2] if pitch else 1.3 * L[0]["size"]
    for i, l in enumerate(L):
        t = l["text"].strip(); new = cur is None
        if not new:
            p = L[i - 1]; dy = l["y"] - p["y"]
            col_left = min(x["bbox"][0] for x in L[max(0, i - 6):i + 6] if abs(x["bbox"][0] - l["bbox"][0]) < 60)
            if dy < -2 * pitch: new = abs(l["size"] - p["size"]) > 0.8 or p["text"].rstrip()[-1:] in ".!?।:”’\"'"      # next column: continue the paragraph unless it ended
            elif dy > 1.55 * pitch: new = True
            elif abs(l["size"] - p["size"]) > 1.2: new = True
            elif l["bbox"][0] - col_left > 0.9 * l["size"] and p["bbox"][0] - col_left < 0.5 * l["size"]: new = True
        if new:
            cur = [t]; paras.append(cur)
        else:
            prev = cur[-1]
            if re.search(r"[ఀ-౿][-‐‑­]$", prev) and TEL.match(t): cur[-1] = re.sub(r"[-‐‑­]$", "", prev) + t
            else: cur.append(t)
    return [unicodedata.normalize("NFC", re.sub(r"\s+", " ", " ".join(p))).strip() for p in paras]
