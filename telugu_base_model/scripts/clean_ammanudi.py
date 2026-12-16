"""Clean the Ammanudi monthly: converted old-font pages to plain text, one file per issue.

    python clean_ammanudi.py <interim_dir> <out_dir> [--issues notice|all] [--lexicon DIR ...]
                             [--min-telugu 0.8]

<interim_dir> is data/interim/ammanudi as written by font_conversion/convert_all.py: one folder
per issue with one pNNNN.json per page (text lines with the position of every word, the type
size and the font family).

Which issues
  - notice (default): only issues that print the publisher's own licence notice ("'అమ్మనుడి'
    పత్రిక సిసి-బై-ఎస్ఎ లైసెన్సు ... లో ప్రచురితమవుతున్నది") on one of their pages. The notice is
    searched in the text of every issue; no list of issues is built in.
  - all: every issue that has text.
  Issues without a text layer (page images only) cannot be used either way. All issues are
  cleaned and counted in clean_stats.tsv; only the chosen ones are written as text files.

Reading order
  The order of the lines in the converter's output is not used: on pages with a narrow space
  between the columns it mixes the columns, and it joins lines of two columns that stand at
  the same height into one line. The order is rebuilt here from the word positions (see
  order()): columns left to right, each top to bottom; a title across the columns separates
  what is above it from what is below; joined lines are cut at the column space.

Lines left out
  - ornaments (no letters, or one or two characters), page numbers, and short lines in the
    top or bottom margin (running title, month, page number);
  - lines in a font the converter could not read (private-use characters in the text);
  - lines under 9.5 points (picture captions, small print);
  - headings: lines set at 1.4 times the body size of the issue or larger. A heading also
    starts a new article;
  - the contents page (one of the first pages of the issue, headed "లోపలి పుటలలో" or with 8 or
    more lines that end in a page number or are a bare number) and the
    masthead page (the page with the heading "చందా వివరాలు", subscription rates);
  - table rows: three or more short pieces of text side by side, one of them a number;
  - "continued on page N", "continued from page N", "to be continued" notes. The paragraph
    cut by a jump to another page is put together again: the paragraph before "continued on
    page N" is joined with the first paragraph after "continued from page M" on that page;
  - repeated lines, digits ignored: a line of 20 or more characters that occurs in 4 or more
    issues (subscription rates, bank account, addresses, standing calls for contributions,
    advertisements that run for months), and a line of 10 or more characters that occurs on
    5 or more pages of one issue (running titles).

Paragraphs
  - Lines are joined into paragraphs. A paragraph goes on from a full line (one that reaches
    the right edge of its column) to the next line, also across a column or page break, unless
    the next line is indented. After a line that stops short, a line that is neither indented
    nor preceded by a sentence end is kept as a new line of the same block (verse, lists).
    A vertical gap, a change of type size, a heading or a dropped line starts a new paragraph.
  - Words broken at the end of a line. The magazine breaks words at line ends without a
    hyphen. The last word of a full line (A) and the first word of the next (B) are written
    as one word when the joined form AB is a known word and
      * A or B alone is not a known word, or
      * AB occurs at least twice and more than 20 times as often as the sequence "A B".
    Word and sequence counts come from the inside of the lines of all issues (never from line
    ends) and from the text folders given with --lexicon (the cleaned Wikipedia, Wikisource
    and other sources). A line-end hyphen is removed when the joined form is a known word and
    kept (without a space) otherwise. The rule is tested on words of the magazine that are
    not at a line end (long words more often, as at real line ends; each cut in two at a
    random syllable) and on pairs of neighbouring words; the rates are printed and written
    to join_test.log together with an estimate of what the rule leaves behind.

Paragraphs left out
  - articles with a translation credit: a short line with "అనువాదం :", "తెలుగు సేత :",
    "<language> మూలం :" and the like. The whole article (from one heading to the next, with
    its continuation on a later page) goes;
  - the licence notice itself, and paragraphs of 8 or more words of which at least half of the
    five-word sequences occur in 3 or more issues (the same text printed month after month,
    whatever its line breaks);
  - paragraphs that are not mostly Telugu (--min-telugu), which also drops number tables;
  - paragraphs under 60 words with a phone number, postal code, e-mail or web address, or the
    words for phone, mobile, "copies from", "price :" or "pages :" (author addresses, book
    notices, advertisements);
  - Sanskrit verses in Telugu script (textutil.is_sanskrit), as in the Wikisource cleaner;
  - paragraphs in which more than 10% of the words (and at least 2) have a letter sequence
    that cannot occur in Telugu (textutil.BADSHAPE): text the font converter got wrong;
  - blocks under 6 Telugu words that do not stand in running text (titles under heading size,
    author names, captions). A short paragraph directly above or below a kept paragraph in
    the same column, at line distance and in the same type size, stays (dialogue).

Writes <out_dir>/<issue>.txt (paragraphs separated by an empty line), <out_dir>/clean_stats.tsv
and <out_dir>/join_test.log.
"""
import argparse, collections, glob, json, os, random, re
from textutil import BADSHAPE, TEW, is_sanskrit, is_telugu, nwords, tidy

