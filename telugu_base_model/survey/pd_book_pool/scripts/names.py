"""Telugu personal-name normalisation and creator-string parsing."""
import re, unicodedata
TEL = re.compile(r"[ఀ-౿]")
HON_PRE = ["శ్రీమాన్", "శ్రీమతి", "శ్రీమత్", "శ్రీమద్", "బ్రహ్మశ్రీ", "శ్రీ", "పండిత", "పండితులు", "డాక్టర్", "డాక్టరు", "డా", "ఆచార్య", "ప్రొఫెసర్", "ప్రొ", "విద్వాన్", "మహామహోపాధ్యాయ",
           "కళాప్రపూర్ణ", "రావుబహద్దూర్", "రావుబహదూర్", "రావుసాహెబ్", "దివాన్ బహదూర్", "మహాకవి", "కవిసామ్రాట్", "కవిసార్వభౌమ", "కవిరాజు", "మహర్షి", "భగవాన్", "కీ.శే", "సర్", "Dr", "Prof", "Sri", "Shri", "Acharya", "Pandit"]
HON_POST = ["గారు", "గారి", "పంతులుగారు", "పంతులు", "ఎం.ఏ", "ఎం.ఎ", "బి.ఏ", "బి.ఎ", "బి.ఎల్", "పి.హెచ్.డి", "శిరోమణి", "ఉభయభాషాప్రవీణ"]
ROLE = [("translator", ["అను", "ఆను", "అనువాద", "అనుసరణ", "అనుసృజన", "వచనానువాద", "ఆంధ్రీకరణ", "tr"]),
        ("commentator", ["వ్యాఖ్య", "టీకా", "భాష్య", "తాత్పర్య", "టిప్పణ", "వివరణ", "భావార్థ", "ఆంధ్రటీకా", "టీకాతాత్పర్య"]),
        ("editor", ["సం", "సంపాద", "పరిష్కర్త", "పరిష్కరణ", "పరిశోధ", "పరిశోథ", "పరి", "కూర్పు", "కూర్పరి", "సంకలన", "సేకరణ", "సంశోధ", "పర్యవేక్షణ", "ఉ.సం", "ed"]),
        ("source_author", ["మూల"]), ("foreword", ["పీఠిక"]), ("publisher", ["ప్రకాశకులు", "ప్రచురణ"]), ("other", ["ఫొటోలు", "సంగీతరచన", "స్వరరచన", "చిత్ర"])]
def role_of(mark):
    m = mark.strip(" .,")
    for r, keys in ROLE:
        for k in sorted(keys, key=len, reverse=True):
            if m.startswith(k): return r
    return "author?"
ORG = re.compile("ప్రభుత్వ|సంఘం|సంఘము|సమితి|పరిషత్|అకాడమీ|అకాడెమీ|మండలి|శాఖ$|విశ్వవిద్యాలయ|దేవస్థాన|కంపెనీ|గ్రంథమాల|గ్రంధమాల|ప్రచురణ|సంస్థ|కార్యాలయ|సమాజం|సమాజము|ట్రస్ట్|కమిటీ|బోర్డు|పార్టీ|సొసైటీ|ప్రెస్$|Govern|Minist|Univers|Societ|Depart|Academy|Board|Committee|Trust|Mission|Press|Library|Institute|Association")
def parse_creator(c):
    """-> list of (name, role). Splits on commas; role markers in parentheses."""
    if c is None: return []
    if isinstance(c, list):
        out = []
        for x in c: out += parse_creator(x)
        return out
    c = unicodedata.normalize("NFC", c).replace("\u200c", "").replace("\u200d", "")
    c = re.sub(r"\(([^)(,]*),\)", r"(\1)", c)
    latin = not TEL.search(c)
    out = []
    parts = [c] if (latin and re.fullmatch(r"[^,;]+,[^,;]+", c)) else re.split(r"\s*[,;/]\s*|\)\.\s+|\s+&\s+|\s+మరియు\s+", c)
    for seg in parts:
        seg = seg.strip()
        if not seg: continue
        marks = re.findall(r"\(([^)]*)\)?", seg)
        name = re.sub(r"\([^)]*\)?", " ", seg).strip(" .-)")
        role = "author"
        for mk in marks:
            r = role_of(mk)
            if r != "author?": role = r
        if not name or name in ("సం", "అను") or name.lower() in ("ccl", "not available", "unknown", "anonymous", "various"): continue
        if latin and "," in name: a, b = name.split(",", 1); name = b.strip() + " " + a.strip()
        if ORG.search(name) and not re.search("మఠ", name): role = "organisation"
        out.append((name, role))
    return out
