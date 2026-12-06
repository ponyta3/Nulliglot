"""Validate the assembled Georgian corpus, independently of the cleaners.

    python corpus_validate.py <final_dir> <report.md> [--detail-dir DIR] [--notes notes.md] [--jobs 12]

Reads every document of <final_dir>/<source>/ and writes one report with, per source:
  (a) the character inventory and every unexpected character class (private use, U+FFFD,
      control and format characters, combining marks, other scripts) with example documents;
  (b) words that mix Georgian with Latin or Cyrillic letters; Georgian typed in a legacy font
      (Latin letters standing for Georgian ones);
  (c) very long words, repeated-character runs, lines with no spaces, glued words (a word form
      seen at most twice in the corpus that splits into two forms each seen 30 times or more,
      the test of the Voice of America cleaner, with the word list built from this corpus);
  (d) leftover markup: wiki markup, HTML tags and entities, URLs, e-mail addresses, DOIs, ISBN
      and ISSN, page numbers, running heads, footnote-number debris, hyphenation debris;
  (e) paragraphs not ending in sentence punctuation, very short paragraphs;
  (f) the most frequent paragraphs and lines of the whole corpus;
  (g) words per document;
  (h) a random sample of 15 documents per source as head / middle / tail excerpts
      (<detail-dir>/samples_<source>.txt), to be read by eye.
For every check: occurrences, documents, and the Georgian words of the paragraphs that hold it
("words affected"). The judgments written by hand are taken from --notes and put first.
Deterministic: files in sorted order, fixed random seed, no hash() of strings.
"""
import argparse, collections, hashlib, os, random, re, sys, unicodedata
from multiprocessing import Pool
from textutil import KAW

MOD = "ა-ჰ"
EXPECTED_PUNCT = set(".,;:!?()[]\"'-/%*+=&#@_<>|\\{}~^`$„“”«»–—…’‘·•№§°′″‚‹›−×÷±€£")
SENT_END = tuple(".!?…:;)»“”\"'’]›")
TOKEN = re.compile(r"[^\W\d_]+")
NUMCH = re.compile("[\u00b2\u00b3\u00b9\u2070-\u209c\u00bc-\u00be\u2150-\u218b]")
LATIN = re.compile(r"[A-Za-zÀ-ɏ]"); CYR = re.compile(r"[Ѐ-ӿ]")
CAMEL = re.compile(r"^[a-zTRSJZWC]*[a-z][TRSJZWC][a-z]*$")       # saqarTvelo, aRniSnuli: a capital after a small letter
ACAD = set("saqarTvelos saqarTvelo saqarTvelosi aris romelic rogorc magram Semdeg mier unda iyo misi wlis Tbilisi Tbilisis "
           "aRniSnuli Sesaxeb agreTve mixedviT SemTxvevaSi".split())
SUFFIX = set("თვის კენ თან გან მდე ვით დან ზეც შიც საც ების ებს ებმა ებში ებზე ებით ებად".split())

