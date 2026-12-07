"""Fetch the Georgian text of the National Statistics Office of Georgia (Geostat, www.geostat.ge/ka).

    python download_geostat.py <raw_dir> [--pause 1.5] [--max-hours 3] [--phases news,methodology,publications]
                               [--max-mb 80] [--list-only]

--list-only: for the publications, fetch the folder pages only and print how many items there
are (to see what is left); the item pages and their files are not fetched.

<raw_dir> is data/raw. Licence basis and rules: survey/geostat.md.

What is fetched, in this order (the order is the priority when --max-hours ends the run):
  0. the terms of use page (the licence basis), in every run, whatever --phases says;
  1. the news archive listing (/ka/news?page=N), which names every news item and press release;
  2. the methodology section: the category pages of the menu "მეთოდოლოგია" (read from the home
     page) and the PDF and HTML files they link to;
  3. every news page (/ka/single-news/<id>), newest first. When the text of the page is only a
     teaser (fewer than 40 Georgian words under the headline) its attached PDF files are
     fetched too (at most 4 per item): that is where the text of a statistical release is;
  4. the publications (/ka/archive: quarterly, annual and any other folder): the folder pages
     (/ka/single-categories/<id>), the item pages (/ka/single-archive/<id>) and their PDF files.
Not fetched, by rule, and written to the manifest as "skipped: <rule>" (clean_geostat.py lists
them as excluded documents; the rules are explained there and in survey/geostat.md):
  - methodology files of the categories "კითხვარები" (questionnaires, 555) and "კლასიფიკაციები"
    (classification lists, 125);
  - methodology files and publications whose title on the site or file name marks them as a
    translated international or third-party document (rules T1 and T2 of `title_rule`). These
    are mostly large English or translated manuals of Eurostat, the UN, the IMF and others.
Only .pdf, .html and .htm attachments are fetched. Others (zip, xls, xlsx, doc, docx, mp4 ...)
are written to the manifest with status "skipped: type" and not asked for. A file larger than
--max-mb is recorded as "skipped: too large".

Manners:
  - robots.txt is fetched first and obeyed for every address;
  - one request at a time, --pause seconds (default 1.5, never less) after every answer;
  - the User-Agent is a generic client name; nothing else is sent;
  - a page or file that is already saved is not asked for again (stop and start at will);
  - the script STOPS, and says so in the log, when the site refuses: HTTP 401, 403, 429 or 503,
    or 5 addresses in a row that fail after 3 tries each. It does not try another way in;
  - HTTP 404 and 410 are recorded as missing and not asked for again.

Layout under <raw_dir>/geostat/:
  pages/<id>.html.gz    a page as served, gzip-compressed
  files/<id>.<ext>      an attached file as served (<id> = file_<media number>)
  robots.txt            the robots.txt that was obeyed
  manifest.tsv          id, url, kind, status, bytes, sha256, fetched (one line per answer; the
                        last line of an id counts)
ids: terms, home, news_list_<page>, news_<n>, meth_cat_<n>, pub_root, pub_cat_<n>[_p<page>],
pub_item_<n>, file_<media n>.
kinds: terms, home, news_list, news_page, news_file, methodology_page, methodology_file,
publication_list, publication_page, publication_file.
Progress is printed (send it to logs/download_geostat.log).
Exit code: 0 finished, 2 stopped because the site refused, 3 stopped by robots.txt, 4 stopped
by --max-hours (run again to continue).
"""
import argparse, gzip, hashlib, html, os, re, sys, time, urllib.error, urllib.parse, urllib.request, urllib.robotparser
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from textutil import nwords

UA = "research-downloader/1.0"
SITE = "https://www.geostat.ge"
TERMS = SITE + "/ka/page/monacemta-gamoyenebis-pirobebi"
REFUSED = (401, 403, 429, 503)
FETCH_EXT = (".pdf", ".html", ".htm")
METH_FALLBACK = [121, 120, 122, 809, 119, 552, 125, 124, 123, 555, 730]
MEDIA = re.compile(r"""href=["'](https?://(?:www\.)?geostat\.ge/media/(\d+)/[^"']+)["']""")
SECTION_OUT = {"125": "classification lists (section rule)", "555": "questionnaires (section rule)"}
T1 = re.compile(
    r"ევროსტატ|ევროპ|ევროკავშირ|გაერო|გაერთიანებული ერები|გაერთიანებული ორგანიზაციები|საერთაშორისო|მსოფლიო|სავალუტო ფონდ|"
    r"ეკონომიკური თანამშრომლობისა|ტასისი|გერმანიის|იუნისეფ|"
    r"\b(?:eurostat|oecd|unsd|unece|undp|unicef|unfpa|unesco|unido|unwto|fao|imf|ilo|wcms|iea|jodi|tacis|sna|esa|bpm\d?|"
    r"un|eu|international|european|world|manual|handbook|guidelines?|recommend\w*|glossary|compendium|nations|oslo|frascati|"
    r"canberra|isic|nace|coicop|cpa|cpc|isced|isco|hs|sitc|nuts|sdmx|gsbpm|sdds)\b|\bKS ", re.I)
