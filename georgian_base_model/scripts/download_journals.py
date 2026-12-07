"""Download the open-access journals for the Georgian corpus. Nothing is cleaned here.

    python download_journals.py <out_dir> [stage ...] [--journals a,b,...]

<out_dir> is data/raw/journals. Stages, run in this order when none is named:

  oai         every record of each journal through its OAI-PMH feed (oai_dc), and the list of
              sections (ListSets)
  pages       the article page of every record (the licence printed on the page is read from
              it, and the links to the full-text files)
  records     no download: reads the two stages above and writes the per-article licence table
              survey/exclusions/journal_records.tsv (see journal_records.py, which this calls)
  galleys     the full-text file (PDF, or HTML where there is no PDF) of every article that is
              IN in that table
  constcourt  Journal of Constitutional Law (Constitutional Court): the journal page and the
              PDF of every issue. This site is not an Open Journal Systems site.

Files that are already present are skipped, so the script can be run again after a failure.
Politeness: one request at a time per host, at least one second apart, or the Crawl-delay of
the site's robots.txt when that is longer; paths disallowed by robots.txt are not fetched. The
hosts are worked in parallel (one thread per host).

Layout under <out_dir>:
  <journal>/oai/records_NNN.xml    OAI-PMH ListRecords answers, as received
  <journal>/oai/sets.xml           OAI-PMH ListSets answer (section names)
  <journal>/pages/<id>.html        article page of record <id>
  <journal>/<id>.pdf | <id>.html   full text of an IN article
  <journal>/galleys.tsv            record id, galley label, galley URL, file (every galley tried)
  constcourt/journal.html, journal_editions.html   journal page (licence statement), list of issues
  constcourt/<issue>/issue.html    page of one issue
  constcourt/<issue>/NN.pdf        every PDF linked from that page (whole issue, single articles)
  constcourt/<issue>/files.tsv     file, link text on the issue page, URL
  manifest.tsv                     every file fetched: journal, path, URL, bytes, time
"""
import argparse, html, os, re, subprocess, sys, threading, time, urllib.error, urllib.parse, urllib.request, urllib.robotparser

UA = "research-downloader/1.0"

# name -> OAI-PMH base (Open Journal Systems). The licence is decided per record, not here.
JOURNALS = {
    "healthecosoc": "https://heconomic.cu.edu.ge/index.php/healthecosoc",
    "lawandworld": "https://lawandworld.ge/index.php/law",
    "hos": "https://hos.openjournals.ge/index.php/hos",
    "orbeliani": "https://journals.sabauni.edu.ge/index.php/jo",
    "legalmethods": "https://journals.sabauni.edu.ge/index.php/lm",
    "dialogue": "https://journals.sabauni.edu.ge/index.php/jd",
    "kly": "https://yearbook.openjournals.ge/index.php/kly",
    "adr": "https://adryearbook.tsu.ge/index.php/ADR",
    "philosophy": "https://philosophy.journals.humanities.tsu.ge/index.php/philosophy",
    "apk": "https://openjournals.ge/index.php/apk",
    "icl": "https://openjournals.ge/index.php/icl",
    "linguistics": "https://openjournals.ge/index.php/linguistics",
    "zneni": "https://openjournals.ge/index.php/zneni",
    "eeu": "https://journals.eeu.edu.ge/index.php/collection-of-scientific-papers",
    # added 7 Dec 2026 (fourth search round, survey/search_round4_scholarly.md)
    "eugb": "https://eugb.ge/index.php/111",
    "interpretation": "https://interpretation.tsu.ge/index.php/main",
    "civres": "https://civilizationresearches.journals.humanities.tsu.ge/index.php/civilizationresearches",
}
CONSTCOURT = "https://constcourt.ge/ka/journal"

_lock = threading.Lock()
_hosts = {}          # host -> dict(lock, last, delay, robots)

def log(*a):
    with _lock:
        print(time.strftime("%H:%M:%S"), *a, flush=True)

def _host(url):
    h = urllib.parse.urlsplit(url).netloc
    with _lock:
        if h not in _hosts:
            _hosts[h] = dict(lock=threading.Lock(), last=0.0, delay=1.0, robots=None)
            first = True
        else:
            first = False
    st = _hosts[h]
    if first:
        with st["lock"]:
            rp = urllib.robotparser.RobotFileParser()
            try:
                req = urllib.request.Request(f"https://{h}/robots.txt", headers={"User-Agent": UA})
                with urllib.request.urlopen(req, timeout=60) as r:
                    rp.parse(r.read().decode("utf-8", "replace").splitlines())
                d = rp.crawl_delay(UA)
                if d: st["delay"] = max(1.0, float(d))
                st["robots"] = rp
            except urllib.error.HTTPError as e:
                if e.code not in (404, 410): raise        # no robots.txt: nothing is disallowed
            st["last"] = time.time()
            log("host", h, "delay", st["delay"], "s")
    return st

def manifest(out, journal, path, url):
    with _lock:
        with open(f"{out}/manifest.tsv", "a", encoding="utf-8") as m:
            m.write(f"{journal}\t{os.path.relpath(path, out)}\t{url}\t{os.path.getsize(path)}\t"
                    f"{time.strftime('%Y-%m-%d %H:%M:%S')}\n")