def char_class(ch):
    o = ord(ch)
    if 0x10D0 <= o <= 0x10F0: return "Georgian letter (modern 33)"
    if 0x10F1 <= o <= 0x10F5: return "Georgian letter, old spelling (ჱ ჲ ჳ ჴ ჵ)"
    if 0x10F6 <= o <= 0x10FA or 0x10FD <= o <= 0x10FF: return "Georgian letter, sister languages"
    if o in (0x10FB, 0x10FC): return "Georgian sign (჻ ჼ)"
    if 0x1C90 <= o <= 0x1CBF: return "Georgian capital (Mtavruli)"
    if 0x10A0 <= o <= 0x10CF or 0x2D00 <= o <= 0x2D2F: return "Georgian old alphabets (Asomtavruli, Nuskhuri)"
    if ch in " \n": return "space, line break"
    if "0" <= ch <= "9": return "digit"
    if ("a" <= ch <= "z") or ("A" <= ch <= "Z"): return "Latin letter (basic)"
    if o == 0xFFFD: return "BAD replacement character U+FFFD"
    c = unicodedata.category(ch)
    if c == "Co": return "BAD private-use character"
    if c == "Cc": return "BAD control character"
    if c == "Cf": return "BAD format character (zero width, soft hyphen, direction marks)"
    if c in ("Cn", "Cs"): return "BAD unassigned or surrogate"
    if c in ("Mn", "Mc", "Me"): return "combining mark"
    if c.startswith("Z"): return "unusual space"
    if c.startswith("L"):
        n = unicodedata.name(ch, "")
        for k in ("LATIN", "CYRILLIC", "GREEK", "ARMENIAN", "ARABIC", "HEBREW", "CJK", "HANGUL", "HIRAGANA", "KATAKANA", "DEVANAGARI"):
            if k in n: return {"LATIN": "Latin letter (extended)"}.get(k, f"letter, {k.capitalize()}")
        return "letter, other script"
    if c.startswith("N"): return "number, not ASCII (raised digits, fractions, other digits)"
    if c.startswith("P"): return "punctuation, expected" if ch in EXPECTED_PUNCT else "punctuation, other"
    return "symbol, expected" if ch in EXPECTED_PUNCT else "symbol, other"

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
    ("paragraph that is only a number (page number)", re.compile(r"^\W*\d{1,4}\W*$")),
    ("digits glued to the end of a Georgian word (footnote number)", re.compile(f"[{MOD}]\\d{{1,3}}(?![\\d{MOD}])")),
    ("digits after closing punctuation (footnote number)", re.compile(f"[{MOD}][.,;:!?“”»\"]\\d{{1,3}}(?=\\s|$)")),
    ("hyphen and space inside a word (line-break hyphenation)", re.compile(f"[{MOD}]{{2,}}[-‐] [{MOD}]{{2,}}")),
    ("letters spaced out (ს ა ქ ა რ თ ვ ე ლ ო)", re.compile(f"(?:(?<=\\s)|^)(?:[{MOD}] ){{5,}}[{MOD}](?=\\s|$)")),
    ("same letter 4 or more times in a row", re.compile(f"([{MOD}])\\1{{3,}}")),
    ("same punctuation mark 6 or more times in a row", re.compile(r"([^\w\s])\1{5,}")),
    ("Georgian word over 30 letters", re.compile(f"[{MOD}]{{31,}}")),
    ("unbroken string over 45 characters", re.compile(r"\S{46,}")),
    ("paragraph starts with a closing mark (, . ; : ) cut fragment)", re.compile(r"^[,.;:)\]»!?]")),
    ("unbalanced or empty brackets ( ) [ ] ()", re.compile(r"\(\s*\)|\[\s*\]")),
]
LINE_NOSPACE = re.compile(r"^\S{30,}$", re.M)

G = {}
def init(glued):
    G["glued"] = glued