NAS = {"ఙ": "కఖగఘ", "ఞ": "చఛజఝ", "ణ": "టఠడఢ", "న": "తథదధ", "మ": "పఫబభ"}
def tokens(name):
    s = unicodedata.normalize("NFC", name).replace("‌", "").replace("‍", "")
    s = re.sub(r"\([^)]*\)?", " ", s)
    s = re.sub(r"[.\-_'\"‘’“”:]+", " ", s)
    t = [x for x in s.split() if x]
    while t and (t[0] in HON_PRE or t[0].rstrip(".") in HON_PRE) and len(t) > 1: t = t[1:]
    # glued leading శ్రీ
    if t and t[0].startswith("శ్రీ") and len(t[0]) > 5 and not t[0].startswith(("శ్రీనివాస", "శ్రీరామ", "శ్రీరంగ", "శ్రీపాద", "శ్రీధర", "శ్రీకృష్ణ", "శ్రీనాథ", "శ్రీనాధ", "శ్రీహరి", "శ్రీశ్రీ", "శ్రీకాంత", "శ్రీపతి", "శ్రీదేవి", "శ్రీశైల", "శ్రీవాత్సవ", "శ్రీరాముల", "శ్రీమన్నారాయణ", "శ్రీలక్ష్మి", "శ్రీవిరించి", "శ్రీరాగి")):
        t[0] = t[0][3:]
    while len(t) > 1 and t[-1] in ("గారు", "గారి", "పంతులుగారు"): t = t[:-1]
    return t
def l1(s):
    """light key: nasal clusters -> anusvara, drop arasunna, ఱ->ర."""
    s = s.replace("ఁ", "").replace("ఱ", "ర")
    for n, cs in NAS.items(): s = re.sub(n + "్(?=[" + cs + "])", "ం", s)
    s = re.sub("మ్$", "ం", s)
    return s
L2MAP = str.maketrans({"ఆ": "అ", "ా": "ా", "ఈ": "ఇ", "ీ": "ి", "ఊ": "ఉ", "ూ": "ు", "ఏ": "ఎ", "ే": "ె", "ఓ": "ఒ", "ో": "ొ", "ఖ": "క", "ఘ": "గ", "ఛ": "చ", "ఝ": "జ", "ఠ": "ట", "ఢ": "డ", "థ": "త", "ధ": "ద",
                       "ఫ": "ప", "భ": "బ", "ష": "శ", "ళ": "ల", "ణ": "న", "ః": "", "ౖ": "ై"})
def l2(s):
    """aggressive key: vowel length, aspiration, gemination, common endings."""
    s = l1(s).translate(L2MAP)
    s = s.replace("ృ", "్రు").replace("ఋ", "రు")
    s = re.sub(r"(.)్\1", r"\1", s)          # gemination
    s = re.sub(r"యి", "ఇ", s)
    for _ in range(2):
        for a, b in (("గారు", ""), ("పంతులు", ""), ("కవులు", "కవి"), ("కవి", "")):
            if s.endswith(a) and len(s) - len(a) >= 5: s = s[: len(s) - len(a)] + b
    for a, b in (("ాచార్యులు", "ాచార్య"), ("ాచారి", "ాచార్య"), ("ాచార్లు", "ాచార్య"), ("శాస్త్రులు", "శాస్త్రి"), ("ము", "ం"), ("ుడు", ""), ("ులు", ""), ("రావ్", "రావు")):
        if s.endswith(a) and len(s) - len(a) >= 4: s = s[: len(s) - len(a)] + b; break
    if s.endswith("ా") and len(s) > 5: s = s[:-1]
    s = s.replace("సుబ్రహ్మన్య", "సుబ్రమన్య").replace("నరసింహ", "నరసింహ").replace("న్రుసింహ", "నరసింహ").replace("నారసింహ", "నరసింహ").replace("లక్ష్మి", "లక్ష్మి")
    return s
def keys(name):
    """-> (set of L1 keys incl. rotations, set of L2 keys incl. rotations, token list)"""
    t = tokens(name)
    if not t: return set(), set(), []
    rots = {"".join(t)}
    if 2 <= len(t) <= 5:
        for i in range(1, len(t)): rots.add("".join(t[i:] + t[:i]))
    k1 = {l1(x) for x in rots}; k2 = {l2(x) for x in rots}
    return k1, k2, t
INIT = {"ఎ": "అఆఎఏఐ", "ఏ": "అఆఎఏఐ", "బి": "బభ", "సి": "చసశక", "డి": "దధడఢ", "ఇ": "ఇఈఎఏ", "ఈ": "ఇఈఎఏ", "ఎఫ్": "ఫ", "జి": "గఘజ", "హెచ్": "హ", "ఐ": "ఐఇఈ", "జె": "జఝ", "జే": "జఝ", "కె": "కఖ", "కే": "కఖ",
        "ఎల్": "లళ", "యల్": "లళ", "ఎం": "మ", "ఎమ్": "మ", "యం": "మ", "యమ్": "మ", "ఎన్": "నణ", "యన్": "నణ", "ఒ": "ఒఓ", "ఓ": "ఒఓ", "పి": "పఫ", "ఆర్": "రఱ", "ఎస్": "సశషశ్", "యస్": "సశష", "టి": "తథటఠ",
        "యు": "ఉఊ", "వి": "వ", "వై": "యవ", "డబ్ల్యు": "వ", "జడ్": "జ"}
def initials_split(t):
    """if name begins with Latin-letter initials written in Telugu, return (initials list, rest tokens) else None"""
    i = 0
    while i < len(t) - 1 and t[i] in INIT: i += 1
    return (t[:i], t[i:]) if i else None
