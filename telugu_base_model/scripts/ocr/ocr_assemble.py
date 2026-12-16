"""Put the text of scanned books together from the lines read by the two readers.

    python ocr_assemble.py --lines <dir> [<dir> ...] --out <dir> [--lexicon DIR ...]
                           [--lists books.tsv ...] [--pages-wanted pages.tsv]
                           [--rule loose|exact] [--min-run 3] [--trim] [--min-telugu 0.9]

<dir> holds the <book>.lines.tsv files written by ocr_books.py (every cut line with the
reading of reader A and of reader B). Nothing is read from the page images here.

Lines that are not text of the book (taken out before anything else; they do not count as gaps)
  - lines in which neither reader wrote a Telugu letter (page numbers, rules, ornaments);
  - the running title: the top line of a page when it has a number as first or last word and
    stands apart from the line below or has at most four words, or when the same top line
    (numbers ignored) stands on three or more pages of the book;
  - a bottom line of at most three words and fifteen characters with a number (page number,
    sheet mark);
  - contents and index pages: pages with eight or more lines of which half end in a number.

Which lines are kept
  - A line is agreed when both readers wrote the same text. With --rule loose (default) spaces
    next to punctuation are ignored in the comparison and reader A's text is used.
  - Only runs of --min-run (default 3) or more agreed lines in a row are kept, so that the
    text is continuous. A run goes on across a page or column break.
  - A run that starts in the middle of a paragraph may start with the second half of a word
    broken at the line end before it, and a run that ends in the middle of a paragraph may end
    with the first half of one. The first word of such a run, or the last, is removed when it
    is not a known word (see the word counts below).
  - With --trim such a run also loses its text up to the first sentence end, or after the
    last sentence end, so that what is left is whole sentences. Not the default: on the
    sample of 40 books it removes 23% of the words in runs.

Paragraphs
  - The left and right edge of the text is measured for every page and column. A line that
    starts to the right of the left edge (indented) starts a new paragraph. After a line that
    stops short of the right edge, a line that is not indented is kept as a new line of the
    same block (verse, lists).
  - Words broken at the end of a full line are put together with the rule of the Ammanudi
    cleaner (clean_ammanudi.joined): the last word A and the first word B of the next line
    become one word when AB is a known word and A or B alone is not, or AB is much more
    frequent than "A B". A line-end hyphen is removed when the joined form is a known word.
    Word counts come from the inside of the agreed lines of all books given and from the
    --lexicon folders (the cleaned text of the other sources). The rule is tested as there
    (words from inside lines cut in two, pairs of neighbouring words); see join_test.log.

Paragraphs left out
  - not mostly Telugu (--min-telugu); Sanskrit verses in Telugu script (textutil.is_sanskrit);
  - more than 10% of the words (and at least 2) with a letter sequence that cannot occur in
    Telugu (textutil.BADSHAPE).

--lists: tables with the book identifier in the first column; year, era and status are copied
into the statistics when present. --pages-wanted: table of identifier and page; for the books
named in it only these pages are used.

Writes <out>/<book>.txt (paragraphs separated by an empty line; no file for a book without
text), <out>/assemble_stats.tsv (one row per book) and <out>/join_test.log.
"""
import argparse, collections, csv, glob, os, random, re, statistics, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from textutil import BADSHAPE, TE, TEW, is_sanskrit, is_telugu, nwords, tidy
from clean_ammanudi import AKSHARA, ENDS_TE, HYPH, STARTS_TE, core, count_run, joined

csv.field_size_limit(10 ** 9)
LOOSE = re.compile(r"(?<=[^ఀ-౿0-9A-Za-z ]) +| +(?=[^ఀ-౿0-9A-Za-z ])")
NUM = re.compile(r"^[\W_]*[\d౦-౯]+[\W_]*$")
MASK = re.compile(r"[\d౦-౯\W_]+")
SENT = re.compile(r"[.!?।][\"'”’)\]]*(?= )")
SENT_LAST = re.compile(r"[.!?।][\"'”’)\]]*$")
EDGE = 0.6          # of the line height: how far from the edge a line must start or stop to count as indented or short

