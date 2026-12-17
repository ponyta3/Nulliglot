"""Validate the assembled Telugu corpus, independently of the cleaners.

    python corpus_validate.py <final_dir> <report.md> [--detail-dir DIR] [--notes notes.md] [--jobs 8]

The Hindi corpus_validate.py with Telugu letters, signs and words; the checks are the same.
Reads every document of <final_dir>/<source>/ and writes one report with, per source:
  (a) the character inventory and every unexpected character class (private use, U+FFFD,
      control and format characters, combining marks that are not Telugu, other scripts) with
      example documents. Counted on their own, as information: the zero-width joiner and
      non-joiner, the old Telugu letters (ఱ ఴ ౘ ౙ ౚ) and the half nasal ఁ of older spelling, the
      Telugu fraction signs and other rare Telugu characters, documents not in Unicode NFC;
  (b) words that mix Telugu with Latin, with another Indic script, or with another script or
      stray mark; words in Latin letters and in every other script, with their share of all
      words (the corpus must be Telugu only); paragraphs under 90% Telugu words (condition 11);
      paragraphs and documents with few common Telugu words (another language, Sanskrit verse,
      lists); words with a letter sequence Telugu does not allow (textutil.BADSHAPE); joiners
      in a wrong place;
  (c) very long words, repeated-character runs, lines with no spaces, glued words (a word form
      seen at most twice that splits into two forms each seen 30 times or more; Telugu joins
      words by sandhi, so many flags are real words and the rate per source is what matters);
      per document the share of rare word forms (seen under 10 times in the corpus), which shows
      uncorrected OCR;
  (d) leftover markup: wiki markup, HTML tags and entities, URLs, e-mail addresses, DOIs, ISBN
      and ISSN, page numbers, footnote-number debris, hyphenation debris;
  (e) paragraphs not ending in sentence punctuation, very short paragraphs;
  (f) the most frequent paragraphs and lines of the whole corpus; paragraphs over 300
      characters that are found more than once;
  (g) words per document;
  (h) a random sample of 15 documents per source as head / middle / tail excerpts
      (<detail-dir>/samples_<source>.txt), to be read by eye.
For every check: occurrences, documents, and the Telugu words of the paragraphs that hold it
("words affected"). A Telugu word is a run of Telugu letters (textutil.TEW), as in count_words.py
and SUMMARY.tsv. The judgments written by hand are taken from --notes and put first.
Deterministic: files in sorted order, fixed random seed, no hash() of strings.
"""
import argparse, collections, functools, hashlib, os, random, re, sys, unicodedata
from multiprocessing import Pool
from textutil import TEW as HIW, TE as DEV, BADSHAPE

# Common standalone Telugu words (pronouns, demonstratives, postpositions written apart, conjunctions,
# forms of 'to be'), chosen from the most frequent words of the corpus. Running Telugu prose has a few
# per cent of them; text in another language or Sanskrit verse has almost none.
TELUGU_WORDS = set('''ఈ ఆ ఒక అని అనే అంటే అనగా ఇది అది ఇవి అవి తన తమ తనకు దాని దీని ఆయన ఆమె వారు వారి వారికి అతను అతని
    అతడు నేను నా నాకు నీ నీకు నువ్వు మీ మీకు మా మాకు మేము మనం మన కూడా ఉంది ఉన్న ఉన్నాయి ఉంటుంది ఉండే ఉన్నది
    లేదా లేదు కాదు కాని కానీ అయితే మరియు ఇంకా మరి చాలా వంటి మీద పై నుండి నుంచి తరువాత తర్వాత ద్వారా యొక్క కోసం
    వరకు గురించి ప్రకారం కొన్ని అనేక ఇతర ఇక్కడ అక్కడ ఏమి ఎందుకు ఎలా ఎవరు ఏ ప్రతి అన్ని'''.split())

MOD = "ఀ-ౣ"                                  # Telugu letters and signs (not the digits and fraction signs)
EXPECTED_PUNCT = set(".,;:!?()[]\"'-/%*+=&#@_<>|\\{}~^`$„“”«»–—…’‘·•№§°′″‚‹›−×÷±€£₹")
SENT_END = tuple(".!?…:;)»“”\"'’]›।॥")
def _ranges(test, lo, hi):
    out = []; start = None
    for o in range(lo, hi + 1):
        if test(chr(o)):
            if start is None: start = o
        elif start is not None: out.append((start, o - 1)); start = None
    return "".join(f"\\U{a:08X}" if a == b else f"\\U{a:08X}-\\U{b:08X}" for a, b in out)
MARKS = _ranges(lambda c: unicodedata.category(c)[0] == "M", 0x300, 0x1FFFF)
# a word of any script: letters, their combining signs (Python's \w leaves these out), joiners
TOKEN = re.compile(f"(?:[^\\W\\d_]|[{MARKS}\u200c\u200d])+")
NUMCH = re.compile("[\u00b2\u00b3\u00b9\u2070-\u209c\u00bc-\u00be\u2150-\u218b]")
ROMAN = re.compile("[IVXLCDM]+")
LATIN = re.compile(r"[A-Za-zÀ-ɏ]"); INDIC = re.compile("[\u0900-\u0bff\u0c80-\u0dff]")
TEL = set("ఁంః" + "".join(chr(o) for o in range(0x0C05, 0x0C3A) if o not in (0x0C0D, 0x0C11, 0x0C29, 0x0C31, 0x0C34))
          + "ాిీుూృౄెేైొోౌ్ౠౡౢౣౕౖ")