T2 = re.compile(r"სახელმძღვანელო|რეკომენდაცი|გლოსარიუმ|რეზოლუცი|კლასიფიკა|კონვენცი|კოდექს|სტანდარტ")
STRIP = re.compile(r"<script.*?</script>|<style.*?</style>|<!--.*?-->", re.S)

class Stop(Exception):
    def __init__(self, code, why): self.code, self.why = code, why

def log(*a):
    print(time.strftime("%Y-%m-%d %H:%M:%S"), *a, flush=True)

def region(markup):
    """The part of a page between its heading and the right-hand bar (or the footer)."""
    t = STRIP.sub("", markup)
    i = t.find("current-page"); i = max(i, 0)
    j = t.find("rightbar-wrapper", i)
    if j < 0: j = t.find("<footer", i)
    return t[i:j if j > 0 else len(t)]

def media_links(seg):
    out, seen = [], set()
    for m in MEDIA.finditer(seg):
        if m.group(2) not in seen:
            seen.add(m.group(2)); out.append((m.group(2), html.unescape(m.group(1))))
    return out

def text_of(markup):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", markup))).strip()

def title_rule(title, url):
    """The rule by which the title on the site or the file name marks a methodology file or a
    publication as a translated international or third-party document, or None."""
    name = urllib.parse.unquote(os.path.basename(urllib.parse.urlparse(url).path))
    name = re.sub(r"[_\-.,()]+", " ", os.path.splitext(name)[0])
    if T1.search(title) or T1.search(name): return "T1 international or foreign body in the title or file name"
    if T2.search(title): return "T2 manual, recommendations, glossary, classification, code or standard in the title"
    return None

def methodology_files(seg):
    """(media number, address, title) of the files linked from a methodology category page."""
    out = []
    for chunk in re.split(r"(?=<(?:a|div)\b[^>]*class='mistake\b)", seg)[1:]:
        t = re.search(r"<(span|p)\b[^>]*>(.*?)</\1>", chunk, re.S)
        for mid, u in media_links(chunk): out.append((mid, u, text_of(t.group(2)) if t else ""))
    return out

def page_title(seg):
    t = re.match(r"current-page'>(.*?)</h3>", seg, re.S)
    return text_of(t.group(1)) if t else ""

def news_teaser_words(markup):
    """Georgian words of a news page under its headline and date."""
    seg = region(markup)
    m = re.search(r"class='news-items-text'>(.*?)(?:<div class='news-items-price|<div class='social-static-icons)", seg, re.S)
    if not m: return 0
    body = re.sub(r"<h3>.*?</h3>|<p id='date'>.*?</p>", "", m.group(1), flags=re.S)
    return nwords(html.unescape(re.sub(r"<[^>]+>", " ", body)))