def read_book(path, wanted):
    """Lines of one book in reading order: dict(page, col, x0, y0, x1, y1, a, b)."""
    out = []
    for r in csv.reader(open(path, encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE):
        if r[0] == "page" or len(r) < 10: continue
        if wanted is not None and int(r[0]) not in wanted: continue
        x0, y0, x1, y1 = (int(v) for v in r[3].split(","))
        out.append(dict(page=int(r[0]), col=int(r[2]), x0=x0, y0=y0, x1=x1, y1=y1, a=r[8], b=r[9], kind="body"))
    return out

def mark(lines, rule):
    """Sets kind (body, noise, title, foot, contents), ok (agreed), and the paragraph marks indent and short."""
    pages = collections.defaultdict(list)
    for l in lines:
        if not TE.search(l["a"]) and not TE.search(l["b"]): l["kind"] = "noise"
        pages[l["page"]].append(l)
    h = statistics.median([l["y1"] - l["y0"] for l in lines]) if lines else 1
    numbered = lambda l: any(t and (NUM.match(t[0]) or NUM.match(t[-1])) for t in (l["a"].split(), l["b"].split()))
    key = lambda l: MASK.sub("", l["a"])
    tops = {}
    for p, L in pages.items():
        body = [l for l in L if l["kind"] == "body"]
        if len(body) >= 8 and sum(bool(l["a"].split()) and bool(NUM.match(l["a"].split()[-1])) for l in body) >= 0.5 * len(body):
            for l in body: l["kind"] = "contents"
            continue
        if not body: continue
        top = min(body, key=lambda l: l["y0"]); tops[p] = top
        below = min((l["y0"] for l in body if l is not top and l["col"] == top["col"]), default=None)
        apart = below is None or below - top["y1"] > 0.25 * h
        if numbered(top) and len(top["a"].split()) <= 10 and (apart or len(top["a"].split()) <= 4): top["kind"] = "title"
        foot = max(body, key=lambda l: l["y1"])
        if (foot is not top and len(foot["a"].split()) <= 3 and len(foot["a"].replace(" ", "")) <= 15
                and any(NUM.match(t) for t in (foot["a"] + " " + foot["b"]).split())): foot["kind"] = "foot"
    often = collections.Counter(key(l) for l in tops.values() if len(key(l)) >= 4)
    for l in tops.values():
        if l["kind"] == "body" and often[key(l)] >= 3 and len(l["a"].split()) <= 10: l["kind"] = "title"
    for p, L in pages.items():
        for c in {l["col"] for l in L}:
            body = [l for l in L if l["col"] == c and l["kind"] == "body"]
            if not body: continue
            xs = sorted(l["x0"] for l in body); xe = sorted(l["x1"] for l in body)
            left = xs[int(0.15 * (len(xs) - 1))]; right = xe[round(0.85 * (len(xe) - 1))]
            for l in body:
                sure = len(body) >= 4                  # on a page with a few lines the edges are not known
                l["indent"] = sure and l["x0"] > left + EDGE * h
                l["short"] = sure and l["x1"] < right - EDGE * h
    for l in lines:
        a, b = l["a"], l["b"]
        l["ok"] = bool(a) and bool(b) and (a == b if rule == "exact" else LOOSE.sub("", a) == LOOSE.sub("", b))

def runs(lines, min_run):
    """Runs of agreed body lines; each run is a list of blocks, each block a list of [separator, text].
    Returns (runs, words in agreed lines, words in runs); a run is dict(blocks, open_start, open_end)."""
    body = [l for l in lines if l["kind"] == "body"]
    out = []; i = 0
    while i < len(body):
        if not body[i]["ok"]: i += 1; continue
        j = i
        while j < len(body) and body[j]["ok"]: j += 1
        if j - i >= min_run:
            R = body[i:j]; blocks = []
            for k, l in enumerate(R):
                if k == 0 or l["indent"]: blocks.append([["", l["a"]]])
                else: blocks[-1].append(["\n" if R[k - 1]["short"] else "?", l["a"]])
            out.append(dict(blocks=blocks, open_start=not R[0]["indent"], open_end=not R[-1]["short"],
                            words=sum(len(l["a"].split()) for l in R)))
        i = j
    return out, sum(len(l["a"].split()) for l in body if l["ok"])

def breaks(block):
    """(index, A, B, hyphen) for every line break in a block where a word may have been broken."""
    for i in range(1, len(block)):
        if block[i][0] != "?": continue
        a = block[i - 1][1].rsplit(" ", 1)[-1]; b = block[i][1].split(" ", 1)[0]
        h = HYPH.match(a)
        if h: a = h.group(1)
        if not ENDS_TE.search(a) or not STARTS_TE.match(b): continue
        A, B = core(a), core(b)
        if A and B: yield i, A, B, bool(h)

def resolve(block, uni, bi, c):
    dec = {}
    for i, A, B, hy in breaks(block):
        if hy:
            dec[i] = "hj" if uni.get(A + B, 0) >= 1 else "hk"; c["line-end hyphens removed" if dec[i] == "hj" else "line-end hyphens kept"] += 1
        else:
            c["line breaks with a word on both sides"] += 1
            if joined(A, B, uni, bi): dec[i] = "j"; c["line breaks joined"] += 1
            elif uni.get(A, 0) <= 0 or uni.get(B, 0) <= 0: c["line breaks open, one side unknown"] += 1
    s = block[0][1]
    for i in range(1, len(block)):
        sep, t = block[i]; d = dec.get(i)
        if sep == "\n": s += "\n" + t
        elif d in ("j", "hk"): s += t
        elif d == "hj": s = s[:-1] + t
        else: s += " " + t
    return s

def trim(texts, open_start, open_end):
    """Whole sentences only: cut the open start and the open end of a run."""
    if texts and open_start:
        m = SENT.search(texts[0].replace("\n", " "))
        texts[0] = texts[0][m.end():].lstrip() if m else ""
    if texts and open_end and not SENT_LAST.search(texts[-1]):
        flat = texts[-1].replace("\n", " "); last = None
        for m in SENT.finditer(flat): last = m
        texts[-1] = texts[-1][:last.end()] if last else ""
    return [t for t in texts if t]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lines", nargs="+", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--lexicon", nargs="*", default=[]); ap.add_argument("--lists", nargs="*", default=[])
    ap.add_argument("--pages-wanted"); ap.add_argument("--rule", choices=("loose", "exact"), default="loose")
    ap.add_argument("--min-run", type=int, default=3); ap.add_argument("--trim", action="store_true")
    ap.add_argument("--min-telugu", type=float, default=0.9)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    meta = {}
    for f in a.lists:
        for r in csv.DictReader(open(f, encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE):
            meta[list(r.values())[0]] = r
    wanted = None
    if a.pages_wanted:
        wanted = collections.defaultdict(set)
        for l in open(a.pages_wanted, encoding="utf-8"):
            p = l.rstrip("\n").split("\t")
            if len(p) >= 2 and p[1].isdigit(): wanted[p[0]].add(int(p[1]))
    files = {}
    for d in a.lines:
        for f in sorted(glob.glob(f"{d}/*.lines.tsv")): files.setdefault(os.path.basename(f)[:-10], f)
    books = {}; stats = {}
    for b in sorted(files):
        lines = read_book(files[b], wanted.get(b) if wanted is not None and b in wanted else None)
        mark(lines, a.rule); R, agreed = runs(lines, a.min_run); books[b] = R
        c = collections.Counter(collections.Counter(l["kind"] for l in lines)); c = collections.Counter({f"lines: {k}": v for k, v in c.items()})
        c["pages"] = len({l["page"] for l in lines}); c["lines"] = len(lines)
        c["words read (body lines, reader A)"] = sum(len(l["a"].split()) for l in lines if l["kind"] == "body")
        c["words in agreed lines"] = agreed; c["words in runs"] = sum(r["words"] for r in R)
        stats[b] = c; books[b] = (R, lines)

    # word counts for the line-end rule and its test
    rng = random.Random(1); need = set(); inside = []
    for b, (R, lines) in books.items():
        for r in R:
            for blk in r["blocks"]:
                for _, A, B, _ in breaks(blk): need.add((A, B))
        for l in lines:
            t = l["a"].split(" ")
            if l["kind"] == "body" and l["ok"] and len(t) > 2: inside.append(t[1:-1])
    pos, neg = [], []
    picks = list(range(len(inside))); rng.shuffle(picks)
    for r in picks:
        if len(pos) >= 20000 and len(neg) >= 20000: break
        run = inside[r]; i = rng.randrange(len(run)); cw = core(run[i])
        if cw and len(pos) < 20000:
            ak = AKSHARA.findall(cw)
            if len(ak) >= 2 and rng.random() < len(ak) / 10:
                j = rng.randrange(1, len(ak)); A, B = "".join(ak[:j]), "".join(ak[j:])
                if STARTS_TE.match(B): pos.append((A, B)); need.add((A, B))
        if cw and i + 1 < len(run) and len(neg) < 20000:
            B = core(run[i + 1])
            if B and ENDS_TE.search(run[i]) and STARTS_TE.match(run[i + 1]): neg.append((cw, B)); need.add((cw, B))
    lex = [f for d in a.lexicon for f in sorted(glob.glob(f"{d}/**/*.txt", recursive=True))
           if not os.path.abspath(f).startswith(os.path.abspath(a.out) + os.sep)]
    ref = []
    for f in rng.sample(lex, min(len(lex), 2000)):
        ls = [l.split() for l in open(f, encoding="utf-8").read().split("\n")[:400]]; ls = [l for l in ls if len(l) > 3]
        for l in rng.sample(ls, min(len(ls), 10)):
            i = rng.randrange(len(l) - 1); A, B = core(l[i]), core(l[i + 1])
            if A and B and ENDS_TE.search(l[i]) and STARTS_TE.match(l[i + 1]): ref.append((A, B)); need.add((A, B))
    uni = collections.Counter(); bi = collections.Counter()
    for run in inside: count_run(run, uni, bi, need)
    own = sum(uni.values())
    for f in lex:
        for line in open(f, encoding="utf-8"): count_run(line.split(), uni, bi, need)
    print(f"word counts: {own} words inside agreed lines, {sum(uni.values()) - own} words from {len(a.lexicon)} lexicon folders, {len(uni)} different words")
    hit = sum(joined(A, B, uni, bi, dj=1) for A, B in pos) / max(1, len(pos))
    inline = sum(joined(A, B, uni, bi, da=1, db=1, dab=1) for A, B in neg) / max(1, len(neg))
    false = sum(joined(A, B, uni, bi, da=1, db=1, dab=1) for A, B in ref) / max(1, len(ref)) if ref else inline

    tot = collections.Counter()
    for b, (R, _) in books.items():
        c = stats[b]; out = []
        for r in R:
            texts = [tidy_block(resolve(blk, uni, bi, c)) for blk in r["blocks"]]
            before = sum(len(t.split()) for t in texts)
            if texts and r["open_start"]:
                w = texts[0].split(" ", 1); k = core(w[0])
                if k and uni.get(k, 0) <= 0: texts[0] = w[1] if len(w) > 1 else ""; c["half words removed at run ends"] += 1
            if texts and texts[-1] and r["open_end"]:
                w = texts[-1].rsplit(" ", 1); k = core(w[-1])
                if k and uni.get(k, 0) <= 0: texts[-1] = w[0] if len(w) > 1 else ""; c["half words removed at run ends"] += 1
            texts = [t for t in texts if t]
            if a.trim: texts = trim(texts, r["open_start"], r["open_end"])
            c["words cut at open run ends"] += before - sum(len(t.split()) for t in texts)
            for t in texts:
                w = len(t.split()); tw = TEW.findall(t); bad = sum(1 for x in tw if BADSHAPE.search(x))
                if not is_telugu(t, a.min_telugu): c["words dropped: not Telugu"] += w
                elif is_sanskrit(t): c["words dropped: Sanskrit"] += w
                elif bad >= 2 and bad > 0.1 * len(tw): c["words dropped: malformed"] += w
                else: out.append(t); c["words kept"] += w; c["paragraphs kept"] += 1; c["malformed words kept"] += bad
        if out: open(f"{a.out}/{b}.txt", "w", encoding="utf-8").write("\n\n".join(out) + "\n")
        tot.update(c); tot["books"] += 1; tot["books with text"] += bool(out)
    cols = sorted({k for c in stats.values() for k in c})
    extra = [k for k in ("year", "era", "status") if any(k in m for m in meta.values())]
    with open(f"{a.out}/assemble_stats.tsv", "w", encoding="utf-8") as rep:
        rep.write("book\t" + "\t".join(extra + [k.replace(" ", "_").replace(":", "").replace(",", "").replace("(", "").replace(")", "") for k in cols]) + "\n")
        for b in sorted(stats):
            rep.write(b + "\t" + "\t".join([meta.get(b, {}).get(k, "") or "" for k in extra] + [str(stats[b][k]) for k in cols]) + "\n")
    for k, v in sorted(tot.items()): print(k, v)

    cand = tot["line breaks with a word on both sides"]; done = tot["line breaks joined"]
    rate = done / max(1, cand); split = min(1.0, max(0.0, (rate - false) / max(1e-9, hit - false)))
    words = max(1, tot["words in runs"])
    rep = (f"line-end rule, tested on {len(pos)} words from inside agreed lines cut in two, on {len(ref)} pairs of\n"
           f"neighbouring words from the lexicon text and on {len(neg)} pairs from inside agreed lines:\n"
           f"  cut words joined again: {100 * hit:.1f}%\n  separate words wrongly joined (lexicon text): {100 * false:.2f}%\n"
           f"  neighbouring words inside agreed lines that the rule would join: {100 * inline:.2f}%\n"
           f"line breaks inside paragraphs with a word on both sides (no hyphen): {cand}; joined: {done} ({100 * rate:.1f}%)\n"
           f"line-end hyphens: {tot['line-end hyphens removed']} removed, {tot['line-end hyphens kept']} kept\n"
           f"estimated share of these line breaks that cut a word: {100 * split:.1f}%\n"
           f"estimated words left broken in two: {cand * split * (1 - hit):.0f} = {100 * cand * split * (1 - hit) / words:.2f} per 100 words\n"
           f"estimated wrong joins: {cand * (1 - split) * false:.0f} = {100 * cand * (1 - split) * false / words:.2f} per 100 words\n")
    print(rep); open(f"{a.out}/join_test.log", "w", encoding="utf-8").write(rep)

def tidy_block(s):
    return "\n".join(t for t in (tidy(x) for x in s.split("\n")) if t)

if __name__ == "__main__":
    main()
