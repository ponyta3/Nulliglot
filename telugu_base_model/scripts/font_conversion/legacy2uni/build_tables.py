"""Build the mapping tables in tables/*.json.

Table format (one per legacy encoding family):
  encoding : Python codec that turns the character a PDF reports for a glyph back into the font's byte code
  fonts    : regex of font names that use this encoding
  drop     : byte codes that carry no text (talakattu tick that only marks the inherent vowel, kerning fillers)
  pre      : codes typed BEFORE the base they belong to (used only when the outline geometry is unavailable)
  seq      : "c1 c2 ..." -> pieces.  The first code is the glyph that opens the rule; with a base glyph the other codes may sit
             anywhere among the marks attached to that base (order-free), otherwise they must follow in order.
  Pieces: C:<cons> base consonant | V:<vowel> | M:<matra> | A (length mark turning e into ai) | S:<cons> subscript consonant (vattu)
          H (pollu / virama) | X:<sign> anusvara, visarga | D:b aspiration dot under the base | D:i dot inside the base
          D:v aspiration dot under the last vattu | P:<text> literal
Sources: Anu = SIL "Telegu Anu" TECkit map (TELAnu2Uni.map, MIT, 2011) re-expressed and extended after reading the glyph
outlines of Priyaanka/Anupama/Brahma etc. and checking against page images; Shree = Padma 0.4.x ShreeTel0900.js (GPL-2+),
parsed mechanically, plus repairs. Run: python -I -m legacy2uni.build_tables [path/to/padma/src/content]"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))

def anu():
    seq = {}
    def put(codes, pieces): seq[" ".join(str(c) for c in (codes if isinstance(codes, (list, tuple)) else [codes]))] = pieces
    for c, t in {33: "!", 37: "%", 39: "‘", 40: "(", 41: ")", 44: ",", 45: "-", 46: ".", 47: "/", 58: ":", 63: "?", 123: "+", 160: ";",
                 171: "=", 208: "–", 209: "’", 211: "÷", 254: "×", 73: "।", 32: " "}.items(): put(c, "P:" + t)
    for d in range(10): put(48 + d, "P:" + str(d))
    for c, v in {74: "అ", 80: "ఆ", 87: "ఇ", 68: "ఈ", 76: "ఉ", 84: "ఊ", 90: "ఎ", 85: "ఏ", 83: "ఐ", 88: "ఒ", 70: "ఓ", 66: "ఔ"}.items(): put(c, "V:" + v)
    cons = {72: "క", 228: "క", 89: "ఖ", 81: "గ", 86: "ఙ", 75: "చ", 42: "జ", 91: "జ", 38: "ఞ", 62: "ట", 64: "ట", 92: "ట", 95: "డ", 125: "ణ",
            96: "త", 94: "ద", 35: "న", 60: "న", 132: "ప", 135: "ప", 124: "బ", 131: "బ", 126: "ర", 142: "ఱ", 129: "ల", 133: "ల", 136: "ళ",
            34: "వ", 61: "వ", 137: "శ", 43: "ష", 145: "ష", 139: "స", 170: "స", 77: "ఖ"}
    for c, v in cons.items(): put(c, "C:" + v)
    cm = {97: "బి", 98: "లీ", 99: "బీ", 100: "ఖి", 101: "లి", 102: "తీ", 103: "వీ", 104: "నీ", 105: "రి", 106: "శీ", 107: "ది", 108: "జి", 109: "ళీ",
          110: "దీ", 111: "ళి", 112: "చీ", 113: "వి", 114: "జీ", 115: "రీ", 116: "శి", 117: "తి", 118: "ఖీ", 119: "గీ", 120: "ని", 121: "గి", 122: "చి",
          65: "జు", 69: "జూ"}
    for c, v in cm.items(): put(c, f"C:{v[0]} M:{v[1]}")
    put(71, "C:స S:త S:ర"); put(78, "C:శ S:ర M:ీ"); put(82, "C:ష S:ట S:ర")
    # letters built from a base shape plus a hook / stroke
    for b in (61, 34):
        for h in (176, 181): put([b, h], "C:మ")
        for h in (175, 182, 180): put([b, h], "C:మ M:ా")
        put([b, 242], "C:మ M:ు"); put([b, 252], "C:మ M:ూ")
    for h in (176, 181): put([113, h], "C:మ M:ి"); put([103, h], "C:మ M:ీ")
    for h in (176, 181): put([134, h], "C:య")
    for h in (175, 182, 180): put([134, h], "C:య M:ా")
    put([134, 242], "C:య M:ు"); put([134, 252], "C:య M:ూ"); put(134, "C:య")
    put([126, 242], "C:య M:ి"); put([126, 252], "C:య M:ీ")
    for a in (140, 144, 165, 167, 168, 234, 236): put([130, a], "C:హ")
    put([130, 240], "C:హ M:ా"); put([130, 149], "C:హ M:ు"); put([130, 250], "C:హ M:ూ"); put(130, "C:హ")
    for p in (132, 135):
        for h in (176, 181): put([p, 143, h], "C:ఘ")
        for h in (175, 182, 180): put([p, 143, h], "C:ఘ M:ా")
        put([p, 143, 242], "C:ఘ M:ు"); put([p, 143, 252], "C:ఘ M:ూ")
        for h in (176, 181): put([p, 166, h], "C:ఘ")
        for h in (175, 182, 180): put([p, 166, h], "C:ఘ M:ా")
        put([p, 166, 242], "C:ఘ M:ు"); put([p, 166, 252], "C:ఘ M:ూ")
    put([30, 143], "C:ఘ"); put(30, "C:ఘ")
    put([126, 173], "C:ఝ"); put([105, 173], "C:ఝ M:ి"); put([115, 173], "C:ఝ M:ీ")
    put([126, 148], "C:ఠ"); put([79, 148], "C:ఠ"); put([105, 148], "C:ఠ M:ి"); put([115, 148], "C:ఠ M:ీ")
    put([126, 138], "C:ఠ"); put([79, 138], "C:ఠ")
    put([124, 176, 176], "V:ఋ"); put([124, 76, 76], "V:ఋ")
    put(79, "X:ం"); put(151, "X:ః")
    for c in (140, 144, 165, 167, 168, 234, 236): put(c, "M:ా")
    for c in (141, 178, 247): put(c, "M:ి")
    for c in (153, 169, 212): put(c, "M:ీ")
    for c in (176, 181, 195, 189, 244): put(c, "M:ు")
    for c in (175, 180, 182, 128, 238): put(c, "M:ూ")
    for c in (179, 204, 220, 239, 255): put(c, "M:ె")
    for c in (192, 205, 232, 245, 246): put(c, "M:ే")
    for c in (216, 225, 229): put(c, "A")
    for c in (184, 218, 231, 249): put(c, "M:ొ")
    for c in (203, 213, 217, 233): put(c, "M:ో")
    for c in (186, 191, 207, 210, 241): put(c, "M:ౌ")
    put(36, "M:ృ"); put([36, 140], "M:ౄ")
    put(240, "M:ా"); put(149, "M:ు"); put(250, "M:ూ"); put(242, "M:ు"); put(252, "M:ూ")
    for c in (152, 159, 163, 177, 183, 185): put(c, "H")
    put(143, "D:b"); put(166, "D:b"); put(148, "D:i"); put(138, "D:i"); put(157, "D:v"); put(173, "D:j")
    vat = {93: "ఱ", 147: "ట", 154: "ఖ", 156: "ధ", 158: "స", 162: "ర", 164: "ళ", 187: "ఠ", 188: "య", 190: "గ", 193: "ల", 194: "ష", 196: "బ",
           197: "శ", 198: "ష", 201: "ఘ", 214: "థ", 219: "డ", 221: "హ", 222: "వ", 223: "న", 224: "మ", 226: "ణ", 227: "ర", 230: "ప", 235: "త",
           237: "ద", 243: "చ", 248: "క", 251: "జ", 253: "ఞ"}
    for c, v in vat.items(): put(c, "S:" + v)
    put(59, "S:ష S:మ"); put(67, "S:ప M:ు")
    put([214, 237], "S:థ"); put([237, 214], "S:థ")      # the tha subscript is typed as its dotted ring plus the da subscript
    drop = [146, 155, 161, 172, 174, 199, 200, 206, 215]
    pre = [204, 205, 239, 232, 245, 246, 192, 178, 247, 169, 212, 227, 162, 159, 163]
    return dict(name="anu", encoding="mac_roman",
                fonts=r"(?i)^(priyaanka|brahma|pallavi|anupama|rohini|pragathi|prabhava|kranthi|jyothi|gowthami|rachana|dharani|vasundhara|"
                      r"bapu|ramana|ravali|sravya|harshapriya|amma|tikkana|suguna|chandra|ranjani|sirisha|kalyani|teja|vennela|nannaya|anu)",
                drop=drop, pre=pre, seq=seq)

TE = dict(A="అ", AA="ఆ", I="ఇ", II="ఈ", U="ఉ", UU="ఊ", R="ఋ", RR="ౠ", E="ఎ", EE="ఏ", AI="ఐ", O="ఒ", OO="ఓ", AU="ఔ",
          KA="క", KHA="ఖ", GA="గ", GHA="ఘ", NGA="ఙ", CA="చ", CHA="ఛ", JA="జ", JHA="ఝ", NYA="ఞ", TTA="ట", TTHA="ఠ", DDA="డ", DDHA="ఢ", NNA="ణ",
          TA="త", THA="థ", DA="ద", DHA="ధ", NA="న", PA="ప", PHA="ఫ", BA="బ", BHA="భ", MA="మ", YA="య", RA="ర", RRA="ఱ", LA="ల", LLA="ళ", VA="వ",
          SHA="శ", SSA="ష", SA="స", HA="హ")
MAT = dict(AA="ా", I="ి", II="ీ", U="ు", UU="ూ", R="ృ", RR="ౄ", E="ె", EE="ే", AI="ై", O="ొ", OO="ో", AU="ౌ")

def padma_piece(sym):
    m = re.match(r"(vowel|consnt|vowelsn|vattu|digit)_([A-Z]+)$", sym)
    if m:
        k, x = m.groups()
        if k == "vowel": return "V:" + TE[x]
        if k == "consnt": return "C:" + TE[x]
        if k == "vowelsn": return "A" if x == "AILEN" else "M:" + MAT[x]
        if k == "vattu": return "S:" + TE[x]
        if k == "digit": return "P:" + str(["ZERO", "ONE", "TWO", "THREE", "FOUR", "FIVE", "SIX", "SEVEN", "EIGHT", "NINE"].index(x))
    return {"candrabindu": "X:ఁ", "visarga": "X:ః", "anusvara": "X:ం", "syllbreak": "H", "danda": "P:।", "ddanda": "P:॥", "avagraha": "P:ఽ",
            "om": "P:ఓం", "chillu": "H"}.get(sym)

def padma(js_path, cls, name, fonts, encoding="cp1252"):
    src = open(js_path, encoding="utf8", errors="replace").read()
    val = {}
    def lit(s):
        out = ""
        for part in re.findall(r'"((?:\\u[0-9A-Fa-f]{4}|\\.|[^"\\])*)"|\'((?:[^\'\\])*)\'', s):
            p = part[0] or part[1]; out += re.sub(r"\\u([0-9A-Fa-f]{4})", lambda m: chr(int(m.group(1), 16)), p).replace('\\"', '"').replace("\\\\", "\\")
        return out
    for m in re.finditer(rf"^{cls}\.(\w+)\s*=\s*(.+?);", src, re.M):
        if '"' in m.group(2) or "'" in m.group(2): val[m.group(1)] = lit(m.group(2))
    def key(expr):
        expr = expr.strip()
        if expr.startswith(cls + "."): return val.get(expr[len(cls) + 1:])
        return lit(expr)
    seq = {}; pre = []; drop = []; skipped = []
    for m in re.finditer(rf"^{cls}\.(toPadma|prefixList|redundantList)\[(.+?)\]\s*=\s*(.+?);", src, re.M):
        kind, k, rhs = m.groups(); k = key(k)
        if k is None: continue
        try: codes = [c.encode(encoding)[0] if ord(c) > 127 else ord(c) for c in k]
        except Exception: skipped.append(k); continue
        ks = " ".join(map(str, codes))
        if kind == "prefixList": pre += codes if len(codes) == 1 else []; continue
        if kind == "redundantList": drop += codes if len(codes) == 1 else []; continue
        pieces = []
        for t in rhs.split("+"):
            t = t.strip()
            if t.startswith("Padma."): p = padma_piece(t[6:])
            elif t.startswith(cls + "."): p = "P:" + val.get(t[len(cls) + 1:], "")
            else: p = "P:" + lit(t)
            if p is None: pieces = None; break
            pieces.append(p)
        if pieces: seq[ks] = " ".join(pieces)
        else: skipped.append((ks, rhs))
    for c in list(range(48, 58)) + [ord(x) for x in "!%'()+,./:;=?"]: seq.setdefault(str(c), "P:" + chr(c))
    seq.setdefault("32", "P: ")
    return dict(name=name, encoding=encoding, fonts=fonts, attach="list", drop=sorted(set(drop)), pre=sorted(set(pre)), seq=seq, _skipped=[str(s) for s in skipped])

def shree_repairs(t):
    """Corrections to the Padma table found by comparing conversions with page images (dev pages of the Assembly debates).
    In Shree-Lipi a base glyph carries only part of its advance and marks/subscripts follow it, so marks always belong to the
    previous base except the listed pre-typed ones (attach = "list")."""
    seq = t["seq"]
    seq["171"] = "D:b"; t["pre"] = sorted(set(t["pre"]) | {171, 91})  # aspiration mark and the second ra hook are typed before their base
    for k in [k for k in seq if k.split()[0] == "171" and " " in k]: del seq[k]
    # Shree-Lipi 7 keyboard output set in a 0900 font (seen in 2009 debates): '@' and the pilcrow act as the talakattu tick
    # when a filler glyph follows; 172 is an u sign
    t["drop_before"] = {"64": [252, 253, 254, 255], "182": [252, 253, 254, 255]}
    seq.setdefault("172", "M:ు")

if __name__ == "__main__":
    out = os.path.join(HERE, "tables"); os.makedirs(out, exist_ok=True)
    json.dump(anu(), open(f"{out}/anu.json", "w"), ensure_ascii=False, indent=0)
    if len(sys.argv) > 1:
        enc = sys.argv[1] + "/encodings/Telugu/"
        t = padma(enc + "ShreeTel0900.js", "Shree_Tel_0900", "shree-tel-0900", r"(?i)shree-?\s*tel")
        shree_repairs(t)
        json.dump(t, open(f"{out}/shree0900.json", "w"), ensure_ascii=False, indent=0); print("shree", len(t["seq"]), "rules; skipped", t["_skipped"][:10], "pre", t["pre"], "drop", t["drop"])
    print("anu", len(anu()["seq"]), "rules")
