#!/usr/bin/env python3
"""Download the Hindi speech pages of pmindia.gov.in (the Prime Minister's Office).

  python download_pmindia.py <raw_dir> [tag ...]

The site lists speeches under a tag, ten at a time, through the same address its own
"load more" script calls. Default tag: pmspeechhindi (the Hindi "speeches" list).
Writes
  <raw_dir>/pmindia/index.tsv            tag, date, url, file   (one line per speech page)
  <raw_dir>/pmindia/pages/<file>.html    the page as served
A page already on disk is not fetched again, so the script can be rerun after a break.
One request per second. Standard library only.

Licence basis (site policy, read 7 Dec 2026): "Material featured on this website may be
reproduced free of charge ... reproduced accurately ... source must be prominently
acknowledged." Accepted by the user on 7 Dec 2026.
"""
import hashlib
import os
import re
import sys
import time
import urllib.parse
import urllib.request

UA = "research-downloader/1.0"
AJAX = "https://www.pmindia.gov.in/wp-admin/admin-ajax.php"
PAUSE = 1.0
ITEM = re.compile(
    r'href="(https://www\.pmindia\.gov\.in/hi/news_updates/[^"?#]+)[^"]*".*?'
    r'<span class="date">([^<]+)', re.S)


def fetch(url, data=None, tries=4):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, data=data, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except Exception as e:  # network errors: wait and try again
            if k == tries - 1:
                raise
            print(f"  retry {k + 1} after error: {e}", flush=True)
            time.sleep(10 * (k + 1))


def list_tag(tag):
    """All (url, date) pairs under a tag, newest first."""
    out, seen, page = [], set(), 1
    while True:
        body = urllib.parse.urlencode({
            "action": "infinite_scroll_speeches", "page_no": page, "tag": tag,
            "loop_file": 10, "language": "hi"}).encode()
        html = fetch(AJAX, body).decode("utf-8", "replace")
        if html.strip() == "empty" or not html.strip():
            break
        new = 0
        for url, date in ITEM.findall(html):
            if url not in seen:
                seen.add(url)
                out.append((url, date.strip()))
                new += 1
        if page % 25 == 0:
            print(f"  {tag}: list page {page}, {len(out)} speeches", flush=True)
        if new == 0 and page > 3:
            break
        page += 1
        time.sleep(PAUSE)
    return out


def main():
    raw = os.path.join(sys.argv[1], "pmindia")
    tags = sys.argv[2:] or ["pmspeechhindi"]
    pages = os.path.join(raw, "pages")
    os.makedirs(pages, exist_ok=True)
    rows = []
    for tag in tags:
        items = list_tag(tag)
        print(f"{tag}: {len(items)} speech pages listed", flush=True)
        rows += [(tag, d, u) for u, d in items]
    done = fetched = failed = 0
    with open(os.path.join(raw, "index.tsv"), "w", encoding="utf-8") as idx:
        idx.write("tag\tdate\turl\tfile\n")
        seen = set()
        for tag, date, url in rows:
            if url in seen:
                continue
            seen.add(url)
            name = hashlib.sha1(url.encode()).hexdigest()[:16] + ".html"
            path = os.path.join(pages, name)
            if not os.path.exists(path) or os.path.getsize(path) < 2000:
                try:
                    data = fetch(url)
                except Exception as e:
                    print(f"FAILED {url}: {e}", flush=True)
                    failed += 1
                    continue
                with open(path + ".part", "wb") as f:
                    f.write(data)
                os.replace(path + ".part", path)
                fetched += 1
                time.sleep(PAUSE)
            done += 1
            idx.write(f"{tag}\t{date}\t{url}\t{name}\n")
            if done % 200 == 0:
                print(f"  {done} pages on disk", flush=True)
    print(f"pages on disk {done}, fetched now {fetched}, failed {failed}")


if __name__ == "__main__":
    main()
