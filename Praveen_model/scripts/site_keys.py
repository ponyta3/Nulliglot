#!/usr/bin/env python3
"""Count documents per site in every language, to find sites that publish the same pages in
many languages (the main sign of an automatically translated site). Nothing is filtered.

A site key is the host without "www." and without a leading language label (ta., tamil., hi.,
hindi., ml., malayalam., ur., urdu., en., m.), so tamil.example.com and hindi.example.com count
as one site. Reads only the url column of the train split.

Writes survey/site_keys_<language>.tsv (all sites) and survey/sites_in_3_or_more.tsv
(sites found in at least three of the four languages) under the Praveen_model folder.
"""
from __future__ import annotations
import os, re, sys
from collections import Counter
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from filter_corpus import ROOT, host_of, read_languages

LABEL_RE = re.compile(r"^(?:ta|tam|tamil|hi|hin|hindi|ml|mal|malayalam|ur|urd|urdu|en|m|amp|mobile)\.(?=[^.]+\.)")


def site_key(host: str) -> str:
    prev = None
    while prev != host:
        prev = host
        host = LABEL_RE.sub("", host)
    return host


def unit(job):
    import pyarrow.parquet as pq
    path, rg = job
    c = Counter()
    for u in pq.ParquetFile(path).read_row_group(rg, columns=["url"]).column("url").to_pylist():
        c[site_key(host_of(u or ""))] += 1
    return c


def main():
    import pyarrow.parquet as pq
    langs = read_languages()
    out = ROOT / "survey"; out.mkdir(exist_ok=True)
    counts = {}
    for folder, lang in langs.items():
        files = sorted((ROOT / folder / "data" / "raw" / "fineweb2" / "data" / lang["config"] / "train").glob("*.parquet"))
        jobs = [(str(p), rg) for p in files for rg in range(pq.ParquetFile(p).num_row_groups)]
        c = Counter()
        with Pool(int(os.environ.get("SLURM_CPUS_PER_TASK", "4"))) as pool:
            for part in pool.imap_unordered(unit, jobs, chunksize=20):
                c.update(part)
        counts[folder] = c
        with (out / f"site_keys_{folder}.tsv").open("w", encoding="utf-8") as f:
            f.write("site\tdocuments\n")
            for k, n in c.most_common():
                f.write(f"{k}\t{n}\n")
        print(folder, sum(c.values()), "documents,", len(c), "sites", flush=True)
    folders = list(langs)
    rows = []
    for k in set().union(*counts.values()):
        v = [counts[f].get(k, 0) for f in folders]
        if sum(1 for x in v if x > 0) >= 3:
            rows.append((k, v))
    rows.sort(key=lambda r: -sum(r[1]))
    with (out / "sites_in_3_or_more.tsv").open("w", encoding="utf-8") as f:
        f.write("site\t" + "\t".join(folders) + "\n")
        for k, v in rows:
            f.write(k + "\t" + "\t".join(map(str, v)) + "\n")
    tot = [sum(counts[f].values()) for f in folders]
    got = [sum(v[i] for _, v in rows) for i in range(len(folders))]
    print("sites in 3 or more languages:", len(rows))
    for f, t, g in zip(folders, tot, got):
        print(f"  {f}: {g} of {t} documents ({100*g/t:.2f}%)")


if __name__ == "__main__":
    main()