def work(job):
    """One chunk of files of one source. Returns counters (see keys)."""
    src, root, names, second = job
    R = dict(chars=collections.Counter(), cls=collections.Counter(), clsdocs=collections.Counter(), clsworst={},
             iss=collections.Counter(), issdocs=collections.Counter(), issw=collections.Counter(), issex={}, issworst={},
             vocab=collections.Counter(), mixed=collections.Counter(), paras=collections.Counter(), lines=collections.Counter(),
             docw=[], gen=collections.Counter(), badch={})
    glued = G.get("glued")
    for name in names:
        t = open(f"{root}/{src}/{name}.txt", encoding="utf-8").read()
        paras = [p for p in t.rstrip("\n").split("\n\n")]
        dw = 0; dissue = collections.Counter()
        if second:                                   # second pass: glued words only
            n = 0
            for p in paras:
                ws = KAW.findall(p); g = [w for w in ws if w in glued]
                if g:
                    n += len(g); R["iss"]["glued words (word-list test)"] += len(g); R["issw"]["glued words (word-list test)"] += len(ws)
                    R["issex"].setdefault("glued words (word-list test)", [])
                    if len(R["issex"]["glued words (word-list test)"]) < 3: R["issex"]["glued words (word-list test)"].append((name, " ".join(g[:6])))
            if n:
                R["issdocs"]["glued words (word-list test)"] += 1
                R["issworst"].setdefault("glued words (word-list test)", []).append((n, name, len(KAW.findall(t))))
            continue
        cc = collections.Counter(t); R["chars"].update(cc)
        dcls = collections.Counter()
        for ch, n in cc.items():
            k = char_class(ch); dcls[k] += n
            if k.startswith("BAD") or k in ("combining mark", "unusual space", "letter, other script", "symbol, other", "punctuation, other"):
                R["badch"].setdefault(k, collections.Counter())[ch] += n
        for k, n in dcls.items():
            R["cls"][k] += n; R["clsdocs"][k] += 1
            if k.startswith("BAD") or k.startswith("letter,") or k in ("combining mark", "unusual space", "Georgian old alphabets (Asomtavruli, Nuskhuri)"):
                R["clsworst"].setdefault(k, []).append((n, name))
        seen_short = collections.Counter()
        for pi, p in enumerate(paras):
            ws = KAW.findall(p); nw = len(ws); dw += nw
            R["vocab"].update(ws)
            R["gen"]["paragraphs"] += 1
            body = pi > 0
            if body:
                R["gen"]["body paragraphs"] += 1; R["gen"]["body words"] += nw
                if not p.rstrip().endswith(SENT_END): R["gen"]["body paragraphs not ending in sentence punctuation"] += 1; R["gen"]["words in them"] += nw
                if nw < 3: R["gen"]["body paragraphs under 3 Georgian words"] += 1
                if nw < 5: R["gen"]["body paragraphs under 5 Georgian words"] += 1; R["gen"]["words in paragraphs under 5 words"] += nw
                if "\n" in p: R["gen"]["body paragraphs with line breaks (verse)"] += 1
            if len(p) <= 300 and nw >= 1: R["paras"][p] += 1
            if "\n" in p:
                for l in p.split("\n"):
                    if len(l) <= 200 and len(KAW.findall(l)) >= 2: R["lines"][l] += 1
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
            mixed = []; legacy = []
            for tok in TOKEN.findall(p):
                tok = NUMCH.sub("", tok)                 # კმ² is a unit, not a mixed word
                ka = bool(KAW.search(tok))
                if ka and len(tok) > 1 and not KAW.fullmatch(tok):
                    if LATIN.search(tok): mixed.append(("Georgian and Latin letters in one word", tok))
                    elif CYR.search(tok): mixed.append(("Georgian and Cyrillic letters in one word", tok))
                    else: mixed.append(("Georgian and another script or mark in one word", tok))
                elif not ka and len(tok) >= 3 and (tok in ACAD or CAMEL.match(tok)) and tok.isascii(): legacy.append(tok)
            by = collections.defaultdict(list)
            for k, tok in mixed: by[k].append(tok); R["mixed"][(k, tok)] += 1
            for k, v in by.items(): hit(k, len(v), " ".join(v[:5]))
            if len(legacy) >= 3: hit("Georgian in a legacy font (3 or more Latin-coded words in a paragraph)", len(legacy), " ".join(legacy[:8]))
        rep = {p: n for p, n in seen_short.items() if n >= 3}
        if rep:
            k = "short paragraph repeated 3 or more times in one document (running head, refrain)"
            R["iss"][k] += sum(rep.values()); R["issw"][k] += sum(len(KAW.findall(p)) * n for p, n in rep.items()); dissue[k] += sum(rep.values())
            e = R["issex"].setdefault(k, [])
            if len(e) < 3: e.append((name, max(sorted(rep), key=lambda p: rep[p])[:70].replace("\n", " / ") + f" (x{max(rep.values())})"))
        for k, n in dissue.items():
            R["issdocs"][k] += 1; R["issworst"].setdefault(k, []).append((n, name, dw))
        R["docw"].append((name, dw))
    for d in (R["clsworst"], R["issworst"]):
        for k in d: d[k] = sorted(d[k], key=lambda x: (-x[0], x[1]))[:5]
    return src, R

