"""Download the Wikisource scans of one set and cut each down to the pages still to be read.

    python wsun_fetch.py <files.tsv> <pages_wanted.tsv> <set> <out_dir> [pdf|djvu|all|pictures] [<identifier>]

<files.tsv> and <pages_wanted.tsv> come from wsun_list.py. For each book of <set> (only those of
the kind named, default all; or only the one book named):
  PDF   the file is downloaded from Wikimedia and a PDF holding only the wanted pages, in scan
        order, is saved as <out_dir>/<identifier>.pdf. The pages themselves are not changed, so
        a scanned page is still the scan image. The full file is not kept.
  DjVu  (our tools cannot open DjVu) the wanted pages are fetched as the page pictures that
        Wikimedia serves, 1920 pixels wide, one request every 10 seconds (faster requests are
        refused), and put into
        <out_dir>/<identifier>.pdf one picture per page.
  pictures  every book of the set, PDF or DjVu, is fetched the DjVu way, as page pictures.
        Wikimedia refuses bulk downloads of whole files (HTTP 429) and names page pictures in
        its standard sizes as the way to use instead; only the wanted pages are asked for.
Page k of the saved PDF is the page of the scan given in <pages_wanted.tsv> (page_in_pdf k).
If the file has fewer pages than the list expects, wanted pages beyond its end are not there;
the log then says so and the book is NOT saved, because its page numbers could not be trusted.
Books already saved are skipped, so the job can be run again. One file at a time, a pause
between files, up to six tries per request. User-Agent research-downloader/1.0.
Writes <out_dir>/fetch_log.tsv: identifier, status, file name, bytes downloaded, pages in the
file, pages saved.
"""
import csv, os, sys, time, urllib.parse, urllib.request
import pymupdf

UA = {"User-Agent": "research-downloader/1.0"}

def get(url, timeout, tries=6):
    for attempt in range(tries):
        try: return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout).read()
        except Exception as e:
            print("retry", url[:120], e, flush=True); time.sleep(30 * (attempt + 1))
    return None

def thumb(url, page, width=1920):
    """Address of the picture of one page of a DjVu file (page from 1)."""
    head, h1, h2, name = url.rsplit("/", 3)
    return f"{head}/thumb/{h1}/{h2}/{name}/page{page}-{width}px-{name}.jpg"

def main():
    files, wanted, which, out = sys.argv[1:5]; kind = sys.argv[5] if len(sys.argv) > 5 else "all"; only = sys.argv[6] if len(sys.argv) > 6 else None
    os.makedirs(out, exist_ok=True)
    pymupdf.TOOLS.mupdf_display_errors(False)
    want = {}
    for r in csv.DictReader(open(wanted, encoding="utf-8"), delimiter="\t"):
        want.setdefault(r["identifier"], []).append((int(r["page_in_pdf"]), int(r["page_in_scan"])))
    books = [r for r in csv.DictReader(open(files, encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE) if r["set"] == which and only in (None, r["identifier"]) and kind in ("all", "pictures", r["kind"])]
    with open(f"{out}/fetch_log.tsv", "a", encoding="utf-8") as log:
        def note(i, status, name="", size=0, n=0, kept=0):
            log.write(f"{i}\t{status}\t{name}\t{size}\t{n}\t{kept}\n"); log.flush(); print(i, status, size, n, kept, flush=True)
        for b in books:
            i = b["identifier"]; pdf = f"{out}/{i}.pdf"
            if os.path.exists(pdf): continue
            pages = [p for _, p in sorted(want.get(i, []))]
            if not pages: note(i, "no pages wanted"); continue
            if b["kind"] == "pdf" and kind != "pictures":
                data = get(b["address"], 1800)
                if not data or data[:4] != b"%PDF": note(i, "download failed", b["file"]); continue
                try:
                    doc = pymupdf.open(stream=data, filetype="pdf"); n = len(doc)
                    if n != int(b["file_pages"]) or pages[-1] > n:
                        note(i, "page count differs from the list", b["file"], len(data), n); continue
                    doc.select([p - 1 for p in pages])
                    doc.save(pdf + ".part", garbage=3, deflate=False)
                    kept = len(pymupdf.open(pdf + ".part"))
                except Exception as e:
                    note(i, f"cannot cut: {type(e).__name__} {str(e)[:80]}", b["file"], len(data)); continue
                if kept != len(pages):
                    os.remove(pdf + ".part"); note(i, "cut file has the wrong number of pages", b["file"], len(data), n, kept); continue
                os.replace(pdf + ".part", pdf); note(i, "ok", b["file"], len(data), n, kept); time.sleep(5)
            else:
                doc = pymupdf.open(); size = 0; bad = None
                for p in pages:
                    data = get(thumb(b["address"], p), 180)
                    if not data: bad = p; break
                    try:
                        im = pymupdf.open(stream=data, filetype="jpg"); r = im[0].rect
                        doc.new_page(width=r.width, height=r.height).insert_image(r, stream=data)
                    except Exception as e:
                        bad = p; print(i, "bad picture", p, e, flush=True); break
                    size += len(data); time.sleep(10)
                if bad is not None: note(i, f"page picture {bad} failed", b["file"], size, int(b["file_pages"]), len(doc)); continue
                doc.save(pdf + ".part", deflate=False); os.replace(pdf + ".part", pdf)
                note(i, "ok", b["file"], size, int(b["file_pages"]), len(pages))

if __name__ == "__main__":
    main()