def fetch(out, url, path, journal, tries=4, limit=80 << 20):
    """Download url to path (skipped if present). Returns True when the file is there."""
    if os.path.exists(path) and os.path.getsize(path) > 0:
        return True
    os.makedirs(os.path.dirname(path), exist_ok=True)
    st = _host(url)
    if st["robots"] is not None and not st["robots"].can_fetch(UA, url):
        log("robots.txt disallows", url); return False
    for t in range(tries):
        with st["lock"]:
            wait = st["last"] + st["delay"] - time.time()
            if wait > 0: time.sleep(wait)
            try:
                req = urllib.request.Request(url, headers={"User-Agent": UA})
                n = 0
                with urllib.request.urlopen(req, timeout=120) as r, open(path + ".part", "wb") as o:
                    while True:
                        b = r.read(1 << 20)
                        if not b: break
                        n += len(b)
                        if n > limit: raise ValueError("file over the size limit")
                        o.write(b)
                os.replace(path + ".part", path)
                st["last"] = time.time()
                manifest(out, journal, path, url)
                return True
            except urllib.error.HTTPError as e:
                st["last"] = time.time()
                log("HTTP", e.code, url)
                if e.code in (400, 401, 403, 404, 410): break      # refused or missing: do not retry
            except Exception as e:
                st["last"] = time.time()
                log("error", repr(e)[:120], url)
        time.sleep(10 * (t + 1))
    if os.path.exists(path + ".part"): os.remove(path + ".part")
    return False

def read(path):
    return open(path, encoding="utf-8", errors="replace").read()

# ---------------------------------------------------------------- stages

def oai(out, j):
    base, d = JOURNALS[j], f"{out}/{j}/oai"
    fetch(out, base + "/oai?verb=ListSets", f"{d}/sets.xml", j)
    url, k = base + "/oai?verb=ListRecords&metadataPrefix=oai_dc", 1
    while True:
        f = f"{d}/records_{k:03d}.xml"
        if not fetch(out, url, f, j): log(j, "OAI page failed", k); break
        m = re.search(r"<resumptionToken[^>]*>([^<]+)</resumptionToken>", read(f))
        if not m: break
        url = base + "/oai?verb=ListRecords&resumptionToken=" + urllib.parse.quote(html.unescape(m.group(1)))
        k += 1
    log(j, "oai:", k, "pages")

def record_ids(out, j):
    """(record id, article page URL) of every live record in the saved OAI answers."""
    ids = []
    k = 1
    while os.path.exists(f"{out}/{j}/oai/records_{k:03d}.xml"):
        for r in re.findall(r"(?s)<record>.*?</record>", read(f"{out}/{j}/oai/records_{k:03d}.xml")):
            if 'status="deleted"' in r: continue
            m = re.search(r"<identifier>[^<]*?article/(\d+)</identifier>", r)
            if m: ids.append((m.group(1), f"{JOURNALS[j]}/article/view/{m.group(1)}"))
        k += 1
    return ids

def pages(out, j):
    ids = record_ids(out, j)
    n = sum(fetch(out, u, f"{out}/{j}/pages/{i}.html", j) for i, u in ids)
    log(j, "pages:", n, "of", len(ids))

GALLEY = re.compile(r'<a[^>]+class="[^"]*obj_galley_link[^"]*"[^>]*>', re.S)

def galley_links(page, rid, relations):
    """Full-text links of record rid: (label, URL, kind), PDFs first. They are read from the
    article page (links with a "galley" class that point to .../article/view/<rid>/<galley>;
    some sites serve these from a second host name) and from the dc:relation fields of the OAI
    record, which name the galleys also where the page of the default language shows none."""
    out, seen = [], set()
    for m in re.finditer(r'(?s)<a\b([^>]*\bclass="[^"]*galley[^"]*"[^>]*)>(.*?)</a>', page):
        href = re.search(r'href="([^"]+)"', m.group(1))
        if not href: continue
        u = html.unescape(href.group(1))
        g = re.search(rf"/article/view/{rid}/(\d+)$", u)
        if not g or g.group(1) in seen: continue
        seen.add(g.group(1))
        label = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", m.group(2))).strip()
        kind = "pdf" if "pdf" in m.group(1).lower() or "pdf" in label.lower() else "other"
        out.append((label, u, kind))
    for u, fmt in relations:
        g = re.search(rf"/article/view/{rid}/(\d+)$", u)
        if g and g.group(1) not in seen:
            seen.add(g.group(1)); out.append(("(OAI dc:relation)", u, "pdf" if "pdf" in fmt else "other"))
    return sorted(out, key=lambda x: x[2] != "pdf")

def oai_relations(out, j):
    """record id -> [(galley URL, formats of the record)] from the saved OAI answers."""
    rel, k = {}, 1
    while os.path.exists(f"{out}/{j}/oai/records_{k:03d}.xml"):
        for r in re.findall(r"(?s)<record>.*?</record>", read(f"{out}/{j}/oai/records_{k:03d}.xml")):
            m = re.search(r"<identifier>[^<]*?article/(\d+)</identifier>", r)
            if not m: continue
            fmt = " ".join(re.findall(r"<dc:format[^>]*>([^<]*)", r))
            rel[m.group(1)] = [(html.unescape(u), fmt) for u in re.findall(r"<dc:relation[^>]*>([^<]*)", r)]
        k += 1
    return rel

