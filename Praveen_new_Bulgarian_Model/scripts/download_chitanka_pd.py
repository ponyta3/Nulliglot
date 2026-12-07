"""Download public-domain original Bulgarian works from chitanka.info. Nothing is cleaned here.

    python download_chitanka_pd.py <out_dir> <pd_authors.tsv>

Chitanka as a whole does not pass the corpus conditions (volunteer uploads, mixed catalogue).
Only this narrow part is taken: works whose author is on our own list of Bulgarian authors
dead for 70 years (pd_authors.tsv, the legal basis), and whose page on the site
  - is marked "Обществено достояние" (public domain),
  - carries no "Пълни авторски права" (full copyright) mark, e.g. of an editor or translator,
  - is not a translation (no "Превод от", no "Оригинално заглавие").
The site's public-domain mark alone is not relied on; both tests must hold.

Steps: the list of Bulgarian authors gives each author's page; the author's page gives the ids
of the works; each work's page is tested; the plain text is fetched for the works that pass.

Writes <out_dir>/texts/<id>.txt, works.tsv (id, author, title, status) and authors.tsv
(author, death year, page, works listed). Works already in works.tsv are skipped, except failed ones.
"""
import html, os, re, sys, time, urllib.error, urllib.parse, urllib.request

UA = "research-downloader/1.0"
OUT, AUTHORS = sys.argv[1], sys.argv[2]
BASE, PAUSE = "https://chitanka.info", 3.0   # the site answers 429 at one request a second

def log(*a): print(time.strftime("%H:%M:%S"), *a, flush=True)

def get(path):
    for t in range(4):
        try:
            req = urllib.request.Request(BASE + urllib.parse.quote(path, safe="/.-_"), headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=120) as r:
                b = r.read()
            time.sleep(PAUSE)
            return b.decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            log("HTTP", e.code, path)
            if e.code in (400, 401, 403, 404, 410): return None
        except Exception as e:
            log("error", repr(e)[:100], path)
        time.sleep(20 * (t + 1))
    return None

def strip(s): return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()

want = {}
for l in open(AUTHORS, encoding="utf-8"):
    if l.strip() and not l.startswith("#"):
        n, y = l.rstrip("\n").split("\t"); assert int(y) <= 1955, l
        want[n] = int(y)

os.makedirs(f"{OUT}/texts", exist_ok=True)
# 1. author pages, from the list of Bulgarian authors
slug = {}
page = 1
while True:
    t = get("/authors/country/bg" if page == 1 else f"/authors/country/bg/first-name.html/{page}")
    if not t: break
    found = re.findall(r'href="(/person/[^"]+)"[^>]*>(.*?)</a>', t, flags=re.S)
    for href, name in found:
        name = strip(name)
        if name in want: slug.setdefault(name, href)
    if f"first-name.html/{page + 1}" not in t: break
    page += 1
log("author pages found:", len(slug), "of", len(want), "| not on the site:", sorted(set(want) - set(slug)))

done = set()
wpath = f"{OUT}/works.tsv"
if os.path.exists(wpath):
    done = {l.split("\t")[0] for l in open(wpath, encoding="utf-8") if "\tfailed" not in l}   # failures are tried again
with open(wpath, "a", encoding="utf-8") as works, open(f"{OUT}/authors.tsv", "a", encoding="utf-8") as au:
    for name in sorted(slug):
        t = get(slug[name])
        if not t: log("author page failed", name); continue
        ids = list(dict.fromkeys(re.findall(r'href="/text/(\d+)(?:-[^"#/.]*)?"', t)))
        au.write(f"{name}\t{want[name]}\t{slug[name]}\t{len(ids)}\n"); au.flush()
        kept = 0
        for i in ids:
            if i in done: continue
            p = get(f"/text/{i}")
            if not p:
                works.write(f"{i}\t{name}\t\tfailed: page\n"); continue
            title = strip(re.search(r"<title>(.*?)</title>", p, flags=re.S).group(1)).split(" — Моята библиотека")[0]
            head = p[:p.find('id="textstart"')] if 'id="textstart"' in p else p
            meta = strip(head)
            if "Превод от" in meta or "Оригинално заглавие" in meta: st = "dropped: translation"
            elif "Пълни авторски права" in meta: st = "dropped: full copyright mark"
            elif "Обществено достояние" not in meta: st = "dropped: no public-domain mark"
            elif name not in title: st = "dropped: author not in the title"     # e.g. listed as editor
            else:
                txt = get(f"/text/{i}.txt")
                if txt and len(txt) > 200:
                    open(f"{OUT}/texts/{i}.txt", "w", encoding="utf-8").write(txt); st = "kept"; kept += 1
                else: st = "failed: text"
            works.write(f"{i}\t{name}\t{title}\t{st}\n"); works.flush(); done.add(i)
        log(name, "works listed", len(ids), "kept now", kept)
log("finished")