NOTICE = re.compile(r"అమ్మనుడి.{0,12}పత్రిక\s*సిసి.{0,3}బై.{0,3}ఎస్.{0,2}ఎ\s*లైసెన్సు")
_LANG = "కన్నడ|ఆంగ్ల|ఇంగ్లీషు|ఇంగ్లిష్|హిందీ|తమిళ|ఉర్దూ|బెంగాలీ|బంగ్లా|మరాఠీ|మలయాళ|సంస్కృత|ఒడియా|ఒరియా|గుజరాతీ|పంజాబీ|రష్యన్"
CREDIT = re.compile(r"(?:అనువాదం|అనువాదకు[లడ]ు|తెలుగు\s*సేత|తెనిగింపు|అనుసృజన|స్వేచ్ఛానువాదం)\s*[:：]"
                    r"|(?:^|[\s(])(?:[ఀ-౿]+\s)?మూలం\s*[:：]|(?:" + _LANG + r")\s?మూలం"
                    r"|^\W*(?:తెలుగు\s)?(?:అనువాదం|తెలుగు\s*సేత|అనుసృజన|స్వేచ్ఛానువాదం)\W*$")
CONTACT = re.compile(r"\d{5}\s?\d{5}|\d{3,5}\s?[-–]\s?\d{6,8}|\b\d{3}\s?\d{3}\b|@|www\.|https?:|ఫోన్|ఫోను|సెల్\s*[:.]|చరవాణి|మొబైల్"
                     r"|ప్రతులకు|వెల\s*[:.]|పుటలు\s*[:.]|పేజీలు\s*[:.]")
MASTHEAD = re.compile(r"చందా\s*వివరాలు")
INSIDE = re.compile(r"^\W*లోపలి\s*పుటలలో")
_PG = r"(?:పుట|పేజీ|ేపజీ)"
FORWARD = re.compile(r"తరువాయి[\s.…]*(\d+)\s*వ?\s*" + _PG)                      # continued on page N
BACK = re.compile(r"(\d+)\s*వ?\s*" + _PG + r"\s*తరువాయి")                        # continued from page M
NOTE = re.compile(r"\(?[\s.…]*(?:(?:గత\s+సంచిక|\d+\s*వ?\s*" + _PG + r")\s*తరువాయి|(?:ముగింపు\s+)?తరువాయి[\s.…]*"
                  r"(?:\d+\s*వ?\s*" + _PG + r"(?:లో)?|వచ్చే\s+సంచికలో|సంచికలో))[\s.…]*\)?[\s.…]*")
PAGENUM = re.compile(r"^[\W_]*(?:\d{1,4}|[ivxlc]{1,6})[\W_]*$", re.I)
ENDNUM = re.compile(r"\s\d{1,2}\W*$")
NUMBER = re.compile(r"^[\W\d_]+$")
PUA = re.compile(r"[-�]")
MASK = re.compile(r"[\d౦-౯]+")
LETTER = re.compile(r"\w")
SENT_END = re.compile(r"[.!?।:”’\"')]\s*$")
TE1 = "ఀ-౿‌"
PURE = re.compile(rf"^[^{TE1}]*([{TE1}]+)[^{TE1}]*$")
ENDS_TE = re.compile(rf"[{TE1}]$"); STARTS_TE = re.compile(r"^[అ-హౘ-ౡ]")
HYPH = re.compile(rf"^(.*[{TE1}])[-‐‑­]$")
AKSHARA = re.compile(r"(?:[క-హౘ-ౚ]్‌?)*[క-హౘ-ౚ][ా-ౌౕౖ]?[ంఃఁ]*్?|[అ-ఔౠౡ][ంఃఁ]*|.")
RATIO = 20
GAP = 5            # points of empty space that separate two columns

