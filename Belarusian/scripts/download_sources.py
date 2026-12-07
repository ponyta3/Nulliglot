"""Download raw source files for the Belarusian corpus. Nothing is cleaned here.

    python download_sources.py <out_dir> [source ...]

Sources: wikimedia (the Belarusian Wikisource, Wikibooks, Wikiquote and the two Wikipedias,
dumps of 1 December 2026), knihi (public-domain authors of knihi.com). With no source named, only wikimedia is fetched. Files that are already
present are skipped, so the script can be run again after a failure.

A source is a function of this file with the same name and no arguments (see SOURCE FUNCTIONS
below). To add one, add a function; nothing else has to change. Use fetch() so that the file
is resumable and listed in the manifest.

Layout under <out_dir>:
  wikimedia/<wiki>-20261201-<file>   dump files, with the sha1 list of each wiki
  manifest.tsv                       every file fetched: source, path, URL, bytes, time

Per wiki:
  every wiki      pages-articles.xml.bz2   current text of every page
  Wikisource      page.sql.gz, page_props.sql.gz, categorylinks.sql.gz, linktarget.sql.gz
  Wikipedia       stub-meta-history.xml.gz   every revision without text: who created each
                                             article and when
                  change_tag.sql.gz, change_tag_def.sql.gz   revision tags (used to drop
                                             articles made with the Content Translation tool)
                  page.sql.gz, page_props.sql.gz (disambiguation pages),
                  categorylinks.sql.gz, linktarget.sql.gz (categories),
                  user_groups.sql.gz (accounts with the bot flag)
"""
import hashlib, os, sys, time, urllib.error, urllib.parse, urllib.request

UA = "research-downloader/1.0"          # generic on purpose: no personal details
OUT = sys.argv[1] if len(sys.argv) > 1 else "."
WANT = sys.argv[2:] or ["wikimedia"]

def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)

def manifest(source, path, url):
    with open(f"{OUT}/manifest.tsv", "a") as m:
        m.write(f"{source}\t{os.path.relpath(path, OUT)}\t{url}\t{os.path.getsize(path)}\t"
                f"{time.strftime('%Y-%m-%d %H:%M:%S')}\n")

def fetch(url, path, source, tries=4, pause=1.0):
    """Download url to path (skipped if present). Returns True when the file is there. An
    interrupted download leaves <path>.part, which is continued from where it stopped when
    the server accepts a Range request."""
    if os.path.exists(path) and os.path.getsize(path) > 0:
        return True
    os.makedirs(os.path.dirname(path), exist_ok=True)
    part = path + ".part"
    for t in range(tries):
        try:
            have = os.path.getsize(part) if os.path.exists(part) else 0
            h = {"User-Agent": UA}
            if have: h["Range"] = f"bytes={have}-"
            safe = urllib.parse.quote(url, safe=":/?&=%#,()'!*@+;~")     # page names with Cyrillic letters
            with urllib.request.urlopen(urllib.request.Request(safe, headers=h), timeout=120) as r:
                mode = "ab" if have and r.status == 206 else "wb"
                with open(part, mode) as o:
                    while True:
                        b = r.read(1 << 20)
                        if not b: break
                        o.write(b)
            os.replace(part, path)
            manifest(source, path, url)
            time.sleep(pause)
            return True
        except urllib.error.HTTPError as e:
            log("HTTP", e.code, url)
            if e.code == 416 and os.path.exists(part): os.remove(part)   # bad range: start again
            elif e.code in (400, 401, 403, 404, 410): break              # refused or missing: do not retry
        except Exception as e:
            log("error", repr(e)[:120], url)
        time.sleep(10 * (t + 1))
    return False

def sha1(path):
    h = hashlib.sha1()
    with open(path, "rb") as i:
        for b in iter(lambda: i.read(1 << 20), b""): h.update(b)
    return h.hexdigest()

# ---------------------------------------------------------------- SOURCE FUNCTIONS