def galleys(out, j, table):
    """Full text of the IN records of journal j. `table` is survey/exclusions/journal_records.tsv."""
    want = []
    for l in open(table, encoding="utf-8"):
        p = l.rstrip("\n").split("\t")
        if p[0] == j and p[-1].startswith("in"): want.append(p[1])
    n, rows, rel = 0, [], oai_relations(out, j)
    for i in want:
        pg = f"{out}/{j}/pages/{i}.html"
        if not os.path.exists(pg): log(j, i, "no article page"); continue
        links = galley_links(read(pg), i, rel.get(i, []))
        got = False
        for k, (label, u, kind) in enumerate(links):
            # /article/view/<id>/<galley> is the viewer page; /article/download/ is the file
            ext = "pdf" if kind == "pdf" else "html"
            f = f"{out}/{j}/{i}.{ext}" if k == 0 else f"{out}/{j}/{i}_{k + 1}.{ext}"
            ok = fetch(out, u.replace("/article/view/", "/article/download/"), f, j)
            rows.append((i, label, u, os.path.basename(f) if ok else "FAILED"))
            got = got or ok
        if not links: rows.append((i, "", "", "NO GALLEY"))
        n += got
    with open(f"{out}/{j}/galleys.tsv", "w", encoding="utf-8") as o:
        o.write("id\tlabel\turl\tfile\n")
        for r in rows: o.write("\t".join(r) + "\n")
    log(j, "galleys:", n, "of", len(want), "IN records have a file")

def constcourt(out):
    """The journal page, the list of issues, the page of every issue and every PDF linked from
    an issue page (the whole issue and, where the site has them, the single articles)."""
    d = f"{out}/constcourt"
    fetch(out, CONSTCOURT, f"{d}/journal.html", "constcourt")
    if not fetch(out, CONSTCOURT + "/journal_editions", f"{d}/journal_editions.html", "constcourt"): return
    eds = []
    for u in re.findall(r'href="(https://constcourt\.ge/ka/journal/journal_editions/[^"]+)"', read(f"{d}/journal_editions.html")):
        if u not in eds: eds.append(u)
    n = 0
    for u in eds:
        name = re.sub(r"[^A-Za-z0-9._-]", "_", u.rsplit("/", 1)[1])
        if not fetch(out, u, f"{d}/{name}/issue.html", "constcourt"): log("constcourt: no issue page", u); continue
        rows = []
        for m in re.finditer(r'(?s)<a\b[^>]*href="([^"]+\.pdf)"[^>]*>(.*?)</a>', read(f"{d}/{name}/issue.html")):
            link = urllib.parse.urljoin(u, html.unescape(m.group(1)).strip())
            text = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", m.group(2)))).strip()
            if link not in [r[1] for r in rows]: rows.append([text, link])
        with open(f"{d}/{name}/files.tsv", "w", encoding="utf-8") as o:
            o.write("file\tlink text\turl\n")
            for k, (text, link) in enumerate(rows, 1):
                p = urllib.parse.urlsplit(link)
                ok = fetch(out, urllib.parse.urlunsplit(p._replace(path=urllib.parse.quote(p.path))), f"{d}/{name}/{k:02d}.pdf", "constcourt")
                o.write(f"{k:02d}.pdf\t{text}\t{link}\t{'' if ok else 'FAILED'}\n"); n += ok
    log("constcourt:", len(eds), "issues,", n, "PDF files")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out"); ap.add_argument("stages", nargs="*")
    ap.add_argument("--journals"); ap.add_argument("--table")
    a = ap.parse_args()
    here = os.path.dirname(os.path.abspath(__file__))
    table = a.table or os.path.join(here, "..", "survey", "exclusions", "journal_records.tsv")
    names = a.journals.split(",") if a.journals else list(JOURNALS)
    os.makedirs(a.out, exist_ok=True)
    for stage in a.stages or ["oai", "pages", "records", "galleys", "constcourt"]:
        log("===", stage)
        if stage == "constcourt": constcourt(a.out); continue
        if stage == "records":
            subprocess.run([sys.executable, os.path.join(here, "journal_records.py"), a.out, table], check=True); continue
        byhost = {}
        for j in names: byhost.setdefault(urllib.parse.urlsplit(JOURNALS[j]).netloc, []).append(j)
        def work(js):
            for j in js:
                try:
                    {"oai": lambda: oai(a.out, j), "pages": lambda: pages(a.out, j),
                     "galleys": lambda: galleys(a.out, j, table)}[stage]()
                except Exception as e:
                    log(j, stage, "FAILED", repr(e)[:200])
        ts = [threading.Thread(target=work, args=(js,)) for js in byhost.values()]
        for t in ts: t.start()
        for t in ts: t.join()
    log("finished")

if __name__ == "__main__":
    main()
