"""Fetch proofread Hindi Wikisource pages as picture plus text, to train a Hindi-only OCR reader.

    python fetch_wikisource_pages.py <books.tsv> <out_dir> [<pages_per_book>]

<books.tsv> is data/clean/wikisource/clean_stats.tsv (column "index" names the scan file).
For each scan file the pages of the page namespace are listed through the hi.wikisource.org
API; pages marked proofread or validated (quality 3 or 4) are the candidates, and up to
<pages_per_book> of them (default 40), spread evenly over the book, are taken:
  <out_dir>/text/<book>/<page>.wiki   the page as the volunteers typed it (markup not removed)
  <out_dir>/img/<book>/<page>.jpg     the scan of that page, 1920 pixels wide, as Wikimedia serves it
One picture every 10 seconds and one listing request every 5 seconds (Wikimedia refuses faster
requests with HTTP 429; a refused request is tried again after a growing wait). Pages already saved are skipped, so
the job can be run again. Writes <out_dir>/pages.tsv: book, scan file, page, quality, status.
Books are taken in turn so that an early stop still leaves pages from many books.
User-Agent research-downloader/1.0.
"""
import csv, json, os, sys, time, urllib.parse, urllib.request

API = "https://hi.wikisource.org/w/api.php"; UA = {"User-Agent": "research-downloader/1.0"}

def get(url, raw=False, tries=10):
    for k in range(tries):
        try:
            b = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120).read()
            return b if raw else json.loads(b)
        except Exception as e:
            print("retry", url[:110], e, flush=True); time.sleep(60 * (k + 1))
    return None

def api(**q):
    return get(API + "?" + urllib.parse.urlencode({"action": "query", "format": "json", "formatversion": 2, **q}))

def book_pages(name):
    """Scan address and the proofread pages of one scan file: [(page number, quality, text)]."""
    j = api(titles="File:" + name, prop="imageinfo", iiprop="url"); time.sleep(5)
    try: url = j["query"]["pages"][0]["imageinfo"][0]["url"].split("?")[0]
    except Exception: return None, []
    pages = []; cont = {}
    while True:
        j = api(generator="allpages", gapnamespace=250, gapprefix=name + "/", gaplimit=50,
                prop="proofread|revisions", rvprop="content", rvslots="main", **cont)
        if j is None: break
        for p in j.get("query", {}).get("pages", []):
            try:
                n = int(p["title"].rsplit("/", 1)[1]); q = p.get("proofread", {}).get("quality", -1)
                text = p["revisions"][0]["slots"]["main"]["content"]
            except Exception: continue
            if q in (3, 4): pages.append((n, q, text))
        if "continue" not in j: break
        cont = j["continue"]; time.sleep(5)
    return url, sorted(pages)

def thumb(url, page, width=1920):
    head, h1, h2, name = url.rsplit("/", 3)
    return f"{head}/thumb/{h1}/{h2}/{name}/page{page}-{width}px-{name}.jpg"

def main():
    books, out = sys.argv[1:3]; per = int(sys.argv[3]) if len(sys.argv) > 3 else 40
    os.makedirs(out, exist_ok=True)
    rows = [r for r in csv.DictReader(open(books, encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE)
            if r["index"].lower().endswith((".pdf", ".djvu"))]
    log = open(f"{out}/pages.tsv", "a", encoding="utf-8"); plan = []
    for r in rows:
        b = r["file"]; url, pages = book_pages(r["index"])
        if not pages: log.write(f"{b}\t{r['index']}\t\t\tno proofread pages or no scan\n"); log.flush(); continue
        step = max(1, len(pages) / per); chosen = [pages[int(i * step)] for i in range(min(per, len(pages)))]
        os.makedirs(f"{out}/text/{b}", exist_ok=True); os.makedirs(f"{out}/img/{b}", exist_ok=True)
        for n, q, text in chosen:
            open(f"{out}/text/{b}/{n:04d}.wiki", "w", encoding="utf-8").write(text)
        plan.append((b, r["index"], url, [(n, q) for n, q, _ in chosen]))
        print("listed", b, len(pages), "proofread,", len(chosen), "taken", flush=True); time.sleep(5)
    for k in range(per):
        for b, name, url, chosen in plan:
            if k >= len(chosen): continue
            n, q = chosen[k]; fn = f"{out}/img/{b}/{n:04d}.jpg"
            if os.path.exists(fn): continue
            data = get(thumb(url, n), raw=True, tries=5)
            ok = bool(data) and data[:2] == b"\xff\xd8"
            if ok: open(fn + ".part", "wb").write(data); os.replace(fn + ".part", fn)
            log.write(f"{b}\t{name}\t{n}\t{q}\t{'ok' if ok else 'failed'}\n"); log.flush(); time.sleep(10)
        print("round", k + 1, "of", per, "done", flush=True)

main()