class Fetcher:
    def __init__(self, root, pause, max_hours, max_mb):
        self.root, self.pause, self.max_mb = root, pause, max_mb
        self.deadline = time.time() + max_hours * 3600
        os.makedirs(f"{root}/pages", exist_ok=True); os.makedirs(f"{root}/files", exist_ok=True)
        self.state = {}
        self.manpath = f"{root}/manifest.tsv"
        if os.path.exists(self.manpath):
            for l in open(self.manpath, encoding="utf-8"):
                p = l.rstrip("\n").split("\t")
                if len(p) >= 4 and p[0] != "id": self.state[p[0]] = p[3]
        new = not os.path.exists(self.manpath)
        self.man = open(self.manpath, "a", encoding="utf-8")
        if new: self.man.write("id\turl\tkind\tstatus\tbytes\tsha256\tfetched\n"); self.man.flush()
        self.failed = 0; self.fetched = 0; self.rp = None

    def robots(self):
        try:
            req = urllib.request.Request(SITE + "/robots.txt", headers={"User-Agent": UA})
            txt = urllib.request.urlopen(req, timeout=60).read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if e.code in REFUSED: raise Stop(2, f"robots.txt answered HTTP {e.code}")
            raise Stop(2, f"robots.txt could not be read: HTTP {e.code}")
        except Exception as e:
            raise Stop(2, "robots.txt could not be read: " + repr(e)[:120])
        open(f"{self.root}/robots.txt", "w", encoding="utf-8").write(txt)
        self.rp = urllib.robotparser.RobotFileParser(); self.rp.parse(txt.splitlines())
        d = self.rp.crawl_delay(UA)
        if d: self.pause = max(self.pause, float(d))
        log(f"robots.txt read; pause {self.pause} s")
        time.sleep(self.pause)

    def record(self, fid, url, kind, status, size=0, sha=""):
        self.man.write(f"{fid}\t{url}\t{kind}\t{status}\t{size}\t{sha}\t{time.strftime('%Y-%m-%d %H:%M:%S')}\n"); self.man.flush()
        self.state[fid] = status

    def path(self, fid, url):
        if fid.startswith("file_"):
            return f"{self.root}/files/{fid}{os.path.splitext(urllib.parse.urlparse(url).path)[1].lower()}"
        return f"{self.root}/pages/{fid}.html.gz"

    def get(self, fid, url, kind, skip=None):
        """Path of the saved page or file, or None (missing, skipped). Fetches when not saved.
        `skip` is the rule by which the file is not fetched."""
        path = self.path(fid, url)
        if os.path.exists(path): return path
        st = self.state.get(fid, "")
        if st in ("404", "410") or st.startswith("skipped"): return None
        if skip:
            self.record(fid, url, kind, "skipped: " + skip); return None
        if fid.startswith("file_") and not path.endswith(FETCH_EXT):
            self.record(fid, url, kind, "skipped: type"); return None
        if time.time() > self.deadline: raise Stop(4, "time budget (--max-hours) reached")
        if self.rp is None: self.robots()
        quoted = urllib.parse.quote(url, safe=":/?&=%#")
        if not self.rp.can_fetch(UA, quoted): raise Stop(3, "robots.txt does not allow " + url)
        body, status = None, ""
        for attempt in range(3):
            try:
                req = urllib.request.Request(quoted, headers={"User-Agent": UA})
                with urllib.request.urlopen(req, timeout=120) as r:
                    n = r.headers.get("Content-Length")
                    if fid.startswith("file_") and n and int(n) > self.max_mb * 1e6:
                        status = "skipped: too large"; size = int(n)
                    else:
                        body = r.read(); status = str(r.status)
                break
            except urllib.error.HTTPError as e:
                status = str(e.code)
                if e.code in REFUSED: raise Stop(2, f"the site answered HTTP {e.code} for {url}. Nothing more is asked.")
                if e.code in (404, 410): break
                log("HTTP", e.code, url)
            except Exception as e:
                status = "error"; log("error", repr(e)[:100], url)
            time.sleep(30 * (attempt + 1))
        if body is None:
            if status in ("404", "410"): self.record(fid, url, kind, status); self.failed = 0
            elif status == "skipped: too large": self.record(fid, url, kind, status, size); self.failed = 0
            else:
                self.record(fid, url, kind, "failed: " + status); self.failed += 1
                if self.failed >= 5: raise Stop(2, "5 addresses in a row failed; the site may be down or refusing.")
            time.sleep(self.pause); return None
        self.failed = 0
        tmp = path + ".part"
        if path.endswith(".gz"):
            with open(tmp, "wb") as raw, gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0) as o: o.write(body)
        else:
            open(tmp, "wb").write(body)
        os.replace(tmp, path)
        self.record(fid, url, kind, status, len(body), hashlib.sha256(body).hexdigest())
        self.fetched += 1
        if self.fetched % 100 == 0: log(f"{self.fetched} answers saved in this run")
        time.sleep(self.pause)
        return path

    def page(self, fid, url, kind):
        p = self.get(fid, url, kind)
        return gzip.open(p, "rt", encoding="utf-8", errors="replace").read() if p else None

def news_ids(f):
    first = f.page("news_list_1", f"{SITE}/ka/news?page=1", "news_list")
    if first is None: raise Stop(2, "the news archive could not be read")
    last = max([int(x) for x in re.findall(r"/ka/news\?page=(\d+)", first)] or [1])
    ids = []
    for n in range(1, last + 1):
        t = f.page(f"news_list_{n}", f"{SITE}/ka/news?page={n}", "news_list")
        if t is None: continue
        i = t.find('id="newsRow"'); j = t.find("</section>", i)
        for x in re.findall(r"/ka/single-news/(\d+)", t[i:j]):
            if x not in ids: ids.append(x)
    log(f"news archive: {last} listing pages, {len(ids)} news items")
    return ids

