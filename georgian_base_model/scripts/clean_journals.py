"""Clean the open-access journals: text-layer lines of the article PDFs to plain prose.

    python clean_journals.py <interim_dir> <records.tsv> <out_dir> [--min-words 200] [--min-georgian 0.9]

<interim_dir> is data/interim/journals as written by extract_journals.py (one JSON per PDF:
lines with position, type size and font flags); <records.tsv> is
survey/exclusions/journal_records.tsv (journal_records.py). Only records with verdict "in" are
read. Writes <out_dir>/<journal>/<record id>.txt (one article per file, paragraphs separated
by an empty line, the title first), <out_dir>/<journal>/clean_stats.tsv (one row per record:
status, words, title, licence, URL, font, shares of unusual letters, what was removed),
<out_dir>/SUMMARY.tsv and <out_dir>/join_test.log.

Reading order
  Lines at the same height are put together into one row, left to right. Pages are read top
  to bottom; a page set in two columns (at least 8 long lines on each side of the middle and
  none across it between them) is read column by column, a line across both columns
  separating what is above it from what is below. When at least 40% of the pages of an
  article (at least 2) are in two columns, a page with fewer lines is read in two columns too
  if at least 2 long lines stand on each side of the middle and the two groups do not overlap by 3 points or more. Reference-list headings that stand side by
  side in both columns, or in the left column more than 20 points below the end of the right
  column when the two columns end within 50 points of each other, end the columns above them.

Lines left out
  - running heads and page numbers: a line under 120 characters in the top 11% or bottom 10%
    of the page, or one of the two highest or two lowest lines of the page, whose text (digits
    ignored) stands in such a place on at least a fifth of the pages (at least 2); a line under
    60 characters in that top or bottom band made only of words that stand in the band on that
    many pages (the same head broken into lines differently); bare numbers there;
  - lines inside a ruled table (rectangles found by the extractor), and rows of three or more
    pieces of text side by side with wide gaps whose pieces start at the same places as in the
    row above or below (tables without rules);
  - footnotes: the run of lines at the foot of a page set more than 0.4 points smaller than the
    body size of the article, from the first line of the run that starts with a footnote mark
    (a raised number or asterisk, or a number at the start of the line); when the page before
    ended in footnotes the whole run goes (a footnote continued from that page). On a page in
    two columns each column has its own run;
  - lines with a font that could not be read (U+FFFD from the extractor), and text with the
    letters ჽ ჾ ჿ, which no Georgian text uses (a font with a wrong character table gives
    "სამაჽთლის" for "სამართლის"): the paragraph goes;
  - text set with a space after every letter, for emphasis (6 or more single letters in a
    row): a word is put together when the result is a known word, otherwise the paragraph
    goes, because the word boundaries are lost.

Paragraphs
  A new paragraph starts after a line that ends early (the first word of the next line would
  have fitted before the right edge of the block, which is taken from the three lines above
  and below in the same type size), at an indented line, at a change of type size or weight, at a vertical gap,
  and at a line that is a reference-list heading or starts a keyword line. A paragraph goes on across a page or column break when the line before the break is
  full and the next one is not indented.
  Words broken at the end of a line with a hyphen: Georgian has no capital letters, so the
  shape of the word does not tell a broken word from a compound written with a hyphen
  ("სოციალურ-ეკონომიკური"). The two parts A- and B are written as one word AB, or as A-B:
      * a soft hyphen (U+00AD) is always a break: AB;
      * AB if AB occurs inside lines more often than A-B does; A-B if A-B occurs more often;
      * if neither occurs: A-B when the article does not break words at line ends at all
        (breaks_words), or when A is known as the first part of hyphenated compounds (at
        least twice) and B is a word that occurs on its own; AB otherwise.
  Spaces inside words: the text layer of some PDFs has a space inside a word ("ჯანმ რთელო
  ბისათვის"). Two or three neighbouring pieces are written as one word when the joined word
  occurs at least 5 times, one of the pieces occurs at most twice on its own and the joined
  word is at least 5 times as frequent as the rarest piece (respace).
  The counts come from the inside of the lines of all articles (never from line ends). The
  rule is tested on words and compounds that stand inside lines (join_test.log).

Paragraphs left out
  - everything before the title of the record, when the title is found on the first two pages,
    and everything before the first paragraph of 30 or more Georgian words (title, authors,
    affiliations, addresses); the title is written from the record;
  - at the end, paragraphs under 30 Georgian words that do not end a sentence (authors' posts
    and addresses, a signature);
  - the reference list: from a short heading such as "გამოყენებული ლიტერატურა",
    "ბიბლიოგრაფია", "References" (REFS) to the end of the article, or to the next paragraph of
    40 or more Georgian words that has no year, page mark or address in it (a Georgian summary
    printed after the references);
  - keyword lines, figure and table captions, lines with an e-mail or web address, ORCID or
    DOI under 40 words;
  - paragraphs that are not Georgian (textutil.is_georgian with --min-georgian): English and
    Russian abstracts and summaries, formulae, examples in other languages;
  - a paragraph that occurs in 5 or more articles of the same journal (digits ignored).

Articles left out
  - a translator credit in the first two pages, on the last page or on the last page that is
    mostly in Georgian: a line under 100 characters without a year that starts with "თარგმნა" /
    "ინგლისურიდან თარგმნა" / "ნაშრომი გერმანულიდან თარგმნა" / "თარგმანი:" / "თარგმანი ...დან" /
    "მთარგმნელი:" / "translated by", when the line before it ends a sentence (or there is
    none), or a line under 60 characters without a digit with "(მთარგმნელი)" after a name: status "dropped: translator credit";
  - under 30% of the words of the PDF in Georgian script: "dropped: not a Georgian article";
  - under --min-words Georgian words after cleaning;
  - no full-text file, or a PDF without a text layer (no OCR is used).
When a record has several full-text files, the one that keeps the most Georgian words is used.
"""
import argparse, collections, glob, json, math, os, random, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from textutil import KA, KAW, OTHERW, extra_letter_share, is_georgian, nwords, tidy

