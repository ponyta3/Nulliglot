"""Legacy glyph stream -> Unicode Telugu.

A legacy font stores text as glyph pieces in typing order: a base (consonant shape or independent vowel), then the marks
that belong to it (vowel sign, pollu, subscript consonants) -- except a few marks that are typed BEFORE their base
(pre-positioned e/ee/i signs, the ra-vattu hook).  Steps:
  1. codes   : character reported by the PDF -> font byte code (table["encoding"]); glyph name is the fallback
  2. clusters: every mark is attached to the previous or the next base.  The embedded outline decides: a mark whose ink
               hangs to the right of its own advance belongs to the NEXT base, otherwise to the previous one.
               Without outlines the table's "pre" list is used.
  3. pieces  : longest rule in table["seq"]; a rule opened by the base may take its other codes from anywhere in the cluster
  4. compose : base (+ aspiration dots) + virama+subscripts + vowel sign (two-part signs joined) or virama + anusvara/visarga
Unknown codes are emitted as U+E000+code (private use) so they are visible to the validity checks, never silently dropped."""
import json, os, re, unicodedata
from fontTools.agl import toUnicode

HERE = os.path.dirname(os.path.abspath(__file__))
ALT = {0xA4: [0x20AC], 0x20AC: [0xA4], 0x2206: [0x394], 0x394: [0x2206], 0x2126: [0x3A9], 0x3A9: [0x2126], 0xB5: [0x3BC], 0x3BC: [0xB5],
       0x2215: [0x2044], 0x2219: [0xB7], 0x2C9: [0xAF], 0x2D8: [0x306], 0x2DA: [0x30A], 0x131: [0x69]}
ASP = {"చ": "ఛ", "డ": "ఢ", "ద": "ధ", "బ": "భ", "ప": "ఫ", "జ": "ఝ", "గ": "ఘ", "క": "ఖ", "ట": "ఠ", "త": "థ"}
DOTI = {"ద": "థ", "ర": "ఠ", "త": "థ", "డ": "ఢ", "బ": "భ"}
PAIR = {("ె", "ు"): "ొ", ("ె", "ా"): "ో", ("ె", "ూ"): "ో", ("ె", "ౌ"): "ౌ", ("ే", "ా"): "ో", ("ె", "ొ"): "ొ", ("ె", "ో"): "ో",
        ("ృ", "ా"): "ౄ", ("ె", "ే"): "ే", ("ి", "ీ"): "ీ", ("ు", "ూ"): "ూ", ("ొ", "ో"): "ో", ("ొ", "ా"): "ో"}

class Table:
    def __init__(self, path):
        t = json.load(open(path, encoding="utf8")); self.name = t["name"]; self.enc = t["encoding"]; self.fonts = re.compile(t["fonts"])
        self.drop = set(t.get("drop", [])); self.pre = set(t.get("pre", []))
        self.drop_before = {int(k): set(v) for k, v in t.get("drop_before", {}).items()}   # code is a filler when followed by one of these
        self.attach = t.get("attach", "geometry")      # "geometry": outlines decide where a mark belongs; "list": only the pre list
        self.seq = {tuple(int(c) for c in k.split()): v.split(" ") if not v.startswith("P: ") else ["P: "] for k, v in t["seq"].items()}
        self.by_first = {}
        for k in self.seq: self.by_first.setdefault(k[0], []).append(k)
        for v in self.by_first.values(): v.sort(key=len, reverse=True)
        self.kind = {}
        for c, ks in self.by_first.items():
            p = self.seq.get((c,)) or self.seq[ks[-1]]
            self.kind[c] = p[0][0]           # C V M A S H X D P
        self.single = {}
    def is_base(self, c): return self.kind.get(c) in ("C", "V")
    def is_mark(self, c): return self.kind.get(c) in ("M", "A", "S", "H", "X", "D") or c in self.drop

    def _enc(self, cand):
        for c in [cand] + ALT.get(cand, []):
            if c < 128: return c
            if 0xF000 <= c <= 0xF0FF: return c & 0xFF
            try: return chr(c).encode(self.enc)[0]
            except Exception: pass
        return None

    def code(self, u, gname=None):
        """PDF character (or glyph name) -> byte code of the legacy font."""
        if u is not None and u != 0xFFFD:
            c = self._enc(u)
            if c is not None: return c
        if gname:
            try:
                uu = toUnicode(gname)
                if len(uu) == 1:
                    c = self._enc(ord(uu))
                    if c is not None: return c
            except Exception: pass
            m = re.match(r"^(?:g|G|glyph|cid|c|char)(\d{1,3})$", gname)
            if m and int(m.group(1)) < 256: return int(m.group(1))
        if u is not None and u < 256 and self.enc != "mac_roman": return u       # Latin-1 fallback (C1 range of cp1252 fonts)
        return None

def load_tables(d=None):
    d = d or os.path.join(HERE, "tables")
    return {t.name: t for t in (Table(os.path.join(d, f)) for f in sorted(os.listdir(d)) if f.endswith(".json"))}

def attach_dir(g, size, code, T):
    """-1: mark belongs to the previous base, +1: to the next one."""
    if T.attach == "list": return 1 if code in T.pre else -1
    if g.get("ink"):
        left = g["x"] - g["ix0"]; right = g["ix1"] - (g["x"] + g["adv"])
        if g["adv"] < 0.3 * size and right > left + 0.04 * size and right > 0.08 * size: return 1
        return -1
    return 1 if code in T.pre else -1