def phase_news_pages(f, ids):
    left = [x for x in ids if not os.path.exists(f"{f.root}/pages/news_{x}.html.gz") and f.state.get(f"news_{x}") not in ("404", "410")]
    log(f"news pages: {len(ids) - len(left)} saved, {len(left)} to fetch (about {len(left) * (f.pause + 1.0) / 3600:.1f} h without attachments)")
    for k, x in enumerate(sorted(ids, key=int, reverse=True)):
        t = f.page(f"news_{x}", f"{SITE}/ka/single-news/{x}", "news_page")
        if t is None: continue
        if news_teaser_words(t) < 40:
            pdfs = [(mid, u) for mid, u in media_links(region(t)) if urllib.parse.urlparse(u).path.lower().endswith(".pdf")]
            for mid, u in pdfs[:4]: f.get(f"file_{mid}", u, "news_file")
    log("news pages: done")

def phase_methodology(f):
    home = f.page("home", f"{SITE}/ka", "home") or ""
    i = home.find(">მეთოდოლოგია"); j = home.find(">მეტამონაცემები", i)
    cats = re.findall(r"/ka/modules/categories/(\d+)", home[i:j]) if 0 <= i < j else []
    if not cats:
        log("methodology menu not found on the home page; using the list in the script"); cats = [str(x) for x in METH_FALLBACK]
    seen, files = [], 0
    while cats:
        c = cats.pop(0)
        if c in seen: continue
        seen.append(c)
        t = f.page(f"meth_cat_{c}", f"{SITE}/ka/modules/categories/{c}", "methodology_page")
        if t is None: continue
        seg = region(t)
        for x in re.findall(r"/ka/modules/categories/(\d+)", seg):      # a folder inside a category
            if x not in seen and x not in cats: cats.append(x)
        for mid, u, title in methodology_files(seg):
            f.get(f"file_{mid}", u, "methodology_file", SECTION_OUT.get(c) or title_rule(title, u)); files += 1
    log(f"methodology: {len(seen)} category pages, {files} linked files")

def phase_publications(f, list_only=False):
    root = f.page("pub_root", f"{SITE}/ka/archive", "publication_list")
    if root is None: raise Stop(2, "the publications page could not be read")
    todo = [(x, 1) for x in dict.fromkeys(re.findall(r"/ka/single-categories/(\d+)", region(root)))]
    seen, items = set(), []
    while todo:
        c, pg = todo.pop(0)
        if (c, pg) in seen: continue
        seen.add((c, pg))
        fid = f"pub_cat_{c}" if pg == 1 else f"pub_cat_{c}_p{pg}"
        t = f.page(fid, f"{SITE}/ka/single-categories/{c}" + (f"?page={pg}" if pg > 1 else ""), "publication_list")
        if t is None: continue
        seg = region(t)
        for x in re.findall(r"/ka/single-categories/(\d+)", seg):
            if x != c and (x, 1) not in seen: todo.append((x, 1))
        for x in re.findall(r"/ka/single-categories/%s[^'\"]*[?&]page=(\d+)" % c, seg):
            if (c, int(x)) not in seen: todo.append((c, int(x)))
        for x in re.findall(r"/ka/single-archive/(\d+)", seg):
            if x not in items: items.append(x)
    saved = sum(os.path.exists(f"{f.root}/pages/pub_item_{x}.html.gz") for x in items)
    log(f"publications: {len({c for c, _ in seen})} folders, {len(items)} items, {saved} item pages saved")
    if list_only: return
    for x in sorted(items, key=int, reverse=True):
        t = f.page(f"pub_item_{x}", f"{SITE}/ka/single-archive/{x}", "publication_page")
        if t is None: continue
        seg = region(t)
        for mid, u in media_links(seg): f.get(f"file_{mid}", u, "publication_file", title_rule(page_title(seg), u))
    log("publications: done")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("raw"); ap.add_argument("--pause", type=float, default=1.5)
    ap.add_argument("--max-hours", type=float, default=3.0); ap.add_argument("--max-mb", type=float, default=80)
    ap.add_argument("--phases", default="news,methodology,publications"); ap.add_argument("--list-only", action="store_true")
    a = ap.parse_args()
    phases = a.phases.split(",")
    f = Fetcher(f"{a.raw}/geostat", max(1.5, a.pause), a.max_hours, a.max_mb)
    log(f"=== start; phases {phases}; {len(f.state)} ids in the manifest")
    code = 0
    try:
        f.get("terms", TERMS, "terms")
        ids = news_ids(f) if "news" in phases else []
        if "methodology" in phases: phase_methodology(f)
        if "news" in phases: phase_news_pages(f, ids)
        if "publications" in phases: phase_publications(f, a.list_only)
        log(f"finished: {f.fetched} answers saved in this run")
    except Stop as s:
        log(f"STOPPED: {s.why} ({f.fetched} answers saved in this run)"); code = s.code
    return code

if __name__ == "__main__":
    sys.exit(main())
