"""Split the final corpus into train, validation and test by whole document.

    python make_split.py <final_dir> <out_dir> [--limit-docs N]

<final_dir> holds one <source>.jsonl per source (one document per line: id, title, text).
Each document goes to one split, chosen from a hash of "<source>/<id>", so the split is the
same every time and does not change when other documents are added or removed. Whole documents
are held out, so validation and test text never share a sitting, act, article or work with
training text.

Shares: 99% train, 0.5% validation, 0.5% test inside each source. A source with fewer than
SMALL words in all (Wikisource, Wikinews) uses 90% / 5% / 5%, so that its held-out sets are not
only a handful of documents.

Writes to <out_dir>:
  val/<source>.jsonl, test/<source>.jsonl   the held-out documents (copies of the lines)
  val_ids.tsv, test_ids.tsv                 source and id of every held-out document
  SPLIT.tsv                                 documents and Bulgarian words per source and split
Training text is every document of <final_dir> that is in neither id list; it is not copied.
--limit-docs reads only the first N documents of each source, for tests.
"""
import argparse, glob, hashlib, json, os, sys

from bgtext import nwords

SMALL = 1_000_000
SPLITS = ("train", "val", "test")


def split_of(key, small):
    b = int(hashlib.sha1(key.encode("utf-8")).hexdigest(), 16) % 200
    step = 10 if small else 1                 # 10/200 = 5%, 1/200 = 0.5%
    return "val" if b < step else "test" if b < 2 * step else "train"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("final_dir"); ap.add_argument("out_dir")
    ap.add_argument("--limit-docs", type=int, default=0)
    a = ap.parse_args()
    for s in ("val", "test"):
        os.makedirs(os.path.join(a.out_dir, s), exist_ok=True)
    ids = {s: open(os.path.join(a.out_dir, s + "_ids.tsv"), "w", encoding="utf-8") for s in ("val", "test")}
    rows = []
    for path in sorted(glob.glob(os.path.join(a.final_dir, "*.jsonl"))):
        src = os.path.basename(path)[:-len(".jsonl")]
        # first pass: words per document (decides whether the source is a small one)
        docs = []
        with open(path, encoding="utf-8") as f:
            for i, line in enumerate(f):
                if a.limit_docs and i >= a.limit_docs: break
                d = json.loads(line)
                docs.append((str(d["id"]), nwords(d["text"])))
        seen = set()
        for k, _ in docs:
            if k in seen: sys.exit(f"{src}: id {k} occurs twice; the split needs one id per document")
            seen.add(k)
        small = sum(w for _, w in docs) < SMALL
        n = dict.fromkeys(SPLITS, 0); w = dict.fromkeys(SPLITS, 0)
        out = {s: open(os.path.join(a.out_dir, s, src + ".jsonl"), "w", encoding="utf-8") for s in ("val", "test")}
        with open(path, encoding="utf-8") as f:
            for (k, words), line in zip(docs, f):
                s = split_of(src + "/" + k, small)
                n[s] += 1; w[s] += words
                if s != "train":
                    out[s].write(line if line.endswith("\n") else line + "\n")
                    ids[s].write(f"{src}\t{k}\n")
        for o in out.values(): o.close()
        rows.append((src, "5%" if small else "0.5%", n, w))
        print(src, "done", flush=True)
    for o in ids.values(): o.close()
    lines = ["source\theld_out_share_each\ttrain_docs\tval_docs\ttest_docs\ttrain_words\tval_words\ttest_words"]
    T = [0] * 6
    for src, share, n, w in rows:
        v = [n[s] for s in SPLITS] + [w[s] for s in SPLITS]
        T = [x + y for x, y in zip(T, v)]
        lines.append(f"{src}\t{share}\t" + "\t".join(map(str, v)))
    lines.append("TOTAL\t\t" + "\t".join(map(str, T)))
    open(os.path.join(a.out_dir, "SPLIT.tsv"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
