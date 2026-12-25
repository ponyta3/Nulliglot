#!/usr/bin/env python3
"""Look at where the FineWeb-2 documents of one language come from, to build the
machine-translation lists (scripts/mt_domains.txt, scripts/mt_markers.txt). Nothing is filtered.

Writes to <language folder>/data/survey/:
  hosts.tsv            documents per host, all train documents (top 5000)
  marker_counts.tsv    for each candidate phrase: documents and hosts that contain it (in a
                       drawn share of the documents), with the hosts that use it most
  marker_examples.jsonl  a few passages around each phrase
"""
from __future__ import annotations
import argparse, json, os, re, sys
from collections import Counter, defaultdict
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from filter_corpus import ROOT, doc_key, host_of, read_languages

CANDIDATES = [
    r"translated by google", r"google translate", r"google translation", r"machine[- ]translat", r"automatic(?:ally)? translat",
    r"auto[- ]?translat", r"translated automatically", r"translat(?:ed|ion) (?:by|using|with) (?:an? )?(?:ai|machine|deepl|bing|microsoft|software|computer)",
    r"இயந்திர மொழிபெயர்ப்பு", r"கூகுள் மொழிபெயர்ப்பு", r"தானியங்கி மொழிபெயர்ப்பு", r"கூகுள் டிரான்ஸ்லேட்",
    r"मशीन अनुवाद", r"मशीनी अनुवाद", r"गूगल अनुवाद", r"गूगल ट्रांसलेट", r"स्वचालित अनुवाद", r"स्वचालित रूप से अनुवाद",
    r"യന്ത്ര വിവർത്തന", r"മെഷീൻ വിവർത്തന", r"ഗൂഗിൾ ട്രാൻസ്", r"ഗൂഗിൾ വിവർത്തന", r"യാന്ത്രിക വിവർത്തന",
    r"مشینی ترجمہ", r"گوگل ٹرانسلیٹ", r"گوگل ترجمہ", r"خودکار ترجمہ",
]
RES = [re.compile(c, re.IGNORECASE) for c in CANDIDATES]
ANY = re.compile("|".join(f"(?:{c})" for c in CANDIDATES), re.IGNORECASE)
A = {}

def unit(job):
    import pyarrow.parquet as pq
    path, rg = job
    t = pq.ParquetFile(path).read_row_group(rg, columns=["id", "url", "text"])
    hosts = Counter(); mdocs = Counter(); mhosts = defaultdict(Counter); ex = defaultdict(list); drawn = 0
    for i, u, x in zip(t.column("id").to_pylist(), t.column("url").to_pylist(), t.column("text").to_pylist()):
        h = host_of(u or ""); hosts[h] += 1
        if doc_key(1, i) >= A["fraction"]:
            continue
        drawn += 1
        if not ANY.search(x):
            continue
        for c, r in zip(CANDIDATES, RES):
            m = r.search(x)
            if m:
                mdocs[c] += 1; mhosts[c][h] += 1
                if len(ex[c]) < 3:
                    ex[c].append({"url": u, "passage": x[max(0, m.start() - 200): m.end() + 200]})
    return hosts, mdocs, {k: dict(v) for k, v in mhosts.items()}, dict(ex), drawn

def init(a):
    A.update(a)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("language"); ap.add_argument("--fraction", type=float, default=0.05)
    ap.add_argument("--workers", type=int, default=int(os.environ.get("SLURM_CPUS_PER_TASK", "4")))
    a = ap.parse_args()
    import pyarrow.parquet as pq
    lang = read_languages()[a.language]
    raw = ROOT / a.language / "data" / "raw" / "fineweb2" / "data" / lang["config"] / "train"
    files = sorted(raw.glob("*.parquet"))
    pf = pq.ParquetFile(files[0])
    print("columns:", pf.schema_arrow.names, flush=True)
    jobs = [(str(p), rg) for p in files for rg in range(pq.ParquetFile(p).num_row_groups)]
    rows = sum(pq.ParquetFile(p).metadata.num_rows for p in files)
    print(f"{a.language}: {len(files)} files, {len(jobs)} row groups, {rows} documents", flush=True)
    hosts = Counter(); mdocs = Counter(); mhosts = defaultdict(Counter); ex = defaultdict(list); drawn = 0
    with Pool(a.workers, initializer=init, initargs=({"fraction": a.fraction},)) as pool:
        for h, md, mh, e, d in pool.imap_unordered(unit, jobs):
            hosts.update(h); mdocs.update(md); drawn += d
            for k, v in mh.items(): mhosts[k].update(v)
            for k, v in e.items(): ex[k].extend(v[: max(0, 12 - len(ex[k]))])
    out = ROOT / a.language / "data" / "survey"; out.mkdir(parents=True, exist_ok=True)
    with (out / "hosts.tsv").open("w", encoding="utf-8") as f:
        f.write(f"# {rows} documents, {len(hosts)} hosts\nhost\tdocuments\tshare_percent\n")
        for h, n in hosts.most_common(5000): f.write(f"{h}\t{n}\t{100*n/rows:.3f}\n")
    with (out / "marker_counts.tsv").open("w", encoding="utf-8") as f:
        f.write(f"# share of documents searched: {a.fraction} ({drawn} documents)\nphrase\tdocuments\thosts\ttop_hosts\n")
        for c in CANDIDATES:
            top = "; ".join(f"{h}:{n}" for h, n in mhosts[c].most_common(8))
            f.write(f"{c}\t{mdocs[c]}\t{len(mhosts[c])}\t{top}\n")
    with (out / "marker_examples.jsonl").open("w", encoding="utf-8") as f:
        for c in CANDIDATES:
            for e in ex[c]: f.write(json.dumps({"phrase": c, **e}, ensure_ascii=False) + "\n")
    print(f"hosts: {len(hosts)}; top 15:", hosts.most_common(15))
    print(open(out / "marker_counts.tsv", encoding="utf-8").read())

if __name__ == "__main__":
    main()
