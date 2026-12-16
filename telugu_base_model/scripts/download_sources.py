"""Download raw source files for the Telugu corpus. Nothing is cleaned here.

    python download_sources.py <out_dir> [source ...]

Sources: wikimedia (the Telugu Wikisource, Wikipedia, Wikibooks and Wikiquote dumps), factly
(Factly Telugu fact-checks, CC BY 4.0), blogs (author-licensed blogs), sahithivani (Sahithi
Vani research journal, CC BY 4.0), ammanudi (Ammanudi monthly, CC BY-SA 4.0), auchithyam (Auchithyam research journal, CC BY 4.0). With no source named,
only wikimedia is fetched. Files that are already present are skipped, so the script can
be run again after a failure.

Layout under <out_dir>:
  wikimedia/<wiki>-latest-<file>     dump files, with the sha1 list of each wiki
  factly/telugu_<n>.json             Telugu posts, 100 per file, as the site's WordPress API gives them
  factly/english_index_<n>.json      slug, date and title of every other post (to find Telugu
                                     posts that have an English twin)
  auchithyam/archives.html           the list of issues
  auchithyam/<issue>/toc.html        contents page of an issue (issue = apr_2023, ...)
  auchithyam/<issue>/<article>.html  one article, as its web page
  auchithyam/<issue>/urls.tsv        issues before April 2023 only: article file, web address
  ammanudi/<issue>.pdf               one issue of the magazine (old-font PDF), and metadata.json
  sahithivani/posts_<n>.json         journal articles, 100 per file, from the WordPress API
  blogs/<name>_<n>.json              Blogger feed pages, 150 posts per file
  manifest.tsv                       every file fetched: source, path, URL, bytes, time

Per wiki:
  all four        pages-articles.xml.bz2   current text of every page
  Wikisource      page.sql.gz, page_props.sql.gz
  Wikipedia       stub-meta-history.xml.gz   every revision without text: who created each
                                             article and when (used to drop bot-created ones)
                  change_tag.sql.gz, change_tag_def.sql.gz   revision tags (used to drop
                                             articles made with the Content Translation tool)
                  page.sql.gz, page_props.sql.gz, categorylinks.sql.gz, linktarget.sql.gz
"""
import hashlib, json, os, re, sys, time, urllib.error, urllib.request

UA = "research-downloader/1.0"
OUT = sys.argv[1]
WANT = sys.argv[2:] or ["wikimedia"]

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

def sha1(path):
    h = hashlib.sha1()
    with open(path, "rb") as i:
        for b in iter(lambda: i.read(1 << 20), b""): h.update(b)
    return h.hexdigest()

WIKIS = {
    "tewikisource": ["pages-articles.xml.bz2", "page.sql.gz", "page_props.sql.gz"],
    "tewiki": ["pages-articles.xml.bz2", "stub-meta-history.xml.gz", "change_tag.sql.gz",
               "change_tag_def.sql.gz", "page.sql.gz", "page_props.sql.gz",
               "categorylinks.sql.gz", "linktarget.sql.gz"],
    "tewikibooks": ["pages-articles.xml.bz2"],
    "tewikiquote": ["pages-articles.xml.bz2"],
}

def wikimedia():
    d = f"{OUT}/wikimedia"
    for w, names in WIKIS.items():
        base = f"https://dumps.wikimedia.org/{w}/latest/{w}-latest-"
        sums = f"{d}/{w}-latest-sha1sums.txt"
        fetch(base + "sha1sums.txt", sums, "wikimedia")
        # The sha1 list names files by dump date (tewiki-20261101-...), not "latest".
        want = {}
        if os.path.exists(sums):
            for l in open(sums):
                p = l.split()
                if len(p) == 2: want[p[1].split("-", 2)[2]] = p[0]
        for n in names:
            f = f"{d}/{w}-latest-{n}"
            if not fetch(base + n, f, "wikimedia"):
                log(w, n, "FAILED"); continue
            got = sha1(f)
            state = "sha1 matches" if want.get(n) == got else f"sha1 NOT VERIFIED (list has {want.get(n)})"
            log(w, n, os.path.getsize(f), "bytes,", state)

def paged(url, stem, source, is_last, first=1, step=1):
    """Fetch url.format(n) for n = first, first+step, ... until is_last(parsed JSON) or a failure."""
    n, k = first, 1
    while True:
        f = f"{stem}_{k:03d}.json"
        if not fetch(url.format(n), f, source): break       # WordPress answers 400 past the last page
        try:
            if is_last(json.load(open(f))): break
        except ValueError:
            log("not JSON:", f); os.remove(f); break
        n += step; k += 1
    log(source, os.path.basename(stem), k, "files")

FACTLY = "https://factly.in/wp-json/wp/v2/posts?per_page=100&orderby=id&order=asc&page={}"
FACTLY_TELUGU = "308,440"       # category ids: Telugu, Coronavirus Telugu

