"""Clean books converted from old-font PDFs: converted pages to plain text, one file per book.

    python clean_oldfont_books.py <interim_dir> <out_dir> --books <books.tsv> [--lexicon DIR ...]
                                  [--min-telugu 0.8] [--max-malformed 1.0] [--max-verse 50]

<interim_dir> is written by font_conversion/convert_all.py: one folder per book with one
pNNNN.json per page. <books.tsv> has a header with the columns "identifier" (the folder name)
and "use"; only books with use = yes are written as text. Every book that has text is cleaned
and counted in clean_stats.tsv, whatever its "use".

The reading order, the paragraphs and the rule for words broken at line ends are those of
clean_ammanudi.py and are imported from it (see the top of that file): columns are rebuilt
from the word positions; lines are joined into paragraphs; the last word of a full line and
the first word of the next are written as one word when the word counts say so. The counts
come from the inside of the lines of these books and from the --lexicon folders.

One letter form is put right first: some Anu 6 books set "మీ" as the glyphs of "వి" and "ూ",
which the converter writes as "విూ"; that sequence does not occur in Telugu and is written "మీ".

Lines left out
  - ornaments, page numbers, short lines in the top or bottom margin (running title);
  - lines in a font the converter could not read;
  - small print: lines under 9.5 points, or under 0.85 of the book's body size when that is
    smaller (footnotes, captions);
  - headings: lines at 1.4 times the body size of the book or larger. A heading starts a new
    chapter;
  - contents and index pages: any page with 8 or more lines that end in a page number or are
    a bare number, when these are at least 40% of its lines;
  - table rows;
  - a line of 10 or more characters that occurs on 5 or more pages of one book (running
    titles), and a line of 20 or more characters that occurs in 4 or more books.

Paragraphs left out
  - chapters with a translation credit (a short line with "అనువాదం :", "<language> మూలం" ...);
  - paragraphs of 8 or more words of which at least half of the five-word sequences occur in
    3 or more books (a publisher's standing foreword, the same text in several volumes);
  - paragraphs that are not mostly Telugu (--min-telugu);
  - paragraphs under 60 words with a phone number, postal code, e-mail or web address, or
    the words for phone, "copies from", "price :", "pages :" (imprint page, addresses);
  - Sanskrit verses in Telugu script (textutil.is_sanskrit);
  - paragraphs in which more than 10% of the words (and at least 2) have a letter sequence
    that cannot occur in Telugu (textutil.BADSHAPE): text the font converter got wrong;
  - blocks under 6 Telugu words that do not stand in running text (titles, names, captions).

Books left out (counted, not written)
  - use is not yes in <books.tsv>;
  - no text layer (page images only), or unreadable font: more than half of the lines with
    letters are in a font the converter cannot read, or fewer than 500 words are left. These
    need the scan route;
  - malformed: more than --max-malformed % of the kept words have an impossible letter
    sequence. Measured on Ammanudi: 0.02% for the Anu 6 font family, 2.11% for Anu 7 (left
    out there);
  - verse: more than --max-verse % of the kept words stand in blocks made of short lines
    (lines that stop before the right edge and do not end a sentence).

Writes <out_dir>/<identifier>.txt (paragraphs separated by an empty line),
<out_dir>/clean_stats.tsv and <out_dir>/join_test.log.
"""
import argparse, collections, csv, glob, os, random, re
import clean_ammanudi as ca
from textutil import BADSHAPE, TEW, is_sanskrit, is_telugu, nwords

ENDNUM = re.compile(r"(?:\s|\.{2,}|…)\s*[\d౦-౯]{1,3}\W*$")
SMALL = 9.5

def read_book(folder):
    """Pages of a book in reading order, each line marked (as clean_ammanudi.read_issue), with the limit for
    small print set from the book's own body size."""
    pages, skipped = ca.read_issue(folder)
    c = collections.Counter()
    for L in pages:
        for l in L:
            l["text"] = l["text"].replace("విూ", "మీ")
            if l["kind"] in ("text", "small print"): c[round(l["size"])] += len(l["text"])
    limit = min(SMALL, 0.85 * c.most_common(1)[0][0]) if c else SMALL
    for L in pages:
        for l in L:
            if l["kind"] in ("text", "small print"): l["kind"] = "small print" if l["size"] < limit else "text"
    return pages, skipped

def mark_lists(pages):
    """Contents and index pages anywhere in the book. Called before clean_ammanudi.mark."""
    for L in pages:
        T = [l for l in L if l["kind"] == "text"]
        n = sum(1 for l in T if ENDNUM.search(l["text"])) + (L[0]["nums"] if L else 0)
        if n >= 8 and n >= 0.4 * (len(T) + (L[0]["nums"] if L else 0)):
            for l in T: l["kind"] = "contents or index page"

