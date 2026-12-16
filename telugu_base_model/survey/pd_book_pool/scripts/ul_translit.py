"""Rule-based Telugu -> Latin transliteration and a common folding for Latin-letter names/titles
(several romanisation styles: plain English-like, ISO with diacritics, the DLI 'shrii vein'kat'a' style).
No model, no service: tables and regular expressions only.
  tel2lat(s)            Telugu script -> plain Latin (short vowels only, e/o kept apart)
  ftokens(s)            Latin or Telugu string -> list of folded tokens (level 1)
  k2(tok_or_joined)     aggressive key (level 2: e/i and o/u merged, h dropped, endings)
"""
import re, unicodedata
TEL = re.compile(r"[ఀ-౿]")
CONS = {"క": "k", "ఖ": "k", "గ": "g", "ఘ": "g", "ఙ": "n", "చ": "c", "ఛ": "c", "జ": "j", "ఝ": "j", "ఞ": "n", "ట": "t", "ఠ": "t", "డ": "d", "ఢ": "d", "ణ": "n",
        "త": "t", "థ": "t", "ద": "d", "ధ": "d", "న": "n", "ప": "p", "ఫ": "p", "బ": "b", "భ": "b", "మ": "m", "య": "y", "ర": "r", "ఱ": "r", "ల": "l", "ళ": "l",
        "వ": "v", "శ": "s", "ష": "s", "స": "s", "హ": "h", "ౘ": "c", "ౙ": "j"}
VOW = {"అ": "a", "ఆ": "a", "ఇ": "i", "ఈ": "i", "ఉ": "u", "ఊ": "u", "ఋ": "ri", "ౠ": "ri", "ఎ": "e", "ఏ": "e", "ఐ": "ai", "ఒ": "o", "ఓ": "o", "ఔ": "au"}
SIGN = {"ా": "a", "ి": "i", "ీ": "i", "ు": "u", "ూ": "u", "ృ": "ri", "ౄ": "ri", "ె": "e", "ే": "e", "ై": "ai", "ొ": "o", "ో": "o", "ౌ": "au", "ౖ": "ai"}
def tel2lat(s):
    s = unicodedata.normalize("NFC", s).replace("‌", "").replace("‍", "")
    out = []; n = len(s); i = 0
    while i < n:
        c = s[i]
        if c in CONS:
            out.append(CONS[c]); nx = s[i + 1] if i + 1 < n else ""
            if nx == "్": i += 2; continue
            if nx in SIGN: out.append(SIGN[nx]); i += 2; continue
            out.append("a")
        elif c in VOW: out.append(VOW[c])
        elif c == "ం": out.append("m")
        elif c in "ఁః్": pass
        elif TEL.match(c): pass
        else: out.append(c)
        i += 1
    return "".join(out)
DLI_STYLE = re.compile(r"[a-z]'|shh|qs-|nd-|rx|[a-z]0[a-z]")
def is_dli_style(s): return s == s.lower() and bool(DLI_STYLE.search(s) or re.search(r"aa|ii|uu|ei", s))
STOP = {"sri", "sree", "shri", "shree", "srimati", "srimathi", "smt", "dr", "prof", "pandit", "pandita", "sir", "garu", "gaaru", "pantulu", "pantulugaru", "ma", "ba", "bl", "phd", "late",
        "mr", "mrs", "rev", "kavi", "brahmasri", "vidvan", "vidwan", "acharya", "mahamahopadhyaya", "kalaprapurna", "sriman", "srimat", "srimad", "virachitamu", "virachitam", "pranitamu",
        "pranitam", "krutamu", "kritamu", "rachitamu", "by", "raobahadur", "ravubahaddar", "bahadur", "ravusaheb", "sahityacharya", "siromani", "kaviraju", "mahakavi", "avadhani" if False else "__"}
