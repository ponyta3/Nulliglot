"""Fetch the page pictures that fetch_wikisource_pages.py has not saved yet.

    python fetch_missing_pictures.py <books.tsv> <out_dir> [<seconds between pictures>]

fetch_wikisource_pages.py first saves the typed text of every chosen page (<out_dir>/text/<book>/<page>.wiki)
and then the pictures. From Hopper, Wikimedia refuses most picture requests with HTTP 429; from an ordinary
connection the same requests are served. This script reads the chosen pages from the text folders (no page
listing is repeated), asks once per book for the address of the scan file, and saves every missing
<out_dir>/img/<book>/<page>.jpg (1920 pixels wide). Books are taken in turn. One picture every 2 seconds unless
another wait is given; a refused request is tried again after a growing wait. Can be run again.
Appends to <out_dir>/pages.tsv: book, scan file, page, quality (left empty here), status.
User-Agent names the project page, as the Wikimedia policy asks.
"""
import csv, json, os, sys, time, urllib.parse, urllib.request

API = "https://hi.wikisource.org/w/api.php"
UA = {"User-Agent": "HindiOCRResearch/1.0 (https://github.com/ponyta3/Nulliglot) python-urllib"}

def get(url, raw=False, tries=6):
    for k in range(tries):
        try:
            b = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120).read()
            return b if raw else json.loads(b)
        except Exception as e:
            print("retry", url[:110], e, flush=True); time.sleep(30 * (k + 1))
    return None

def scan_url(name):
    j = get(API + "?" + urllib.parse.urlencode({"action": "query", "format": "json", "formatversion": 2,
                                                "titles": "File:" + name, "prop": "imageinfo", "iiprop": "url"}))
    try: return j["query"]["pages"][0]["imageinfo"][0]["url"].split("?")[0]
    except Exception: return None

def thumb(url, page, width=1920):
    head, h1, h2, name = url.rsplit("/", 3)
    return f"{head}/thumb/{h1}/{h2}/{name}/page{page}-{width}px-{name}.jpg"

def main():
    books, out = sys.argv[1:3]; wait = float(sys.argv[3]) if len(sys.argv) > 3 else 2.0
    rows = [r for r in csv.DictReader(open(books, encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE)
            if r["index"].lower().endswith((".pdf", ".djvu"))]
    log = open(f"{out}/pages.tsv", "a", encoding="utf-8"); plan = []; todo = 0
    for r in rows:
        b = r["file"]; d = f"{out}/text/{b}"
        if not os.path.isdir(d): continue
        miss = [n for n in sorted(int(f[:-5]) for f in os.listdir(d) if f.endswith(".wiki"))
                if not os.path.exists(f"{out}/img/{b}/{n:04d}.jpg")]
        if miss: plan.append([b, r["index"], None, miss]); todo += len(miss)
    print("books with missing pictures", len(plan), "pictures to fetch", todo, flush=True)
    done = failed = 0; k = 0
    while any(k < len(p[3]) for p in plan):
        for p in plan:
            b, name, url, miss = p
            if k >= len(miss): continue
            if url is None:
                url = p[2] = scan_url(name) or ""; time.sleep(1)
            if not url: continue
            n = miss[k]; fn = f"{out}/img/{b}/{n:04d}.jpg"; os.makedirs(os.path.dirname(fn), exist_ok=True)
            data = get(thumb(url, n), raw=True)
            ok = bool(data) and data[:2] == b"\xff\xd8"
            if ok: open(fn + ".part", "wb").write(data); os.replace(fn + ".part", fn)
            done += ok; failed += not ok
            log.write(f"{b}\t{name}\t{n}\t\t{'ok' if ok else 'failed'}\n"); log.flush(); time.sleep(wait)
        k += 1
        print("round", k, "done; saved", done, "failed", failed, "of", todo, flush=True)

main()
