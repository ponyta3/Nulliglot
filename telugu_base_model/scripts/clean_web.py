"""Clean the web sources: Factly Telugu, the research journals Auchithyam and Sahithi Vani, and
the author-licensed blogs.

    python clean_web.py <raw_dir> <out_dir> <factly|auchithyam|sahithivani|blogs> [--twins factly_posts.tsv]
                        [--min-telugu 0.8] [--min-words N]

<raw_dir> is data/raw, as filled by download_sources.py. One plain text file per post.
  - Text is taken from the post body. Embedded tweets, videos and images with their captions,
    scripts and (for Sahithi Vani) tables are left out.
  - Paragraphs that are not mostly Telugu are dropped (web addresses, English quotations,
    phone numbers, dates).
  - A line that occurs in many posts of the same source is dropped everywhere: site
    advertisements ("have you seen our videos"), picture labels, stock headings. Digits are
    ignored in the comparison. The limit is 10 posts, or 5 for a source under 500 posts.
  - Factly: posts marked "twin" in the table written by factly_twins.py are left out (a
    Telugu version of an English fact-check is a translation).
  - Journals (Auchithyam, Sahithi Vani): the footnotes and the list of references at the end
    of an article are cut, tables are left out, and Sanskrit verses quoted in Telugu script are
    dropped as in the Wikisource cleaner. Notices and issue index pages fall under the word
    limit. For Auchithyam only the article itself is read (title and body), not the site
    menus, the author's address or the side bar.
  - Posts left with under --min-words Telugu words are dropped (default 50; 200 for the
    journals, whose shortest research article is longer than that).
Writes <out_dir>/<post id>.txt and <out_dir>/clean_stats.tsv.
"""
import argparse, collections, glob, html, json, os, re
from textutil import html_paragraphs, is_sanskrit, is_telugu, nwords, tidy

EMBEDS = ("twitter-tweet", "wp-block-embed", "instagram-media", "wp-block-image", "wp-element-caption",
          "recentcomments", "comment-author")
JOURNALS = ("auchithyam", "sahithivani")
MONTHS = {m: i + 1 for i, m in enumerate("jan feb mar apr may jun jul aug sep oct nov dec".split())}
AU_ISSUE = re.compile(r"AUCHITHYAM\s*\|\s*Volume", re.I)
AU_CONTACT = re.compile(r"e-?mail|@|సెల్\s*:|చరవాణి|స్థిరవాణి|\d{10}", re.I)
KEYWORDS = re.compile(r"^\s*key\s*words?\s*[:\-–]\s*", re.I)
TITLE = re.compile(r"<h4\b[^>]*>(.*?)</h4>", re.S | re.I)
# heading of the reference list in a journal article: "ఆధార గ్రంథాలు", "ఉపయుక్త గ్రంథ సూచి", "పాదసూచికలు"
REFS = re.compile(r"^[\d.\s]*(?:ఆధారా?\s*గ్రం[థధ]|ఉపయుక్త\s*గ్రం[థధ]|పాద\s*సూచిక|సూచికలు|references|bibliography)", re.I)
MASK = re.compile(r"[\d౦-౯]+")