OLD_TEL = set("ఱఴౘౙౚఀఁ")                       # old letters and the half nasal of older spelling
SUFFIX = set()
SCRIPTS = ("LATIN", "DEVANAGARI", "ARABIC", "BENGALI", "GURMUKHI", "GUJARATI", "ORIYA", "TAMIL", "TELUGU", "KANNADA", "MALAYALAM",
           "SINHALA", "TIBETAN", "CYRILLIC", "GREEK", "ARMENIAN", "HEBREW", "GEORGIAN", "THAI", "CJK", "HANGUL", "HIRAGANA", "KATAKANA")

@functools.lru_cache(maxsize=None)
def script_of(ch):
    n = unicodedata.name(ch, "")
    for k in SCRIPTS:
        if k in n: return k.capitalize() if k != "CJK" else "CJK"
    return "other script"

C_OTHERDEV = "old Telugu letter or half nasal (ఱ ఴ ౘ ౙ ౚ ఀ ఁ; older spelling)"
C_DEVREST = "Telugu, other (fraction signs, rare signs)"
C_DEVEXT = "Devanagari letter or sign (not the danda)"
C_NFC = "unused"
C_ZW = "zero-width joiner or non-joiner"
C_MARK = "combining mark (not Telugu)"

@functools.lru_cache(maxsize=None)
def char_class(ch):
    o = ord(ch)
    if ch in OLD_TEL: return C_OTHERDEV
    if ch in TEL: return "Telugu letter or sign"
    if 0x0C66 <= o <= 0x0C6F: return "Telugu digit"
    if ch in "।॥": return "danda, double danda"
    if 0x0C00 <= o <= 0x0C7F: return C_DEVREST
    if 0x0900 <= o <= 0x097F: return C_DEVEXT
    if ch in " \n": return "space, line break"
    if "0" <= ch <= "9": return "digit"
    if ("a" <= ch <= "z") or ("A" <= ch <= "Z"): return "Latin letter (basic)"
    if o in (0x200C, 0x200D): return C_ZW
    if o == 0xFFFD: return "BAD replacement character U+FFFD"
    c = unicodedata.category(ch)
    if c == "Co": return "BAD private-use character"
    if c == "Cc": return "BAD control character"
    if c == "Cf": return "BAD format character (zero width, soft hyphen, direction marks)"
    if c in ("Cn", "Cs"): return "BAD unassigned or surrogate"
    if c[0] in "LM":
        s = script_of(ch)
        if s == "Latin": return "Latin letter (extended)"
        if s != "other script": return f"letter or sign, {s}"
        return C_MARK if c[0] == "M" else "letter, other script"
    if c.startswith("Z"): return "unusual space"
    if c.startswith("N"): return "number, not ASCII (raised digits, fractions, other digits)"
    if c.startswith("P"): return "punctuation, expected" if ch in EXPECTED_PUNCT else "punctuation, other"
    return "symbol, expected" if ch in EXPECTED_PUNCT else "symbol, other"

def listed(k):
    """Classes whose characters and worst documents are listed."""
    return k.startswith(("BAD", "letter")) or k in (C_MARK, "unusual space", C_OTHERDEV, C_DEVREST, C_DEVEXT, C_NFC, C_ZW)

AK = "[\u0c05-\u0c39\u0c3d\u0c58-\u0c5d\u0c60\u0c61][\u0c00-\u0c04\u0c3c\u0c3e-\u0c56\u0c62\u0c63]*"          # one letter with its signs
# paragraph checks: (name, regex)
PARA = [
    ("wiki link brackets [[ ]]", re.compile(r"\[\[|\]\]")),
    ("wiki template braces {{ }}", re.compile(r"\{\{|\}\}")),
    ("wiki bold or italic quotes ''", re.compile(r"''")),
    ("pipe character |", re.compile(r"\|")),
    ("<ref or other HTML tag", re.compile(r"</?[A-Za-z][^<>\n]{0,80}>|<ref\b")),
    ("HTML entity (&nbsp; &amp; &#160;)", re.compile(r"&(?:[A-Za-z]{2,8}|#\d{2,5}|#x[0-9A-Fa-f]{2,5});")),
    ("URL (http, www)", re.compile(r"https?://|\bwww\.[A-Za-z0-9]")),
    ("e-mail address", re.compile(r"[\w.+-]+@[\w-]+\.[A-Za-z]{2,}")),
    ("DOI", re.compile(r"\bdoi\b|\b10\.\d{4,9}/\S+", re.I)),
    ("ISBN or ISSN", re.compile(r"\bIS[BS]N\b")),
    ("reference number in brackets [12]", re.compile(r"\[\d{1,3}\]")),
    ("paragraph that is only a number (page number)", re.compile(r"^[^\w\u0c00-\u0c7f]*[\d౦-౯]{1,4}[^\w\u0c00-\u0c7f]*$")),
    ("digits glued to the end of a Telugu word (footnote number)", re.compile(f"[{MOD}][0-9౧-౯][\\d౦-౯]{{0,2}}(?![\\d౦-౯{MOD}])")),
    ("digits after closing punctuation (footnote number)", re.compile(f"[{MOD}][.,;:!?“”»\"।॥]\\d{{1,3}}(?=\\s|$)")),
    ("hyphen and space inside a word (line-break hyphenation)", re.compile(f"[{MOD}]{{2,}}[-‐] [{MOD}]{{2,}}")),
    ("letters spaced out (భా ర త దే శం)", re.compile(f"(?:(?<=\\s)|^)(?:{AK} ){{5,}}{AK}(?=\\s|$)")),
    ("same letter 4 or more times in a row", re.compile(f"([{MOD}])\\1{{3,}}")),
    ("same punctuation mark 6 or more times in a row", re.compile(r"([^\w\s\u0c00-\u0c7f])\1{5,}")),
    ("Telugu word over 30 characters", re.compile(f"[{MOD}]{{31,}}")),
    ("unbroken string over 45 characters", re.compile(r"\S{46,}")),
    ("paragraph starts with a closing mark (, . ; : ) । cut fragment)", re.compile(r"^[,.;:)\]»!?।॥]")),
    ("unbalanced or empty brackets ( ) [ ] ()", re.compile(r"\(\s*\)|\[\s*\]")),
    ("joiner (ZWJ, ZWNJ) not between a virama and a consonant", re.compile("(?<!్)[\u200c\u200d]|[\u200c\u200d](?![\u0c15-\u0c39\u0c58-\u0c5a])")),
    ("old letter ఱ ఴ ౘ ౙ ౚ or half nasal ఁ (older spelling; information)", re.compile("[ఱఴౘౙౚఁ]")),
]
LINE_NOSPACE = re.compile(r"^\S{30,}$", re.M)
K_MIXLAT, K_MIXIND, K_MIXOTH = ("Telugu and Latin letters in one word", "Telugu and another Indic script in one word",
                                "Telugu and another script or stray mark in one word")