SOFT = "­"
HYPHENS = "-‐‑" + SOFT
MASK = re.compile(r"\d+")
NUMBER = re.compile(r"^[\W_]*(?:\d{1,4}|[ivxlc]{1,6})[\W_]*$", re.I)
MARKED = re.compile(r"^\s*(?:\d{1,3}|\*{1,3}|[†‡])(?=[\s.) ]|[^\d\s.,:;)\]%-])")
REFS = re.compile(r"^[\dIVX.\s•]*(?:(?:გამოყენებული|დამოწმებული|ციტირებული|მითითებული|ძირითადი)\s*(?:\w+\s+){0,2}?(?:ლიტერატურ\w*|წყარო\w*)"
                  r"(?:\s+და\s+\w+)?(?:\s+სია)?|ლიტერატურა(?:\s+და\s+წყაროები)?|ლიტერატურის\s+(?:სია|ჩამონათვალი)|ბიბლიოგრაფია"
                  r"|წყაროები(?:\s+და\s+ლიტერატურა)?|დამოწმებანი|სქოლიო|შენიშვნები(?:\s+და\s+ლიტერატურა)?"
                  r"|references?(?:\s+and\s+sources)?|bibliography|literature|works\s+cited|notes|endnotes|sources|литература|библиография)"
                  r"(?:\s*/\s*references)?\s*[:.]?\s*$", re.I)
KEYWORDS = re.compile(r"^\s*(?:საკვანძო|საძიებო|გასაღები|ძირითადი)\s+(?:სიტყვ|ტერმინ)\w*|^\s*key\s*-?\s*words?\b|^\s*ключевые\s+слова", re.I)
CAPTION = re.compile(r"^\s*(?:ცხრილი|ცხრ\.|სურათი|სურ\.|დიაგრამა|დიაგრ\.|გრაფიკი|გრაფ\.|ნახაზი|ნახ\.|სქემა|ილუსტრაცია|ილ\.|ფოტო|რუკა|"
                     r"figure|fig\.|table|chart|diagram)\s*[#№N]?\s*\d|^\s*(?:წყარო|source)\s*:", re.I)
CONTACT = re.compile(r"@|https?://|www\.|\borcid\b|\bdoi\b|ელ\.?\s*ფოსტა|\bისსნ\b|\bissn\b|\budc\b|\bუაკ\b", re.I)
REFLIKE = re.compile(r"(?:1[5-9]|20)\d\d|გვ\.|\bpp?\.|https?://|www\.")
TRANSLATOR = re.compile(r"^\W*(?:(?:ნაშრომი|სტატია|ტექსტი|წერილი)\s+)?(?:\w+იდან\s+)?თარგმნ(?:ა|ეს)(?!\w)|"
                        r"^\W*მთარგმნელ(?:ი|ები)\s*[:–—-]|^\W*თარგმანი\s*[:–—-]|^\W*თარგმანი\s+\w+(?:იდან|დან)(?!\w)|"
                        r"^\W*translated\s+(?:by|from)\b", re.I)
NAMED_TRANSLATOR = re.compile(r"\(მთარგმნელ(?:ი|ები)\)")
SENTENCE_END = re.compile(r"[.!?…:;“”\"»)\]]\s*$")
YEAR = re.compile(r"(?:1[5-9]|20)\d\d")
BROKEN = re.compile("[\u10fd-\u10ff]")      # ჽ ჾ ჿ in the text layer: a font with a wrong character table
SPACED = re.compile(r"(?:(?<=\s)|^)(?:[ა-ჰ][ ,.;:→]{1,3}){6,}")      # words set with a space after every letter
BRACKET_REF = re.compile(r"\s*\[\s*\d+(?:\s*[,;–-]\s*\d+)*\s*\]")

INVISIBLE = re.compile("[\u200b-\u200d\u2060\ufeff]|\u00ad(?=.*\\S)")
# Two faults in the text layer of some Alternative Dispute Resolution Yearbook files: the letter შ
# is stored as the Hebrew letter shin (U+05E9), and a no-break space as the old capital Ⴐ.
STRAY_CAPITAL = re.compile("(?<=[ა-ჰ])\u10b0(?=[ა-ჰ])")
Row = collections.namedtuple("Row", "page col x0 y0 x1 y1 size flag text")