def verse_words(block):
    """Words of a block that is made of short lines (more line breaks kept than joined)."""
    kept = sum(1 for sep, _ in block["lines"][1:] if sep == "\n"); joined = len(block["lines"]) - 1 - kept
    return block["words"] if kept >= 2 and kept > joined else 0

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("interim"); ap.add_argument("out"); ap.add_argument("--books", required=True)
    ap.add_argument("--lexicon", nargs="*", default=[]); ap.add_argument("--min-telugu", type=float, default=0.8)
    ap.add_argument("--max-malformed", type=float, default=1.0); ap.add_argument("--max-verse", type=float, default=50.0)
    ap.add_argument("--show-malformed", help="print the most frequent malformed words of this book")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    use = {r["identifier"]: r["use"].strip().lower() == "yes" for r in csv.DictReader(open(a.books, encoding="utf-8"), delimiter="\t")}
    names = sorted(d for d in os.listdir(a.interim) if os.path.isdir(f"{a.interim}/{d}"))
    books = {}; margins = {}
    for n in names: books[n], margins[n] = read_book(f"{a.interim}/{n}")

    across = collections.Counter(); repeated = {}
    for n, pages in books.items():
        seen = set(); inside = collections.Counter()
        for L in pages:
            ks = {ca.key(l["text"]) for l in L if l["kind"] == "text"}
            seen |= ks; inside.update(ks)
        across.update(k for k in seen if len(k) >= 20)
        repeated[n] = {k for k, v in inside.items() if v >= 5 and len(k) >= 10}
    often = {k for k, v in across.items() if v >= 4}

    parts = {}
    for n, pages in books.items():
        mark_lists(pages)
        body = ca.body_size(pages)
        ca.mark(pages, body, often | repeated[n])
        parts[n] = ca.blocks(pages) if body else ([], set())

    # counts for the line-end rule: inside of the books' lines, then the lexicon folders; and its test
    rng = random.Random(1); need = set(); inside = []
    for n in names:
        for b in parts[n][0]:
            for _, A, B, _ in ca.candidates(b): need.add((A, B))
        inside += list(ca.tokens_inside(books[n]))
    pos, neg = [], []
    picks = list(range(len(inside))); rng.shuffle(picks)
    for r in picks:
        if len(pos) >= 20000 and len(neg) >= 20000: break
        run = inside[r]; i = rng.randrange(len(run)); c = ca.core(run[i])
        if c and len(pos) < 20000:
            ak = ca.AKSHARA.findall(c)
            if len(ak) >= 2 and rng.random() < len(ak) / 10:
                j = rng.randrange(1, len(ak)); A, B = "".join(ak[:j]), "".join(ak[j:])
                if ca.STARTS_TE.match(B): pos.append((A, B)); need.add((A, B))
        if c and i + 1 < len(run) and len(neg) < 20000:
            B = ca.core(run[i + 1])
            if B and ca.ENDS_TE.search(run[i]) and ca.STARTS_TE.match(run[i + 1]): neg.append((c, B)); need.add((c, B))
    files = [f for d in a.lexicon for f in sorted(glob.glob(f"{d}/**/*.txt", recursive=True))
             if not os.path.abspath(f).startswith(os.path.abspath(a.out) + os.sep)]
    ref = []
    for f in rng.sample(files, min(len(files), 2000)):
        lines = [l.split() for l in open(f, encoding="utf-8").read().split("\n")[:400]]; lines = [l for l in lines if len(l) > 3]
        for l in rng.sample(lines, min(len(lines), 10)):
            i = rng.randrange(len(l) - 1); A, B = ca.core(l[i]), ca.core(l[i + 1])
            if A and B and ca.ENDS_TE.search(l[i]) and ca.STARTS_TE.match(l[i + 1]): ref.append((A, B)); need.add((A, B))
    uni = collections.Counter(); bi = collections.Counter()
    for run in inside: ca.count_run(run, uni, bi, need)
    own = sum(uni.values())
    for f in files:
        for line in open(f, encoding="utf-8"):
            ca.count_run(line.split(), uni, bi, need)
    print(f"word counts: {own} words inside the books' lines, {sum(uni.values()) - own} words from {len(a.lexicon)} lexicon folders, {len(uni)} different words")
    hit = sum(ca.joined(A, B, uni, bi, dj=1) for A, B in pos) / max(1, len(pos))
    inline = sum(ca.joined(A, B, uni, bi, da=1, db=1, dab=1) for A, B in neg) / max(1, len(neg))
    false = sum(ca.joined(A, B, uni, bi, da=1, db=1, dab=1) for A, B in ref) / max(1, len(ref)) if ref else inline

    tot = collections.Counter(); per = {}; counts = {}; where = collections.Counter()
    for n in names:
        counts[n] = c = collections.Counter(); own5 = set()
        for b in parts[n][0]:
            b["text"] = ca.resolve(b, uni, bi, c); b["words"] = nwords(b["text"]); b["sh"] = ca.shingles(b["text"]); own5 |= b["sh"]
        where.update(own5)

    for n in names:
        bl, credit = parts[n]; c = counts[n]; texts = []
        for k, v in margins[n].items(): c["lines: " + k] += v
        for L in books[n]:
            for l in L: c["lines: " + l["kind"]] += 1
        for b in bl:
            w = TEW.findall(b["text"]); bad = sum(1 for x in w if BADSHAPE.search(x)); b["bad"] = bad
            c["malformed words before"] += bad; c["words before"] += len(w)
            if b["art"] in credit: b["why"] = "translated chapter"
            elif b["words"] >= 8 and 2 * sum(1 for s in b["sh"] if where[s] >= 3) >= len(b["sh"]): b["why"] = "printed in several books"
            elif not is_telugu(b["text"], a.min_telugu): b["why"] = "not Telugu"
            elif b["words"] < 60 and ca.CONTACT.search(b["text"]): b["why"] = "address, price or notice"
            elif is_sanskrit(b["text"]): b["why"] = "Sanskrit"
            elif bad >= 2 and bad > 0.10 * len(w): b["why"] = "malformed"
            else: b["why"] = "" if b["words"] >= 6 else "?"
        change = True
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
            else:
                texts.append(b["text"]); c["words kept"] += b["words"]; c["malformed words kept"] += b["bad"]
                c["paragraphs kept"] += 1; c["verse words kept"] += verse_words(b)
        c["chapters with a translation credit"] = len(credit)
        fams = collections.Counter(l["fam"] for L in books[n] for l in L)
        bad_share = 100 * c["malformed words kept"] / max(1, c["words kept"]); verse = 100 * c["verse words kept"] / max(1, c["words kept"])
        unread = c["lines: unknown font"] / max(1, c["lines: unknown font"] + c["lines: text"] + c["lines: heading"] + c["lines: small print"])
        if not c["words before"] and not c["lines: unknown font"]: status = "dropped: no text layer"
        elif unread > 0.5 or c["words kept"] < 500: status = "dropped: unreadable font"
        elif not use.get(n, False): status = "dropped: not for use (books.tsv)"
        elif bad_share > a.max_malformed: status = "dropped: malformed"
        elif verse > a.max_verse: status = "dropped: verse"
        else:
            status = "kept"
            open(f"{a.out}/{n}.txt", "w", encoding="utf-8").write("\n\n".join(texts) + "\n")
        if a.show_malformed == n:
            bw = collections.Counter(x for b in bl if not b["why"] for x in TEW.findall(b["text"]) if BADSHAPE.search(x))
            print("malformed words in", n, bw.most_common(40))
        per[n] = (status, fams.most_common(1)[0][0] if fams else "", len(books[n]), bad_share, verse, c)
        tot["books " + status] += 1; tot["words in books " + status] += c["words kept"]
        for k, v in c.items(): tot[f"[all books] {k}"] += v
    cols = sorted({k for v in per.values() for k in v[5]})
    with open(f"{a.out}/clean_stats.tsv", "w", encoding="utf-8") as rep:
        rep.write("book\tstatus\tfont\tpages\tmalformed_%_of_kept\tverse_%_of_kept\t" + "\t".join(k.replace(" ", "_").replace(":", "") for k in cols) + "\n")
        for n in names:
            s, fam, pg, bs, vs, c = per[n]
            rep.write(f"{n}\t{s}\t{fam}\t{pg}\t{bs:.2f}\t{vs:.1f}\t" + "\t".join(str(c[k]) for k in cols) + "\n")
    for k, v in sorted(tot.items()): print(k, v)

    T = lambda k: tot["[all books] " + k]
    cand = T("line breaks inside paragraphs, word on both sides"); done = T("line breaks joined into one word")
    rate = done / max(1, cand); split = min(1.0, max(0.0, (rate - false) / max(1e-9, hit - false)))
    words = max(1, T("words before"))
    rep = (f"line-end rule, tested on {len(pos)} words from inside the books' lines cut in two, on {len(ref)} pairs of\n"
           f"neighbouring words from the lexicon text and on {len(neg)} pairs from inside the books' lines:\n"
           f"  cut words joined again: {100 * hit:.1f}%\n  separate words wrongly joined (lexicon text): {100 * false:.2f}%\n"
           f"  neighbouring words inside the books' lines that the rule would join: {100 * inline:.2f}%\n"
           f"line breaks inside paragraphs with a word on both sides (no hyphen): {cand}; joined: {done} ({100 * rate:.1f}%)\n"
           f"line-end hyphens removed: {T('line-end hyphens: removed')}; kept: {T('line-end hyphens: kept')}\n"
           f"estimated share of these line breaks that cut a word: {100 * split:.1f}%\n"
           f"estimated words left broken in two: {cand * split * (1 - hit):.0f} = {100 * cand * split * (1 - hit) / words:.2f} per 100 words\n"
           f"estimated wrong joins: {cand * (1 - split) * false:.0f} = {100 * cand * (1 - split) * false / words:.2f} per 100 words\n")
    print(rep); open(f"{a.out}/join_test.log", "w", encoding="utf-8").write(rep)

if __name__ == "__main__":
    main()
