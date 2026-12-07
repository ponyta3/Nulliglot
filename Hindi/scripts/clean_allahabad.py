#!/usr/bin/env python3
"""Clean the OCR text of the Hindi Allahabad High Court orders.

  python clean_allahabad.py <raw_dir>/allahabad <out_dir>

Reads   <in>/orders.tsv (rows with hindi=1) and <in>/ocr/<year>/<file>.txt
Writes  <out_dir>/hc_<file>.txt (one paragraph per line, a blank line between paragraphs)
        <out_dir>/clean_stats.tsv

Rules
  - the case header (case number, parties, counsel: Latin script, which the Hindi-only
    OCR model turns into noise) is removed: on the first page everything before the first
    line with two Hindi function words is dropped
  - lines are joined into paragraphs; a new paragraph starts at a numbered point
    ("3.", "(क)", "(ii)") or after a line that ends a sentence and is short
  - page numbers, the order date and place line and signature lines are dropped
  - a paragraph is kept when at least 90% of its words are Devanagari and it reads as Hindi
    (textutil.is_hindi); a paragraph with more than 3% of impossible letter sequences
    is dropped as an OCR failure
  - an order is kept when it has at least 100 Hindi words and 25% function words
"""
import csv
import os
import re
import sys
from collections import Counter

from textutil import DEVW, HINDI_WORDS, badshape_share, hindi_share, is_hindi, nwords, tidy

POINT = re.compile(r"^\s*(?:\(?[0-9०-९]{1,3}[.)]|\([^\s()]{1,4}\))\s*")       # 3.  12)  (क)  (ii)
PAGENO = re.compile(r"^[\s\-–—|.]*[0-9०-९]{1,3}[\s\-–—|.]*$")
TAIL = re.compile(r"^\s*(?:आदेश\s+(?:दिनांक|तिथि)|दिनांक\s*[:ः-]|Order Date|Digitally signed)", re.I)
END = re.compile(r"[।.?!:\"”’)]\s*$")
MAX_BAD = 0.03


def fwords(line):
    return sum(1 for w in DEVW.findall(line) if w in HINDI_WORDS)


def paragraphs(text):
    """OCR pages -> list of paragraphs."""
    pages = text.split("\f")
    lines = []
    for k, page in enumerate(pages):
        pl = [l.strip() for l in page.split("\n")]
        if k == 0:                                   # header of the order
            start = next((i for i, l in enumerate(pl) if fwords(l) >= 2), len(pl))
            pl = pl[start:]
        width = max((len(l) for l in pl), default=0)
        for l in pl:
            if not l:
                lines.append(("", 0)); continue
            if PAGENO.match(l) or TAIL.match(l):
                continue
            lines.append((l, width))
    pars, cur, prev_short = [], [], False
    for l, width in lines:
        if not l:
            if cur and prev_short:
                pars.append(" ".join(cur)); cur = []
            continue
        if cur and (POINT.match(l) or prev_short):
            pars.append(" ".join(cur)); cur = []
        cur.append(l)
        prev_short = bool(END.search(l)) and len(l) < 0.75 * width
    if cur:
        pars.append(" ".join(cur))
    return [tidy(re.sub(r"^[\s.)\]|]+", "", POINT.sub("", p, count=1))) for p in pars]   # also a point whose number was not read


def main():
    src, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    for f in os.listdir(out):
        if f.startswith("hc_") and f.endswith(".txt"):
            os.remove(os.path.join(out, f))
    tot = Counter()
    with open(f"{src}/orders.tsv", encoding="utf-8") as f, \
            open(f"{out}/clean_stats.tsv", "w", encoding="utf-8") as rep:
        rep.write("id\tstatus\tyear\tbench\tjudge\tdate\tpages\tparas\twords\tfunction_word_share\t"
                  "words_dropped_not_hindi\twords_dropped_ocr\n")
        for r in csv.DictReader(f, delimiter="\t"):
            if r["hindi"] != "1":
                continue
            path = f"{src}/ocr/{r['year']}/{r['file'][:-4]}.txt"
            if not os.path.exists(path):
                tot["not read yet"] += 1; continue
            keep, d_lang, d_ocr = [], 0, 0
            for p in paragraphs(open(path, encoding="utf-8").read()):
                n = nwords(p)
                if n == 0:
                    continue
                if not is_hindi(p):
                    d_lang += n
                elif badshape_share(p) > MAX_BAD:
                    d_ocr += n
                else:
                    keep.append(p)
            text = "\n\n".join(keep)
            words, share = nwords(text), hindi_share(text)
            if words < 100:
                status = "dropped: under 100 Hindi words"
            elif share < 0.25:
                status = "dropped: not Hindi prose (function words)"
            else:
                status = "kept"
                fid = "hc_" + r["file"][:-4]
                with open(f"{out}/{fid}.txt", "w", encoding="utf-8") as o:
                    o.write(text + "\n")
            tot[status] += 1; tot["words " + status] += words
            tot["words dropped: paragraph not Hindi"] += d_lang; tot["words dropped: OCR failure"] += d_ocr
            rep.write(f"hc_{r['file'][:-4]}\t{status}\t{r['year']}\t{r['bench']}\t{r['judge']}\t"
                      f"{str(r['decision_date'])[:10]}\t{r['pages']}\t{len(keep)}\t{words}\t{share:.3f}\t{d_lang}\t{d_ocr}\n")
    for k, v in sorted(tot.items()):
        print(f"{k}\t{v}")


if __name__ == "__main__":
    main()
