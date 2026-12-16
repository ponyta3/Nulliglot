"""Count the words of the cleaned text, by source, with the project's one rule.

A word is a run of Telugu letters (textutil.nwords). Spaces-separated counts are given beside it
for comparison only: they also count digits, punctuation and Latin pieces, and the OCR assemble
step (ocr_assemble.py) reported its numbers that way.

usage: python3 scripts/count_words.py [clean_dir] [out_tsv]
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from textutil import nwords

clean = sys.argv[1] if len(sys.argv) > 1 else "data/clean"
out = sys.argv[2] if len(sys.argv) > 2 else None
rows = []
for src in sorted(os.listdir(clean)):
    p = os.path.join(clean, src)
    if not os.path.isdir(p):
        continue
    files = te = ws = 0
    for root, _, names in os.walk(p):
        for n in names:
            if n.endswith(".txt"):
                t = open(os.path.join(root, n), encoding="utf-8").read()
                files += 1; te += nwords(t); ws += len(t.split())
    rows.append((src, files, te, ws))
rows.sort(key=lambda r: -r[2])
tot = ("total", sum(r[1] for r in rows), sum(r[2] for r in rows), sum(r[3] for r in rows))
lines = ["source\tfiles\ttelugu_words\tspace_separated_tokens"] + ["\t".join(map(str, r)) for r in rows + [tot]]
print("\n".join(lines))
if out:
    open(out, "w", encoding="utf-8").write("\n".join(lines) + "\n")
