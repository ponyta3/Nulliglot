"""Turn the hand-checked Parliament lines into the test file the training script reads.

    python build_test_set.py <candidates.parquet> <test_lines_checked.tsv> <out_dir>

<candidates.parquet> is written by sample_parliament_lines.py; the tsv is saved from its check.html by the
person who checked the lines (columns id, status, text; status is checked, skip or open). Only lines with
status "checked" whose text is Hindi only are taken. Writes <out_dir>/parliament.parquet (image, text, id,
file, page, line) and prints the counts. <out_dir> is data/ocr/lines/test.
"""
import collections, csv, os, sys
import pyarrow as pa, pyarrow.parquet as pq
from ocr_common import hindi_only, norm_label

cand, tsv, out = sys.argv[1:4]
rows = {r["id"]: r for r in pq.read_table(cand).to_pylist()}
c = collections.Counter(); keep = []
for r in csv.DictReader(open(tsv, encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE):
    t = norm_label(r["text"]); c[r["status"]] += 1
    if r["status"] != "checked" or r["id"] not in rows: continue
    if not hindi_only(t): c["checked but not Hindi only"] += 1; continue
    x = rows[r["id"]]; keep.append(dict(image=x["image"], text=t, id=r["id"], file=x["file"], page=x["page"], line=x["line"]))
os.makedirs(out, exist_ok=True)
pq.write_table(pa.Table.from_pylist(keep), f"{out}/parliament.parquet")
print(dict(c), "test lines written:", len(keep), "words:", sum(len(k["text"].split()) for k in keep))