def fold_word(w):
    """level-1 folding of one lower-case ASCII word"""
    for a, b in (("ksh", "ks"), ("x", "ks"), ("chh", "c"), ("ch", "c"), ("sh", "s"), ("kh", "k"), ("gh", "g"), ("jh", "j"), ("th", "t"), ("dh", "d"), ("ph", "p"), ("bh", "b"),
                 ("w", "v"), ("z", "j"), ("q", "k"), ("f", "p"), ("aa", "a"), ("ii", "i"), ("uu", "u"), ("gn", "jn"), ("jnj", "jn")):
        w = w.replace(a, b)
    w = re.sub(r"(rao|rau|rav|rov)$", "ravu", w)
    w = re.sub(r"aiah$|iah$|ayya$|aiya$|aya$", "aya", w)
    w = re.sub(r"h$", "", w) if len(w) > 3 else w
    w = re.sub(r"(?<=[^aeiou])y$", "i", w)
    w = re.sub(r"([^aeiou])\1", r"\1", w)                 # double consonants
    w = re.sub(r"[mn](?=[kgcjtdpbsvh])", "n", w)          # nasal + consonant
    return w
def ftokens(s, keep_stop=False):
    """-> folded tokens (level 1). Works for Telugu script and for Latin strings."""
    if s is None: return []
    s = unicodedata.normalize("NFC", s)
    if TEL.search(s):
        s = tel2lat(s).lower(); dli = False; plain = True
    else:
        dli = is_dli_style(s); plain = False
        s = s.lower()
        if dli:
            for a, b in (("qs-", "ks"), ("nd-", "n"), ("rx", "ri"), ("shh", "s"), ("ei", "e"), ("oo", "o"), ("jnj", "jn")): s = s.replace(a, b)
            s = re.sub(r"(?<=[a-z])0(?=[a-z])", "n", s)
            s = re.sub(r"(?<=[a-z])['-]", "", s)
        s = "".join(c for c in unicodedata.normalize("NFD", s) if not unicodedata.combining(c))
        if not dli: s = s.replace("ee", "i").replace("oo", "u")
    toks = [fold_word(w) for w in re.findall(r"[a-z]+", s)]
    if not keep_stop: toks = [t for t in toks if t not in STOPF] or toks[-1:]
    return toks
def k2(w):
    """level-2 key of a folded word or of joined folded tokens"""
    w = w.replace("e", "i").replace("o", "u")
    w = w[0] + w[1:].replace("h", "") if w else w
    w = re.sub(r"(?<=[^aeiou])ru", "ri", w)
    w = re.sub(r"aidu$", "ayudu", w)
    w = w.replace("subramany", "subramani").replace("nrisin", "narasin").replace("narsin", "narasin").replace("laksmana", "laksman")
    for _ in range(2):
        for a, b in (("garu", ""), ("pantulu", ""), ("kavulu", "kavi"), ("kavi", "")):
            if w.endswith(a) and len(w) - len(a) >= 6: w = w[: len(w) - len(a)] + b
    for a, b in (("acaryulu", "acarya"), ("acari", "acarya"), ("acarlu", "acarya"), ("acaryulu", "acarya"), ("sastrulu", "sastri"), ("amu", "am"), ("udu", ""), ("ulu", ""), ("am", "a"), ("an", "a")):
        if w.endswith(a) and len(w) - len(a) >= 4: w = w[: len(w) - len(a)] + b; break
    if w.endswith("am"): w = w[:-1]
    w = re.sub(r"([^aeiou])\1", r"\1", w)
    return w
STOPF = {fold_word(x) for x in STOP}
if __name__ == "__main__":
    for a in ["కందుకూరి వీరేశలింగం పంతులు", "Kandukuri Veeresalingam Pantulu", "GUDIPATI VENKATA CHALAM", "గుడిపాటి వెంకటచలం", "Venkatarayasastri, Vedamu", "వేదము వేంకటరాయశాస్త్రి",
              "peddaad'a chit't'iraamayya", "పెద్దాడ చిట్టిరామయ్య", "10580 shrii nivaasaayanama", "శ్రీ నివాసాయనమ", "Śrīnivāsarāo, Kōlācalam", "కోలాచలం శ్రీనివాసరావు", "shrii krxshhnd-a mooqs-amu", "శ్రీ కృష్ణ మోక్షము",
              "Chilakamarthi Lakshmi Narasimham", "చిలకమర్తి లక్ష్మీనరసింహం", "Panuganti Lakshmi Narasimha Rao", "పానుగంటి లక్ష్మీనరసింహారావు"]:
        t = ftokens(a); print(a, "->", t, k2("".join(t)))