def posts(raw, source):
    """Yield (id, date, title, link, body html)."""
    if source == "blogs":
        for f in sorted(glob.glob(f"{raw}/blogs/*.json")):
            name = os.path.basename(f).rsplit("_", 1)[0]
            for e in json.load(open(f, encoding="utf-8"))["feed"].get("entry", []):
                link = next((l["href"] for l in e["link"] if l["rel"] == "alternate"), "")
                yield (f"{name}_{e['id']['$t'].rsplit('-', 1)[-1]}", e["published"]["$t"][:10], e["title"]["$t"], link,
                       e.get("content", {}).get("$t", ""))
    elif source == "auchithyam":
        for f in sorted(glob.glob(f"{raw}/auchithyam/*/*.html")):
            issue, art = f.split(os.sep)[-2], os.path.basename(f)[:-5]
            if art == "toc": continue
            t = open(f, encoding="utf-8", errors="replace").read()
            mm = re.search(r"([a-z]{3})[a-z]*_?(\d{4})$", issue.replace("_spl", ""))
            date = f"{mm.group(2)}-{MONTHS.get(mm.group(1), 0):02d}" if mm else ""
            link = f"https://www.auchithyam.com/{date[:4]}/{issue}/full_papers/{art}.php"
            urls = os.path.join(os.path.dirname(f), "urls.tsv")
            if os.path.exists(urls):
                link = dict(l.rstrip("\n").split("\t") for l in open(urls, encoding="utf-8")).get(art, "")
            h, b = t.find('id="article_head"'), t.find('id="article_body"')
            if b >= 0:                                      # layout used since late 2022
                e = t.find('id="callforpapers"', b)
                m = TITLE.search(t[h:b]) if h >= 0 else None
                title = tidy(html.unescape(re.sub(r"<[^>]+>", " ", m.group(1)))) if m else ""
                body = "<div " + t[b:e if e > 0 else len(t)]
            else:                                           # older layouts: the article lies between the issue line and the footer
                ps = html_paragraphs(t)
                i = next((k for k, x in enumerate(ps) if AU_ISSUE.search(x)), -1)
                j = next((k for k, x in enumerate(ps) if x.startswith("Copyright ©")), len(ps))
                ps = ps[i + 1:j]
                if not ps: continue
                title = ps[0]
                c = max((k for k, x in enumerate(ps[:12]) if AU_CONTACT.search(x)), default=0)   # author's address ends here
                body = "".join(f"<p>{html.escape(x)}</p>" for x in ps[c + 1:])
            yield (f"{issue}_{art}", date, re.sub(r"^\s*\d+\.\s*", "", title), link, body)
    else:
        pattern = {"factly": "factly/telugu_*.json", "sahithivani": "sahithivani/posts_*.json"}[source]
        for f in sorted(glob.glob(f"{raw}/{pattern}")):
            for x in json.load(open(f, encoding="utf-8")):
                yield (str(x["id"]), x["date"][:10], html.unescape(x["title"]["rendered"]), x["link"], x["content"]["rendered"])

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("raw"); ap.add_argument("out"); ap.add_argument("source", choices=["factly", "auchithyam", "sahithivani", "blogs"])
    ap.add_argument("--twins"); ap.add_argument("--min-telugu", type=float, default=0.8)
    ap.add_argument("--min-words", type=int)
    a = ap.parse_args()
    min_words = a.min_words or (200 if a.source in JOURNALS else 50)
    os.makedirs(a.out, exist_ok=True)
    twins = set()
    if a.twins:
        for l in open(a.twins, encoding="utf-8"):
            p = l.rstrip("\n").split("\t")
            if len(p) > 4 and p[4] == "twin": twins.add(p[0])
    docs = []
    for pid, date, title, link, body in posts(a.raw, a.source):
        paras = html_paragraphs(body, skip_classes=EMBEDS, skip_tables=a.source in JOURNALS)
        if a.source in JOURNALS:
            for i, p in enumerate(paras):
                if i > len(paras) // 2 and len(p) < 60 and REFS.match(p):       # only in the second half of the article
                    paras = paras[:i]; break
        if a.source in JOURNALS: paras = [KEYWORDS.sub("", p) for p in paras]     # the English label before Telugu keywords
        paras = [p for p in paras if is_telugu(p, a.min_telugu)]
        if a.source in JOURNALS: paras = [p for p in paras if not is_sanskrit(p)]
        docs.append((pid, date, tidy(title), link, paras))
    seen = collections.Counter()
    for d in docs:
        seen.update({MASK.sub("0", p) for p in d[4]})
    limit = 10 if len(docs) >= 500 else 5
    tot = collections.Counter()
    with open(f"{a.out}/clean_stats.tsv", "w", encoding="utf-8") as rep:
        rep.write("id\tdate\tstatus\tparas\twords\trepeated_words_dropped\ttitle\tlink\n")
        for pid, date, title, link, paras in docs:
            kept = [p for p in paras if seen[MASK.sub("0", p)] < limit]
            words = nwords("\n".join(kept)); rep_w = nwords("\n".join(paras)) - words
            if pid in twins: status = "dropped: English twin"
            elif words < min_words: status = f"dropped: under {min_words} Telugu words"
            else:
                status = "kept"
                head = [title] if is_telugu(title, a.min_telugu) and not (kept and title.startswith(kept[0])) else []
                open(f"{a.out}/{pid}.txt", "w", encoding="utf-8").write("\n\n".join(head + kept) + "\n")
            tot[status] += 1; tot["words " + status] += words
            tot["repeated words dropped from kept posts"] += rep_w if status == "kept" else 0
            rep.write(f"{pid}\t{date}\t{status}\t{len(kept)}\t{words}\t{rep_w}\t{title}\t{link}\n")
    for k, v in sorted(tot.items()): print(k, v)
    print("most repeated lines:", [(k[:50], v) for k, v in seen.most_common(8)])

if __name__ == "__main__":
    main()
