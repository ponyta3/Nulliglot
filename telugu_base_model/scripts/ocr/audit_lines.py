"""Audit the line-image sets before any OCR training: sizes, languages, characters, and how many
lines must be held out because they come from the benchmark books or the human-checked test pages.

    python audit_lines.py <data/ocr/hf> <tewikisource dump> <bench.json> <out_dir>

Reads only the text columns. Writes <out_dir>/audit.txt, graphemes.tsv (every character cluster
of the usable Telugu lines with its count) and heldout_pages.tsv.
A line is "Telugu-only" when it has no Latin letter and no letter of another script; digits and
punctuation are allowed.
A Wikisource line is held out when it is on a page of the human-checked test set, or when at
least half of its three-word sequences occur in the text of one of the 47 benchmark books.
"""
import collections, glob, io, json, os, re, sys
import pyarrow.parquet as pq
import regex
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import wikitext
from textutil import TEW

hf, dump, benchf, out = sys.argv[1:5]
os.makedirs(out, exist_ok=True)
rep = open(f"{out}/audit.txt", "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); rep.write(s + "\n"); rep.flush()

LATIN = re.compile(r"[A-Za-z]")
OTHER = regex.compile(r"[^\p{Telugu}\p{Common}\p{Inherited}]")      # a letter of any script but Telugu
def telugu_only(t): return not OTHER.search(t) and bool(TEW.search(t))
def shingles(t):
    w = TEW.findall(t); return [hash((w[i], w[i + 1], w[i + 2])) for i in range(len(w) - 2)]

# text of the benchmark books, from the Wikisource dump
bench = json.load(open(benchf, encoding="utf-8"))
names = {re.sub(r"\s+", " ", b["index"].replace("_", " ")).strip() for b in bench.values()}
held = set(); found = collections.Counter()
for pid, title, ns, text, red in wikitext.dump_pages(dump):
    if ns != 104: continue
    idx = re.sub(r"\s+", " ", title.split(":", 1)[1].rpartition("/")[0].replace("_", " ")).strip()
    if idx in names:
        found[idx] += 1; held.update(shingles(text))
say("benchmark books", len(names), "found in dump", len(found), "pages", sum(found.values()), "three-word sequences", len(held))
say("benchmark books not found:", sorted(names - set(found)))

def files(name): return sorted(glob.glob(f"{hf}/{name}/**/*.parquet", recursive=True))

# human-checked test lines
tp = set(); n = 0; lat = 0
for f in files("telugu-line-ocr-bench"):
    pf = pq.ParquetFile(f); say("test set columns:", pf.schema_arrow.names)
    for r in pf.read(columns=["text", "slug"]).to_pylist():
        n += 1; tp.add(r["slug"]); lat += not telugu_only(r["text"])
say("test lines", n, "pages", len(tp), "not Telugu-only", lat)

# Wikisource line crops
c = collections.Counter(); why = collections.Counter(); gr = collections.Counter(); src = collections.Counter()
glen = collections.Counter(); hp = collections.Counter()
fs = files("telugu-wikisource-text-images")
pf = pq.ParquetFile(fs[0]); say("wikisource columns:", pf.schema_arrow.names, "files", len(fs))
from PIL import Image
im = [Image.open(io.BytesIO(r["image"]["bytes"])) for r in pf.read_row_group(0, columns=["image"]).slice(0, 200).to_pylist()]
say("image mode/height/width of 200 crops:", collections.Counter(i.mode for i in im), collections.Counter(i.height for i in im).most_common(3),
    "width min/median/max", sorted(i.width for i in im)[0], sorted(i.width for i in im)[100], sorted(i.width for i in im)[-1])
for f in fs:
    t = pq.ParquetFile(f).read(columns=["text", "accepted", "reject_reason", "source_file", "slug"]).to_pylist()
    for r in t:
        c["rows"] += 1; why[r["reject_reason"]] += 1
        ok = telugu_only(r["text"]); c["Telugu-only"] += ok; c["accepted"] += r["accepted"]
        sh = shingles(r["text"])
        h = r["slug"] in tp                                  # slug = book and page, the same in both sets
        b = bool(sh) and sum(x in held for x in sh) >= 0.5 * len(sh)
        c["on a test page"] += h; c["in a benchmark book"] += b
        if h or b: hp[(r["slug"], "test page" if h else "benchmark book")] += 1; continue
        if not ok: continue
        c["Telugu-only, not held out"] += 1
        if r["accepted"]:
            c["usable: accepted, Telugu-only, not held out"] += 1; src[r["source_file"]] += 1
            g = regex.findall(r"\X", r["text"]); gr.update(g); glen[min(len(g) // 10 * 10, 120)] += 1
for k, v in c.items(): say(f"  wikisource {k}: {v}")
say("  reject reasons:", why.most_common())
say("  books (source files) with usable lines:", len(src), "largest", src.most_common(5), "smallest", src.most_common()[-3:])
say("  line length in character clusters (bucket: lines):", sorted(glen.items()))
say("  distinct character clusters:", len(gr), "covering 99.9% of text:", next(i + 1 for i, _ in enumerate(gr.most_common())
    if sum(v for _, v in gr.most_common(i + 1)) >= 0.999 * sum(gr.values())), "seen 5 times or more:", sum(v >= 5 for v in gr.values()))
with open(f"{out}/graphemes.tsv", "w", encoding="utf-8") as o:
    for g, v in gr.most_common(): o.write(f"{v}\t{g!r}\n")
with open(f"{out}/heldout_pages.tsv", "w", encoding="utf-8") as o:
    for (s, p), v in sorted(hp.items()): o.write(f"{s}\t{p}\t{v}\n")

# rendered lines
c = collections.Counter(); lang = collections.Counter(); font = collections.Counter(); ts = collections.Counter(); new = collections.Counter()
fs = files("telugu-synthetic-line-images")
say("synthetic columns:", pq.ParquetFile(fs[0]).schema_arrow.names, "files", len(fs))
for f in fs:
    val = "validation" in f
    for r in pq.ParquetFile(f).read(columns=["language", "text", "text_source", "font", "glyph_ok", "is_fragment"]).to_pylist():
        if val: c["validation rows"] += 1; continue
        c["rows"] += 1; lang[r["language"]] += 1
        if r["language"] != "telugu": continue
        ok = telugu_only(r["text"]) and r["glyph_ok"]; c["marked Telugu"] += 1; c["marked Telugu, Telugu-only, glyphs ok"] += ok
        if not ok: continue
        ts[r["text_source"]] += 1; font[r["font"]] += 1
        sh = shingles(r["text"]); c["of these, in a benchmark book"] += bool(sh) and sum(x in held for x in sh) >= 0.5 * len(sh)
        for g in regex.findall(r"\X", r["text"]):
            if g not in gr: new[g] += 1
for k, v in c.items(): say(f"  synthetic {k}: {v}")
say("  languages:", lang.most_common()); say("  text source:", ts.most_common()); say("  fonts:", len(font), font.most_common(8))
say("  character clusters not seen in Wikisource lines:", len(new), "occurrences", sum(new.values()))