def factly():
    d = f"{OUT}/factly"
    paged(FACTLY + f"&categories={FACTLY_TELUGU}&_fields=id,date,slug,link,title,content,categories",
          f"{d}/telugu", "factly", lambda j: len(j) < 100)
    paged(FACTLY + f"&categories_exclude={FACTLY_TELUGU}&_fields=id,date,slug,title",
          f"{d}/english_index", "factly", lambda j: len(j) < 100)

AU = "https://www.auchithyam.com"
# links on an old contents page that are not articles
AU_NAV = re.compile(r"/(?:index|aboutus|editorialboard|callforpapers|contactus|archives\w*|submission|search_new|digi_library|parisodhakamitra|"
                    r"vol\d+_issue\w+)\.(?:php|html?)$|/parisodhakamitra/|/toc/", re.I)

def auchithyam():
    """Every issue listed on the archive page, and every full-text article of each issue. The
    site's robots.txt allows /advanced/ and the year folders."""
    d = f"{OUT}/auchithyam"
    if not fetch(f"{AU}/advanced/latest/archives_new.php", f"{d}/archives.html", "auchithyam"): return
    page = open(f"{d}/archives.html", encoding="utf-8", errors="replace").read()
    issues = sorted(set(re.findall(r"/(20\d\d/[a-z0-9_]+)/toc/?[\"']", page)))
    n = 0
    for iss in issues:
        name = iss.split("/")[1]
        if not fetch(f"{AU}/{iss}/toc/", f"{d}/{name}/toc.html", "auchithyam"):
            log("no contents page:", iss); continue
        toc = open(f"{d}/{name}/toc.html", encoding="utf-8", errors="replace").read()
        for art in sorted(set(re.findall(r"/" + re.escape(iss) + r"/full_papers/([\w.-]+\.php)", toc))):
            n += fetch(f"{AU}/{iss}/full_papers/{art}", f"{d}/{name}/{art[:-4]}.html", "auchithyam")
    # Issues before April 2023 have their own contents pages and keep their articles in other folders.
    base = f"{AU}/advanced/latest/archives_new.php"
    old = sorted({urllib.parse.urljoin(base, l) for l in re.findall(r"href=[\"']([^\"'#]+)", page)
                  if re.search(r"vol\d+_issue\w+\.(?:php|html)$", l)})
    for u in old:
        name = u.rsplit("/", 1)[1].rsplit(".", 1)[0]
        if not fetch(u, f"{d}/{name}/toc.html", "auchithyam"):
            log("no contents page:", u); continue
        toc = open(f"{d}/{name}/toc.html", encoding="utf-8", errors="replace").read()
        arts = []
        for l in re.findall(r"href=[\"']([^\"'#]+)", toc):
            a = urllib.parse.urljoin(u, l.replace("\\", "/")).replace("//auchithyam.com", "//www.auchithyam.com")
            if a.startswith(AU + "/") and re.search(r"\.(?:php|html?)$", a) and not AU_NAV.search(a) and a not in arts:
                arts.append(a)
        with open(f"{d}/{name}/urls.tsv", "w", encoding="utf-8") as o:
            for a in arts:
                stem = a.rsplit("/", 1)[1].rsplit(".", 1)[0]
                o.write(f"{stem}\t{a}\n")
                n += fetch(a, f"{d}/{name}/{stem}.html", "auchithyam")
    log("auchithyam", len(issues), "issues from April 2023,", len(old), "older issues,", n, "articles")

def ammanudi():
    """Ammanudi monthly, 2015 to 2025: the publisher's own PDFs in one Internet Archive item."""
    d = f"{OUT}/ammanudi"; item = "ammanudi-telugu-magazine"
    if not fetch(f"https://archive.org/metadata/{item}", f"{d}/metadata.json", "ammanudi"): return
    files = [x["name"] for x in json.load(open(f"{d}/metadata.json", encoding="utf-8"))["files"]
             if x.get("source") == "original" and x["name"].lower().endswith(".pdf")]
    n = sum(fetch(f"https://archive.org/download/{item}/{urllib.parse.quote(f)}", f"{d}/{f}", "ammanudi") for f in sorted(files))
    log("ammanudi", n, "of", len(files), "issues")

def sahithivani():
    paged("https://sahithivani.com/wp-json/wp/v2/posts?per_page=100&orderby=id&order=asc&page={}"
          "&_fields=id,date,slug,link,title,content,categories",
          f"{OUT}/sahithivani/posts", "sahithivani", lambda j: len(j) < 100)

BLOGS = {"spveerapaneni": "https://spveerapaneni.blogspot.com"}     # CC BY-SA 3.0, stated by the author

def blogs():
    for name, site in BLOGS.items():
        paged(site + "/feeds/posts/default?alt=json&max-results=150&start-index={}",
              f"{OUT}/blogs/{name}", "blogs", lambda j: len(j["feed"].get("entry", [])) < 150,
              first=1, step=150)

os.makedirs(OUT, exist_ok=True)
for s in WANT:
    log("=== ", s)
    {"wikimedia": wikimedia, "factly": factly, "blogs": blogs, "sahithivani": sahithivani, "auchithyam": auchithyam, "ammanudi": ammanudi}[s]()
log("finished")
