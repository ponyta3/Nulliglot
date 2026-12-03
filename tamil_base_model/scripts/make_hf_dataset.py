"""Pack the final corpus into dataset files for Hugging Face, one row per document.

    python make_hf_dataset.py <final_dir> <splits_dir> <meta_dir> <out_dir>

<final_dir>   data/final (one folder per source, one .txt per document)
<splits_dir>  folder with train.txt, val.txt, test.txt (the split the model was trained with)
<meta_dir>    the per-source tables written by the cleaners (clean_stats.tsv of each source,
              renamed <source>_clean_stats.tsv), kaniyam_links.tsv (post id, link, author) and
              the two book lists the OCR runs read, tdl_books_1979_on.json and
              tdl_books_1950_78.json (rows of the Tamil Digital Library listing of nationalised
              books: id, title, author, year, publisher, ..., page link)

Writes <out_dir>/data/{train,validation,test}-*.parquet and <out_dir>/stats.json.

Columns: id, source, split, title, author, year, url, licence, tamil_words, text.
The text is exactly the text of the file in <final_dir>; nothing is changed here. Title, author
and link are there so that every document can be attributed, as its licence asks.

Checks; the script stops on the first failure:
- every document of the three split lists exists and gets a row, and no file is left over;
- every row has a link and a licence;
- the Tamil word count per source and in total equals SUMMARY.tsv.
"""
import argparse, collections, csv, json, os, re, sys, urllib.parse
import pyarrow as pa, pyarrow.parquet as pq
from textutil import nwords

SHARD_BYTES = 400_000_000
WIKI = {"wikisource": "ta.wikisource.org", "wikibooks": "ta.wikibooks.org",
        "wikinews": "ta.wikinews.org", "wikiquote": "ta.wikiquote.org"}
TM_URL = "https://github.com/Digital-Tamil-Studies/open_tamil_texts/tree/master/collections/thamizh_mann"
OCR_LICENCE = "CC0 (nationalised book; declared by Tamil Virtual Academy)"


def table(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))


def fte_licence(evidence):
    """The licence of an ebook, read from the licence lines found on the book's page and inside
    the book. Share-alike wins over attribution, attribution over CC0."""
    e = evidence.lower().replace("cco", "cc0")
    if re.search(r"noncommercial|non commercial|-nc|noderiv|no deriv|-nd", e):
        sys.exit(f"restricted licence in a kept ebook: {evidence}")
    if re.search(r"by-sa|share ?alike|sharealike", e): return "CC BY-SA"
    if re.search(r"cc-by|attribution|attibution", e): return "CC BY"       # one book page has the typo
    if re.search(r"cc0|public domain|பொதுக் கள", e): return "CC0 / public domain"
    # clean_fte.py kept the book for an open licence found further on in its licence text;
    # the table keeps only the first 300 characters of that text
    return "Creative Commons, open (exact licence on the book's page)"


def load_meta(meta_dir):
    """(source, document name) -> dict(title, author, year, url, licence)"""
    m = {}
    for r in table(os.path.join(meta_dir, "wikisource_clean_stats.tsv")):
        m["wikisource", r["file"]] = dict(
            title=re.sub(r"\.(pdf|djvu)$", "", r["index"]), author="", year="",
            url="https://ta.wikisource.org/wiki/Index:" + urllib.parse.quote(r["index"].replace(" ", "_")),
            licence="CC BY-SA 4.0")
    for s in ("wikibooks", "wikinews", "wikiquote"):
        for r in table(os.path.join(meta_dir, s + "_clean_stats.tsv")):
            m[s, r["id"]] = dict(title=r["title"], author="", year="",
                                 url=f"https://{WIKI[s]}/?curid={r['id']}",
                                 licence="CC BY 4.0" if s == "wikinews" else "CC BY-SA 4.0")
    for r in table(os.path.join(meta_dir, "thamizh_mann_clean_stats.tsv")):
        m["thamizh_mann", r["work"]] = dict(title=r["title"], author=r["author"].replace("ஆசிரியர்:", "").strip(),
                                            year="", url=TM_URL, licence="CC BY-SA 4.0")
    links = {}
    with open(os.path.join(meta_dir, "kaniyam_links.tsv"), encoding="utf-8") as f:
        for line in f:
            i, url, name = line.rstrip("\n").split("\t")
            links[i] = (url, name)
    for r in table(os.path.join(meta_dir, "kaniyam_clean_stats.tsv")):
        url, name = links[r["id"]]
        m["kaniyam", r["id"]] = dict(title=r["title"], author=name, year=r["date"][:4], url=url, licence="CC BY-SA")
    for r in table(os.path.join(meta_dir, "fte_clean_stats.tsv")):
        if r["status"] != "kept": continue
        m["fte", r["slug"]] = dict(title=r["title"], author="", year="",
                                   url=f"https://freetamilebooks.com/ebooks/{r['slug']}/",
                                   licence=None, evidence=r["licence_evidence"])   # read when used
    for s, name in (("ocr_1979_on", "tdl_books_1979_on.json"), ("ocr_1950_78", "tdl_books_1950_78.json")):
        for c in json.load(open(os.path.join(meta_dir, name), encoding="utf-8")):
            url = c[-1]                                       # the book number, as in tdl_pilot.py
            g = re.search(r"-(\d+)-", urllib.parse.unquote(url)) or re.search(r"/Articles/0*(\d+)_", url)
            if not g: continue                                # such a book was never given a number
            m[s, g.group(1)] = dict(title=re.sub(r"\s*-\s*0?$", "", c[1]).strip(),
                                    author=re.sub(r"\s*-$", "", c[2]).strip(), year=c[3].strip(),
                                    url=url, licence=OCR_LICENCE)
    return m


