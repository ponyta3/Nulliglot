"""Fetch the article pages of the Voice of America Georgian site (amerikiskhma.com) themselves.

    python download_voa_site.py <raw_dir> <voa_origin.tsv> [--pause 1.5] [--limit N]

Why: the MOT archive keeps only part of each article (text inside links, bold and italics is
lost, see survey/voa.md). The site stopped publishing on 15 March 2025 and is still online.

Which pages: every article of the MOT archive whose bucket in voa_origin.tsv is "original" or
"unknown" and that is not marked as agency or RFE/RL material. This includes the damaged batch
of June 2008 to May 2010. Articles already shown to be translated, agency and RFE/RL articles
and the audio, video and photo items are not fetched. Order: the "original" bucket first, then
the rest from the newest article to the oldest.

Manners:
  - robots.txt of the site is fetched first and obeyed for every address;
  - one request at a time, --pause seconds (default 1.5, never less) after every answer;
  - the User-Agent is a generic client name;
  - a page that is already saved is not asked for again (the script can be stopped and started);
  - the script STOPS, and says so in the log, when the site refuses: HTTP 401, 403, 429 or 503,
    a page that is not an article page 20 times in a row, or 5 addresses in a row that fail
    after 3 tries each. It does not try another way in.
  - HTTP 404 and 410 are recorded as missing and not asked for again.

Layout under <raw_dir>/voa/site/:
  <article number>.html.gz   the page as served, gzip-compressed
  robots.txt                 the robots.txt that was obeyed
  manifest.tsv               one line per answer: article number, address, HTTP status, bytes
                             of the page, SHA-256 of the page, time
Progress is printed (send it to logs/download_voa_site.log).
Exit code: 0 finished, 2 stopped because the site refused, 3 stopped by robots.txt.
"""
import urllib.parse, argparse, gzip, hashlib, os, sys, time, urllib.error, urllib.request, urllib.robotparser

UA = "research-downloader/1.0"
SITE = "https://www.amerikiskhma.com"
REFUSED = (401, 403, 429, 503)

def log(*a):
    print(time.strftime("%Y-%m-%d %H:%M:%S"), *a, flush=True)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("raw"); ap.add_argument("origin")
    ap.add_argument("--pause", type=float, default=1.5); ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()
    pause = max(1.5, a.pause)
    d = f"{a.raw}/voa/site"; os.makedirs(d, exist_ok=True)
    man = f"{d}/manifest.tsv"

    want = []
    with open(a.origin, encoding="utf-8") as i:
        head = i.readline().rstrip("\n").split("\t")
        for l in i:
            r = dict(zip(head, l.rstrip("\n").split("\t")))
            if r["bucket"] in ("original", "unknown") and not r["agency"] and r["link"].startswith(SITE + "/a/"):
                want.append((r["bucket"] != "original", -int(r["id"]), r["id"], r["link"]))
    want.sort()
    missing = set()
    if os.path.exists(man):
        for l in open(man, encoding="utf-8"):
            p = l.rstrip("\n").split("\t")
            if len(p) > 2 and p[2] in ("404", "410"): missing.add(p[0])
    todo = [(pid, url) for _, _, pid, url in want if pid not in missing and not os.path.exists(f"{d}/{pid}.html.gz")]
    log(f"=== wanted {len(want)}, already saved {len(want) - len(todo) - len(missing)}, recorded missing {len(missing)}, to fetch {len(todo)}")
    if a.limit: todo = todo[:a.limit]
    if not todo:
        log("finished: nothing to fetch"); return 0

    try:
        req = urllib.request.Request(SITE + "/robots.txt", headers={"User-Agent": UA})
        robots = urllib.request.urlopen(req, timeout=60).read().decode("utf-8", "replace")
    except Exception as e:
        log("STOPPED: robots.txt could not be read:", repr(e)[:120]); return 2
    open(f"{d}/robots.txt", "w", encoding="utf-8").write(robots)
    rp = urllib.robotparser.RobotFileParser(); rp.parse(robots.splitlines())
    delay = rp.crawl_delay(UA)
    if delay: pause = max(pause, float(delay))
    log(f"robots.txt read; pause {pause} s")
    time.sleep(pause)

    done = bad_page = failed = 0
    start = time.time()
    with open(man, "a", encoding="utf-8") as m:
        for pid, url in todo:
            if not rp.can_fetch(UA, url):
                log("STOPPED: robots.txt does not allow", url); return 3
            body, status = None, ""
            for attempt in range(3):
                try:
                    req = urllib.request.Request(urllib.parse.quote(url, safe=":/?&=%#"), headers={"User-Agent": UA})   # an address may hold Georgian letters
                    with urllib.request.urlopen(req, timeout=90) as r:
                        body, status = r.read(), str(r.status)
                    break
                except urllib.error.HTTPError as e:
                    status = str(e.code)
                    if e.code in REFUSED:
                        log(f"STOPPED: the site answered HTTP {e.code} for {url}. Nothing more is asked."); return 2
                    if e.code in (404, 410): break
                    log("HTTP", e.code, url)
                except Exception as e:
                    status = "error"; log("error", repr(e)[:100], url)
                time.sleep(30 * (attempt + 1))
            now = time.strftime("%Y-%m-%d %H:%M:%S")
            if body is None:
                if status in ("404", "410"):
                    m.write(f"{pid}\t{url}\t{status}\t0\t\t{now}\n"); m.flush(); failed = 0
                else:
                    failed += 1
                    if failed >= 5:
                        log("STOPPED: 5 addresses in a row failed; the site may be down or refusing."); return 2
                time.sleep(pause); continue
            failed = 0
            if b'id="article-content"' not in body and b"article__content" not in body:
                bad_page += 1
                if bad_page >= 20:
                    log("STOPPED: 20 answers in a row were not article pages (a block page?). Last:", url); return 2
            else:
                bad_page = 0
            tmp = f"{d}/{pid}.html.gz.part"
            with open(tmp, "wb") as raw, gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0) as o:
                o.write(body)
            os.replace(tmp, f"{d}/{pid}.html.gz")
            m.write(f"{pid}\t{url}\t{status}\t{len(body)}\t{hashlib.sha256(body).hexdigest()}\t{now}\n"); m.flush()
            done += 1
            if done % 200 == 0:
                rate = (time.time() - start) / done
                log(f"{done} of {len(todo)} fetched, {rate:.2f} s per page, about {rate * (len(todo) - done) / 3600:.1f} h left")
            time.sleep(pause)
    log(f"finished: {done} pages fetched in this run")
    return 0

if __name__ == "__main__":
    sys.exit(main())