def core(tok):
    """The Telugu word inside a token (punctuation at both ends removed), or None if it is not one plain word."""
    m = PURE.match(tok)
    return m.group(1) if m else None

def key(t):
    return MASK.sub("0", t.replace(" ", ""))

def mode(vals, step=3.0, low=False):
    """Most frequent value (in steps); among equally frequent ones the smallest (low) or largest. Returns (value, count)."""
    c = collections.Counter(round(v / step) for v in vals)
    top = max(c.values()); best = [k for k, v in c.items() if v == top]
    return (min(best) if low else max(best)) * step, top

# ---------------------------------------------------------------- reading an issue

def cut_line(l, a, b):
    """The two halves of a line that the converter joined across the space between two columns, or None."""
    W = l["w"]
    for k in range(1, len(W)):
        if W[k - 1][1] <= a + 1.5 and W[k][0] >= b - 1.5:
            if W[k][0] - W[k - 1][1] <= 0.6 * l["size"]: return None
            return [dict(l, x0=h[0][0], x1=max(x[1] for x in h), w=h, text=tidy(" ".join(x[2] for x in h))) for h in (W[:k], W[k:])]
    return None

def order(L, depth=0, banned=()):
    """Reading order of the lines of a page area: columns left to right, each from top to bottom.
    The space between two columns is the vertical strip that the fewest words lie across, with lines on both
    sides of it. The converter sometimes joins the lines of two columns that stand at the same height into one
    line; such a line has no word across the strip and a wide gap there, and is cut in two (not when more
    of the lines next to it have words across the strip than not, or when one has and the two halves do not
    end and start where the columns do: then the gap is only a wide word space). Lines that do run
    across the strip (a title over both columns, or a part of the page with other columns) cut the area into
    an upper and a lower part: the upper part is read first, then those lines together with what stands
    between them, ordered in the same way on their own, then the lower part."""
    by_y = lambda X: sorted(X, key=lambda l: (l["y"], l["x0"]))
    if len(L) < 4 or depth > 12: return by_y(L)
    lo = int(min(l["x0"] for l in L)); hi = int(max(l["x1"] for l in L)) + 1
    cov = [0] * (hi - lo + 2)
    for l in L:
        for x0, x1, _ in l["w"]:
            for x in range(int(x0) + 1, int(x1) + 1): cov[x - lo] += 1
    wins = sorted((max(cov[i:i + GAP]), i) for i in range(1, len(cov) - GAP)); tried = []; best = None
    for c, i in wins:
        a, b = lo + i, lo + i + GAP
        if any(abs(i - j) < 20 for j in tried) or any(abs(a - x) < 20 for x in banned): continue
        tried.append(i)
        left = right = 0; over = []; rest = []; cuts = []
        for l in L:
            if l["x1"] <= a + 1.5: left += 1; rest.append(l)
            elif l["x0"] >= b - 1.5: right += 1; rest.append(l)
            else:
                h = cut_line(l, a, b)
                if h: cuts.append((l, h))
                else: over.append(l)
        near = lambda l, X: sum(1 for o in X if o is not l and abs(o["y"] - l["y"]) <= 1.6 * l["size"]
                                and abs(o["size"] - l["size"]) <= 1.2)
        whole = list(over); sides = list(rest); halves = [l for l, _ in cuts]
        for l, h in cuts:
            n_over = near(l, whole); n_cols = near(l, halves) + min(1, near(l, sides))
            edge = any(abs(o["x1"] - h[0]["x1"]) <= 2 for o in sides if o["x1"] <= a + 1.5) and \
                any(abs(o["x0"] - h[1]["x0"]) <= 2 for o in sides if o["x0"] >= b - 1.5)
            if n_over > n_cols or (n_over and not edge): over.append(l)
            else: left += 1; right += 1; rest += h
        if left >= 2 and right >= 2 and (best is None or len(over) < len(best[0])): best = (over, rest, a, b)
        if len(tried) >= 6 or (best and not best[0]): break
    if best is None: return by_y(L)
    over, rest, a, b = best; over = by_y(over); mid = (a + b) / 2
    runs = []
    for o in over:
        if runs and o["y"] - runs[-1][-1]["y"] <= 2.2 * max(o["size"], runs[-1][-1]["size"]): runs[-1].append(o)
        else: runs.append([o])
    out = []; top = float("-inf")
    for run in runs + [None]:
        y0 = run[0]["y"] if run else float("inf")
        band = [l for l in rest if top < l["y"] < y0]
        out += order([l for l in band if (l["x0"] + l["x1"]) / 2 < mid], depth + 1, banned)
        out += order([l for l in band if (l["x0"] + l["x1"]) / 2 >= mid], depth + 1, banned)
        if run:
            y1 = run[-1]["y"]; inner = [l for l in rest if y0 <= l["y"] <= y1]
            out += order(run + inner, depth + 1, banned + (a,)) if inner else run
            top = y1
    return out

