"""Download the Lok Sabha debate scans of 1952 to 1965 (original-language records).

    python download_parliament.py <out_dir> [<first_year> <last_year>]

Source: elibrary.sansad.in (DSpace). For each year the records are listed 100 at a time and
every file of the ORIGINAL bundle is saved as <out_dir>/pdf/<year>/<record id>_<k>.pdf.
<out_dir>/records.tsv gets one row per file: year, record id, date, type, title, file name,
bytes, saved path, status. Files already saved are skipped, so the job can be run again.
One request at a time, one second between records. User-Agent research-downloader/1.0.
Nothing here is corpus text yet: the scans must pass an OCR accuracy test first.
"""
import json, os, sys, time, urllib.parse, urllib.request

E = "https://elibrary.sansad.in/server/api"; SCOPE = "03c67f26-e547-4c6f-914d-e4b443281a8c"
UA = {"User-Agent": "research-downloader/1.0"}

def get(url, raw=False, tries=6):
    for k in range(tries):
        try:
            b = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=600).read()
            return b if raw else json.loads(b)
        except Exception as e:
            print("retry", url[:110], e, flush=True); time.sleep(20 * (k + 1))
    return None

def main():
    out = sys.argv[1]; y0, y1 = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (1952, 1965)
    os.makedirs(out, exist_ok=True)
    seen = set()
    if os.path.exists(f"{out}/records.tsv"):
        seen = {l.split("\t")[7] for l in open(f"{out}/records.tsv", encoding="utf-8") if l.rstrip().endswith("\tok")}
    log = open(f"{out}/records.tsv", "a", encoding="utf-8")
    for year in range(y0, y1 + 1):
        os.makedirs(f"{out}/pdf/{year}", exist_ok=True)
        q = {"scope": SCOPE, "f.dateIssued": f"[{year} TO {year}],equals", "f.language": "Original,equals",
             "size": 100, "sort": "dc.date.issued,ASC"}
        page = 0; pages = 1; n = 0
        while page < pages:
            j = get(f"{E}/discover/search/objects?{urllib.parse.urlencode({**q, 'page': page})}")
            if j is None: print("LIST FAILED", year, page, flush=True); page += 1; continue
            res = j["_embedded"]["searchResult"]; pages = res["page"]["totalPages"]
            for o in res["_embedded"].get("objects", []):
                io = o["_embedded"]["indexableObject"]; md = io["metadata"]; k = 0
                bundles = get(io["_links"]["bundles"]["href"])
                for bu in (bundles or {}).get("_embedded", {}).get("bundles", []):
                    if bu["name"] != "ORIGINAL": continue
                    files = get(bu["_links"]["bitstreams"]["href"])
                    for bs in (files or {}).get("_embedded", {}).get("bitstreams", []):
                        k += 1; fn = f"pdf/{year}/{io['id']}_{k}.pdf"
                        if fn in seen and os.path.exists(f"{out}/{fn}"): continue
                        data = get(bs["_links"]["content"]["href"], raw=True)
                        status = "ok" if data and data[:4] == b"%PDF" else "failed"
                        if status == "ok":
                            open(f"{out}/{fn}.part", "wb").write(data); os.replace(f"{out}/{fn}.part", f"{out}/{fn}")
                        row = [year, io["id"], md.get("dc.date.issued", [{}])[0].get("value", ""), md.get("dc.type", [{}])[0].get("value", ""),
                               " ".join((io.get("name") or "").split())[:150], " ".join((bs.get("name") or "").split()), bs.get("sizeBytes", ""), fn, status]
                        log.write("\t".join(map(str, row)) + "\n"); log.flush(); n += 1
                time.sleep(1)
            page += 1
        print("year", year, "files handled", n, flush=True)

main()
