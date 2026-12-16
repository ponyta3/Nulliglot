"""Yield of the OCR sample run: how many words are kept under each rule for keeping a line.

    python sample_yield.py <dir of *.lines.tsv from ocr_books.py> <sample_books.tsv>

Rules, each on lines where both readers wrote something:
  exact     the two readings are the same string
  loose     the same after removing spaces next to punctuation
  nospace   the same after removing all spaces (upper bound for any spacing rule)
Also: exact with both confidences at least 0.8, and words in exact lines that are less than
half Telugu letters. Words are counted in reader A's text. Prints one row per book, then
one row per print era and for all books.
"""
import csv, glob, os, re, sys, collections
csv.field_size_limit(10**9)
base, meta = sys.argv[1], sys.argv[2]
era = {r["identifier"]: r for r in csv.DictReader(open(meta, encoding="utf-8"), delimiter="\t")}
def loose(t):
    return re.sub(r"(?<=[^ఀ-౿0-9A-Za-z ]) +| +(?=[^ఀ-౿0-9A-Za-z ])", "", t)
TEL = re.compile(r"[ఀ-౿]")
tot = collections.defaultdict(lambda: collections.Counter()); rows = []
for f in sorted(glob.glob(base + "/*.lines.tsv")):
    b = os.path.basename(f)[:-10]; c = collections.Counter()
    for r in csv.reader(open(f, encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE):
        if r[0] == "page": continue
        x, y = r[8], r[9]; w = len(x.split()); c["lines"] += 1; c["w"] += w
        if not x or not y: c["empty"] += 1; continue
        if x == y: c["exact"] += w; c["exact_l"] += 1
        if loose(x) == loose(y): c["loose"] += w
        if x.replace(" ", "") == y.replace(" ", ""): c["nosp"] += w
        if x == y and min(float(r[6]), float(r[7])) >= 0.8: c["exact80"] += w
        if x == y and len(TEL.findall(x)) < 0.5 * len(x.replace(" ", "")): c["nontel"] += w
    e = era[b]; rows.append((e["era"], e["year"], b, int(e["pages"]), int(e["est_raw_words"]), c))
    for k in (e["era"], "ALL"):
        tot[k].update(c); tot[k]["books"] += 1; tot[k]["pages"] += int(e["pages"]); tot[k]["est"] += int(e["est_raw_words"])
print("era\tyear\tbook\tpages\twords_read\texact%\tloose%\tnospace%\texact_w/page")
for e, y, b, p, est, c in sorted(rows):
    print(f"{e}\t{y}\t{b[-12:]}\t{p}\t{c['w']}\t{100*c['exact']/max(1,c['w']):.0f}\t{100*c['loose']/max(1,c['w']):.0f}\t{100*c['nosp']/max(1,c['w']):.0f}\t{c['exact']/p:.0f}")
print()
print("era\tbooks\tpages\test_words\twords_read\texact\tloose\tnospace\texact%\tloose%\tnospace%\texact>=0.8%\tloose_w/page\tnon-telugu in exact")
for k, c in sorted(tot.items()):
    print(f"{k}\t{c['books']}\t{c['pages']}\t{c['est']}\t{c['w']}\t{c['exact']}\t{c['loose']}\t{c['nosp']}\t{100*c['exact']/c['w']:.1f}\t{100*c['loose']/c['w']:.1f}\t{100*c['nosp']/c['w']:.1f}\t{100*c['exact80']/c['w']:.1f}\t{c['loose']/c['pages']:.0f}\t{c['nontel']}")