K_LAT, K_OTH = "word in Latin letters", "word in another script (not Telugu, not Latin)"
K_C11 = "paragraph with under 90% of its words in Telugu script (condition 11)"
K_FW = "paragraph of 30 or more words with no common Telugu word (other language, Sanskrit verse, list)"
K_SHAPE = "word with a letter sequence Telugu does not allow (broken conversion, OCR)"
K_GLUED = "glued words (word-list test)"
K_HYPH = "hyphen and space inside a word, and the joined form is a known word (word-list test)"
HYPH = re.compile(f"([{MOD}]{{2,}})[-‐] ([{MOD}]{{2,}})")
K_REP = "short paragraph repeated 3 or more times in one document (running head, refrain)"
K_NFC = "document not in Unicode NFC"
LOW_A, LOW_B = 0.04, 0.02          # documents with few common Telugu words (set from the first run, see README)
COUNTERS = ("chars", "cls", "clsdocs", "iss", "issdocs", "issw", "vocab", "mixed", "paras", "lines", "gen", "latin", "oword", "osw", "long")

G = {}
def init(glued, common):
    G["glued"] = glued; G["common"] = common

def new():
    R = {k: collections.Counter() for k in COUNTERS}
    R.update(clsworst={}, issex={}, issworst={}, docw=[], docrare=[], badch={}, longw={})
    return R

