"""Decide once which line images are used for OCR training, and fix the output alphabets.

    python prep_lines.py <data/ocr/hf> <tewikisource dump> <bench.json> <out_dir>

For every parquet file of the two training sets, writes <out_dir>/<set>__<file>.npy with one
number per row: 0 not used, 1 training, 2 validation.
  Wikisource line crops: used when the line was accepted by the makers of the set (the scan and
    the proofread text match), is Telugu-only, is not on a page of the human-checked test set,
    and is not from one of the 47 benchmark books (half or more of its three-word sequences
    occur in such a book). Books chosen by ocr_common.is_val_book are validation.
  Rendered lines: used when marked Telugu, Telugu-only, all glyphs present, not benchmark text.
    Training only.
Alphabets, from the training lines: chars.txt (single characters seen 50 times or more) and
aksharas.txt (written syllables seen 50 times or more); one unit per line, then a tab and its
count. A space is written as the word <space>. A training line with a rarer unit keeps its
place in the files but is skipped by a reader that cannot write it.
"""
import collections, glob, json, os, re, sys
import numpy as np
import pyarrow.parquet as pq
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import wikitext
from ocr_common import is_val_book, norm_label, shingles, telugu_only, units

hf, dump, benchf, out = sys.argv[1:5]
MIN = 50
os.makedirs(out, exist_ok=True)
rep = open(f"{out}/prep.txt", "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); rep.write(s + "\n"); rep.flush()

bench = json.load(open(benchf, encoding="utf-8"))
names = {re.sub(r"\s+", " ", b["index"].replace("_", " ")).strip() for b in bench.values()}
held = set(); found = set()
for pid, title, ns, text, red in wikitext.dump_pages(dump):
    if ns != 104: continue
    idx = re.sub(r"\s+", " ", title.split(":", 1)[1].rpartition("/")[0].replace("_", " ")).strip()
    if idx in names: found.add(idx); held.update(shingles(norm_label(text)))
assert found == names, names - found
def benchmark_text(t):
    sh = shingles(t); return bool(sh) and sum(x in held for x in sh) >= 0.5 * len(sh)

def files(name): return sorted(glob.glob(f"{hf}/{name}/**/*.parquet", recursive=True))
def save(name, f, st):
    np.save(f"{out}/{name}__{os.path.relpath(f, f'{hf}/{name}').replace(os.sep, '__')}.npy", np.asarray(st, dtype=np.uint8))

test_pages = set()
for f in files("telugu-line-ocr-bench"):
    test_pages.update(r["slug"] for r in pq.ParquetFile(f).read(columns=["slug"]).to_pylist())

cnt = {"char": collections.Counter(), "akshara": collections.Counter()}
c = collections.Counter(); books = collections.Counter()
for f in files("telugu-wikisource-text-images"):
    st = []
    for r in pq.ParquetFile(f).read(columns=["text", "accepted", "source_file", "slug"]).to_pylist():
        t = norm_label(r["text"]); s = 0
        if r["accepted"] and telugu_only(t) and r["slug"] not in test_pages and not benchmark_text(t):
            s = 2 if is_val_book(r["source_file"]) else 1
            books[(s, r["source_file"])] += 1
            if s == 1:
                for k in cnt: cnt[k].update(units(t, k))
        st.append(s); c[f"wikisource {('not used', 'training', 'validation')[s]}"] += 1
    save("telugu-wikisource-text-images", f, st)
say("wikisource books: training", sum(1 for s, _ in books if s == 1), "validation", sum(1 for s, _ in books if s == 2),
    [b for s, b in books if s == 2])
for f in files("telugu-synthetic-line-images"):
    st = []
    val = "validation" in os.path.relpath(f, hf)
    for r in pq.ParquetFile(f).read(columns=["language", "text", "glyph_ok"]).to_pylist():
        t = norm_label(r["text"])
        s = int(not val and r["language"] == "telugu" and bool(r["glyph_ok"]) and telugu_only(t) and not benchmark_text(t))
        if s:
            for k in cnt: cnt[k].update(units(t, k))
        st.append(s); c[f"rendered {('not used', 'training')[s]}"] += 1
    save("telugu-synthetic-line-images", f, st)
for k, v in sorted(c.items()): say(k, v)
for k, name in (("char", "chars.txt"), ("akshara", "aksharas.txt")):
    keep = [(u, v) for u, v in cnt[k].most_common() if v >= MIN]
    with open(f"{out}/{name}", "w", encoding="utf-8") as o:
        for u, v in keep: o.write(f"{'<space>' if u == ' ' else u}\t{v}\n")
    tot = sum(cnt[k].values())
    say(f"{k}: {len(cnt[k])} distinct, {len(keep)} kept, covering {100 * sum(v for _, v in keep) / tot:.3f}% of all units")
say("characters kept:", "".join(u for u, v in cnt["char"].most_common() if v >= MIN))
say("characters dropped:", [(u, hex(ord(u)), v) for u, v in cnt["char"].most_common() if v < MIN][:80])