DUMP_DATE = "20261201"
WIKIS = {                                   # in fetch order: the small ones first
    "bewikisource": ["pages-articles.xml.bz2", "page.sql.gz", "page_props.sql.gz",
                     "categorylinks.sql.gz", "linktarget.sql.gz"],
    "bewikibooks": ["pages-articles.xml.bz2"],
    "bewikiquote": ["pages-articles.xml.bz2"],
}
_WP = ["pages-articles.xml.bz2", "page.sql.gz", "page_props.sql.gz", "change_tag_def.sql.gz",
       "change_tag.sql.gz", "linktarget.sql.gz", "categorylinks.sql.gz", "user_groups.sql.gz",
       "stub-meta-history.xml.gz"]
# Two Wikipedias: bewiki in the official spelling (narkamauka) and be_x_oldwiki (the dump name
# of be-tarask.wikipedia.org) in the classical spelling (tarashkevitsa). Both are Belarusian.
WIKIS["be_x_oldwiki"] = _WP
WIKIS["bewiki"] = _WP
# Not fetched: Belarusian Wiktionary (dictionary entries, not running text).

def wikimedia():
    """The dumps of DUMP_DATE (a fixed date, so that a rerun gives the same files). Every file is
    checked against the sha1 list published with the dump; a file that does not match is
    renamed to <file>.bad and reported."""
    d = f"{OUT}/wikimedia"; bad = 0
    for w, names in WIKIS.items():
        base = f"https://dumps.wikimedia.org/{w}/{DUMP_DATE}/{w}-{DUMP_DATE}-"
        sums = f"{d}/{w}-{DUMP_DATE}-sha1sums.txt"
        fetch(base + "sha1sums.txt", sums, "wikimedia")
        want = {}
        if os.path.exists(sums):
            for l in open(sums):
                p = l.split()
                if len(p) == 2: want[p[1]] = p[0]
        for n in names:
            f = f"{d}/{w}-{DUMP_DATE}-{n}"
            if not fetch(base + n, f, "wikimedia"):
                log(w, n, "FAILED"); bad += 1; continue
            got = sha1(f); exp = want.get(os.path.basename(f))
            if exp == got: state = "sha1 matches"
            elif exp is None: state = "sha1 NOT VERIFIED (file not in the list)"; bad += 1
            else:
                os.replace(f, f + ".bad"); bad += 1
                state = f"sha1 WRONG (list has {exp}, file has {got}); renamed to .bad"
            log(w, n, os.path.getsize(f) if os.path.exists(f) else 0, "bytes,", state)
    log("wikimedia:", "all files verified" if not bad else f"{bad} files failed or not verified")

def knihi():
    """knihi.com (Belaruskaja Palichka): the text pages of the authors marked take=yes in
    survey/knihi_authors.tsv (died in 1973 or earlier; made by knihi_authors.py) and of the
    folk-works section. Only items offered as text (the list shows an epub link) are taken;
    scans (pdf, djvu) and audio are not. robots.txt forbids only /php/; one request every
    1.5 seconds."""
    import csv, re
    d = f"{OUT}/knihi"; here = os.path.dirname(os.path.abspath(__file__))
    slugs = [r["slug"] for r in csv.DictReader(open(f"{here}/../survey/knihi_authors.tsv", encoding="utf-8"), delimiter="\t")
             if r["take"] == "yes"] + ["Bielaruskaja_Narodnaja_Tvorcasc"]
    item = re.compile(r'href="/([A-Za-z0-9_\-]+)/([^"/]+)\.epub"')
    pages = fails = 0
    for n, slug in enumerate(slugs):
        idx = f"{d}/{slug}/index.html"
        if not fetch(f"https://knihi.com/{slug}/", idx, "knihi", pause=1.5):
            log(slug, "author page FAILED"); fails += 1; continue
        names = sorted({m.group(2) for m in item.finditer(open(idx, encoding="utf-8", errors="replace").read()) if m.group(1) == slug})
        for name in names:
            if fetch(f"https://knihi.com/{slug}/{name}.html", f"{d}/{slug}/{name}.html", "knihi", pause=1.5): pages += 1
            else: fails += 1
        log(f"{n + 1}/{len(slugs)}", slug, len(names), "texts")
    log("knihi:", pages, "text pages present,", fails, "failed")

# (other sources: add a function here, named as the source is named on the command line)

# ---------------------------------------------------------------- dispatch

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for s in WANT:
        f = globals().get(s)
        if not callable(f) or s.startswith("_"):
            sys.exit(f"unknown source: {s}")
        log("=== ", s)
        f()
    log("finished")
