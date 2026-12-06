"""Fetch a small sample of document pages from matsne.gov.ge for the fidelity check.

    python matsne_live_fetch.py <sample.tsv> <out_dir>

<sample.tsv>: type<TAB>URL, one document per line (survey/matsne/live_sample.tsv, 40 pages).
One request every 12 seconds (robots.txt of the site asks for 10), generic User-Agent, no
retries. The run stops at the first refusal (HTTP 403 or 429, or a page saying "Access
Denied"): a refusal is not worked around. Pages already in <out_dir> are not fetched again.
Writes <out_dir>/<id>.html and <out_dir>/fetch_log.tsv.
"""
import os, sys, time, urllib.error, urllib.request

UA = "research-downloader/1.0"          # generic on purpose: no personal details
PAUSE = 12

def main():
    sample, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    log = open(f"{out}/fetch_log.tsv", "a", encoding="utf-8")
    for line in open(sample, encoding="utf-8"):
        kind, url = line.rstrip("\n").split("\t")
        path = f"{out}/{url.rsplit('/', 1)[1]}.html"
        if os.path.exists(path): continue
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=120) as r:
                body = r.read(); status = r.status
        except urllib.error.HTTPError as e:
            body = b""; status = e.code
        except Exception as e:
            body = b""; status = repr(e)[:80]
        refused = status in (403, 429) or b"Access Denied" in body[:2000]
        if status == 200 and not refused:
            open(path, "wb").write(body)
        log.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')}\t{url}\t{status}\t{len(body)}\t{'refused' if refused else ''}\n"); log.flush()
        print(url, status, len(body), flush=True)
        if refused:
            print("refused: stopping", flush=True); sys.exit(2)
        time.sleep(PAUSE)

if __name__ == "__main__":
    main()
