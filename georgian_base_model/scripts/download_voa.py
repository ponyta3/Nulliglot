"""Download the Voice of America Georgian archive from the MOT corpus. Nothing is cleaned here.

    python download_voa.py <out_dir> [release]

MOT (Multilingual Open Text, https://github.com/bltlab/mot) is a scrape of the Voice of America
language sites. The Georgian file is `kat_amerikiskhma.tgz` (amerikiskhma.com), one JSON file
per document. Release v1.11 (8 May 2025) is the last one: it holds the site up to 16 March
2025, when VOA stopped publishing. Another release can be named as the second argument.

<out_dir> is data/raw. A file that is already present is skipped, so the script can be run
again after a failure. The archive is unpacked into its own folder; member names are checked
first (regular files and folders only, no absolute path, no "..", no links).

Layout under <out_dir>:
  voa/kat_amerikiskhma_<release>.tgz      the archive as published
  voa/kat_amerikiskhma_<release>.sha256   our own SHA-256 of the archive (MOT publishes no
                                          checksum; GitHub's release listing gives the size
                                          and, for newer uploads, a digest: both are compared)
  voa/release_<release>.json              GitHub's description of the release
  voa/unpacked/                           the unpacked archive
  voa/eng_voanews_<release>.tgz, .sha256  the English site (voanews.com), 916 MB, not unpacked
  voa/eng_voanews_index.tsv               one line per English document: type, id, web-address
                                          slug, date, authors, agencies named in a byline or
                                          credit line, number of paragraphs, title. Used by
                                          voa_origin.py to find Georgian articles that are
                                          versions of an English report. No English text is kept.
  voa/eng_sitemaps/                       sitemap.xml of voanews.com and the sitemap files it
                                          lists (web addresses only)
  manifest.tsv                            every file fetched: source, path, URL, bytes, time
"""
import hashlib, json, os, re, sys, tarfile, time, urllib.error, urllib.request

UA = "research-downloader/1.0"
OUT = sys.argv[1]
REL = sys.argv[2] if len(sys.argv) > 2 else "v1.11"
NAME = "kat_amerikiskhma.tgz"
ENG = "eng_voanews.tgz"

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

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as i:
        for b in iter(lambda: i.read(1 << 20), b""): h.update(b)
    return h.hexdigest()

def unpack(tgz, dest):
    """Unpack into dest after checking every member name. Returns the number of files."""
    root = os.path.realpath(dest); n = 0
    with tarfile.open(tgz, "r:gz") as t:
        members = []
        for m in t:
            target = os.path.realpath(os.path.join(root, m.name))
            if not (m.isfile() or m.isdir()) or os.path.isabs(m.name) or not (target + os.sep).startswith(root + os.sep):
                log("skipped unsafe member:", m.name[:100]); continue
            m.mode = 0o755 if m.isdir() else 0o644
            members.append(m); n += m.isfile()
        t.extractall(root, members=members, filter="data")
    return n

def archive(name):
    """Fetch one archive of the release; write our SHA-256 and compare size and digest with
    GitHub's release listing. Returns the path, or None."""
    d = f"{OUT}/voa"; stem = name[:-4]
    tgz = f"{d}/{stem}_{REL}.tgz"; meta = f"{d}/release_{REL}.json"
    if not fetch(f"https://github.com/bltlab/mot/releases/download/{REL}/{name}", tgz, "voa"):
        log(name, "FAILED"); return None
    got = sha256(tgz)
    with open(f"{d}/{stem}_{REL}.sha256", "w") as o: o.write(f"{got}  {os.path.basename(tgz)}\n")
    state = "no release listing: size and digest NOT compared"
    if fetch(f"https://api.github.com/repos/bltlab/mot/releases/tags/{REL}", meta, "voa"):
        asset = next((a for a in json.load(open(meta, encoding="utf-8"))["assets"] if a["name"] == name), {})
        size_ok = asset.get("size") == os.path.getsize(tgz)
        digest = asset.get("digest")
        state = (f"size {'matches' if size_ok else 'DOES NOT MATCH'} the release listing ({asset.get('size')}); "
                 + ("no digest published" if not digest else
                    "digest matches" if digest == "sha256:" + got else f"digest DOES NOT MATCH ({digest})"))
    log(os.path.basename(tgz), os.path.getsize(tgz), "bytes, sha256", got + ";", state)
    return tgz

