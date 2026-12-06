"""Look for a copyright or licence statement on each website in a list.

    python check_licence.py <sites.tsv> <out.json>

<sites.tsv>: registered domain, tab, host to open (the host of that domain with most words).
For every site: fetch the home page and up to three pages it links to whose link looks like
a terms, copyright, licence or about page (English or Georgian wording). Record the page
title, every open-licence phrase found (with the text around it), the first "all rights
reserved" phrase, and the first copyright line. One home-page request and at most three more
per site. This only finds candidates: each hit must still be read by hand.
"""
import html, json, os, re, ssl, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urljoin, urlsplit

UA = "Mozilla/5.0 (compatible; research-licence-check/1.0)"
OPEN = re.compile(
    r"creativecommons\.org/(?:licenses|publicdomain)/[a-z\-]+(?:/[0-9.]+)?|creative\s+commons|"
    r"\bCC[ \-]?(?:BY|0|ZERO)(?:[ \-](?:SA|NC|ND))*\b|კრეატივ\s*კომონს|ქრიეითივ\s*ქომონს|\bGFDL\b|GNU Free Documentation|"
    r"public\s+domain|საზოგადოებრივი\s+საკუთრება|open\s+government\s+licen[sc]e|ღია\s+ლიცენზი|თავისუფალი\s+ლიცენზი|"
    r"copyleft|free\s+to\s+(?:copy|reuse|reproduce|share)|may\s+be\s+(?:freely\s+)?reproduced|"
    r"თავისუფლად\s+(?:გამოყენებ|გავრცელებ|გადაბეჭდ)|"
    r"reproduced\s+free\s+of\s+charge|no\s+rights\s+reserved|some\s+rights\s+reserved", re.I)
CLOSED = re.compile(r"all\s+rights\s+reserved|ყველა\s+უფლება\s+დაცული|უფლებები\s+დაცული|უფლება\s+დაცული|"
                    r"все\s+права\s+защищены", re.I)
COPY = re.compile(r"©|&copy;|\(c\)\s*(?:19|20)\d\d|copyright|საავტორო\s+უფლებ", re.I)
POLICY = re.compile(r"terms|copyright|licen[sc]e|disclaimer|legal|about|rules|"
                    r"საავტორო|უფლებ|პირობები|ლიცენზი|წესები|შესახებ", re.I)
STRONG = re.compile(r"terms|copyright|licen[sc]e|legal|საავტორო|უფლებ|პირობები|ლიცენზი", re.I)
A = re.compile(r"<a\b[^>]*href=[\"']?([^\"' >]+)[^>]*>(.*?)</a>", re.I | re.S)
TITLE = re.compile(r"<title[^>]*>(.*?)</title>", re.I | re.S)
DESC = re.compile(r"<meta[^>]+name=[\"']description[\"'][^>]+content=[\"']([^\"']*)", re.I)
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "ka,en;q=0.8"})
    with urllib.request.urlopen(req, timeout=25, context=CTX) as r:
        raw = r.read(3_000_000)
        return r.geturl(), raw.decode("utf-8", "replace")

def text_of(page):
    page = re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", page)
    page = re.sub(r"(?i)<a\b[^>]*href=[\"']?([^\"' >]+)[^>]*>", r" [\1] ", page)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", page)))

def scan(url, page, rec):
    t = text_of(page)
    for m in OPEN.finditer(t):
        if len(rec["open"]) < 10:
            rec["open"].append({"page": url, "hit": m.group(0), "context": t[max(0, m.start() - 250):m.end() + 250]})
    m = CLOSED.search(t)
    if m and not rec["closed"]:
        rec["closed"] = {"page": url, "context": t[max(0, m.start() - 150):m.end() + 100]}
    for m in COPY.finditer(t):
        if len(rec["copy"]) < 4:
            rec["copy"].append({"page": url, "context": t[max(0, m.start() - 120):m.end() + 200]})

def check(row):
    domain, host = row
    rec = {"domain": domain, "host": host, "status": "", "final_url": "", "title": "", "description": "",
           "pages": [], "open": [], "closed": None, "copy": []}
    page = None
    tries = [host] + ([domain] if domain != host else []) + (["www." + domain] if not host.startswith("www.") else [])
    for h in tries:
        for scheme in ("https://", "http://"):
            try:
                final, page = fetch(scheme + h + "/")
                break
            except Exception as e:
                rec["status"] = repr(e)[:160]
        if page is not None:
            break
    if page is None:
        return rec
    rec["status"], rec["final_url"] = "ok", final
    m = TITLE.search(page); rec["title"] = html.unescape(re.sub(r"\s+", " ", m.group(1)).strip())[:200] if m else ""
    m = DESC.search(page); rec["description"] = html.unescape(m.group(1))[:300] if m else ""
    rec["pages"].append(final); scan(final, page, rec)
    seen, strong, weak = {final}, [], []
    core = domain.split(".")[0]
    for href, label in A.findall(page):
        if href.startswith(("#", "mailto:", "javascript:", "tel:")): continue
        lab = href + " " + re.sub(r"<[^>]+>", " ", html.unescape(label))
        if not POLICY.search(lab): continue
        u = urljoin(final, html.unescape(href)).split("#")[0]
        hn = urlsplit(u).hostname
        if not hn or core not in hn: continue
        if u in seen: continue
        seen.add(u); (strong if STRONG.search(lab) else weak).append(u)
    for u in (strong + weak)[:3]:
        try:
            f, p = fetch(u)
            rec["pages"].append(f); scan(f, p, rec)
        except Exception:
            pass
    return rec

if __name__ == "__main__":
    rows = [tuple(l.rstrip("\n").split("\t")[:2]) for l in open(sys.argv[1]) if l.strip()]
    with ThreadPoolExecutor(int(os.environ.get("THREADS", "16"))) as ex:
        out = list(ex.map(check, rows))
    json.dump(out, open(sys.argv[2], "w"), ensure_ascii=False, indent=1)
    ok = [r for r in out if r["status"] == "ok"]
    print(len(out), "sites,", len(ok), "answered,", sum(1 for r in ok if r["open"]), "with an open-licence phrase")
