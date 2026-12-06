"""Download the parquet files of the legal sources from the two Hugging Face crawl datasets.

    python download_legal.py <out_dir> [source ...]

<out_dir> is data/raw/legal. With no source named, every source of SOURCES is fetched. The
crawl is used as a copy of the official sites only; whether a document may be used is decided
by the cleaners (court acts and official documents, Article 8(1)(a) of the copyright law), not
by the licence tag of the collection.

Layout:
  <out_dir>/<source>/raw/*.parquet        from mewmeters/georgian-web-raw (snapshot 2026-10-13)
  <out_dir>/<source>/filtered/*.parquet   from mewmeters/georgian-web-dedub-filtered
  <out_dir>/manifest.tsv                  source, version, path, URL, bytes, sha256, time

To add a source, add one line to SOURCES: the folder name under data/ in each dataset. Files
already present with the right size are skipped, an interrupted file is continued, and the
sha256 of each file is compared with the one Hugging Face lists.
"""
import hashlib, json, os, sys, time, urllib.error, urllib.parse, urllib.request

UA = "research-downloader/1.0"          # generic on purpose: no personal details
DATASETS = {"raw": "mewmeters/georgian-web-raw", "filtered": "mewmeters/georgian-web-dedub-filtered"}

# source name -> folder under data/ in each dataset (None: not in that dataset)
SOURCES = {
    "ecd-court": {"raw": "ecd-court", "filtered": "ecd-court"},
    "const-court": {"raw": "const-court", "filtered": "const-court"},
    "ecd-court-notifications": {"raw": "ecd-court-notifications", "filtered": "ecd-court-notifications"},
    "legali": {"raw": "legali", "filtered": "legali"},      # analysis only: see survey/legali.md
    "matsne": {"raw": "matsne", "filtered": "matsne"},      # matsne.gov.ge, the Legislative Herald
}

def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)

def get(url, headers=None):
    h = {"User-Agent": UA}; h.update(headers or {})
    return urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=120)

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as i:
        for b in iter(lambda: i.read(1 << 20), b""): h.update(b)
    return h.hexdigest()

def fetch(url, path, size, tries=4):
    """Download url to path. True when the file is there with the listed size."""
    if os.path.exists(path) and os.path.getsize(path) == size:
        return True
    os.makedirs(os.path.dirname(path), exist_ok=True)
    part = path + ".part"
    for t in range(tries):
        try:
            have = os.path.getsize(part) if os.path.exists(part) else 0
            if have < size:
                with get(url, {"Range": f"bytes={have}-"} if have else None) as r:
                    with open(part, "ab" if have and r.status == 206 else "wb") as o:
                        for b in iter(lambda: r.read(1 << 20), b""): o.write(b)
            if os.path.getsize(part) == size:
                os.replace(part, path); return True
            if os.path.getsize(part) > size: os.remove(part)
        except urllib.error.HTTPError as e:
            log("HTTP", e.code, url)
            if e.code == 416 and os.path.exists(part): os.remove(part)
            elif e.code in (400, 401, 403, 404, 410): break       # refused or missing: do not retry
        except Exception as e:
            log("error", repr(e)[:120], url)
        time.sleep(10 * (t + 1))
    return False

def main():
    out = sys.argv[1]; want = sys.argv[2:] or list(SOURCES)
    os.makedirs(out, exist_ok=True)
    man = f"{out}/manifest.tsv"; listed = set()
    if os.path.exists(man):
        listed = {l.split("\t")[2] for l in open(man, encoding="utf-8").read().splitlines()[1:]}
    else:
        open(man, "w", encoding="utf-8").write("source\tversion\tpath\turl\tbytes\tsha256\tfetched\n")
    bad = 0
    for s in want:
        for version, folder in SOURCES[s].items():
            if not folder: continue
            ds = DATASETS[version]
            api = f"https://huggingface.co/api/datasets/{ds}/tree/main/data/{urllib.parse.quote(folder)}"
            files = [f for f in json.load(get(api)) if f["type"] == "file" and f["path"].endswith(".parquet")]
            for f in sorted(files, key=lambda f: f["path"]):
                url = f"https://huggingface.co/datasets/{ds}/resolve/main/{urllib.parse.quote(f['path'])}"
                path = f"{out}/{s}/{version}/{os.path.basename(f['path'])}"
                rel = os.path.relpath(path, out)
                if not fetch(url, path, f["size"]):
                    log("FAILED", rel); bad += 1; continue
                if rel in listed: continue
                digest = sha256(path); want_digest = (f.get("lfs") or {}).get("oid")
                if want_digest and digest != want_digest:
                    log("SHA256 MISMATCH, file removed", rel); os.remove(path); bad += 1; continue
                with open(man, "a", encoding="utf-8") as m:
                    m.write(f"{s}\t{version}\t{rel}\t{url}\t{f['size']}\t{digest}\t{time.strftime('%Y-%m-%d %H:%M:%S')}\n")
                log("ok", rel, f["size"])
                time.sleep(1)
    sys.exit(1 if bad else 0)

if __name__ == "__main__":
    main()