def voa():
    tgz = archive(NAME)
    if not tgz: return
    dest = f"{OUT}/voa/unpacked"
    if os.path.isdir(dest) and os.listdir(dest):
        log("already unpacked:", dest); return
    os.makedirs(dest, exist_ok=True)
    log("unpacked", unpack(tgz, dest), "files into", dest)

# A credit line of an English VOA report: "Some information for this report came from Reuters."
CREDIT = re.compile(r"(?:information|material|reporting)\b.{0,60}\b(?:came from|comes from|provided by|"
                    r"contributed|was taken from|is from)\b|contributed to this (?:report|story)", re.I)
AGENCY = re.compile(r"\b(Reuters|Associated Press|AP|Agence France[- ]Presse|AFP|RFE/RL|Radio Free Europe|"
                    r"Radio Liberty|Bloomberg)\b")

def english_index():
    """The English VOA site (voanews.com) as a table, read straight from the archive without
    unpacking it. No English text is kept: the table is only used to find Georgian articles
    that have an English twin, and twins that carry an agency byline or credit."""
    tgz = archive(ENG)
    if not tgz: return
    out = f"{OUT}/voa/eng_voanews_index.tsv"
    if os.path.exists(out) and os.path.getsize(out) > 0:
        log("already built:", out); return
    clean = lambda s: " ".join(str(s).split())
    n = 0
    with tarfile.open(tgz, "r:gz") as t, open(out + ".part", "w", encoding="utf-8") as o:
        o.write("content_type\tid\tslug\tpublished\tauthors\tagency_credit\tparagraphs\ttitle\n")
        for m in t:
            if not m.isfile() or not m.name.endswith(".json"): continue
            try:
                d = json.load(t.extractfile(m))
            except ValueError:
                continue
            u = re.search(r"/a/(?:(.*)/)?([^/]+)\.html$", d.get("url") or "")
            if not u: continue
            ps = d.get("paragraphs") or []
            cred = sorted({a for p in ps[:2] + ps[-3:] if len(p) < 400 and (CREDIT.search(p) or len(p) < 60)
                           for a in AGENCY.findall(p)})
            o.write("\t".join([clean(d.get("content_type")), u.group(2), clean(u.group(1) or ""),
                               clean(d.get("time_published"))[:10], clean("; ".join(d.get("authors") or [])),
                               clean("; ".join(cred)), str(len(ps)), clean(d.get("title"))]) + "\n")
            n += 1
    os.replace(out + ".part", out)
    log("eng_voanews_index.tsv:", n, "documents")

def english_sitemaps():
    """The sitemap files of voanews.com: the web address of every English VOA page (about
    920,000, half of them with a headline slug). MOT's English archive holds few articles
    before 2017, the sitemaps reach back to 2012."""
    d = f"{OUT}/voa/eng_sitemaps"
    if not fetch("https://www.voanews.com/sitemap.xml", f"{d}/sitemap.xml", "voa"): return
    names = sorted(set(re.findall(r"<loc>https://www\.voanews\.com/(sitemap_\d+_\d+\.xml\.gz)</loc>",
                                  open(f"{d}/sitemap.xml", encoding="utf-8").read())))
    n = sum(fetch(f"https://www.voanews.com/{x}", f"{d}/{x}", "voa", pause=0.5) for x in names)
    log("eng_sitemaps:", n, "of", len(names), "files")

os.makedirs(OUT, exist_ok=True)
log("=== ", "voa", REL)
voa()
english_index()
english_sitemaps()
log("finished")