def read_issue(folder):
    """All lines of an issue in reading order, each marked with what it is. Returns (pages, margin line counts)."""
    pages = []; skipped = collections.Counter()
    for f in sorted(glob.glob(f"{folder}/p[0-9]*.json")):
        pg = json.load(open(f, encoding="utf-8")); H = pg["height"]; L = []; nums = 0
        for l in pg["lines"]:
            t = tidy(l["text"])
            if not t: continue
            x0, y0, x1, y1 = l["bbox"]; yc = (y0 + y1) / 2
            if not LETTER.search(t) or len(t) <= 2 and not t.isdigit(): skipped["ornament"] += 1; continue
            if PAGENUM.match(t) or ((yc < 0.075 * H or yc > 0.925 * H) and len(t) < 90):
                skipped["margin"] += 1; nums += bool(PAGENUM.match(t)) and 0.075 * H <= yc <= 0.925 * H; continue
            W = sorted((w["x0"], w["x1"], w["t"]) for w in l["words"] if w["t"].strip())
            L.append(dict(page=pg["page"], x0=x0, x1=x1, y=l["y"], size=l["size"], fam=l["fam"], text=t, w=W or [(x0, x1, t)]))
        L = order(L)
        for l in L:
            del l["w"]; l["nums"] = nums                          # bare numbers inside the page (contents page)
            l["kind"] = "unknown font" if PUA.search(l["text"]) or l["fam"] == "unknown" else "small print" if l["size"] < 9.5 else "text"
            m = NOTE.search(l["text"])
            if m:                                                 # "continued on page N" and the like
                f, b = FORWARD.search(m.group()), BACK.search(m.group())
                if f: l["forward"] = int(f.group(1))
                if b: l["back"] = int(b.group(1))
                l["text"] = tidy(l["text"][:m.start()] + " " + l["text"][m.end():])
                if not LETTER.search(l["text"]): l["kind"] = "continuation note"
        pages.append(L)
    return pages, skipped

def body_size(pages):
    c = collections.Counter()
    for L in pages:
        for l in L:
            if l["kind"] == "text": c[round(l["size"])] += len(l["text"])
    return c.most_common(1)[0][0] if c else 0

