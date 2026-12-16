"""Which books of the public-domain pool enter the corpus, and which of their pages.

    python pool_select.py <pd_prose_candidates.tsv> <pool_overlap.tsv> <left_out_by_hand.tsv>
                          <books root> <out_dir>

Decided 5 December 2026. A book enters when
  - its status is PD-confident (every named person matched exactly, died 1965 or earlier), or
  - its status is PD-probable and the name was matched as a spelling variant of a known
    author (match confidence high or medium), or it was printed before 1900.
  PD-probable books matched only by a one-letter fuzzy match (low), or not matched and
  printed in 1900 or later, stay out.
Books named in <left_out_by_hand.tsv> (identifier, reason) stay out.
Pages already in the corpus: <pool_overlap.tsv> (from wsun_list.py) names the pool books that
are also Wikisource books, with the pages proofread there; that text is in the corpus from
Wikisource. Where our PDF has the same number of pages as the Wikisource file, these pages
are left out page by page. Where the page counts differ the page numbers cannot be trusted:
the book stays out when a tenth or more of its pages are proofread, and stays whole otherwise.
<books root> holds <set>/lines/books.tsv of the reading run (actual page counts).
Writes <out_dir>/books_in_corpus.tsv (identifier, decision, reason, pages left out) and
<out_dir>/pool_pages_wanted.tsv (identifier, page) for ocr_assemble.py --pages-wanted.
"""
import csv, glob, sys

def main():
    cand, overlap, hand, root, out = sys.argv[1:6]
    pages = {}
    for f in glob.glob(f"{root}/*/lines/books.tsv"):
        for l in open(f, encoding="utf-8"):
            p = l.split("\t")
            if len(p) > 1 and p[1].isdigit(): pages[p[0]] = int(p[1])
    byhand = {r["identifier"]: r["reason"] for r in csv.DictReader(open(hand, encoding="utf-8"), delimiter="\t")}
    over = {r["pool_identifier"]: r for r in csv.DictReader(open(overlap, encoding="utf-8"), delimiter="\t")}
    n = {"in": 0, "out": 0}
    with open(f"{out}/books_in_corpus.tsv", "w", encoding="utf-8") as rep, open(f"{out}/pool_pages_wanted.tsv", "w", encoding="utf-8") as pw:
        rep.write("identifier\tdecision\treason\tpages_left_out\n"); pw.write("identifier\tpage\n")
        for r in csv.DictReader(open(cand, encoding="utf-8"), delimiter="\t"):
            b = r["identifier"]; conf = r["match_confidence"]; left = 0
            if b in byhand: dec, why = "out", byhand[b]
            elif b not in pages: dec, why = "out", "not read"
            elif r["status"] == "PD-confident": dec, why = "in", "PD-confident"
            elif r["status"] == "PD-probable" and conf in ("high", "medium"): dec, why = "in", f"PD-probable, name match {conf}"
            elif r["status"] == "PD-probable" and r["era"] == "pre-1900": dec, why = "in", "PD-probable, printed before 1900"
            else: dec, why = "out", f"{r['status']}, name match {conf}, printed 1900 or later"
            if dec == "in" and b in over:
                done = {int(x) for x in over[b]["proofread_pages"].split(",") if x.strip().isdigit()}
                if done and pages[b] == int(over[b]["file_pages"]):
                    left = len(done); why += "; proofread Wikisource pages left out"
                    for p in range(1, pages[b] + 1):
                        if p not in done: pw.write(f"{b}\t{p}\n")
                    if left >= pages[b]: dec, why = "out", "every page is proofread at Wikisource"
                elif done and len(done) >= 0.1 * int(over[b]["file_pages"]):
                    dec, why = "out", "Wikisource book with proofread pages, page counts differ"
            n[dec] += 1; rep.write(f"{b}\t{dec}\t{why}\t{left}\n")
    print(n)

if __name__ == "__main__":
    main()