_FOLD = {c: c - 0x1C90 + 0x10D0 for c in range(0x1C90, 0x1CC0)}

def fold(s):
    """Mtavruli (capital) letters as ordinary ones, for comparing headings."""
    return s.translate(_FOLD)

def mask(s):
    return MASK.sub("0", re.sub(r"\s+", " ", s)).strip()

# ---------------------------------------------------------------- rows of one page

def page_rows(pi, page, hint=None, found=None):
    """Ordered rows of a page: (rows, Georgian words in the table lines that were dropped).
    hint: the article is set in two columns (for a page with few lines in columns); found: a
    list that gets an entry when this page is in two columns."""
    W, H = page["w"], page["h"]
    ls, tw = [], 0
    for x0, y0, x1, y1, size, flag, text in page["lines"]:
        t = INVISIBLE.sub("", text).strip()             # soft hyphens stay only at the end of a line
        if "\u05e9" in t and KA.search(t): t = t.replace("\u05e9", "შ")
        t = STRAY_CAPITAL.sub(" ", t)
        if not t: continue
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        if any(a <= cx <= c and b <= cy <= d for a, b, c, d in page["tables"]):
            tw += nwords(t); continue
        ls.append([x0, y0, x1, y1, size, flag, t])
    if not ls: return [], tw
    # the number of a footnote set as a piece of its own left of the note (Law and World): the
    # number goes and the note is marked
    sizes = collections.Counter()
    for l in ls: sizes[l[4]] += len(l[6])
    main = sizes.most_common(1)[0][0]
    for l in [l for l in ls if l[4] < main - 0.4 and re.fullmatch(r"\d{1,3}", l[6])]:
        note = [m for m in ls if m is not l and abs(m[4] - l[4]) < 0.2 and abs(m[1] - l[1]) < 3 and 0 < m[0] - l[2] < 40]
        if note:
            note[0][5] |= 1; ls.remove(l)
    # two columns?
    long = [l for l in ls if len(l[6]) >= 25]
    left = [l for l in long if l[2] < 0.52 * W]
    right = [l for l in long if l[0] > 0.48 * W]
    two = len(left) >= 8 and len(right) >= 8 and len(left) + len(right) >= 0.7 * len(long)
    if two and found is not None: found.append(1)
    if not two and hint:                                # a page with few lines in columns, in an article set in two columns
        two = len(left) >= 2 and len(right) >= 2 and max(l[2] for l in left) < min(l[0] for l in right) + 3
    mid = W / 2
    if two:
        mid = (max(l[2] for l in left) + min(l[0] for l in right)) / 2
    def col(l):
        if not two: return 0
        if l[0] < mid - 15 and l[2] > mid + 15: return -1          # across both columns
        return 1 if (l[0] + l[2]) / 2 < mid else 2
    for l in ls: l.append(col(l))
    if two:
        # reference-list headings side by side in both columns (Georgian list left, English list
        # right, under a two-column text): the columns above them end there
        heads = [l for l in ls if len(l[6]) < 60 and REFS.match(fold(tidy(l[6])))]
        pair = {id(l) for l in heads for m in heads if l[7] + m[7] == 3 and abs(l[1] - m[1]) < 6}
        order, seg = [], []
        ys = sorted(ls, key=lambda l: (l[1], l[0]))
        for n, l in enumerate(ys):
            # a reference-list heading in the left column that stands more than 20 points below
            # the last line of the right column, the two columns above it ending within 50
            # points of each other: the list stands under both columns
            if l in heads and l[7] == 1 and any(m[7] == 2 for m in seg) and any(m[7] == 1 for m in seg):
                a, b = max(m[1] for m in seg if m[7] == 1), max(m[1] for m in seg if m[7] == 2)
                if l[1] > b + 20 and abs(a - b) <= 50: pair.add(id(l))
            if l[7] == -1 or id(l) in pair:
                order += sorted(seg, key=lambda l: (l[7], l[1], l[0])); seg = []; order.append(l)
            else: seg.append(l)
        order += sorted(seg, key=lambda l: (l[7], l[1], l[0]))
    else:
        order = sorted(ls, key=lambda l: ((l[1] + l[3]) / 2, l[0]))
    # lines at the same height in the same column make one row
    groups = []
    for l in order:
        g = groups[-1] if groups else None
        if g and g[0][7] == l[7] and abs((g[0][1] + g[0][3]) / 2 - (l[1] + l[3]) / 2) < 0.45 * max(g[0][3] - g[0][1], 1):
            g.append(l)
        else: groups.append([l])
    # bold made by printing the same words twice, slightly shifted: of two pieces that lie over
    # each other the one with more text stays
    for n, g in enumerate(groups):
        g.sort(key=lambda l: (l[0], -len(l[6])))
        keep = []
        for l in g:
            o = keep[-1] if keep else None
            if o and min(o[2], l[2]) - max(o[0], l[0]) > 0.5 * min(o[2] - o[0], l[2] - l[0]):
                if len(l[6]) > len(o[6]): keep[-1] = l
            else: keep.append(l)
        groups[n] = keep
    # rows of a table without rules: three or more pieces side by side with wide gaps, the pieces
    # starting at the same places as in the row above or below (a justified line with wide word
    # spaces also comes in pieces, but they start anywhere)
    def cells(g):
        return [b[0] for a, b in zip(g, g[1:]) if b[0] - a[2] > 12]
    cand = [cells(g) if len(g) >= 3 else [] for g in groups]
    def aligned(i, k):
        return 0 <= k < len(groups) and len(cand[i]) >= 2 and len(cand[k]) >= 2 and \
            sum(1 for x in cand[i] if any(abs(x - y) <= 4 for y in cand[k])) >= 2
    rows = []
    for i, g in enumerate(groups):
        if aligned(i, i - 1) or aligned(i, i + 1):
            tw += sum(nwords(l[6]) for l in g); continue
        big = max(g, key=lambda l: len(l[6]))
        text = " ".join(l[6].strip() for l in g)
        flag = (g[0][5] & 1) | (big[5] & 2) | (big[5] & 16) | (8 if any(l[5] & 8 for l in g) or "\ufffd" in text else 0)
        rows.append(Row(pi, max(g[0][7], 0), g[0][0], min(l[1] for l in g), g[-1][2], max(l[3] for l in g), big[4], flag, text))
    return rows, tw

