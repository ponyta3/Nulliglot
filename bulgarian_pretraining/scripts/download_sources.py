"""Download the raw files of the Bulgarian sources in survey/sources.md. Nothing is cleaned here.

    python download_sources.py <out_dir> [source ...]

Sources: wikimedia (Wikipedia, Wikisource, Wikibooks, Wikiquote, Wikinews dumps) and parlamint
(ParlaMint-BG 5.0, the plenary transcripts of the National Assembly). With no source named, both
are fetched. Files that are already present are skipped, so the script can be run again after a
failure.

Layout under <out_dir>:
  wikimedia/<wiki>-latest-pages-articles.xml.bz2 (+ sha1 list; page tables for Wikisource)
  parlamint/ParlaMint-BG.tgz
  manifest.tsv                every file fetched: source, path, URL, bytes, time
"""
import hashlib, os, sys, time, urllib.error, urllib.request

UA = "research-downloader/1.0"
OUT = sys.argv[1]
WANT = sys.argv[2:] or ["wikimedia", "parlamint"]

def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)

def manifest(source, path, url):
    with open(f"{OUT}/manifest.tsv", "a") as m:
        m.write(f"{source}\t{os.path.relpath(path, OUT)}\t{url}\t{os.path.getsize(path)}\t"
                f"{time.strftime('%Y-%m-%d %H:%M:%S')}\n")

def fetch(url, path, source, tries=4, pause=1.0):
    """Download url to path (skipped if present). Returns True when the file is there."""
    if os.path.exists(path) and os.path.getsize(path) > 0:
        return True
    os.makedirs(os.path.dirname(path), exist_ok=True)
    for t in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=120) as r, open(path + ".part", "wb") as o:
                while True:
                    b = r.read(1 << 20)
                    if not b: break
                    o.write(b)
            os.replace(path + ".part", path)
            manifest(source, path, url)
            time.sleep(pause)
            return True
        except urllib.error.HTTPError as e:
            log("HTTP", e.code, url)
            if e.code in (400, 401, 403, 404, 410): break      # refused or missing: do not retry
        except Exception as e:
            log("error", repr(e)[:120], url)
        time.sleep(10 * (t + 1))
    if os.path.exists(path + ".part"): os.remove(path + ".part")
    return False

def wikimedia():
    d = f"{OUT}/wikimedia"
    for w in ("bgwiki", "bgwikisource", "bgwikibooks", "bgwikiquote", "bgwikinews"):
        base = f"https://dumps.wikimedia.org/{w}/latest/{w}-latest-"
        names = ["pages-articles.xml.bz2", "sha1sums.txt"]
        if w == "bgwikisource": names += ["page.sql.gz", "page_props.sql.gz"]
        for n in names:
            ok = fetch(base + n, f"{d}/{w}-latest-{n}", "wikimedia")
            log(w, n, "ok" if ok else "FAILED")
        f, s = f"{d}/{w}-latest-pages-articles.xml.bz2", f"{d}/{w}-latest-sha1sums.txt"
        if os.path.exists(f) and os.path.exists(s):
            h = hashlib.sha1()
            with open(f, "rb") as i:
                for b in iter(lambda: i.read(1 << 20), b""): h.update(b)
            want = [l.split()[0] for l in open(s) if l.strip().endswith("pages-articles.xml.bz2")]
            log(w, "sha1", "matches" if want and want[0] == h.hexdigest() else f"NOT VERIFIED {want[:1]}")

def parlamint():
    # ParlaMint 5.0, http://hdl.handle.net/11356/2004 (CC BY 4.0). MD5 as listed on that page.
    url = ("https://www.clarin.si/repository/xmlui/bitstream/handle/11356/2004/"
           "ParlaMint-BG.tgz?sequence=4&isAllowed=y")
    path = f"{OUT}/parlamint/ParlaMint-BG.tgz"
    ok = fetch(url, path, "parlamint")
    log("parlamint", "ok" if ok else "FAILED")
    if ok:
        h = hashlib.md5()
        with open(path, "rb") as i:
            for b in iter(lambda: i.read(1 << 20), b""): h.update(b)
        want = "234dcc8823aec76838507c7b87c9a51e"
        log("parlamint md5", "matches" if h.hexdigest() == want else f"NOT VERIFIED {h.hexdigest()}")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for name in WANT:
        {"wikimedia": wikimedia, "parlamint": parlamint}[name]()
