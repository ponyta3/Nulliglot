"""Count words per website in the Georgian part of FineWeb-2 (kat_Geor, train).

    python count_domains.py <out_dir> <work_dir>

FineWeb-2 is used only as a list of websites: no text from it is kept or written to disk.
Reading the files remotely with DuckDB httpfs was tried first and was refused by the server
(HTTP 429, too many range requests), so each parquet file is downloaded to <work_dir> (a
temporary folder), read once and deleted straight away. The text column is read inside the
query only to count words; the query returns, per host: documents, whitespace-separated
words, and words written in Georgian letters. Hosts are then grouped into registered
domains with the Public Suffix List copy bundled in tldextract (no network lookup).

Output:
    <out_dir>/hosts.tsv     host, documents, words, georgian_words, one example URL
    <out_dir>/domains.tsv   registered domain, documents, words, share of all words,
                            georgian_words, hosts; sorted by words; first row = totals
A finished file leaves <out_dir>/parts/<n>.tsv so the script can be run again after a failure.
"""
import csv, os, subprocess, sys, time
from collections import defaultdict

import duckdb, tldextract

BASE = "https://huggingface.co/datasets/HuggingFaceFW/fineweb-2/resolve/main/data/kat_Geor/train/"
FILES = ["000_00000.parquet", "001_00000.parquet"]
SQL = r"""
copy (
  select lower(regexp_extract(url, '^[a-zA-Z]+://(?:[^/@]*@)?([^/:?#]+)', 1)) as host,
         count(*) as documents,
         sum(len(regexp_extract_all(text, '\S+'))) as words,
         sum(len(regexp_extract_all(text, '[\x{10D0}-\x{10FF}\x{1C90}-\x{1CBF}\x{2D00}-\x{2D2F}]+'))) as georgian_words,
         any_value(url) as example_url
  from read_parquet('{src}')
  group by 1
) to '{dst}' (format csv, delimiter '\t', header true)
"""

def main(out, work):
    os.makedirs(out + "/parts", exist_ok=True); os.makedirs(work, exist_ok=True)
    con = duckdb.connect()
    for n, f in enumerate(FILES):
        dst = f"{out}/parts/{n}.tsv"
        if os.path.exists(dst):
            continue
        t = time.time()
        local = f"{work}/{f}"
        subprocess.run(["curl", "-sSL", "--fail", "--retry", "8", "-C", "-", "-A", "research-downloader/1.0",
                        "-o", local, BASE + f], check=True)
        print(time.strftime("%H:%M:%S"), "downloaded", f, os.path.getsize(local), "bytes", flush=True)
        try:
            con.execute(SQL.replace("{src}", local).replace("{dst}", dst + ".part"))
        finally:
            os.remove(local)
        os.replace(dst + ".part", dst)
        print(time.strftime("%H:%M:%S"), "done", f, round(time.time() - t), "s", flush=True)

    hosts = {}
    for n in range(len(FILES)):
        with open(f"{out}/parts/{n}.tsv", newline="") as fh:
            for r in csv.DictReader(fh, delimiter="\t"):
                h = hosts.setdefault(r["host"], [0, 0, 0, r["example_url"]])
                h[0] += int(r["documents"]); h[1] += int(r["words"]); h[2] += int(r["georgian_words"])
    ext = tldextract.TLDExtract(suffix_list_urls=(), cache_dir=None)   # bundled list only
    dom = defaultdict(lambda: [0, 0, 0, 0])
    for h, (d, w, g, _) in hosts.items():
        e = ext(h)
        key = (e.top_domain_under_public_suffix if hasattr(e, "top_domain_under_public_suffix")
               else e.registered_domain) or h
        r = dom[key]; r[0] += d; r[1] += w; r[2] += g; r[3] += 1
    with open(f"{out}/hosts.tsv", "w") as o:
        o.write("host\tdocuments\twords\tgeorgian_words\texample_url\n")
        for h, (d, w, g, u) in sorted(hosts.items(), key=lambda x: -x[1][1]):
            o.write(f"{h}\t{d}\t{w}\t{g}\t{u}\n")
    D = sum(r[0] for r in dom.values()); W = sum(r[1] for r in dom.values()); G = sum(r[2] for r in dom.values())
    with open(f"{out}/domains.tsv", "w") as o:
        o.write("registered_domain\tdocuments\twords\tshare_of_words\tgeorgian_words\thosts\n")
        o.write(f"TOTAL ({len(dom)} domains)\t{D}\t{W}\t1.000000\t{G}\t{len(hosts)}\n")
        for k, (d, w, g, nh) in sorted(dom.items(), key=lambda x: -x[1][1]):
            o.write(f"{k}\t{d}\t{w}\t{w / W:.6f}\t{g}\t{nh}\n")
    print(len(dom), "registered domains,", len(hosts), "hosts,", D, "documents,", W, "words,", G, "Georgian-script words")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
