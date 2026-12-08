#!/usr/bin/env python3
"""Download the posts of Alt News Hindi (altnews.in/hindi) and the list of the English posts.

  python download_altnews.py <raw_dir>

Alt News is published by Pravda Media Foundation; the footer of every page says
"CC BY 3.0 के तहत लाइसेंस प्राप्त" (licensed under CC BY 3.0): a licence from the publisher.
The site's own WordPress address for posts is used, 100 posts a request, one request a
second. Writes
  <raw_dir>/altnews/hi/page_<n>.json   the Hindi posts (all fields)
  <raw_dir>/altnews/en/page_<n>.json   the English posts (all fields): needed only to find
                                       which Hindi posts are versions of an English post
A page file already on disk is not fetched again. Standard library only.
"""
import json
import os
import sys
import time
import urllib.error
import urllib.request

UA = "research-downloader/1.0"
SITES = {"hi": "https://www.altnews.in/hindi/wp-json/wp/v2/posts",
         "en": "https://www.altnews.in/wp-json/wp/v2/posts"}


def fetch(url, tries=5):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.read(), int(r.headers.get("X-WP-TotalPages", 0))
        except urllib.error.HTTPError as e:
            if e.code == 400:                      # past the last page
                return None, 0
            err = e
        except Exception as e:
            err = e
        if k == tries - 1:
            raise err
        print(f"  retry {k + 1} after error: {err}", flush=True)
        time.sleep(15 * (k + 1))


def main():
    raw = os.path.join(sys.argv[1], "altnews")
    for lang, base in SITES.items():
        os.makedirs(f"{raw}/{lang}", exist_ok=True)
        page, pages, posts = 1, None, 0
        while pages is None or page <= pages:
            path = f"{raw}/{lang}/page_{page:03d}.json"
            if os.path.exists(path) and pages is not None:
                posts += len(json.load(open(path, encoding="utf-8"))); page += 1; continue
            data, n = fetch(f"{base}?per_page=100&page={page}&orderby=date&order=asc")
            if data is None:
                break
            pages = n or pages or page
            with open(path + ".part", "wb") as f:
                f.write(data)
            os.replace(path + ".part", path)
            posts += len(json.loads(data)); page += 1
            if page % 10 == 0:
                print(f"  {lang}: page {page - 1} of {pages}", flush=True)
            time.sleep(1.0)
        print(f"{lang}: {posts} posts in {page - 1} pages", flush=True)


if __name__ == "__main__":
    main()
