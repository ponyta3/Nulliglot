"""Read only the provenance columns of the HF model's Wikisource training set and the bench set (range requests)."""
import sys, json, collections, pyarrow.parquet as pq, fsspec
out = sys.argv[1]
fs = fsspec.filesystem("http", headers={"User-Agent": "corpus-survey/1.0"})
res = {}
for ds, split, n in (("telugu-wikisource-text-images", "train", 22), ("telugu-line-ocr-bench", "test", 1)):
    c = collections.Counter()
    for i in range(n):
        u = f"https://huggingface.co/datasets/harsha-desaraju/{ds}/resolve/main/data/{split}-{i:05d}-of-{n:05d}.parquet"
        with fs.open(u, block_size=4 << 20) as f:
            pf = pq.ParquetFile(f)
            cols = [x for x in ("slug", "source_file", "page_no", "accepted") if x in pf.schema_arrow.names]
            t = pf.read(columns=cols).to_pylist()
        for r in t:
            c[(r.get("slug"), r.get("source_file"), r.get("page_no"), r.get("accepted", True))] += 1
        print(ds, i, len(c), flush=True)
    res[ds] = [list(k) + [v] for k, v in c.items()]
json.dump(res, open(out, "w"), ensure_ascii=False)
