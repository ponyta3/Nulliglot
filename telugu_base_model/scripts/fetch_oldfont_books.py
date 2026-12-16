"""Download the PDFs of a list of books (Wikimedia Commons files, Internet Archive files).

    python fetch_oldfont_books.py <books.tsv> <out_dir>

<books.tsv> has a header with the columns "identifier", "file_url" and "use". Each file with
use = yes is saved as <out_dir>/<identifier>.pdf. Files already there are skipped, so the job
can be run again. One file at a time with a pause between files; a refused or failed request is tried again up
to six times with a growing wait. Writes <out_dir>/fetch_log.tsv: identifier, status, bytes.
"""
import csv, os, sys, time, urllib.parse, urllib.request
UA = {"User-Agent": "research-downloader/1.0"}

def get(url):
    parts = urllib.parse.urlsplit(url)
    url = urllib.parse.urlunsplit(parts._replace(path=urllib.parse.quote(urllib.parse.unquote(parts.path))))
    for attempt in range(6):
        try: return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=600).read()
        except Exception as e:
            print("retry", url[:100], e, flush=True); time.sleep(60 * (attempt + 1))
    return None

def main():
    books, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    with open(f"{out}/fetch_log.tsv", "a", encoding="utf-8") as log:
        for r in csv.DictReader(open(books, encoding="utf-8"), delimiter="\t"):
            dst = f"{out}/{r['identifier']}.pdf"
            if os.path.exists(dst) or r["use"].strip().lower() != "yes" or not r["file_url"].strip(): continue
            data = get(r["file_url"].strip())
            if data is None or data[:4] != b"%PDF": status = "failed" if data is None else "not a PDF"
            else:
                open(dst + ".part", "wb").write(data); os.replace(dst + ".part", dst); status = "ok"
            log.write(f"{r['identifier']}\t{status}\t{len(data or b'')}\n"); log.flush()
            print(r["identifier"], status, len(data or b""), flush=True)
            time.sleep(8)

if __name__ == "__main__":
    main()