def clusters(glyphs, size, T):
    """glyphs: list of (code, G) of one word.  Returns list of clusters, each [base_or_None, [mark codes...]] + standalone items."""
    out = []; pend = []          # pend: forward-attaching marks waiting for their base
    for n, (code, g) in enumerate(glyphs):
        if code is None: out.append(dict(base=None, marks=[], lit=chr(0xFFFD))); continue
        if code in T.drop_before and n + 1 < len(glyphs) and glyphs[n + 1][0] in T.drop_before[code]: continue
        if g.get("alt") and T.kind.get(code) in ("X", "C"):
            # one outline, two codes (sunna / ra): a consonant is followed by its own tick, vowel sign or pollu; a sunna is not
            both = [code] + list(g["alt"]); cons = [c for c in both if T.kind.get(c) == "C"]; sun = [c for c in both if T.kind.get(c) == "X"]
            if cons and sun:
                nc, ng = glyphs[n + 1] if n + 1 < len(glyphs) else (None, None)
                own = nc is not None and (nc in T.drop or (T.kind.get(nc) in ("M", "A", "H", "D") and attach_dir(ng, size, nc, T) < 0))
                code = cons[0] if (own or pend) else sun[0]
        k = T.kind.get(code)
        if code in T.drop: continue
        if k in ("C", "V"):
            out.append(dict(base=code, marks=list(pend), g=g)); pend = []
        elif k == "P":
            if pend and out and out[-1].get("base") is not None: out[-1]["marks"] += pend
            pend = []; out.append(dict(base=None, marks=[], lit=T.seq[(code,)][0][2:]))
        elif k is None:
            out.append(dict(base=None, marks=[], lit=chr(0xE000 + code)))
        else:
            d = attach_dir(g, size, code, T)
            if d > 0: pend.append(code)
            elif out and out[-1].get("base") is not None: out[-1]["marks"].append(code)
            elif out and out[-1].get("lit") is None: out[-1]["marks"].append(code)
            else: out.append(dict(base=-1, marks=[code]))      # mark without a base
    if pend:
        if out and out[-1].get("base") is not None: out[-1]["marks"] += pend
        else: out.append(dict(base=-1, marks=pend))
    return out

def pieces(cl, T):
    base, marks = cl["base"], list(cl["marks"]); res = []
    if base is not None and base >= 0:
        best = None
        for k in T.by_first.get(base, []):
            need = list(k[1:]); pool = list(marks); ok = True
            for c in need:
                if c in pool: pool.remove(c)
                else: ok = False; break
            if ok: best = (k, pool); break
        if best: res += T.seq[best[0]]; marks = best[1]
        else: res.append("P:" + chr(0xE000 + base))
    i = 0
    while i < len(marks):
        for k in T.by_first.get(marks[i], []):
            if tuple(marks[i:i + len(k)]) == k: res += T.seq[k]; i += len(k); break
        else:
            res.append("P:" + chr(0xE000 + marks[i])); i += 1
    return res

def compose(ps):
    base = ""; lit = ""; vat = []; mat = []; ail = False; pollu = False; sign = ""; pre_lit = ""
    for p in ps:
        t = p[0]; v = p[2:] if len(p) > 1 else ""
        if t in "CV":
            if base: lit += v            # second base inside one rule (should not happen)
            else: base = v; isv = t == "V"
        elif t == "M": mat.append(v)
        elif t == "A": ail = True
        elif t == "S": vat.append(v)
        elif t == "H": pollu = True
        elif t == "X": sign += v
        elif t == "D":
            if v == "v" and vat: vat[-1] = ASP.get(vat[-1], vat[-1])
            elif v == "i": base = DOTI.get(base, base) if base else base
            elif v == "j": base = {"ర": "ఝ"}.get(base, base)
            elif vat and v == "v": pass
            else: base = ASP.get(base, base) if base else base
        elif t == "P": lit += v
    # vowel sign
    m = ""
    ms = list(dict.fromkeys(mat))
    while len(ms) > 1:
        a, b = ms[0], ms[1]; c = PAIR.get((a, b)) or PAIR.get((b, a))
        if c: ms = [c] + ms[2:]
        else: break
    if ail:
        if not ms or ms[0] in ("ె", "ే"): ms = ["ై"] + ms[1:]
        else: ms.append("ౖ")
    m = "".join(ms)
    if "ర" in vat[:-1] and len(vat) > 1:          # the ra hook is typed before its base but is always the last subscript
        vat = [v for v in vat if v != "ర"] + ["ర"]
    out = base + "".join("్" + v for v in vat)
    if base and pollu and not m: out += "్"
    elif not base and pollu: out += "్"
    out += m + sign + lit
    return out

def convert_word(glyphs, size, T):
    return "".join(compose(pieces(cl, T)) if cl.get("lit") is None else cl["lit"] for cl in clusters(glyphs, size, T))

def post(text):
    """Text-level repairs that hold for every Telugu legacy encoding."""
    t = text
    t = t.replace("ై", "ై")
    t = re.sub(r"(?<![ఀ-౿])ః", ":", t)             # the visarga glyph standing alone is used as a colon
    t = re.sub(r"([ఀ-ఃఅ-హౠ])([ాిీుూృౄెేైొోౌ])\2+", r"\1\2", t)
    return unicodedata.normalize("NFC", t)