def work(job):
    """One chunk of files of one source. Returns counters (see keys)."""
    src, root, names, second = job
    R = new()
    glued = G.get("glued"); common = G.get("common")
    for name in names:
        t = open(f"{root}/{src}/{name}.txt", encoding="utf-8").read()
        paras = [p for p in t.rstrip("\n").split("\n\n")]
        dw = 0; dfw = 0; dissue = collections.Counter()
        if second:                                   # second pass: the two word-list tests
            n = 0; nh = 0
            ws = HIW.findall(t); R["docrare"].append((name, len(ws), sum(1 for w in ws if w not in common)))
            for p in paras:
                # పుస్త- కము: the joined form is seen 10 times or more and more often than one of the halves
                h = [f"{x}- {y}" for x, y in HYPH.findall(p) if common.get(x + y, 0) > min(common.get(x, 0), common.get(y, 0))] if "- " in p or "‐ " in p else []
                if h:
                    nh += len(h); R["iss"][K_HYPH] += len(h); R["issw"][K_HYPH] += len(HIW.findall(p))
                    e = R["issex"].setdefault(K_HYPH, [])
                    if len(e) < 3: e.append((name, " ".join(h[:4])))
                ws = HIW.findall(p); g = [w for w in ws if w in glued]
                if g:
                    n += len(g); R["iss"][K_GLUED] += len(g); R["issw"][K_GLUED] += len(ws)
                    R["issex"].setdefault(K_GLUED, [])
                    if len(R["issex"][K_GLUED]) < 3: R["issex"][K_GLUED].append((name, " ".join(g[:6])))
            if n:
                R["issdocs"][K_GLUED] += 1
                R["issworst"].setdefault(K_GLUED, []).append((n, name, len(HIW.findall(t))))
            if nh:
                R["issdocs"][K_HYPH] += 1
                R["issworst"].setdefault(K_HYPH, []).append((nh, name, len(HIW.findall(t))))
            continue
        cc = collections.Counter(t); R["chars"].update(cc)
        dcls = collections.Counter()
        for ch, n in cc.items():
            k = char_class(ch); dcls[k] += n
            if listed(k) or k in ("symbol, other", "punctuation, other"):
                R["badch"].setdefault(k, collections.Counter())[ch] += n
        for k, n in dcls.items():
            R["cls"][k] += n; R["clsdocs"][k] += 1
            if listed(k): R["clsworst"].setdefault(k, []).append((n, name))
        seen_short = collections.Counter()
        for pi, p in enumerate(paras):
            ws = HIW.findall(p); nw = len(ws); dw += nw
            fw = sum(1 for w in ws if w in TELUGU_WORDS); dfw += fw
            R["vocab"].update(ws)
            R["gen"]["paragraphs"] += 1
            body = pi > 0
            if body:
                R["gen"]["body paragraphs"] += 1; R["gen"]["body words"] += nw
                if not p.rstrip().endswith(SENT_END): R["gen"]["body paragraphs not ending in sentence punctuation"] += 1; R["gen"]["words in them"] += nw
                if nw < 3: R["gen"]["body paragraphs under 3 Telugu words"] += 1
                if nw < 5: R["gen"]["body paragraphs under 5 Telugu words"] += 1; R["gen"]["words in paragraphs under 5 words"] += nw
                if "\n" in p: R["gen"]["body paragraphs with line breaks (verse)"] += 1
            if len(p) <= 300 and nw >= 1: R["paras"][p] += 1
            elif nw >= 1:                                # long paragraphs are counted by digest
                d = hashlib.md5(p.encode("utf-8")).digest(); R["long"][d] += 1
                R["longw"].setdefault(d, (nw, name, p[:90].replace("\n", " / ")))
            if "\n" in p:
                for l in p.split("\n"):
                    if len(l) <= 200 and len(HIW.findall(l)) >= 2: R["lines"][l] += 1
            if 2 <= nw <= 12 and body: seen_short[p] += 1
            def hit(k, n, ex):
                R["iss"][k] += n; R["issw"][k] += nw; dissue[k] += n
                e = R["issex"].setdefault(k, [])
                if len(e) < 3: e.append((name, ex))
            for k, rx in PARA:
                m = rx.findall(p)
                if m:
                    f = rx.search(p); s, e = max(0, f.start() - 30), min(len(p), f.end() + 30)
                    hit(k, len(m), p[s:e].replace("\n", " / "))
            m = LINE_NOSPACE.findall(p)
            if m: hit("line of 30 or more characters with no space", len(m), m[0][:70])
            by = collections.defaultdict(list); other = 0
            for tok in TOKEN.findall(p):
                if HIW.fullmatch(tok.replace("\u200c", "").replace("\u200d", "")): continue   # లోక్‌సభ: the joiner is Telugu spelling
                tok = NUMCH.sub("", tok)                 # కిమీ² is a unit, not a mixed word
                if not tok or HIW.fullmatch(tok): continue
                if DEV.search(tok):
                    k = K_MIXLAT if LATIN.search(tok) else K_MIXIND if INDIC.search(tok) else K_MIXOTH
                    by[k].append(tok); R["mixed"][(k, tok)] += 1
                    continue
                sc = next((script_of(c) for c in tok if unicodedata.category(c)[0] == "L"), "marks only")
                R["osw"][sc] += 1
                if sc == "Latin":
                    R["latin"][tok] += 1; by[K_LAT].append(tok)
                    if ROMAN.fullmatch(tok): R["osw"]["Latin, shaped as a Roman numeral"] += 1; continue
                else: R["oword"][(sc, tok)] += 1; by[K_OTH].append(tok)
                other += 1
            for k, v in by.items(): hit(k, len(v), " ".join(v[:5]))
            if nw < 0.9 * (nw + other): hit(K_C11, 1, p[:70].replace("\n", " / "))
            if nw >= 30 and fw == 0: hit(K_FW, 1, p[:70].replace("\n", " / "))
            bad = [w for w in ws if BADSHAPE.search(w)]
            if bad: hit(K_SHAPE, len(bad), " ".join(bad[:5]))
        rep = {p: n for p, n in seen_short.items() if n >= 3}
        if rep:
            R["iss"][K_REP] += sum(rep.values()); R["issw"][K_REP] += sum(len(HIW.findall(p)) * n for p, n in rep.items()); dissue[K_REP] += sum(rep.values())
            e = R["issex"].setdefault(K_REP, [])
            if len(e) < 3: e.append((name, max(sorted(rep), key=lambda p: rep[p])[:70].replace("\n", " / ") + f" (x{max(rep.values())})"))
        if not unicodedata.is_normalized("NFC", t):
            R["iss"][K_NFC] += 1; R["issw"][K_NFC] += dw; dissue[K_NFC] += 1
            e = R["issex"].setdefault(K_NFC, [])
            if len(e) < 3: e.append((name, "".join(sorted({c for c in t if unicodedata.normalize("NFC", c) != c}))[:20] or "order of marks"))
        for k, n in dissue.items():
            R["issdocs"][k] += 1; R["issworst"].setdefault(k, []).append((n, name, dw))
        R["docw"].append((name, dw, dfw))
    for d in (R["clsworst"], R["issworst"]):
        for k in d: d[k] = sorted(d[k], key=lambda x: (-x[0], x[1]))[:5]
    return src, R

def merge(A, B):
    for k in COUNTERS: A[k].update(B[k])
    for k, v in B["badch"].items(): A["badch"].setdefault(k, collections.Counter()).update(v)
    for d in ("clsworst", "issworst"):
        for k, v in B[d].items(): A[d][k] = sorted(A[d].get(k, []) + v, key=lambda x: (-x[0], x[1]))[:5]
    for k, v in B["issex"].items():
        e = A["issex"].setdefault(k, []); e += v[:3 - len(e)]
    A["docw"] += B["docw"]; A["docrare"] += B["docrare"]
    for k, v in B["longw"].items(): A["longw"].setdefault(k, v)

