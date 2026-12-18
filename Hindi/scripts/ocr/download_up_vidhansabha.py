"""Download the page pictures of the Uttar Pradesh Vidhan Sabha proceedings, 1947 to 1965.

    python download_up_vidhansabha.py <out_dir> [<first_year> <last_year>]

Source: upvidhansabhaproceedings.gov.in (the Assembly's own digitised proceedings). Every
sitting day is one "book" of page pictures, named <year>_<session>_<volume>_<part>. The
site lists the books of a year, and each book's page count stands in its viewer settings.
A page is saved as <out_dir>/img/<year>/<book>/<page, four digits>.jpg (the 1891 x 2877
picture, about 230 dpi). <out_dir>/books.tsv gets one row per book: year, book, sitting
date, pages in the viewer, pages saved, status (the viewer counts one or two blank end
pages that have no picture). Pages already saved are skipped, so the job can be run
again. Years are taken from the last to the first. One request at a time, one second
between pages. User-Agent research-downloader/1.0.

Why these years: a government work is protected for 60 years from publication (Indian
Copyright Act, section 28), so proceedings printed in 1965 or earlier are in the public
domain in 2026. The site's own text search covers headings only; the page text does not
exist as text. Nothing here is corpus text yet: the pages must be read by the Hindi-only
readers and pass the accuracy test of condition 5 first.
"""
import http.cookiejar, os, re, sys, time, urllib.error, urllib.parse, urllib.request

SITE = "https://upvidhansabhaproceedings.gov.in"
UA = {"User-Agent": "research-downloader/1.0"}
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))

def get(url, data=None, tries=6):
    for k in range(tries):
        try:
            return opener.open(urllib.request.Request(url, data=data, headers=UA), timeout=180).read()
        except urllib.error.HTTPError as e:
            if e.code == 404: return None          # no such page: do not ask again
            print("retry", url[:110], e, flush=True); time.sleep(20 * (k + 1))
        except Exception as e:
            print("retry", url[:110], e, flush=True); time.sleep(20 * (k + 1))
    return None

def year_books(portlet, year):
    """[(book, sitting date)] of one year, in the order of the site."""
    url = (f"{SITE}/web/guest/assembly-debates?p_p_id={portlet}&p_p_lifecycle=2&p_p_state=normal"
           "&p_p_mode=view&p_p_resource_id=byYear&p_p_cacheability=cacheLevelPage")
    b = get(url, data=urllib.parse.urlencode({f"_{portlet}_year": year}).encode())
    if b is None: return None
    s = b.decode("utf-8", "replace"); out = []; seen = set()
    for m in re.finditer(r'data-url="[^"]*/new_flipbooks/([^/"]+)/[^"]*"[^>]*>\s*([^<]*)<', s):
        if m.group(1) not in seen:
            seen.add(m.group(1)); out.append((m.group(1), " ".join(m.group(2).split())))
    return out

def main():
    out = sys.argv[1]; y0, y1 = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (1947, 1965)
    os.makedirs(out, exist_ok=True)
    done = set()
    if os.path.exists(f"{out}/books.tsv"):
        done = {l.split("\t")[1] for l in open(f"{out}/books.tsv", encoding="utf-8") if l.rstrip().endswith("\tok")}
    log = open(f"{out}/books.tsv", "a", encoding="utf-8")
    page = get(f"{SITE}/web/guest/assembly-debates")
    m = re.search(r"com_semanticbits_upla_library_AssemblyDebatePortlet_INSTANCE_\w+?(?=_|&|\")", (page or b"").decode("utf-8", "replace"))
    if not m: sys.exit("the list page did not load or has changed")
    portlet = m.group(0)
    for year in range(y1, y0 - 1, -1):
        books = year_books(portlet, year)
        if books is None: print("LIST FAILED", year, flush=True); continue
        print("year", year, "books", len(books), flush=True)
        for book, date in books:
            if book in done: continue
            cfg = get(f"{SITE}/fs/new_flipbooks/{book}/ebook/1/EBookFile/javascript/config.js")
            n = re.search(r"totalPageCount\D+(\d+)", (cfg or b"").decode("utf-8", "replace"))
            if not n:
                log.write(f"{year}\t{book}\t{date}\t\t0\tno page count\n"); log.flush(); continue
            n = int(n.group(1)); d = f"{out}/img/{year}/{book}"; os.makedirs(d, exist_ok=True); saved = 0; missing = []
            for p in range(1, n + 1):
                fn = f"{d}/{p:04d}.jpg"
                if os.path.exists(fn): saved += 1; continue
                data = get(f"{SITE}/fs/books/{book}/jpeg/{book}_{p}.jpg", tries=3)
                if data and data[:2] == b"\xff\xd8":
                    open(fn + ".part", "wb").write(data); os.replace(fn + ".part", fn); saved += 1
                else: missing.append(p)
                time.sleep(1)
            # the viewer pads a book to an even number of pages with one or two blank ones at
            # the end, which have no picture: a book is complete when only those are missing
            status = "ok" if saved and all(p > n - 2 for p in missing) else "incomplete"
            log.write(f"{year}\t{book}\t{date}\t{n}\t{saved}\t{status}\n"); log.flush()
            print(book, date, n, saved, status, flush=True)

if __name__ == "__main__":
    main()