def merge(A, B):
    for k in ("chars", "cls", "clsdocs", "iss", "issdocs", "issw", "vocab", "mixed", "paras", "lines", "gen"): A[k].update(B[k])
    for k, v in B["badch"].items(): A["badch"].setdefault(k, collections.Counter()).update(v)
    for d in ("clsworst", "issworst"):
        for k, v in B[d].items(): A[d][k] = sorted(A[d].get(k, []) + v, key=lambda x: (-x[0], x[1]))[:5]
    for k, v in B["issex"].items():
        e = A["issex"].setdefault(k, []); e += v[:3 - len(e)]
    A["docw"] += B["docw"]

def new():
    return dict(chars=collections.Counter(), cls=collections.Counter(), clsdocs=collections.Counter(), clsworst={}, iss=collections.Counter(),
                issdocs=collections.Counter(), issw=collections.Counter(), issex={}, issworst={}, vocab=collections.Counter(),
                mixed=collections.Counter(), paras=collections.Counter(), lines=collections.Counter(), docw=[], gen=collections.Counter(), badch={})

def natural(s): return [(0, int(x)) if x.isdigit() else (1, x) for x in re.findall(r"\d+|\D+", s)]
def cp(ch): return f"U+{ord(ch):04X}"
def show(ch): return ch if ch.isprintable() and not unicodedata.category(ch).startswith(("M", "Z", "C")) else " "
def pct(a, b): return f"{100 * a / b:.3f}%" if b else "0"
def esc(s): return s.replace("|", "\\|").replace("\n", " / ").replace("`", "'")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("final"); ap.add_argument("report"); ap.add_argument("--detail-dir"); ap.add_argument("--notes")
    ap.add_argument("--jobs", type=int, default=12); ap.add_argument("--sample", type=int, default=15)
    a = ap.parse_args()
    detail = a.detail_dir or os.path.splitext(a.report)[0]
    os.makedirs(detail, exist_ok=True)
    sources = sorted(d for d in os.listdir(a.final) if os.path.isdir(f"{a.final}/{d}"))
    files = {s: sorted((f[:-4] for f in os.listdir(f"{a.final}/{s}") if f.endswith(".txt")), key=natural) for s in sources}
    def jobs(second):
        for s in sources:
            for i in range(0, len(files[s]), 500): yield (s, a.final, files[s][i:i + 500], second)
    S = {s: new() for s in sources}
    with Pool(a.jobs) as pool:
        for s, R in pool.imap(work, jobs(False), chunksize=1): merge(S[s], R)
    vocab = collections.Counter()
    for s in sources: vocab.update(S[s]["vocab"])
    glued = set()
    for w, n in vocab.items():
        if n <= 2 and len(w) >= 7 and any(vocab[w[:i]] >= 30 and vocab[w[i:]] >= 30 and w[i:] not in SUFFIX for i in range(3, len(w) - 2)): glued.add(w)
    with Pool(a.jobs, initializer=init, initargs=(glued,)) as pool:
        for s, R in pool.imap(work, jobs(True), chunksize=1): merge(S[s], R)
    W = {s: sum(S[s]["vocab"].values()) for s in sources}; TW = sum(W.values())
    order = sorted(sources, key=lambda s: -W[s])
    o = []
    o.append("# Validation of the assembled Georgian corpus\n")
    o.append(f"Written by `scripts/corpus_validate.py` from `data/final/`: {sum(len(files[s]) for s in sources):,} documents, "
             f"{TW:,} Georgian words, {len(vocab):,} distinct word forms. Independent of the cleaners: it reads only the final text.\n")
    o.append("\"Words affected\" = Georgian words of the paragraphs that hold the problem (for the glued-word test and the "
             "character classes: see the table). Shares are of the source's words.\n")
    if a.notes and os.path.exists(a.notes): o.append(open(a.notes, encoding="utf-8").read().rstrip() + "\n")

    # ---- (g)
    o.append("## Size and words per document (g)\n")
    o.append("| Source | Documents | Georgian words | min | 5% | 25% | median | 75% | 95% | max | mean | under 30 words | under 50 words |")
    o.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for s in order:
        v = sorted(w for _, w in S[s]["docw"]); n = len(v); q = lambda p: v[min(n - 1, int(p * n))]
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
    classes = sorted({k for s in sources for k in S[s]["cls"]}, key=lambda k: -sum(S[s]["cls"][k] for s in sources))
    o.append("| Class | Total | " + " | ".join(order) + " |"); o.append("|---|---|" + "---|" * len(order))
    for k in classes:
        o.append(f"| {k} | {sum(S[s]['cls'][k] for s in sources):,} | " + " | ".join(f"{S[s]['cls'][k]:,} ({S[s]['clsdocs'][k]:,})" if S[s]['cls'][k] else "0" for s in order) + " |")
    o.append("\nUnexpected classes: the characters, and the documents that hold most of them.\n")
    o.append("| Class | Source | Characters (count) | Documents with most (count) |"); o.append("|---|---|---|---|")
    for k in classes:
        if not (k.startswith("BAD") or k.startswith("letter,") or k in ("combining mark", "unusual space", "symbol, other", "punctuation, other", "Georgian old alphabets (Asomtavruli, Nuskhuri)")): continue
        for s in order:
            if not S[s]["cls"][k]: continue
            chs = S[s]["badch"].get(k) or collections.Counter({c: n for c, n in S[s]["chars"].items() if char_class(c) == k})
            top = ", ".join(f"{cp(c)} {esc(show(c))} ({n})" for c, n in sorted(chs.items(), key=lambda x: (-x[1], x[0]))[:8])
            worst = ", ".join(f"{d} ({n})" for n, d in S[s]["clsworst"].get(k, [])[:4])
            o.append(f"| {k} | {s} | {top}{' ...' if len(chs) > 8 else ''} | {worst} |")
    o.append("")

    # ---- (b)(c)(d) issues
    o.append("## Checks on words, lines and leftover markup (b, c, d)\n")
    o.append("Per check and source: occurrences / documents / words affected (share of the source's words).\n")
    names = [k for k, _ in PARA] + ["line of 30 or more characters with no space", "Georgian and Latin letters in one word",
             "Georgian and Cyrillic letters in one word", "Georgian and another script or mark in one word",
             "Georgian in a legacy font (3 or more Latin-coded words in a paragraph)", "glued words (word-list test)",
             "short paragraph repeated 3 or more times in one document (running head, refrain)"]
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
    o.append(f"Glued-word test: {len(glued):,} word forms of the corpus are flagged. Georgian builds long compounds, so part of these are real words; "
             "the rate per source is what matters.\n")
    o.append("| Source | Flagged occurrences | per 10,000 words | Documents |"); o.append("|---|---|---|---|")
    k = "glued words (word-list test)"
    for s in order: o.append(f"| {s} | {S[s]['iss'][k]:,} | {1e4 * S[s]['iss'][k] / W[s]:.2f} | {S[s]['issdocs'][k]:,} |")
    o.append("")

    # ---- (e)
    o.append("## Paragraphs (e)\n")
    o.append("The first paragraph of a document (its title, where the cleaner writes one) is not counted here.\n")
    o.append("| Source | Body paragraphs | Not ending in sentence punctuation | Words in them | Under 3 words | Under 5 words | Words in paragraphs under 5 words | With line breaks (verse) |")
    o.append("|---|---|---|---|---|---|---|---|")
    for s in order:
        g = S[s]["gen"]; n = g["body paragraphs"]
        o.append(f"| {s} | {n:,} | {g['body paragraphs not ending in sentence punctuation']:,} ({pct(g['body paragraphs not ending in sentence punctuation'], n)}) | "
                 f"{g['words in them']:,} ({pct(g['words in them'], W[s])}) | {g['body paragraphs under 3 Georgian words']:,} ({pct(g['body paragraphs under 3 Georgian words'], n)}) | "
                 f"{g['body paragraphs under 5 Georgian words']:,} ({pct(g['body paragraphs under 5 Georgian words'], n)}) | "
                 f"{g['words in paragraphs under 5 words']:,} ({pct(g['words in paragraphs under 5 words'], W[s])}) | {g['body paragraphs with line breaks (verse)']:,} |")
    o.append("")

    # ---- (f)
    o.append("## Most frequent paragraphs and lines (f)\n")
    for what, key, top in (("paragraphs (up to 300 characters)", "paras", 70), ("lines inside paragraphs with line breaks", "lines", 30)):
        allp = collections.Counter()
        for s in sources: allp.update(S[s][key])
        rows = sorted(allp.items(), key=lambda x: (-x[1], x[0]))[:top]
        rep = sum(n for p, n in allp.items() if n >= 20); repw = sum(n * len(KAW.findall(p)) for p, n in allp.items() if n >= 20)
        o.append(f"Most frequent {what}. Those found 20 times or more: {sum(1 for n in allp.values() if n >= 20):,} distinct, {rep:,} occurrences, {repw:,} words ({pct(repw, TW)}).\n")
        o.append("| Count | Words in all | By source | Text |"); o.append("|---|---|---|---|")
        for p, n in rows:
            by = ", ".join(f"{s} {S[s][key][p]}" for s in order if S[s][key][p])
            o.append(f"| {n:,} | {n * len(KAW.findall(p)):,} | {by} | {esc(p[:110])} |")
        o.append("")
        with open(f"{detail}/frequent_{key}.tsv", "w", encoding="utf-8") as f:
            f.write("count\twords_each\t" + "\t".join(order) + "\ttext\n")
            for p, n in sorted(allp.items(), key=lambda x: (-x[1], x[0])):
                if n < 5: break
                f.write(f"{n}\t{len(KAW.findall(p))}\t" + "\t".join(str(S[s][key][p]) for s in order) + "\t" + p.replace("\n", " / ") + "\n")

    # ---- (h)
    o.append("## Samples read by eye (h)\n")
    o.append(f"{a.sample} documents per source, chosen with a fixed seed, as head / middle / tail excerpts: `{os.path.basename(detail)}/samples_<source>.txt`.\n")
    for s in order:
        rnd = random.Random(795); pick = sorted(rnd.sample(files[s], min(a.sample, len(files[s]))), key=natural)
        with open(f"{detail}/samples_{s}.txt", "w", encoding="utf-8") as f:
            for name in pick:
                t = open(f"{a.final}/{s}/{name}.txt", encoding="utf-8").read(); n = len(t); c = 450
                f.write(f"\n===== {s}/{name}  {len(KAW.findall(t))} Georgian words, {n} characters\n")
                if n <= 3 * c: f.write(t)
                else: f.write(t[:c] + "\n   [...middle...]\n" + t[n // 2 - c // 2:n // 2 + c // 2] + "\n   [...tail...]\n" + t[-c:])
        o.append(f"- {s}: " + ", ".join(pick))
    o.append("")
    open(a.report, "w", encoding="utf-8").write("\n".join(o) + "\n")
    print(f"{a.report}: {len(o)} lines; details in {detail}/")

if __name__ == "__main__":
    main()