def body_size(pages_rows):
    c = collections.Counter()
    for rows in pages_rows:
        for r in rows: c[r.size] += len(KA.findall(r.text))
    return c.most_common(1)[0][0] if c and c.most_common(1)[0][1] else 0

def document_rows(doc, stats):
    """Rows of the whole PDF in reading order, without running heads, page numbers, tables and
    footnotes. Each row keeps its page geometry for the paragraph rules."""
    pages = doc["pages"]
    per = []
    gaps = []
    for pi, p in enumerate(pages): page_rows(pi, p, found=gaps)
    n = len(pages)
    hint = len(gaps) >= max(2, 0.4 * n)
    for pi, p in enumerate(pages):
        rows, tw = page_rows(pi, p, hint); stats["table"] += tw; per.append(rows)
    # running heads and page numbers
    heads = collections.Counter()
    def margin(r, p, rows):
        return r.y1 < 0.11 * p["h"] or r.y0 > 0.90 * p["h"] or r.y0 <= tops[id(rows)] or r.y0 >= bottoms[id(rows)]
    tops, bottoms = {}, {}
    for rows in per:                                   # the two highest and the two lowest rows of a page
        ys = sorted(r.y0 for r in rows)
        tops[id(rows)] = ys[min(1, len(ys) - 1)] if ys else 0
        bottoms[id(rows)] = ys[max(len(ys) - 2, 0)] if ys else 0
    def band(r, p): return r.y1 < 0.11 * p["h"] or r.y0 > 0.90 * p["h"]
    def words(r): return set(re.findall(r"[^\W\d_]+", r.text.lower()))
    piece = collections.Counter()                      # words of the lines in the top and bottom band, by page
    for rows, p in zip(per, pages):
        for k in {mask(r.text) for r in rows if margin(r, p, rows) and len(r.text) < 120}: heads[k] += 1
        for w in set().union(*[words(r) for r in rows if band(r, p) and len(r.text) < 120]): piece[w] += 1
    limit = max(2, math.ceil(0.2 * n))
    def in_pieces(r, p):                               # the same head, broken into lines differently from page to page
        w = words(r)
        return band(r, p) and len(r.text) < 60 and w and all(piece[x] >= limit for x in w)
    for i, (rows, p) in enumerate(zip(per, pages)):
        keep = []
        for r in rows:
            if (margin(r, p, rows) and len(r.text) < 120 and (heads[mask(r.text)] >= limit or NUMBER.match(r.text) or in_pieces(r, p))) or \
                    (r in (rows[0], rows[-1]) and NUMBER.match(r.text)):
                stats["running head"] += nwords(r.text); continue
            keep.append(r)
        per[i] = keep
    body = body_size(per)
    # footnotes
    carry = False
    for i, rows in enumerate(per):
        drop = set()
        for c in sorted({r.col for r in rows}):                    # each column has its own footnotes
            idx = [k for k, r in enumerate(rows) if r.col == c]
            k = len(idx)
            while k > 0 and rows[idx[k - 1]].size < body - 0.4: k -= 1
            run = idx[k:]
            cut = None
            if run:
                if carry and k > 0: cut = 0
                else:
                    for m, q in enumerate(run):
                        if rows[q].flag & 9 or MARKED.match(rows[q].text): cut = m; break
            if cut is not None and (k > 0 or carry or i > 0): drop.update(run[cut:])
        if drop:
            stats["footnote"] += sum(nwords(rows[k].text) for k in drop)
            per[i] = [r for k, r in enumerate(rows) if k not in drop]; carry = True
        else: carry = False
    return per, body

# ---------------------------------------------------------------- paragraphs

