"""Download the scan PDF of each book in a list from the Internet Archive.

    python ocr_fetch.py <books.tsv> <out_dir>

<books.tsv> has a header and the archive identifier in its first column. For each book the
image PDF (the smallest PDF that is not a text PDF) is saved as <out_dir>/<identifier>.pdf.
Books already there are skipped, so the job can be run again after a failure. One book at a
time, with a pause between books and up to six tries per request (the archive often answers
with a time-out). Writes <out_dir>/fetch_log.tsv: identifier, status, file name, bytes.
"""
import json, os, sys, time, urllib.parse, urllib.request
UA = {"User-Agent": "research-downloader/1.0"}

def get(url, timeout):
    for attempt in range(6):
        try: return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout).read()
        except Exception as e:
            print("retry", url[:100], e, flush=True); time.sleep(30 * (attempt + 1))
    return None

def main():
    books, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    ids = [l.split("\t")[0].strip() for l in open(books, encoding="utf-8")][1:]
    with open(f"{out}/fetch_log.tsv", "a", encoding="utf-8") as log:
        for i in [x for x in ids if x]:
            pdf = f"{out}/{i}.pdf"
            if os.path.exists(pdf): continue
            m = get(f"https://archive.org/metadata/{i}/files", 120)
            files = [f for f in json.loads(m).get("result", []) if f["name"].lower().endswith(".pdf")] if m else []
            files = [f for f in files if "text" not in f.get("format", "").lower()] or files
            if not files:
                log.write(f"{i}\t{'no PDF' if m else 'no answer'}\t\t0\n"); log.flush(); continue
            f = min(files, key=lambda f: int(f.get("size", 0) or 0))
            data = get(f"https://archive.org/download/{i}/" + urllib.parse.quote(f["name"]), 900)
            if not data or data[:4] != b"%PDF":
                log.write(f"{i}\tdownload failed\t{f['name']}\t0\n"); log.flush(); continue
            open(pdf + ".part", "wb").write(data); os.replace(pdf + ".part", pdf)
            log.write(f"{i}\tok\t{f['name']}\t{len(data)}\n"); log.flush()
            print(i, "ok", len(data), flush=True); time.sleep(5)

if __name__ == "__main__":
    main()
