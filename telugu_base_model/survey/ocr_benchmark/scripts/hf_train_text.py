"""Read the text + provenance columns of the HF model's Wikisource training lines (no images) -> JSONL.gz"""
import sys, json, gzip, pyarrow.parquet as pq, fsspec
fs = fsspec.filesystem("http", headers={"User-Agent": "corpus-survey/1.0"})
n = 22; k = 0
with gzip.open(sys.argv[1], "wt", encoding="utf8") as o:
    for i in range(n):
        u = f"https://huggingface.co/datasets/harsha-desaraju/telugu-wikisource-text-images/resolve/main/data/train-{i:05d}-of-{n:05d}.parquet"
        with fs.open(u, block_size=8 << 20) as f:
            t = pq.ParquetFile(f).read(columns=["text", "source_file", "page_no", "accepted"]).to_pylist()
        for r in t: o.write(json.dumps([r["source_file"], r["page_no"], r["accepted"], r["text"]], ensure_ascii=False) + "\n"); k += 1
        print(i, k, flush=True)
