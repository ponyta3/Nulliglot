"""Look for a licence statement on each website in a list.

    python check_licence.py <hosts.txt> <out.json>

For every host: fetch the home page and up to five pages it links to whose link looks like a
terms, copyright, licence, disclaimer, policy or about page. Record every open-licence
phrase found (with the text around it) and whether an "all rights reserved" phrase is there.
This only finds candidates: each hit must still be read by hand.
"""
import html, json, os, re, ssl, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urljoin, urlsplit

UA = "Mozilla/5.0 (compatible; research-licence-check/1.0)"
OPEN = re.compile(
    r"creativecommons\.org/(?:licenses|publicdomain)/[a-z\-]+(?:/[0-9.]+)?|creative\s+commons|"
    r"\bCC[ \-]?(?:BY|0|ZERO)(?:[ \-](?:SA|NC|ND))*\b|క్రియేటివ్\s*కామన్స్|\bGFDL\b|GNU Free Documentation|"
    r"public\s+domain|\bGODL\b|Government Open Data Licen[sc]e|open\s+government\s+licen[sc]e|"
    r"copyleft|free\s+to\s+(?:copy|reuse|reproduce|share)|may\s+be\s+(?:freely\s+)?reproduced|"
    r"reproduced\s+free\s+of\s+charge|no\s+rights\s+reserved|some\s+rights\s+reserved", re.I)
CLOSED = re.compile(r"all\s+rights\s+reserved|సర్వ\s*హక్కులు|అన్ని\s*హక్కులు", re.I)
POLICY = re.compile(r"terms|copyright|licen[sc]e|disclaimer|polic|about|legal|హక్కు|నిబంధన|గురించి", re.I)
A = re.compile(r"<a\b[^>]*href=[\"']?([^\"' >]+)[^>]*>(.*?)</a>", re.I | re.S)
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "te,en;q=0.8"})
    with urllib.request.urlopen(req, timeout=25, context=CTX) as r:
        raw = r.read(3_000_000)
        return r.geturl(), raw.decode("utf-8", "replace")

def text_of(page):
    page = re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", page)
    # keep link targets visible: licence links often carry the only statement
    page = re.sub(r"(?i)<a\b[^>]*href=[\"']?([^\"' >]+)[^>]*>", r" [\1] ", page)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", page)))

def scan(url, page, rec):
    t = text_of(page)
    for m in OPEN.finditer(t):
        if len(rec["open"]) < 12:
            rec["open"].append({"page": url, "hit": m.group(0), "context": t[max(0, m.start() - 200):m.end() + 200]})
    m = CLOSED.search(t)
    if m and not rec["closed"]:
        rec["closed"] = {"page": url, "context": t[max(0, m.start() - 120):m.end() + 80]}

def check(host):
    rec = {"host": host, "status": "", "final_url": "", "pages": [], "open": [], "closed": None}
    page = None
    for scheme in ("https://", "http://"):
        try:
            final, page = fetch(scheme + host + "/")
            break
        except Exception as e:
            rec["status"] = repr(e)[:150]
    if page is None:
        return rec
    rec["status"], rec["final_url"] = "ok", final
    rec["pages"].append(final); scan(final, page, rec)
    seen, todo = {final}, []
    for href, label in A.findall(page):
        if href.startswith(("#", "mailto:", "javascript:", "tel:")): continue
        if not POLICY.search(href + " " + re.sub(r"<[^>]+>", " ", label)): continue
        u = urljoin(final, html.unescape(href)).split("#")[0]
        if urlsplit(u).hostname and host.split(".")[-2] not in urlsplit(u).hostname: continue
        if u not in seen:
            seen.add(u); todo.append(u)
    for u in todo[:5]:
        try:
            f, p = fetch(u)
            rec["pages"].append(f); scan(f, p, rec)
        except Exception:
            pass
    return rec

if __name__ == "__main__":
    hosts = [l.split("\t")[0].strip() for l in open(sys.argv[1]) if l.strip()]
    with ThreadPoolExecutor(int(os.environ.get("THREADS", "24"))) as ex:
        out = list(ex.map(check, hosts))
    json.dump(out, open(sys.argv[2], "w"), ensure_ascii=False, indent=1)
    ok = [r for r in out if r["status"] == "ok"]
    print(len(out), "hosts,", len(ok), "answered,", sum(1 for r in ok if r["open"]), "with an open-licence phrase")