def natural(s): return [(0, int(x)) if x.isdigit() else (1, x) for x in re.findall(r"\d+|\D+", s)]
def cp(ch): return f"U+{ord(ch):04X}"
def show(ch): return ch if ch.isprintable() and not unicodedata.category(ch).startswith(("M", "Z", "C")) else " "
def pct(a, b): return f"{100 * a / b:.3f}%" if b else "0"
def esc(s): return s.replace("|", "\\|").replace("\n", " / ").replace("`", "'")
def splits(w):
    """Places where a word can be cut in two: before a letter, not after a virama or joiner."""
    return (i for i in range(3, len(w) - 2) if unicodedata.category(w[i]) == "Lo" and w[i - 1] not in "్\u200c\u200d")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("final"); ap.add_argument("report"); ap.add_argument("--detail-dir"); ap.add_argument("--notes")
    ap.add_argument("--jobs", type=int, default=8); ap.add_argument("--sample", type=int, default=15)
    a = ap.parse_args()
    detail = a.detail_dir or os.path.splitext(a.report)[0]
    os.makedirs(detail, exist_ok=True)
    sources = sorted(d for d in os.listdir(a.final) if os.path.isdir(f"{a.final}/{d}"))
    files = {s: sorted((f[:-4] for f in os.listdir(f"{a.final}/{s}") if f.endswith(".txt")), key=natural) for s in sources}
    def jobs(second):
        for s in sources:
            n = 500 if len(files[s]) > 5000 else 20
            for i in range(0, len(files[s]), n): yield (s, a.final, files[s][i:i + n], second)
    S = {s: new() for s in sources}
    with Pool(a.jobs) as pool:
        for s, R in pool.imap(work, jobs(False), chunksize=1): merge(S[s], R)
    vocab = collections.Counter()
    for s in sources: vocab.update(S[s]["vocab"])
    glued = set()
    for w, n in vocab.items():
        if n <= 2 and len(w) >= 7 and any(vocab[w[:i]] >= 30 and vocab[w[i:]] >= 30 and w[i:] not in SUFFIX for i in splits(w)): glued.add(w)
    with Pool(a.jobs, initializer=init, initargs=(glued, {w: n for w, n in vocab.items() if n >= 10})) as pool:
        for s, R in pool.imap(work, jobs(True), chunksize=1): merge(S[s], R)
    W = {s: sum(S[s]["vocab"].values()) for s in sources}; TW = sum(W.values())
    order = sorted(sources, key=lambda s: -W[s])
    o = []
    o.append("# Validation of the assembled Telugu corpus\n")
    o.append(f"Written by `scripts/corpus_validate.py` from `data/final/`: {sum(len(files[s]) for s in sources):,} documents, "
             f"{TW:,} Telugu words, {len(vocab):,} distinct word forms. Independent of the cleaners: it reads only the final text.\n")
    o.append("\"Words affected\" = Telugu words of the paragraphs that hold the problem (for the glued-word test and the "
             "character classes: see the table). Shares are of the source's words.\n")
    if a.notes and os.path.exists(a.notes): o.append(open(a.notes, encoding="utf-8").read().rstrip() + "\n")

    # ---- (g)
    o.append("## Size and words per document (g)\n")
    o.append("| Source | Documents | Telugu words | min | 5% | 25% | median | 75% | 95% | max | mean | under 30 words | under 50 words |")
    o.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for s in order:
        v = sorted(w for _, w, _ in S[s]["docw"]); n = len(v); q = lambda p: v[min(n - 1, int(p * n))]
        o.append(f"| {s} | {n:,} | {W[s]:,} | {v[0]} | {q(.05)} | {q(.25)} | {q(.5)} | {q(.75)} | {q(.95)} | {v[-1]:,} | {W[s] / n:.0f} | "
                 f"{sum(1 for x in v if x < 30):,} | {sum(1 for x in v if x < 50):,} |")
    o.append("")

    # ---- (a)
    o.append("## Characters (a)\n")
    allc = collections.Counter()
    for s in sources: allc.update(S[s]["chars"])
    with open(f"{detail}/char_inventory.tsv", "w", encoding="utf-8") as f:
        f.write("codepoint\tchar\tname\tclass\ttotal\t" + "\t".join(order) + "\n")
        for ch, n in sorted(allc.items(), key=lambda x: (-x[1], x[0])):
            f.write(f"{cp(ch)}\t{show(ch)}\t{unicodedata.name(ch, '')}\t{char_class(ch)}\t{n}\t" + "\t".join(str(S[s]['chars'][ch]) for s in order) + "\n")
    o.append(f"{len(allc):,} distinct characters; every one with its count per source is in `{os.path.basename(detail)}/char_inventory.tsv`. "
             "Characters by class (count of characters; documents that hold one):\n")
    classes = sorted({k for s in sources for k in S[s]["cls"]}, key=lambda k: (-sum(S[s]["cls"][k] for s in sources), k))
    o.append("| Class | Total | " + " | ".join(order) + " |"); o.append("|---|---|" + "---|" * len(order))
    for k in classes:
        o.append(f"| {k} | {sum(S[s]['cls'][k] for s in sources):,} | " + " | ".join(f"{S[s]['cls'][k]:,} ({S[s]['clsdocs'][k]:,})" if S[s]['cls'][k] else "0" for s in order) + " |")
    o.append("\nUnexpected classes, and the classes counted as information (joiners, old Telugu letters): "
             "the characters, and the documents that hold most of them.\n")
    o.append("| Class | Source | Characters (count) | Documents with most (count) |"); o.append("|---|---|---|---|")
    for k in classes:
        if not (listed(k) or k in ("symbol, other", "punctuation, other")): continue
        for s in order:
            if not S[s]["cls"][k]: continue
            chs = S[s]["badch"].get(k) or collections.Counter({c: n for c, n in S[s]["chars"].items() if char_class(c) == k})
            top = ", ".join(f"{cp(c)} {esc(show(c))} ({n})" for c, n in sorted(chs.items(), key=lambda x: (-x[1], x[0]))[:8])
            worst = ", ".join(f"{d} ({n})" for n, d in S[s]["clsworst"].get(k, [])[:4])
            o.append(f"| {k} | {s} | {top}{' ...' if len(chs) > 8 else ''} | {worst} |")
    o.append("")

    # ---- (b) other scripts, language
    o.append("## Words of other scripts and common Telugu words (b)\n")
    o.append("A word here is a run of letters with their signs. Share = of all words (Telugu and other). Roman numerals (XIX) are "
             "counted apart: the cleaners treat them as numbers.\n")
    o.append("| Source | Telugu words | Latin words | Share | of them Roman numerals | Latin without them | Share | Words of other scripts | By script |")
    o.append("|---|---|---|---|---|---|---|---|---|")
    for s in order + ["TOTAL"]:
        osw = collections.Counter()
        for x in (sources if s == "TOTAL" else [s]): osw.update(S[x]["osw"])
        w = TW if s == "TOTAL" else W[s]
        lat, rom = osw["Latin"], osw["Latin, shaped as a Roman numeral"]
        rest = {k: n for k, n in osw.items() if not k.startswith("Latin")}; nr = sum(rest.values()); allw = w + lat + nr
        o.append(f"| {s} | {w:,} | {lat:,} | {pct(lat, allw)} | {rom:,} | {lat - rom:,} | {pct(lat - rom, allw)} | {nr:,} ({pct(nr, allw)}) | "
                 + ", ".join(f"{k} {n:,}" for k, n in sorted(rest.items(), key=lambda x: (-x[1], x[0]))) + " |")
    o.append("\nMost frequent Latin words (all are in `" + os.path.basename(detail) + "/other_script_words.tsv`):\n")
    for s in order:
        m = sorted(S[s]["latin"].items(), key=lambda x: (-x[1], x[0]))[:40]
        if m: o.append(f"- {s} ({len(S[s]['latin']):,} distinct): " + ", ".join(f"`{esc(t)}` ({n})" for t, n in m))
    o.append("\nMost frequent words of other scripts:\n")
    for s in order:
        m = sorted(S[s]["oword"].items(), key=lambda x: (-x[1], x[0]))[:25]
        if m: o.append(f"- {s}: " + ", ".join(f"`{esc(t)}` ({k}, {n})" for (k, t), n in m))
    with open(f"{detail}/other_script_words.tsv", "w", encoding="utf-8") as f:
        f.write("script\tword\ttotal\t" + "\t".join(order) + "\n")
        allw = collections.Counter()
        for s in sources:
            allw.update({("Latin", t): n for t, n in S[s]["latin"].items()}); allw.update(S[s]["oword"])
        for (k, t), n in sorted(allw.items(), key=lambda x: (-x[1], x[0])):
            f.write(f"{k}\t{t}\t{n}\t" + "\t".join(str(S[s]['latin'][t] if k == 'Latin' else S[s]['oword'][(k, t)]) for s in order) + "\n")
    o.append(f"\nCommon Telugu words (ఈ, ఆ, ఒక, అని, కూడా, ...: `TELUGU_WORDS` in this script) as a share of the Telugu words. Telugu joins its "
             f"postpositions to the word, so the share is low even in running prose; what matters is a document far below its source. "
             f"Flagged: under {100 * LOW_A:g}% and under {100 * LOW_B:g}%.\n")
    o.append(f"| Source | Share in the source | Documents under {100 * LOW_A:g}% | Words in them | Documents under {100 * LOW_B:g}% | Words in them | Lowest documents of 200 words or more (share; words) |")
    o.append("|---|---|---|---|---|---|---|")
    for s in order:
        d = S[s]["docw"]; lo20 = [x for x in d if x[2] < LOW_A * x[1]]; lo10 = [x for x in d if x[2] < LOW_B * x[1]]
        low = sorted((x for x in d if x[1] >= 200), key=lambda x: (x[2] / x[1], x[0]))[:6]
        o.append(f"| {s} | {pct(sum(x[2] for x in d), W[s])} | {len(lo20):,} | {sum(x[1] for x in lo20):,} ({pct(sum(x[1] for x in lo20), W[s])}) | "
                 f"{len(lo10):,} | {sum(x[1] for x in lo10):,} ({pct(sum(x[1] for x in lo10), W[s])}) | "
                 + ", ".join(f"{n} ({100 * f / w:.1f}%; {w:,} w)" for n, w, f in low) + " |")
    with open(f"{detail}/low_function_word_documents.tsv", "w", encoding="utf-8") as f:
        f.write("source\tdocument\ttelugu_words\tcommon_word_pct\n")
        for s in order:
            for n, w, fw in sorted((x for x in S[s]["docw"] if x[2] < LOW_A * x[1]), key=lambda x: (x[2] / max(1, x[1]), x[0])):
                f.write(f"{s}\t{n}\t{w}\t{100 * fw / max(1, w):.1f}\n")
    o.append(f"\nAll documents under {100 * LOW_A:g}%: `{os.path.basename(detail)}/low_function_word_documents.tsv`.\n")

    # ---- (b)(c)(d) issues
    o.append("## Checks on words, lines and leftover markup (b, c, d)\n")
    o.append("Per check and source: occurrences / documents / words affected (share of the source's words).\n")
    names = [k for k, _ in PARA] + ["line of 30 or more characters with no space", K_MIXLAT, K_MIXIND, K_MIXOTH, K_LAT, K_OTH, K_C11, K_FW,
                                    K_SHAPE, K_NFC, K_GLUED, K_HYPH, K_REP]
    o.append("| Check | Total occurrences | Total words affected | " + " | ".join(order) + " |"); o.append("|---|---|---|" + "---|" * len(order))
    for k in names:
        to, tw = sum(S[s]["iss"][k] for s in sources), sum(S[s]["issw"][k] for s in sources)
        o.append(f"| {k} | {to:,} | {tw:,} ({pct(tw, TW)}) | " + " | ".join(
            f"{S[s]['iss'][k]:,} / {S[s]['issdocs'][k]:,} / {S[s]['issw'][k]:,} ({pct(S[s]['issw'][k], W[s])})" if S[s]["iss"][k] else "0" for s in order) + " |")
    o.append("\nExamples (first three in file order) and the documents with most occurrences (count; words of the document):\n")
    for k in names:
        if not sum(S[s]["iss"][k] for s in sources): continue
        o.append(f"**{k}**\n")
        for s in order:
            if not S[s]["iss"][k]: continue
            ex = "; ".join(f"{d}: `{esc(x)}`" for d, x in S[s]["issex"].get(k, []))
            worst = ", ".join(f"{d} ({n}; {w:,} w)" for n, d, w in S[s]["issworst"].get(k, [])[:5])
            o.append(f"- {s}: {ex}. Most: {worst}")
        o.append("")
    o.append("Most frequent mixed-script words:\n")
    for s in order:
        m = sorted(S[s]["mixed"].items(), key=lambda x: (-x[1], x[0]))[:25]
        if m: o.append(f"- {s}: " + ", ".join(f"`{esc(t)}` ({n})" for (k, t), n in m))
    o.append("")
    o.append(f"Glued-word test: {len(glued):,} word forms of the corpus are flagged. Part of these are real compound words, and Telugu "
             "joins words by sandhi; the rate per source is what matters.\n")
    o.append("| Source | Flagged occurrences | per 10,000 words | Documents |"); o.append("|---|---|---|---|")
    for s in order: o.append(f"| {s} | {S[s]['iss'][K_GLUED]:,} | {1e4 * S[s]['iss'][K_GLUED] / W[s]:.2f} | {S[s]['issdocs'][K_GLUED]:,} |")
    o.append("")
    o.append("Rare word forms: share of a document's words whose form is seen under 10 times in the whole corpus. Clean prose has a few "
             "per cent (names, compounds); uncorrected OCR and broken font conversion have much more. Documents of 1,000 words or more:\n")
    o.append("| Source | Share in the source | Documents of 1,000 words or more | of them over 6% | Words in them | of them over 10% | Words in them | Highest (share; words) |")
    o.append("|---|---|---|---|---|---|---|---|")
    with open(f"{detail}/rare_word_documents.tsv", "w", encoding="utf-8") as f:
        f.write("source\tdocument\ttelugu_words\trare_form_pct\n")
        for s in order:
            d = [x for x in S[s]["docrare"] if x[1] >= 1000]; hi6 = [x for x in d if x[2] > 0.06 * x[1]]; hi10 = [x for x in d if x[2] > 0.1 * x[1]]
            top = sorted(d, key=lambda x: (-x[2] / x[1], x[0]))
            o.append(f"| {s} | {pct(sum(x[2] for x in S[s]['docrare']), W[s])} | {len(d):,} | {len(hi6):,} | {sum(x[1] for x in hi6):,} ({pct(sum(x[1] for x in hi6), W[s])}) | "
                     f"{len(hi10):,} | {sum(x[1] for x in hi10):,} ({pct(sum(x[1] for x in hi10), W[s])}) | "
                     + ", ".join(f"{n} ({100 * r / w:.1f}%; {w:,} w)" for n, w, r in top[:8]) + " |")
            for n, w, r in top:
                if r > 0.04 * w: f.write(f"{s}\t{n}\t{w}\t{100 * r / w:.1f}\n")
    o.append(f"\nAll documents of 1,000 words or more over 4%: `{os.path.basename(detail)}/rare_word_documents.tsv`.\n")
    with open(f"{detail}/glued_words.tsv", "w", encoding="utf-8") as f:
        f.write("word\tcount\tsplit\n")
        for w in sorted(glued):
            i = next(i for i in splits(w) if vocab[w[:i]] >= 30 and vocab[w[i:]] >= 30)
            f.write(f"{w}\t{vocab[w]}\t{w[:i]} {w[i:]}\n")

    # ---- (e)
    o.append("## Paragraphs (e)\n")
    o.append("The first paragraph of a document (its title, where the cleaner writes one) is not counted here.\n")
    o.append("| Source | Body paragraphs | Not ending in sentence punctuation | Words in them | Under 3 words | Under 5 words | Words in paragraphs under 5 words | With line breaks (verse) |")
    o.append("|---|---|---|---|---|---|---|---|")
    for s in order:
        g = S[s]["gen"]; n = g["body paragraphs"]
        o.append(f"| {s} | {n:,} | {g['body paragraphs not ending in sentence punctuation']:,} ({pct(g['body paragraphs not ending in sentence punctuation'], n)}) | "
                 f"{g['words in them']:,} ({pct(g['words in them'], W[s])}) | {g['body paragraphs under 3 Telugu words']:,} ({pct(g['body paragraphs under 3 Telugu words'], n)}) | "
                 f"{g['body paragraphs under 5 Telugu words']:,} ({pct(g['body paragraphs under 5 Telugu words'], n)}) | "
                 f"{g['words in paragraphs under 5 words']:,} ({pct(g['words in paragraphs under 5 words'], W[s])}) | {g['body paragraphs with line breaks (verse)']:,} |")
    o.append("")

    # ---- (f)
    o.append("## Most frequent paragraphs and lines (f)\n")
    for what, key, top in (("paragraphs (up to 300 characters)", "paras", 70), ("lines inside paragraphs with line breaks", "lines", 30)):
        allp = collections.Counter()
        for s in sources: allp.update(S[s][key])
        rows = sorted(allp.items(), key=lambda x: (-x[1], x[0]))[:top]
        rep = sum(n for p, n in allp.items() if n >= 20); repw = sum(n * len(HIW.findall(p)) for p, n in allp.items() if n >= 20)
        o.append(f"Most frequent {what}. Those found 20 times or more: {sum(1 for n in allp.values() if n >= 20):,} distinct, {rep:,} occurrences, {repw:,} words ({pct(repw, TW)}).\n")
        o.append("| Count | Words in all | By source | Text |"); o.append("|---|---|---|---|")
        for p, n in rows:
            by = ", ".join(f"{s} {S[s][key][p]}" for s in order if S[s][key][p])
            o.append(f"| {n:,} | {n * len(HIW.findall(p)):,} | {by} | {esc(p[:110])} |")
        o.append("")
        with open(f"{detail}/frequent_{key}.tsv", "w", encoding="utf-8") as f:
            f.write("count\twords_each\t" + "\t".join(order) + "\ttext\n")
            for p, n in sorted(allp.items(), key=lambda x: (-x[1], x[0])):
                if n < 5: break
                f.write(f"{n}\t{len(HIW.findall(p))}\t" + "\t".join(str(S[s][key][p]) for s in order) + "\t" + p.replace("\n", " / ") + "\n")

    longc = collections.Counter(); longw = {}
    for s in order:
        longc.update(S[s]["long"])
        for d, v in S[s]["longw"].items(): longw.setdefault(d, (s,) + v)
    dup = sorted(((n, longw[d], d) for d, n in longc.items() if n > 1), key=lambda x: (-(x[0] - 1) * x[1][1], x[1][2], x[1][3]))
    extra = sum((n - 1) * v[1] for n, v, _ in dup)
    o.append(f"Paragraphs over 300 characters found more than once (same text to the letter): {len(dup):,} distinct, "
             f"{sum(n - 1 for n, _, _ in dup):,} copies beyond the first, {extra:,} words in those copies ({pct(extra, TW)}). "
             "Those with most repeated words:\n")
    o.append("| Count | Words each | By source | First document | Text |"); o.append("|---|---|---|---|---|")
    for n, v, d in dup[:25]:
        by = ", ".join(f"{s} {S[s]['long'][d]}" for s in order if S[s]["long"][d])
        o.append(f"| {n} | {v[1]:,} | {by} | {v[0]}/{v[2]} | {esc(v[3])} |")
    o.append("")

    # ---- (h)
    o.append("## Samples read by eye (h)\n")
    o.append(f"{a.sample} documents per source, chosen with a fixed seed, as head / middle / tail excerpts: `{os.path.basename(detail)}/samples_<source>.txt`.\n")
    for s in order:
        rnd = random.Random(795); pick = sorted(rnd.sample(files[s], min(a.sample, len(files[s]))), key=natural)
        with open(f"{detail}/samples_{s}.txt", "w", encoding="utf-8") as f:
            for name in pick:
                t = open(f"{a.final}/{s}/{name}.txt", encoding="utf-8").read(); n = len(t); c = 450
                f.write(f"\n===== {s}/{name}  {len(HIW.findall(t))} Telugu words, {n} characters\n")
                if n <= 3 * c: f.write(t)
                else: f.write(t[:c] + "\n   [...middle...]\n" + t[n // 2 - c // 2:n // 2 + c // 2] + "\n   [...tail...]\n" + t[-c:])
        o.append(f"- {s}: " + ", ".join(pick))
    o.append("")
    open(a.report, "w", encoding="utf-8").write("\n".join(o) + "\n")
    print(f"{a.report}: {len(o)} lines; details in {detail}/")

if __name__ == "__main__":
    main()