class Lexicon:
    def __init__(self):
        self.word = collections.Counter(); self.hyph = collections.Counter(); self.left = collections.Counter()
    COMPOUND = re.compile(r"([ა-ჰ]+)-(?=([ა-ჰ]+))")
    def add_row(self, text):
        """Count the words and hyphenated compounds that stand inside a line."""
        t = text.strip()
        a, b = t.find(" "), t.rfind(" ")
        if a < 0 or a == b: return
        inner = t[a + 1:b]
        self.word.update(KAW.findall(inner))
        for m in self.COMPOUND.finditer(inner):
            self.hyph[(m.group(1), m.group(2))] += 1; self.left[m.group(1)] += 1
    def clear_break(self, a, b):
        return self.word[a + b] >= 2 and not self.hyph[(a, b)]
    def joined(self, a, b, less=None, breaks=True):
        """True: write AB. False: write A-B. `less` lowers one count by 1 (for the test).
        `breaks` is False for an article that does not break words at line ends."""
        ab = self.word[a + b] - (1 if less == "word" else 0)
        hy = self.hyph[(a, b)] - (1 if less == "hyph" else 0)
        if ab > hy: return True
        if hy > ab: return False
        if ab: return True
        if not breaks: return False
        left = self.left[a] - (1 if less == "hyph" else 0)
        return not (left >= 2 and self.word[b] - (1 if less == "hyph" else 0) >= 1)

TAIL = re.compile(r"([ა-ჰ]+)([" + re.escape(HYPHENS) + r"])$")
HEAD = re.compile(r"^([ა-ჰ]+)")

def line_end(prev, nxt):
    """(A, B, soft hyphen?) when the line `prev` ends in a Georgian word part with a hyphen and
    `nxt` starts with Georgian letters."""
    m, h = TAIL.search(prev.rstrip()), HEAD.match(nxt.lstrip())
    return (m.group(1), h.group(1), m.group(2) == SOFT) if m and h else None

def breaks_words(rows, lex):
    """Does this article break words at line ends? Yes when at least 3 of its line-end hyphens,
    and at least a fifth of them, are certain breaks (a soft hyphen, or AB is a known word and
    A-B is not). Most articles made in a word processor never break a word; every hyphen at a
    line end is then part of a compound."""
    ends = [e for e in (line_end(a.text, b.text) for a, b in zip(rows, rows[1:])) if e]
    sure = sum(1 for a, b, soft in ends if soft or lex.clear_break(a, b))
    return sure >= 3 and sure >= 0.2 * len(ends)

def join(prev, nxt, lex, stats, breaks=True):
    """Text of two consecutive lines of a paragraph."""
    p = prev.rstrip()
    e = line_end(p, nxt)
    if e:
        if e[2] or lex.joined(e[0], e[1], breaks=breaks):
            stats["hyphen joined"] += 1; return p[:-1] + nxt
        stats["hyphen kept"] += 1; return p[:-1] + "-" + nxt
    return p + " " + nxt

PIECE = re.compile(r"^([^ა-ჰ]*)([ა-ჰ]+)([^ა-ჰ]*)$")

def respace(text, lex, stats):
    """Take out spaces that the text layer of some PDFs has inside words ("ჯანმ რთელო ბისათვის").
    Two or three neighbouring pieces are written as one word when the joined word occurs at
    least 5 times inside lines, one of the pieces occurs at most twice on its own, and the
    joined word is at least 5 times as frequent as the rarest piece. Nothing may stand between
    the pieces but the space."""
    tok = text.split(" ")
    out, k = [], 0
    while k < len(tok):
        done = False
        n = 0                                          # a word set with spaces between its letters, for emphasis
        while k + n < len(tok) and len(tok[k + n]) == 1 and "ა" <= tok[k + n] <= "ჰ": n += 1
        if n >= 4:
            if lex.word["".join(tok[k:k + n])] >= 1:
                out.append("".join(tok[k:k + n])); stats["space inside a word removed"] += n - 1
            else: out += tok[k:k + n]
            k += n; continue
        for n in (3, 2):
            ps = [PIECE.match(t) for t in tok[k:k + n]]
            if len(ps) < n or not all(ps): continue
            if ps[0].group(3) or ps[-1].group(1) or any(p.group(1) or p.group(3) for p in ps[1:-1]): continue
            parts = [p.group(2) for p in ps]
            whole = lex.word["".join(parts)]; low = min(lex.word[x] for x in parts)
            if whole >= 5 and low <= 2 and whole >= 5 * max(low, 1):
                out.append(ps[0].group(1) + "".join(parts) + ps[-1].group(3)); k += n
                stats["space inside a word removed"] += n - 1; done = True; break
        if not done: out.append(tok[k]); k += 1
    return " ".join(out)

