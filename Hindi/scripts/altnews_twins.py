#!/usr/bin/env python3
"""Which Alt News Hindi posts are versions of an English Alt News post (condition 4).

  python altnews_twins.py <raw_dir>/altnews <out.tsv>

A Hindi post counts as a version of an English post when
  - its address (slug) is the address of an English post, or
  - it ends with a translator credit ("अनुवाद"), or
  - at least half of its outside links and pictures (and at least three) are those of one
    English post published within 45 days.
"weak" marks a post that shares a quarter of them (at least two) with one English post.
Result of 7 Dec 2026: 4,872 of 5,189 Hindi posts are versions of English posts, 12 weak,
305 posts (0.23M words) show no English twin. The source is left out (survey/sources.md).
"""
import collections
import datetime
import glob
import json
import re
import sys


def links(p):
    out = set()
    for u in set(re.findall(r'(?:href|src)="(https?://[^"]+)"', p["content"]["rendered"])):
        if "altnews.in" in u and "wp-content/uploads" not in u:
            continue
        u = re.sub(r"-\d+x\d+(\.\w+)$", r"\1", u.split("?")[0]).rstrip("/")
        out.add(u.rsplit("/", 1)[-1] if "wp-content/uploads" in u else u)
    return out


def day(p):
    return datetime.date.fromisoformat(p["date"][:10]).toordinal()


def main():
    raw, out = sys.argv[1], sys.argv[2]
    hi = [p for f in sorted(glob.glob(f"{raw}/hi/*.json")) for p in json.load(open(f, encoding="utf-8"))]
    en = [p for f in sorted(glob.glob(f"{raw}/en/*.json")) for p in json.load(open(f, encoding="utf-8"))]
    idx = collections.defaultdict(list)
    for k, p in enumerate(en):
        for u in links(p):
            idx[u].append(k)
    slugs, days = {p["slug"] for p in en}, [day(p) for p in en]
    tot = collections.Counter()
    with open(out, "w", encoding="utf-8") as o:
        o.write("id\tdate\tslug\ttwin\tweak\tlinks\tshared_share\thindi_words\tenglish_post\n")
        for p in hi:
            l, d = links(p), day(p)
            cnt = collections.Counter(k for u in l for k in idx.get(u, ()) if abs(days[k] - d) <= 45)
            best = cnt.most_common(1)
            share = best[0][1] / len(l) if best and l else 0
            text = re.sub("<[^>]+>", " ", p["content"]["rendered"])
            twin = p["slug"] in slugs or "अनुवाद" in text[-600:] or (share >= 0.5 and best[0][1] >= 3)
            weak = not twin and share >= 0.25 and best[0][1] >= 2
            words = len(re.findall("[ऀ-ॿ]+", text))
            kind = "twin" if twin else "weak" if weak else "no twin"
            tot[kind] += 1; tot["words " + kind] += words
            o.write(f"{p['id']}\t{p['date'][:10]}\t{p['slug']}\t{int(twin)}\t{int(weak)}\t{len(l)}\t{share:.2f}\t"
                    f"{words}\t{en[best[0][0]]['slug'] if best else ''}\n")
    print(f"Hindi posts {len(hi)}, English posts {len(en)}")
    for k, v in sorted(tot.items()):
        print(f"{k}\t{v}")


if __name__ == "__main__":
    main()
