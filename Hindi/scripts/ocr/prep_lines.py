"""Decide once which line images are used for OCR training, and fix the output alphabets.

    python prep_lines.py <data/ocr/lines> <out_dir>

For every file <data/ocr/lines>/wikisource/<book>.parquet (written by make_lines.py), writes
<out_dir>/wikisource__<book>.parquet.npy with one number per row: 0 not used, 1 training, 2 validation.
  A line is used when make_lines.py accepted it and its text is Hindi only. Books chosen by
  ocr_common.is_val_book (about one in twenty) are validation, all others training.
  The test lines are cut from the Parliament scans, which are not in this set, so nothing has to be
  held back for them.
Alphabets, from the training lines: chars.txt (single characters seen 50 times or more) and
aksharas.txt (written syllables seen 50 times or more); one unit per line, then a tab and its
count. A space is written as the word <space>. A training line with a rarer unit keeps its
place in the files but is skipped by a reader that cannot write it.
Run it on the machine that trains: the split into written syllables depends on the version of the
regex package.
"""
import collections, glob, os, sys
import numpy as np
import pyarrow.parquet as pq
from ocr_common import hindi_only, is_val_book, norm_label, units

src, out = sys.argv[1:3]
MIN = 50
os.makedirs(out, exist_ok=True)
rep = open(f"{out}/prep.txt", "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); rep.write(s + "\n"); rep.flush()

cnt = {"char": collections.Counter(), "akshara": collections.Counter()}
c = collections.Counter(); val_books = []
for f in sorted(glob.glob(f"{src}/wikisource/*.parquet")):
    st = []; book = os.path.basename(f)[:-8]; val = is_val_book(book); n = 0
    for r in pq.ParquetFile(f).read(columns=["text", "accepted"]).to_pylist():
        t = norm_label(r["text"]); s = 0
        if r["accepted"] and hindi_only(t):
            s = 2 if val else 1; n += 1
            if s == 1:
                for k in cnt: cnt[k].update(units(t, k))
        st.append(s); c[("lines not used", "training lines", "validation lines")[s]] += 1
    np.save(f"{out}/wikisource__{book}.parquet.npy", np.asarray(st, dtype=np.uint8))
    if n: c["validation books" if val else "training books"] += 1
    if n and val: val_books.append(book)
for k, v in sorted(c.items()): say(k, v)
say("validation books:", " ".join(val_books))
for k, name in (("char", "chars.txt"), ("akshara", "aksharas.txt")):
    keep = [(u, v) for u, v in cnt[k].most_common() if v >= MIN]
    with open(f"{out}/{name}", "w", encoding="utf-8") as o:
        for u, v in keep: o.write(f"{'<space>' if u == ' ' else u}\t{v}\n")
    tot = sum(cnt[k].values())
    say(f"{k}: {len(cnt[k])} distinct, {len(keep)} kept, covering {100 * sum(v for _, v in keep) / tot:.3f}% of all units")
say("characters kept:", "".join(u for u, v in cnt["char"].most_common() if v >= MIN))
say("characters dropped:", [(u, hex(ord(u)), v) for u, v in cnt["char"].most_common() if v < MIN][:80])
