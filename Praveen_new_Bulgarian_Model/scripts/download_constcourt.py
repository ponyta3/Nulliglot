"""Download the acts of the Constitutional Court of Bulgaria (constcourt.bg) as HTML pages.

    python download_constcourt.py <out_dir> [--limit N]

These acts are for an extra TEST set only (court acts, a kind of text the model is not trained
on). They are never added to the training corpus.

The page /bg/search-acts lists every act with a link /bg/act-<number>. Each act page is saved
unchanged as <out_dir>/act-<number>.html; the list page as <out_dir>/list.html. A page already
on disk is not fetched again, so the script can be restarted. One request every 2 seconds.
The site's robots.txt (read 10 Dec 2026) closes only /control/.
"""
import argparse, os, re, sys, time, urllib.request

BASE = "https://www.constcourt.bg"
UA = "Mozilla/5.0 (research corpus download)"


def get(url):
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except Exception as e:
            print(f"  retry {attempt + 1} {url}: {e}", flush=True)
            time.sleep(10 * (attempt + 1))
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out_dir"); ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()
    os.makedirs(a.out_dir, exist_ok=True)
    lp = os.path.join(a.out_dir, "list.html")
    if not os.path.exists(lp):
        b = get(BASE + "/bg/search-acts")
        if b is None: sys.exit("list page not reachable")
        open(lp, "wb").write(b)
    ids = sorted({int(x) for x in re.findall(r"/bg/act-(\d+)", open(lp, encoding="utf-8", errors="replace").read())})
    if a.limit: ids = ids[:a.limit]
    print(len(ids), "acts listed", flush=True)
    got = failed = 0
    for n, i in enumerate(ids, 1):
        p = os.path.join(a.out_dir, f"act-{i}.html")
        if os.path.exists(p) and os.path.getsize(p) > 1000: continue
        b = get(f"{BASE}/bg/act-{i}")
        if b is None or len(b) < 1000:
            failed += 1; print("  FAILED act", i, flush=True)
        else:
            open(p, "wb").write(b); got += 1
        if n % 50 == 0: print(f"{n}/{len(ids)} fetched {got} failed {failed}", flush=True)
        time.sleep(2)
    print(f"done: fetched {got}, failed {failed}, on disk {len([f for f in os.listdir(a.out_dir) if f.startswith('act-')])}", flush=True)


if __name__ == "__main__":
    main()