def main():
    ap = argparse.ArgumentParser()
    for x in ("final_dir", "splits_dir", "meta_dir", "out_dir"): ap.add_argument(x)
    a = ap.parse_args()
    meta = load_meta(a.meta_dir)
    os.makedirs(os.path.join(a.out_dir, "data"), exist_ok=True)
    if os.path.exists(os.path.join(a.out_dir, "stats.json")):
        sys.exit(f"{a.out_dir} already holds a dataset; not overwriting")
    on_disk = {os.path.join(s, f) for s in os.listdir(a.final_dir) if os.path.isdir(os.path.join(a.final_dir, s))
               for f in os.listdir(os.path.join(a.final_dir, s)) if f.endswith(".txt")}
    listed, stats = set(), {}
    words = collections.Counter()
    schema = pa.schema([(k, pa.string()) for k in ("id", "source", "split", "title", "author", "year", "url", "licence")]
                       + [("tamil_words", pa.int64()), ("text", pa.string())])
    for split, name in (("train", "train"), ("val", "validation"), ("test", "test")):
        rels = sorted(x for x in open(os.path.join(a.splits_dir, split + ".txt"), encoding="utf-8").read().split("\n") if x)
        st = stats[name] = {"documents": 0, "tamil_words": 0, "characters": 0, "licences": collections.Counter(),
                            "sources": collections.Counter()}
        rows, size, shards = [], 0, []

        def flush():
            nonlocal rows, size
            shards.append(pa.Table.from_pylist(rows, schema=schema)); rows, size = [], 0

        for rel in rels:
            if rel in listed or rel not in on_disk: sys.exit(f"{rel}: listed twice, or no such file")
            listed.add(rel)
            source, doc = rel[:-4].split("/")
            if (source, doc) not in meta: sys.exit(f"{rel}: no title and licence record")
            d = meta[source, doc]
            if d["licence"] is None: d["licence"] = fte_licence(d["evidence"])
            if not d["url"] or not d["licence"]: sys.exit(f"{rel}: no link or no licence")
            text = open(os.path.join(a.final_dir, rel), encoding="utf-8").read()
            n = sum(nwords(p) for p in text.split("\n"))
            rows.append(dict(id=rel[:-4], source=source, split=name, title=d["title"], author=d["author"],
                             year=d["year"], url=d["url"], licence=d["licence"], tamil_words=n, text=text))
            size += len(text.encode("utf-8"))
            st["documents"] += 1; st["tamil_words"] += n; st["characters"] += len(text)
            st["licences"][d["licence"]] += 1; st["sources"][source] += 1; words[source] += n
            if size >= SHARD_BYTES: flush()
        if rows: flush()
        for i, t in enumerate(shards):
            pq.write_table(t, os.path.join(a.out_dir, "data", f"{name}-{i:05d}-of-{len(shards):05d}.parquet"),
                           compression="zstd")
        print(f"{name}: {st['documents']} documents, {st['tamil_words']} Tamil words, {len(shards)} file(s)", flush=True)
    if listed != on_disk: sys.exit(f"{len(on_disk - listed)} files of {a.final_dir} are in no split")
    with open(os.path.join(a.final_dir, "SUMMARY.tsv"), encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            want = int(r["tamil_words"])
            got = sum(words.values()) if r["source"].lower() == "total" else words[r["source"]]
            if got != want: sys.exit(f"{r['source']}: {got} Tamil words here, {want} in SUMMARY.tsv")
    with open(os.path.join(a.out_dir, "stats.json"), "w", encoding="utf-8") as o:
        json.dump(stats, o, indent=1, ensure_ascii=False)
    print(f"total: {len(listed)} documents, {sum(words.values())} Tamil words; counts equal SUMMARY.tsv")


if __name__ == "__main__":
    main()
