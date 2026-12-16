"""Count Telugu words per website in the Telugu part of FineWeb-2 and HPLT 2.0 (cleaned).

    python count_hosts.py <work_dir> <out_dir> [fineweb2|hplt2 ...]

The two collections are used only as a list of websites: no text from them is kept. Each
parquet file is downloaded to <work_dir>, read once (URL and text columns), and deleted.
Output: <out_dir>/hosts_<collection>.tsv with one row per website:
    host, documents, telugu_words, three example URLs
A finished file leaves <out_dir>/parts/<collection>_<n>.json, so the script can be run again
after a failure.
"""
import json, os, re, sys, time, urllib.request
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from urllib.parse import urlsplit

import pyarrow.parquet as pq

UA = "research-downloader/1.0"
HF = "https://huggingface.co"
SETS = {   # repository, folder, URL column
    "fineweb2": ("HuggingFaceFW/fineweb-2", "data/tel_Telu", "url"),
    "hplt2": ("HPLT/HPLT2.0_cleaned", "tel_Telu", "u"),
}
TEW = re.compile(r"[ఀ-౿]+")

def get(url, path=None):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    for t in range(5):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                if path is None:
                    return r.read()
                with open(path + ".part", "wb") as o:
                    while True:
                        b = r.read(1 << 22)
                        if not b: break
                        o.write(b)
                os.replace(path + ".part", path)
                return
        except Exception as e:
            print("retry", t, repr(e)[:100], url, flush=True)
            time.sleep(15 * (t + 1))
    raise RuntimeError("download failed: " + url)

def host(u):
    try:
        h = (urlsplit(u).hostname or "").lower()
    except ValueError:
        return ""
    for p in ("www.", "m.", "amp."):
        if h.startswith(p): h = h[len(p):]
    return h

def one(job):
    name, repo, path, col, work, out, n = job
    done = f"{out}/parts/{name}_{n:03d}.json"
    if os.path.exists(done):
        return done
    local = f"{work}/{name}_{n:03d}.parquet"
    get(f"{HF}/datasets/{repo}/resolve/main/{path}", local)
    docs, words, ex = defaultdict(int), defaultdict(int), {}
    f = pq.ParquetFile(local)
    for b in f.iter_batches(batch_size=2000, columns=[col, "text"]):
        for u, t in zip(b.column(0).to_pylist(), b.column(1).to_pylist()):
            h = host(u or "")
            docs[h] += 1
            words[h] += len(TEW.findall(t or ""))
            e = ex.setdefault(h, [])
            if len(e) < 3: e.append(u)
    os.remove(local)
    with open(done + ".part", "w") as o:
        json.dump({h: [docs[h], words[h], ex[h]] for h in docs}, o, ensure_ascii=False)
    os.replace(done + ".part", done)
    print(time.strftime("%H:%M:%S"), "done", path, sum(docs.values()), "documents", flush=True)
    return done

if __name__ == "__main__":
    work, out = sys.argv[1], sys.argv[2]
    names = sys.argv[3:] or list(SETS)
    os.makedirs(work, exist_ok=True); os.makedirs(out + "/parts", exist_ok=True)
    jobs = []
    for name in names:
        repo, folder, col = SETS[name]
        tree = json.loads(get(f"{HF}/api/datasets/{repo}/tree/main/{folder}?recursive=true"))
        files = sorted(f["path"] for f in tree if f["type"] == "file" and f["path"].endswith(".parquet"))
        jobs += [(name, repo, p, col, work, out, n) for n, p in enumerate(files)]
    with ProcessPoolExecutor(int(os.environ.get("WORKERS", "4"))) as ex:
        parts = list(ex.map(one, jobs))
    for name in names:
        tot = {}
        for j, p in zip(jobs, parts):
            if j[0] != name: continue
            for h, (d, w, e) in json.load(open(p)).items():
                r = tot.setdefault(h, [0, 0, []])
                r[0] += d; r[1] += w; r[2] = (r[2] + e)[:3]
        with open(f"{out}/hosts_{name}.tsv", "w") as o:
            o.write("host\tdocuments\ttelugu_words\texample_urls\n")
            for h, (d, w, e) in sorted(tot.items(), key=lambda x: -x[1][1]):
                o.write(f"{h}\t{d}\t{w}\t{' '.join(e)}\n")
        print(name, len(tot), "websites,", sum(r[0] for r in tot.values()), "documents,",
              sum(r[1] for r in tot.values()), "Telugu words", flush=True)