def paragraphs(per, pages, lex, stats):
    """List of (text, size, bold, page) from the ordered rows."""
    out = []; cur = None; prev = None; geo = {}; was_head = False
    breaks = breaks_words([r for rows in per for r in rows], lex)
    for rows in per:
        for c in sorted({r.col for r in rows}):
            rs = [r for r in rows if r.col == c and len(r.text) >= 25]
            if not rs: rs = [r for r in rows if r.col == c]
            L = collections.Counter(round(r.x0) for r in rs).most_common(1)[0][0]
            xs = sorted(r.x1 for r in rs); R = xs[min(len(xs) - 1, int(0.95 * len(xs)))]
            ys = sorted(b.y0 - a.y0 for a, b in zip(rs, rs[1:]) if 0 < b.y0 - a.y0 < 40)
            geo[(rows[0].page, c)] = (L, R, ys[len(ys) // 2] if ys else 0)
    # the right edge of the block a line stands in: the widest of the lines around it that are in
    # the same column and type size (an abstract or a quotation can be narrower than the body)
    edge = {}
    for rows in per:
        for c in sorted({r.col for r in rows}):
            rs = [r for r in rows if r.col == c]
            for k, r in enumerate(rs):
                edge[id(r)] = max(q.x1 for q in rs[max(0, k - 3):k + 4] if abs(q.size - r.size) <= 0.3)
    for rows in per:
        for r in rows:
            L, R, lead = geo[(r.page, r.col)]
            new = True
            if prev is not None:
                pR = edge[id(prev)]
                first = r.text.split(" ", 1)[0]
                cw = (prev.x1 - prev.x0) / max(len(prev.text), 1)
                early = pR - prev.x1 > (len(first) + 1) * cw + 2
                same = (prev.page, prev.col) == (r.page, r.col)
                style = abs(r.size - prev.size) > 0.6 or (r.flag & 2) != (prev.flag & 2)
                if same:
                    gap = lead and r.y0 - prev.y0 > 1.45 * lead
                    indent = r.x0 > prev.x0 + 3
                    new = early or style or gap or indent or r.y0 < prev.y0 - 2
                    if r.flag & 2 and prev.flag & 2 and not style and not gap and r.y0 > prev.y0 and len(cur[0]) < 200:
                        new = False                                  # a heading in bold over several centred lines
                else:
                    new = early or style or r.x0 > L + 3
            t = r.text.strip()
            head = len(t) < 80 and bool(REFS.match(fold(t)))              # the heading of the reference list stands alone
            if head or was_head or KEYWORDS.match(t): new = True
            was_head = head
            if new:
                cur = [r.text.strip(), r.size, bool(r.flag & 2), r.page]; out.append(cur)
            else:
                cur[0] = join(cur[0], r.text.strip(), lex, stats, breaks)
            prev = r
    return out

# ---------------------------------------------------------------- one PDF

def squeeze(s):
    return re.sub(r"[\W\d_]+", "", fold(s))

def clean_pdf(doc, lex, min_georgian, trace=None, title=""):
    """(paragraphs kept, stats, translator credit line or None). `trace`, a list, receives
    (reason, paragraph) for every paragraph left out (for checking by eye)."""
    stats = collections.Counter()
    per, body = document_rows(doc, stats)
    allrows = [r for rows in per for r in rows]
    text = "\n".join(r.text for r in allrows)
    ka, other = len(KAW.findall(text)), len(OTHERW.findall(text))
    stats["georgian share"] = round(ka / (ka + other), 3) if ka + other else 0
    stats["raw words"] = ka
    n = len(doc["pages"])
    def georgian(rows):
        t = " ".join(r.text for r in rows)
        return len(KAW.findall(t)) > len(OTHERW.findall(t))
    last = max([k for k in range(2, n) if georgian(per[k])], default=None)      # the last page in Georgian
    where = sorted({0, 1, n - 1, last if last is not None else 0} & set(range(n)))
    edge = [(rows[k - 1].text if k else "", r.text)             # with the footnotes of these pages
            for rows in (page_rows(k, doc["pages"][k])[0] for k in where) for k, r in enumerate(rows)]
    credit = next((t for before, t in edge
                   if (len(t) < 100 and TRANSLATOR.search(t) and not YEAR.search(t) and (not before or SENTENCE_END.search(before)))
                   or (len(t) < 60 and NAMED_TRANSLATOR.search(t) and not re.search(r"\d", t))), None)
    paras = paragraphs(per, doc["pages"], lex, stats)
    # the title of the record on the first two pages: what stands before it is not the article
    # (journal name, section, authors; in one file of the Constitutional Court journal the last
    # page of the article before)
    want, first = squeeze(title), 0
    if len(want) >= 12:
        for k, p in enumerate(paras):
            if p[3] > 1: break
            got = squeeze(p[0])
            if len(got) >= 12 and (got.startswith(want[:20]) or want.startswith(got)): first = k; break
    for t, size, bold, page in paras[:first]:
        stats["before the title"] += nwords(t)
        if trace is not None: trace.append(("before the title", t))
    paras = paras[first:]
    kept, started, refs = [], False, False
    half = sum(nwords(p[0]) for p in paras) * 0.3
    seen = 0
    def drop(why):
        stats[why] += w
        if trace is not None: trace.append((why, t))
    for t, size, bold, page in paras:
        t = respace(tidy(BRACKET_REF.sub("", t)), lex, stats); w = nwords(t); seen += w
        if not t: continue
        if "\ufffd" in t or BROKEN.search(t): drop("unreadable font"); continue
        if SPACED.search(t): drop("letter-spaced text"); continue
        if refs:
            if w >= 40 and is_georgian(t, min_georgian) and not REFLIKE.search(t): refs = False
            else: drop("reference list"); continue
        if seen > half and len(t) < 80 and REFS.match(fold(t)):
            refs = True; drop("reference list"); continue
        if KEYWORDS.match(t): drop("keywords"); continue
        if w < 40 and (CAPTION.match(t) or CONTACT.search(t)): drop("caption or address"); continue
        if not is_georgian(t, min_georgian): drop("not Georgian"); continue
        if not started:
            if w < 30: drop("front matter"); continue
            started = True
        kept.append(t)
    # after the last full paragraph: short lines that do not end a sentence (the authors' posts
    # and addresses at the end of the article, a signature, a stray caption)
    while kept and nwords(kept[-1]) < 30 and not SENTENCE_END.search(kept[-1]):
        stats["end matter"] += nwords(kept[-1])
        if trace is not None: trace.append(("end matter", kept[-1]))
        kept.pop()
    return kept, stats, credit

# ---------------------------------------------------------------- test of the hyphen rule

def join_test(lex, log, n=20000, seed=7):
    """Cut words that stand inside lines in two, as a line break would, and see what the rule
    does with them; and the same for hyphenated compounds inside lines."""
    rnd = random.Random(seed)
    words = sorted(w for w in lex.word.elements() if len(w) >= 6)
    comps = sorted(lex.hyph.elements())
    wrong_w = tested_w = 0
    for w in rnd.sample(words, min(n, len(words))):
        k = rnd.randint(2, len(w) - 2); tested_w += 1
        if not lex.joined(w[:k], w[k:], less="word"): wrong_w += 1
    wrong_c = tested_c = 0
    for a, b in rnd.sample(comps, min(n, len(comps))):
        tested_c += 1
        if lex.joined(a, b, less="hyph"): wrong_c += 1
    with open(log, "w", encoding="utf-8") as o:
        o.write(f"words inside lines (6 or more letters), cut at a random place: {tested_w} tested, "
                f"{wrong_w} wrongly written with a hyphen ({100 * wrong_w / max(tested_w, 1):.2f}%)\n")
        o.write(f"hyphenated compounds inside lines: {tested_c} tested, {wrong_c} wrongly written as one word "
                f"({100 * wrong_c / max(tested_c, 1):.2f}%)\n")
        o.write(f"distinct words {len(lex.word)}, word occurrences {sum(lex.word.values())}, "
                f"compound occurrences {sum(lex.hyph.values())}\n")
    return wrong_w, tested_w, wrong_c, tested_c

# ---------------------------------------------------------------- malformed words

BAD = re.compile(r"(.)\1\1\1|^.{36,}$")

def malformed(text):
    """(share of Georgian words that are over 35 letters long or repeat a letter four times,
    share of Georgian words that touch a Latin or Cyrillic letter without a space or hyphen)."""
    w = KAW.findall(text)
    if not w: return 0.0, 0.0
    mixed = len(re.findall(r"[ა-ჿ][A-Za-zА-Яа-я]|[A-Za-zА-Яа-я][ა-ჿ]", text))
    return sum(1 for x in w if BAD.search(x)) / len(w), mixed / len(w)

# ---------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("interim"); ap.add_argument("records"); ap.add_argument("out")
    ap.add_argument("--min-words", type=int, default=200); ap.add_argument("--min-georgian", type=float, default=0.9)
    a = ap.parse_args()
    head = None; recs = []
    for l in open(a.records, encoding="utf-8"):
        p = l.rstrip("\n").split("\t")
        if head is None: head = p; continue
        recs.append(dict(zip(head, p)))
    journals = list(dict.fromkeys(r["journal"] for r in recs))
    # every PDF of every IN record
    docs = {}
    for r in recs:
        if not r["verdict"].startswith("in"): continue
        j, i = r["journal"], r["id"]
        stem = f"{a.interim}/{j}/{i.replace('/', '_')}"
        files = [f for f in [stem + ".json"] + sorted(glob.glob(stem + "_[0-9].json")) if os.path.exists(f)]
        docs[(j, i)] = [(f, json.load(open(f, encoding="utf-8"))) for f in files]
    # pass 1: the words inside the lines of all articles
    lex = Lexicon()
    for key in sorted(docs):
        for f, d in docs[key]:
            per, _ = document_rows(d, collections.Counter())
            for rows in per:
                for r in rows: lex.add_row(r.text)
    os.makedirs(a.out, exist_ok=True)
    test = join_test(lex, f"{a.out}/join_test.log")
    # pass 2
    result = {}
    for r in recs:
        key = (r["journal"], r["id"])
        if key not in docs: continue
        best = None
        for f, d in docs[key]:
            if d["chars"] < 100 * max(len(d["pages"]), 1): cand = ([], collections.Counter(), None, d, f, "no text layer")
            else:
                kept, st, credit = clean_pdf(d, lex, a.min_georgian, title=r["title"])
                cand = (kept, st, credit, d, f, None)
            if best is None or nwords("\n".join(cand[0])) > nwords("\n".join(best[0])): best = cand
        result[key] = best
    # a paragraph printed in many articles of one journal
    common = {j: collections.Counter() for j in journals}
    for (j, i), b in result.items():
        if b: common[j].update({mask(p) for p in b[0]})
    summary = []
    for j in journals:
        os.makedirs(f"{a.out}/{j}", exist_ok=True)
        for f in glob.glob(f"{a.out}/{j}/*.txt"): os.remove(f)
        tot = collections.Counter(); removed = collections.Counter()
        jr = [r for r in recs if r["journal"] == j]
        for r in jr:
            if not r["verdict"].startswith("in"): tot[("licence table: " + r["verdict"], "articles")] += 1
        with open(f"{a.out}/{j}/clean_stats.tsv", "w", encoding="utf-8") as rep:
            rep.write("id\tyear\tstatus\tparas\twords\ttitle\tsection\tlicence\turl\tfile\tfont\tlegacy_font_chars\tgeorgian_share\t"
                      "old_letter_share\tsister_letter_share\told_alphabet_share\tlong_or_repeat_share\tmixed_script_share\tremoved_words\n")
            for r in jr:
                if not r["verdict"].startswith("in"): continue
                i = r["id"]; b = result.get((j, i))
                lic = r["verdict"][4:]
                if not b:
                    status, kept, st, d, f = "dropped: no full-text file", [], collections.Counter(), None, ""
                else:
                    kept, st, credit, d, f, err = b
                    kept = [p for p in kept if common[j][mask(p)] < 5 or (st.update({"repeated in the journal": nwords(p)}) and False)]
                    words = nwords("\n".join(kept))
                    if err: status = "dropped: " + err
                    elif credit: status = "dropped: translator credit"
                    elif st["georgian share"] < 0.3: status = "dropped: not a Georgian article"
                    elif words < a.min_words: status = f"dropped: under {a.min_words} Georgian words"
                    else: status = "kept"
                words = nwords("\n".join(kept))
                text = "\n\n".join(kept)
                title = tidy(r["title"])
                if status == "kept":
                    headline = [title] if is_georgian(title, a.min_georgian) and not (kept and kept[0].startswith(title)) else []
                    name = i.replace("/", "_")
                    open(f"{a.out}/{j}/{name}.txt", "w", encoding="utf-8").write("\n\n".join(headline + kept) + "\n")
                old, sister, alpha = extra_letter_share(text)
                bad, mixed = malformed(text)
                fonts = d["fonts"] if d else {}
                font = max(fonts, key=fonts.get) if fonts else ""
                legacy = sum(d["legacy"].values()) if d else 0
                rem = {k: v for k, v in sorted(st.items()) if k not in ("georgian share", "raw words", "hyphen joined", "hyphen kept", "space inside a word removed") and v}
                note = credit if b and credit and status.endswith("credit") else ""
                rep.write(f"{i}\t{r['year']}\t{status}\t{len(kept)}\t{words}\t{title}\t{r['section']}\t{lic}\t{r['url']}\t"
                          f"{os.path.basename(f)[:-5] if f else ''}\t{font}\t{legacy}\t{st['georgian share']}\t{old:.4f}\t{sister:.4f}\t"
                          f"{alpha:.4f}\t{bad:.5f}\t{mixed:.5f}\t{json.dumps(rem, ensure_ascii=False)}{'  credit: ' + tidy(note) if note else ''}\n")
                tot[(status, "articles")] += 1; tot[(status, "words")] += words
                if status == "kept":
                    for k, v in rem.items(): removed[k] += v
                    tot[("hyphen", "joined")] += st["hyphen joined"]; tot[("hyphen", "kept")] += st["hyphen kept"]
                    tot[("space", "removed")] += st["space inside a word removed"]
        summary.append((j, "records in the licence table", len(jr), ""))
        summary.append((j, "records with CC BY or CC BY-SA, not in a translation section", sum(1 for r in jr if r["verdict"].startswith("in")), ""))
        for (k, what), v in sorted(tot.items()):
            if what == "articles" and k.startswith("licence table"): summary.append((j, k, v, ""))
        for (k, what), v in sorted(tot.items()):
            if what == "articles" and not k.startswith("licence table"): summary.append((j, k, v, tot[(k, "words")]))
        for k, v in sorted(removed.items()): summary.append((j, "removed from kept articles: " + k, "", v))
        summary.append((j, "line-end hyphens in kept articles: word joined / hyphen kept", "", f"{tot[('hyphen', 'joined')]} / {tot[('hyphen', 'kept')]}"))
        summary.append((j, "spaces inside words removed in kept articles", "", tot[("space", "removed")]))
    with open(f"{a.out}/SUMMARY.tsv", "w", encoding="utf-8") as o:
        o.write("journal\tmeasure\tarticles\tgeorgian_words\n")
        for row in summary: o.write("\t".join(str(x) for x in row) + "\n")
        ka = sum(v for j, k, n, v in summary if k == "kept"); na = sum(n for j, k, n, v in summary if k == "kept")
        o.write(f"ALL\tkept\t{na}\t{ka}\n")
    print("kept", na, "articles,", ka, "Georgian words; hyphen test:", test)

if __name__ == "__main__":
    main()
