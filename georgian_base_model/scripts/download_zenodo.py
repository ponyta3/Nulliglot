"""Download the Georgian-language theses that Business and Technology University (BTU) deposited
on Zenodo in its own community ("btu") under CC BY 4.0.

    python download_zenodo.py <raw_dir>

Asks the Zenodo search API for open records with language kat, keeps those that are in the
community btu, of type dissertation (thesis) and with licence cc-by-4.0, and saves their PDF
files to <raw_dir>/zenodo/files/<record id>_<file name> and one line per record to
<raw_dir>/zenodo/records.tsv (id, doi, year, licence, community, type, title, creators, files).
The licence is the one set on the record by the depositing university, not by a third party.
1.5 s between requests, generic User-Agent, files already on disk are not fetched again.
"""
import json, os, sys, time, urllib.parse, urllib.request

UA = "research-downloader/1.0"          # generic on purpose: no personal details
API = "https://zenodo.org/api/records"

def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=120) as r:
        return r.read()

def main():
    out = f"{sys.argv[1]}/zenodo"; os.makedirs(f"{out}/files", exist_ok=True)
    recs, page = [], 1
    while True:
        q = urllib.parse.urlencode({"q": "language:kat AND access_right:open", "size": 25, "page": page, "sort": "oldest"})
        hits = json.loads(get(f"{API}?{q}"))["hits"]["hits"]
        if not hits: break
        recs += hits; page += 1; time.sleep(1.5)
    n = 0
    with open(f"{out}/records.tsv", "w", encoding="utf-8") as o:
        o.write("id\tdoi\tyear\tlicence\tcommunity\ttype\ttitle\tcreators\tfiles\n")
        for h in sorted(recs, key=lambda h: h["id"]):
            m = h["metadata"]; lic = (m.get("license") or {}).get("id", "")
            com = ",".join(c.get("id", "") for c in m.get("communities", []))
            typ = m.get("resource_type", {}).get("subtype") or m.get("resource_type", {}).get("type", "")
            if lic != "cc-by-4.0" or "btu" not in com.split(",") or typ != "dissertation": continue
            names = []
            for f in h.get("files", []):
                if not f["key"].lower().endswith(".pdf"): continue
                name = f"{h['id']}_{f['key'].replace('/', '_')}"; path = f"{out}/files/{name}"; names.append(name)
                if os.path.exists(path): continue
                try:
                    body = get(f["links"]["self"])
                except Exception as e:
                    print(f"{h['id']}: {e!r}", flush=True); time.sleep(10); continue
                open(path, "wb").write(body); n += 1; time.sleep(1.5)
            title = " ".join(m.get("title", "").split()); cr = "; ".join(c.get("name", "") for c in m.get("creators", []))
            o.write(f"{h['id']}\t{h.get('doi', '')}\t{m.get('publication_date', '')[:4]}\t{lic}\t{com}\t{typ}\t{title}\t{cr}\t{' | '.join(names)}\n")
    print(f"records listed: {sum(1 for _ in open(f'{out}/records.tsv')) - 1}; files fetched in this run: {n}")

if __name__ == "__main__":
    main()