def mark(pages, body, repeated):
    """Headings, contents page, repeated lines, table rows; then the column geometry of the text lines."""
    for L in pages:
        if L and L[0]["page"] <= 5 and (sum(1 for l in L if ENDNUM.search(l["text"])) + L[0]["nums"] >= 8
                                        or any(INSIDE.search(l["text"]) for l in L)):
            for l in L:
                if l["kind"] == "text": l["kind"] = "contents page"
        if any(MASTHEAD.search(l["text"]) for l in L):
            for l in L:
                if l["kind"] == "text": l["kind"] = "masthead page"
        for l in L:
            if l["kind"] != "text": continue
            if l["size"] >= 1.4 * body: l["kind"] = "heading"
            elif key(l["text"]) in repeated: l["kind"] = "repeated"
        T = [l for l in L if l["kind"] == "text"]
        for i, l in enumerate(T):
            near = [x for x in T[max(0, i - 10):i + 11] if abs(x["x0"] - l["x0"]) < 40 and abs(x["size"] - l["size"]) <= 1.2]
            right, n = mode([x["x1"] for x in near]); left, _ = mode([x["x0"] for x in near], low=True)
            l["left"] = left; l["indent"] = l["x0"] - left > 0.9 * l["size"]
            l["full"] = n >= 2 and l["x1"] >= right - l["size"]
        rows = collections.defaultdict(list)
        for l in T:
            if not l["full"]: rows[round(l["y"] / 3)].append(l)
        for k in list(rows):
            row = sorted(rows[k] + rows.get(k + 1, []), key=lambda x: x["x0"])
            apart = [x for i, x in enumerate(row) if i == 0 or x["x0"] > row[i - 1]["x1"] + 4]
            if len(apart) >= 3 and any(NUMBER.match(x["text"]) for x in row):
                for x in row: x["kind"] = "table"
        d = sorted(b["y"] - a["y"] for a, b in zip(T, T[1:]) if 0 < b["y"] - a["y"] < 3 * a["size"])
        pitch = d[len(d) // 2] if d else 0
        for l in L: l["pitch"] = pitch or 1.3 * l["size"]

# ---------------------------------------------------------------- paragraphs

def blocks(pages):
    """Join text lines into blocks. A block holds a list of [separator, line text]; the separator "?" marks a
    line break inside a paragraph whose two neighbouring words may be one word. Returns (blocks, numbers of
    the articles that carry a translation credit)."""
    flat = [l for L in pages for l in L]
    out = []; art = 0; credit = set(); cont = {}; prev = None; in_heading = False; back = None
    for n, l in enumerate(flat):
        k = l["kind"]
        if k == "heading":
            if not in_heading: art += 1
            in_heading = True
        if k not in ("contents page", "masthead page", "repeated") and len(l["text"]) < 60 and CREDIT.search(l["text"]):
            credit.add(art)
            if k != "heading" and any(x["kind"] == "heading" and x["page"] == l["page"] for x in flat[n + 1:n + 6]):
                credit.add(art + 1)                               # a credit printed just above the title
        if "back" in l:                                           # what follows continues an article from page M
            art += 1; back = (l["back"], l["page"] + 1); in_heading = False
        if k == "text":
            in_heading = False
            link = "new"; adjacent = False
            if prev is not None and back is None and abs(l["size"] - prev["size"]) <= 1.2:
                same = prev["page"] == l["page"] and abs(l["left"] - prev["left"]) < 30
                dy = l["y"] - prev["y"]
                if not same or 0 < dy <= 1.55 * l["pitch"]:
                    adjacent = same or prev["full"]
                    if prev["full"] and not l["indent"]: link = "join"
                    elif same and not prev["full"] and not SENT_END.search(prev["text"]) and \
                            (not l["indent"] or abs(l["x0"] - prev["x0"]) < 3): link = "verse"
            if link == "new":
                if out: out[-1]["adj_next"] = adjacent
                out.append(dict(art=art, lines=[["", l["text"]]], adj_prev=adjacent, adj_next=False, size=l["size"], page=l["page"] + 1))
                if back: out[-1]["back"] = back; back = None
            else:
                out[-1]["lines"].append(["?" if link == "join" else "\n", l["text"]])
            prev = l
        else:
            prev = None
        if "forward" in l and out: out[-1]["forward"] = (l["page"] + 1, l["forward"]); prev = None
    # put together the paragraph cut by "continued on page N" / "continued from page M"
    src = {b["forward"]: b for b in out if "forward" in b}; gone = set()
    for i, b in enumerate(out):
        s = src.get(b.get("back"))
        if s is not None and s is not b and id(s) not in gone:
            cont[b["art"]] = s["art"]
            s["lines"] += [["?", b["lines"][0][1]]] + b["lines"][1:]; s["adj_next"] = False; gone.add(id(b))
            if i + 1 < len(out): out[i + 1]["adj_prev"] = False
    out = [b for b in out if id(b) not in gone]
    for c, s in cont.items():                                     # a translated article stays translated after its page jump
        if s in credit: credit.add(c)
        if c in credit: credit.add(s)
    return out, credit

def candidates(block):
    """(index, A, B, hyphen) for every line break inside a paragraph where a word may have been broken."""
    for i in range(1, len(block["lines"])):
        if block["lines"][i][0] != "?": continue
        a = block["lines"][i - 1][1].rsplit(" ", 1)[-1]; b = block["lines"][i][1].split(" ", 1)[0]
        h = HYPH.match(a)
        if h: a = h.group(1)
        if not ENDS_TE.search(a) or not STARTS_TE.match(b): continue
        A, B = core(a), core(b)
        if A and B: yield i, A, B, bool(h)

def joined(A, B, uni, bi, da=0, db=0, dj=0, dab=0):
    """True when A at a line end and B at the next line start are one word. The d* arguments take the tested
    occurrence itself out of the counts (used by the test only)."""
    cj = uni.get(A + B, 0) - dj
    if uni.get(A, 0) - da <= 0 or uni.get(B, 0) - db <= 0: return cj >= 1
    return cj >= 2 and cj > RATIO * (bi.get((A, B), 0) - dab)

def resolve(block, uni, bi, tot):
    """Text of a block with its line breaks resolved."""
    dec = {}
    for i, A, B, hy in candidates(block):
        if hy:
            dec[i] = "hyphen-join" if uni.get(A + B, 0) >= 1 else "hyphen-keep"; tot["line-end hyphens: " + ("removed" if dec[i] == "hyphen-join" else "kept")] += 1
        else:
            tot["line breaks inside paragraphs, word on both sides"] += 1
            if joined(A, B, uni, bi): dec[i] = "join"; tot["line breaks joined into one word"] += 1
            elif uni.get(A, 0) <= 0 or uni.get(B, 0) <= 0: tot["line breaks not joined, one side not a known word"] += 1
    s = block["lines"][0][1]
    for i in range(1, len(block["lines"])):
        sep, t = block["lines"][i]; d = dec.get(i)
        if sep == "\n": s += "\n" + t
        elif d == "join": s += t
        elif d == "hyphen-join": s = s[:-1] + t
        elif d == "hyphen-keep": s += t
        else: s += " " + t
    return s

def tokens_inside(pages):
    """Word tokens of the text lines that are not at a line end (first and last token of each line left out)."""
    for L in pages:
        for l in L:
            if l["kind"] != "text": continue
            t = l["text"].split(" ")
            if len(t) > 2: yield t[1:-1]

def count_run(toks, uni, bi, need):
    cs = [core(t) for t in toks]
    for i, c in enumerate(cs):
        if not c: continue
        uni[c] += 1
        if i + 1 < len(cs) and cs[i + 1] and (c, cs[i + 1]) in need and ENDS_TE.search(toks[i]) and STARTS_TE.match(toks[i + 1]):
            bi[(c, cs[i + 1])] += 1

def shingles(text):
    w = TEW.findall(text)
    return {hash(tuple(w[i:i + 5])) for i in range(len(w) - 4)}

# ---------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("interim"); ap.add_argument("out"); ap.add_argument("--issues", choices=["notice", "all"], default="notice")
    ap.add_argument("--lexicon", nargs="*", default=[]); ap.add_argument("--min-telugu", type=float, default=0.8)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    names = sorted(d for d in os.listdir(a.interim) if os.path.isdir(f"{a.interim}/{d}"))
    issues = {}; margins = {}
    for n in names: issues[n], margins[n] = read_issue(f"{a.interim}/{n}")

    # lines repeated across issues, and on many pages of one issue
    across = collections.Counter(); repeated = {}
    for n, pages in issues.items():
        seen = set(); inside = collections.Counter()
        for L in pages:
            ks = {key(l["text"]) for l in L if l["kind"] == "text"}
            seen |= ks; inside.update(ks)
        across.update(k for k in seen if len(k) >= 20)
        repeated[n] = {k for k, v in inside.items() if v >= 5 and len(k) >= 10}
    often = {k for k, v in across.items() if v >= 4}

    notice = {}; book = {}
    for n, pages in issues.items():
        notice[n] = next((L[0]["page"] + 1 for L in pages if L and NOTICE.search(" ".join(l["text"] for l in L))), 0)   # printed page number
        body = body_size(pages)
        mark(pages, body, often | repeated[n])
        book[n] = blocks(pages) if body else ([], set())

    # counts for the line-end rule: inside of the magazine's lines, then the lexicon folders
    rng = random.Random(1); need = set(); inside = []
    for n in names:
        for b in book[n][0]:
            for _, A, B, _ in candidates(b): need.add((A, B))
        inside += list(tokens_inside(issues[n]))
    pos, neg = [], []                                             # the test: cut words, and pairs of neighbouring words
    picks = list(range(len(inside))); rng.shuffle(picks)
    for r in picks:
        if len(pos) >= 20000 and len(neg) >= 20000: break
        run = inside[r]; i = rng.randrange(len(run)); c = core(run[i])
        if c and len(pos) < 20000:
            ak = AKSHARA.findall(c)
            if len(ak) >= 2 and rng.random() < len(ak) / 10:      # a long word is more likely to stand at a line end
                j = rng.randrange(1, len(ak)); A, B = "".join(ak[:j]), "".join(ak[j:])
                if STARTS_TE.match(B): pos.append((A, B)); need.add((A, B))
        if c and i + 1 < len(run) and len(neg) < 20000:
            B = core(run[i + 1])
            if B and ENDS_TE.search(run[i]) and STARTS_TE.match(run[i + 1]): neg.append((c, B)); need.add((c, B))
    files = [f for d in a.lexicon for f in sorted(glob.glob(f"{d}/**/*.txt", recursive=True))
             if not os.path.abspath(f).startswith(os.path.abspath(a.out) + os.sep)]
    ref = []                                                      # pairs of neighbouring words from the lexicon text (typed text, no line ends)
    for f in rng.sample(files, min(len(files), 2000)):
        lines = [l.split() for l in open(f, encoding="utf-8").read().split("\n")[:400]]; lines = [l for l in lines if len(l) > 3]
        for l in rng.sample(lines, min(len(lines), 10)):
            i = rng.randrange(len(l) - 1); A, B = core(l[i]), core(l[i + 1])
            if A and B and ENDS_TE.search(l[i]) and STARTS_TE.match(l[i + 1]): ref.append((A, B)); need.add((A, B))
    uni = collections.Counter(); bi = collections.Counter()
    for run in inside: count_run(run, uni, bi, need)
    own = sum(uni.values())
    for f in files:
        for line in open(f, encoding="utf-8"):
            count_run(line.split(), uni, bi, need)
    print(f"word counts: {own} words inside the magazine's lines, {sum(uni.values()) - own} words from {len(a.lexicon)} lexicon folders, {len(uni)} different words")
    hit = sum(joined(A, B, uni, bi, dj=1) for A, B in pos) / max(1, len(pos))
    inline = sum(joined(A, B, uni, bi, da=1, db=1, dab=1) for A, B in neg) / max(1, len(neg))
    false = sum(joined(A, B, uni, bi, da=1, db=1, dab=1) for A, B in ref) / max(1, len(ref)) if ref else inline
    rare = sum(1 for run in inside for t in run if core(t) and uni.get(core(t), 0) <= 1) / max(1, own)

    # text of every block; five-word sequences printed in many issues
    tot = collections.Counter(); per = {}; counts = {}; where = collections.Counter()
    for n in names:
        counts[n] = c = collections.Counter(); own5 = set()
        for b in book[n][0]:
            b["text"] = resolve(b, uni, bi, c); b["words"] = nwords(b["text"]); b["sh"] = shingles(b["text"]); own5 |= b["sh"]
        where.update(own5)

    for n in names:
        bl, credit = book[n]; c = counts[n]; texts = []
        for k, v in margins[n].items(): c["lines: " + k] += v
        for L in issues[n]:
            for l in L: c["lines: " + l["kind"]] += 1
        for b in bl:
            w = TEW.findall(b["text"]); bad = sum(1 for x in w if BADSHAPE.search(x)); b["bad"] = bad
            c["malformed words before"] += bad; c["words before"] += len(w)
            if b["art"] in credit: b["why"] = "translated article"
            elif NOTICE.search(b["text"].replace("\n", " ")): b["why"] = "printed in many issues"
            elif b["words"] >= 8 and 2 * sum(1 for s in b["sh"] if where[s] >= 3) >= len(b["sh"]): b["why"] = "printed in many issues"
            elif not is_telugu(b["text"], a.min_telugu): b["why"] = "not Telugu"
            elif b["words"] < 60 and CONTACT.search(b["text"]): b["why"] = "address, price or notice"
            elif is_sanskrit(b["text"]): b["why"] = "Sanskrit"
            elif bad >= 2 and bad > 0.10 * len(w): b["why"] = "malformed"
            else: b["why"] = "" if b["words"] >= 6 else "?"
        change = True                                             # short blocks stay only next to kept running text
        while change:
            change = False
            for i, b in enumerate(bl):
                if b["why"] != "?": continue
                if (b["adj_prev"] and i > 0 and bl[i - 1]["why"] == "" and abs(bl[i - 1]["size"] - b["size"]) <= 0.3) or \
                   (b["adj_next"] and i + 1 < len(bl) and bl[i + 1]["why"] == "" and abs(bl[i + 1]["size"] - b["size"]) <= 0.3):
                    b["why"] = ""; change = True
        for b in bl:
            if b["why"] == "?": b["why"] = "short, not in running text"
            if b["why"]: c["words dropped: " + b["why"]] += b["words"]
            else: texts.append(b["text"]); c["words kept"] += b["words"]; c["malformed words kept"] += b["bad"]; c["paragraphs kept"] += 1
        c["articles with a translation credit"] = len(credit)
        fams = collections.Counter(l["fam"] for L in issues[n] for l in L)
        if not c["words before"]: status = "dropped: no text layer"
        elif a.issues == "notice" and not notice[n]: status = "dropped: no licence notice printed"
        else:
            status = "kept"
            open(f"{a.out}/{n}.txt", "w", encoding="utf-8").write("\n\n".join(texts) + "\n")
        per[n] = (status, notice[n], fams.most_common(1)[0][0] if fams else "", len(issues[n]), c)
        tot["issues " + status] += 1; tot["words in issues " + status] += c["words kept"]
        if c["words before"]:
            g = "with notice" if notice[n] else "without notice"
            tot[f"issues with text, {g}"] += 1; tot[f"words after cleaning, issues {g}"] += c["words kept"]
            for k, v in c.items(): tot[f"[all issues with text] {k}"] += v
    cols = sorted({k for v in per.values() for k in v[4]})
    with open(f"{a.out}/clean_stats.tsv", "w", encoding="utf-8") as rep:
        rep.write("issue\tstatus\tnotice_page\tfont\tpages\t" + "\t".join(k.replace(" ", "_").replace(":", "") for k in cols) + "\n")
        for n in names:
            s, np_, fam, pg, c = per[n]
            rep.write(f"{n}\t{s}\t{np_}\t{fam}\t{pg}\t" + "\t".join(str(c[k]) for k in cols) + "\n")
    for k, v in sorted(tot.items()): print(k, v)

    # what the line-end rule leaves behind, estimated from the test rates
    T = lambda k: tot["[all issues with text] " + k]
    cand = T("line breaks inside paragraphs, word on both sides"); done = T("line breaks joined into one word")
    odd = T("line breaks not joined, one side not a known word")
    rate = done / max(1, cand); split = min(1.0, max(0.0, (rate - false) / max(1e-9, hit - false)))
    words = max(1, T("words before"))
    rep = (f"line-end rule, tested on {len(pos)} words from inside the magazine's lines cut in two, on {len(ref)} pairs of\n"
           f"neighbouring words from the lexicon text and on {len(neg)} pairs from inside the magazine's lines:\n"
           f"  cut words joined again: {100 * hit:.1f}%\n  separate words wrongly joined (lexicon text): {100 * false:.2f}%\n"
           f"  neighbouring words inside the magazine's lines that the rule would join: {100 * inline:.2f}% (the magazine also prints\n"
           f"  words in two pieces inside a line, left from an earlier page layout; these are not changed)\n"
           f"line breaks inside paragraphs with a word on both sides (no hyphen): {cand}; joined: {done} ({100 * rate:.1f}%)\n"
           f"estimated share of these line breaks that cut a word: {100 * split:.1f}%\n"
           f"estimated words left broken in two: {cand * split * (1 - hit):.0f} = {100 * cand * split * (1 - hit) / words:.2f} per 100 words\n"
           f"estimated wrong joins: {cand * (1 - split) * false:.0f} = {100 * cand * (1 - split) * false / words:.2f} per 100 words\n"
           f"check without the test: line breaks left open where one side is not a known word: {odd} "
           f"({100 * odd / max(1, cand - done):.2f}% of the open breaks; two whole words would give about {200 * rare:.2f}%, "
           f"as {100 * rare:.2f}% of the words inside lines occur once only)\n")
    print(rep); open(f"{a.out}/join_test.log", "w", encoding="utf-8").write(rep)

if __name__ == "__main__":
    main()
