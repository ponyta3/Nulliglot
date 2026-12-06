"""Clean the Voice of America Georgian articles (amerikiskhma.com, MOT archive).

    python clean_voa.py <raw_dir> <out_dir> --origin voa_origin.tsv --excluded <excluded.tsv> [--min-words 40]

<raw_dir> is data/raw, as filled by download_voa.py; voa_origin.tsv is written by voa_origin.py
(bucket original / translated / unknown, and the agency mark, per article). One plain text file
per kept article: the headline, then the paragraphs, separated by blank lines.

What is left out, in this order (each article is counted once, under the first that applies):
  - audio, video and photo documents of the archive: one-line descriptions of a recording;
  - articles credited to an agency or to RFE/RL (voa_origin.py, column `agency`);
  - the damaged batch: articles written from June 2008 to May 2010 and moved to the present
    site in 2010 lost the space at every line break of their source (about 1 word in 20 is
    two words glued together). The whole batch is dropped; articles of the same move without
    a date in their address are dropped when they hold 2 or more glued words;
  - articles left with fewer than --min-words Georgian words;
  - exact duplicates (same text) and near duplicates (at least 80% of the 8-word sequences of
    the shorter text occur in the longer one): the longer text is kept, then the older.
Articles of every bucket are written; the bucket is in clean_stats.tsv, so a later step can
take or leave a bucket without running this again.

What is removed inside an article:
  - paragraphs that are not Georgian (textutil.is_georgian: 90% of the words);
  - datelines ("ვაშინგტონი —"), reporter sign-offs, "listen" and "watch the video" prompts,
    "end of quote" marks, photo and video credits, the editorial label;
  - leftovers of MOT's text extraction, which keeps only the plain text of a paragraph and
    loses links, bold and italic text: a paragraph with a hole (two spaces in a row, a space
    before a comma or full stop, empty quotation marks), an attribution whose quotation was
    lost ("- ამბობს ის."), a paragraph of punctuation only;
  - the teaser above an article when the article repeats it word for word, and a paragraph
    that occurs twice in one article;
  - a line that occurs in 10 or more articles (digits ignored).

Writes <out_dir>/<article number>.txt, <out_dir>/clean_stats.tsv (one line per article of the
archive), <out_dir>/SUMMARY.tsv, and the list of excluded documents with reasons.
"""
import argparse, collections, glob, hashlib, json, os, re, zlib
from textutil import KAW, is_georgian, nwords, tidy
import voa_page

MASK = re.compile(r"\d+")
LEGACY = re.compile(r"/a/a-54-(?:(?:a-|copy-of-)?((?:19|20)\d\d)-(\d\d)-(\d\d)-)?")
LEGACY2 = re.compile(r"/a/(?:a-54-|article-)")
BATCH = ("2008-06", "2010-05")                 # the damaged batch, by the date in the address
HOLE = re.compile(r"\S {2,}\S| [,.;:!?](?:\s|$)|„[“”\"]|«»|“”|(?:^|\s)\"\"(?=[\s,.]|$)|\(\s*\)|, ,|\s[-–]\s*[.,](?!,)")
EDGE = re.compile(r"^[,.;:)\]»”]|^[-–—]\s*(?:[ა-ჰ]+\s+){0,6}[ა-ჰ]+[.:]?$")       # starts inside a sentence; lone attribution
DATELINE = re.compile(r"^.{0,60}[—–]$")
PROMPT = re.compile(r"^\W*(?:მოისმინეთ|მოუსმინეთ|უყურეთ|იხილეთ|ნახეთ|დააჭირეთ|გაჰყევით|გადადით|წაიკითხეთ ასევე|ასევე წაიკითხეთ|ასევე იხილეთ|"
                    r"იხილეთ ასევე|ვიდეო|ფოტო|აუდიო|ფოტოგალერეა|ინფოგრაფიკა|ციტატის დას[აე]სრული|ციტატის დასაწყისი|"
                    r"ეს არის სარედაქციო წერილი|გადაცემის სრული|სრული ვერსია|ინტერვიუს სრული|დეტალები ვიდეოში)\b.{0,90}$")
PROMPT_END = re.compile(r"(?:იხილეთ|ნახეთ|უყურეთ|მოისმინეთ|მოუსმინეთ)\s+(?:ჩვენი\s+)?(?:ვიდეო|ფოტო|აუდიო|სიუჟეტ|რეპორტაჟ)[ა-ჰ ]{0,40}[.:]?$|"
                        r"(?:გაჰყევით|დააჭირეთ)\s+(?:ამ\s+)?(?:ბმულს|ლინკს)[.:]?$|ვიდეო(?:ში|ს)[.:]$")
CREDITLINE = re.compile(r"^\W*(?:ფოტო|ვიდეო|წყარო|ავტორი|გრაფიკა)\s*[:\-–]")
SIGNOFF = re.compile(r"^(?:რადიო\s+)?(?:ამერიკის\s+ხმა[\s,.]*)?[ა-ჰ]+\s+[ა-ჰ]+(?:შვილი|ძე|ია|ავა|უა)[\s,.\-–—]*"
                     r"(?:(?:რადიო\s+)?ამერიკის\s+ხმა|თბილისი(?:დან)?|ვაშინგტონი(?:დან)?|ნიუ[- ]იორკი(?:დან)?|[\d.\s,]+)*[\s,.]*$")
SUFFIX = set("თვის კენ თან გან მდე ვით დან ზეც შიც საც ების ებს ებმა ებში ებზე ებით ებად".split())

def article_id(url):
    return re.search(r"/(\d+)\.html$", url).group(1)

def paragraphs(d, page=None):
    """Cleaned paragraphs of one article and the Georgian words removed, by reason. The text is
    the page's (voa_page.py) when there is one, else the MOT document's. The rules are the same,
    except the two that only repair MOT's extraction (hole, lone attribution): the page text is
    complete, so they are not applied to it. A quotation box of the page is dropped when the
    article's text already holds its words."""
    kept, cut = [], collections.Counter()
    source = voa_page.page_paragraphs(page) if page else [["p", x] for x in d["paragraphs"]]
    body = "".join(KAW.findall(" ".join(t for k, t in source if k != "quote")))
    for kind, raw in source:
        raw = re.sub("[\u200b-\u200d\u2060\u00ad\ufeff]", "", raw).replace("\u00a0", " ").strip()
        p = tidy(raw)
        if not p: continue
        w = nwords(p)
        if kind == "dateline" or DATELINE.match(p): why = "dateline"
        elif kind == "quote" and "".join(KAW.findall(p)) in body: why = "quotation box repeated in the article"
        elif len(p) < 90 and SIGNOFF.match(p): why = "sign-off"
        elif (len(p) < 110 and PROMPT.match(p)) or (len(p) < 160 and PROMPT_END.search(p)) or (len(p) < 120 and CREDITLINE.match(p)): why = "prompt or credit"
        elif not is_georgian(p): why = "not georgian"
        elif not page and (HOLE.search(raw) or EDGE.search(p)): why = "hole left by lost inline text"
        elif w < 3: why = "fragment"
        else:
            kept.append(p); continue
        cut[why] += w
    # the teaser above the article (MOT puts it first) often repeats a sentence of the article
    letters = lambda s: "".join(KAW.findall(s))
    if len(kept) > 1 and letters(kept[0]) in letters(" ".join(kept[1:])):
        cut["teaser repeated in the article"] += nwords(kept[0]); kept = kept[1:]
    out, had = [], set()
    for p in kept:
        if letters(p) in had: cut["paragraph repeated in the article"] += nwords(p)
        else: had.add(letters(p)); out.append(p)
    return out, cut

def glue_counter(vocab):
    """Number of word forms of a text that are two words glued together: a form seen at most
    twice in the whole archive that splits into two forms each seen 30 times or more."""
    memo = {}
    def glued(w):
        if w not in memo:
            memo[w] = vocab[w] <= 2 and len(w) >= 7 and any(
                vocab[w[:i]] >= 30 and vocab[w[i:]] >= 30 and w[i:] not in SUFFIX for i in range(3, len(w) - 2))
        return memo[w]
    return lambda text: sum(glued(w) for w in set(KAW.findall(text)))

def shingles(text, k=8):
    w = KAW.findall(text)
    return {zlib.crc32(" ".join(w[i:i + k]).encode()) for i in range(max(1, len(w) - k + 1))}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("raw"); ap.add_argument("out"); ap.add_argument("--origin", required=True)
    ap.add_argument("--excluded", required=True); ap.add_argument("--min-words", type=int, default=40)
    ap.add_argument("--pages", help="page records written by voa_page.py; without it only the archive text is used")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True); os.makedirs(os.path.dirname(os.path.abspath(a.excluded)), exist_ok=True)
    for f in glob.glob(f"{a.out}/*.txt"): os.remove(f)          # a rerun leaves no file of an earlier run
    origin = {}
    with open(a.origin, encoding="utf-8") as i:
        head = i.readline().rstrip("\n").split("\t")
        for l in i:
            r = dict(zip(head, l.rstrip("\n").split("\t"))); origin[r["id"]] = r
    pages = voa_page.load(a.pages)
    root = f"{a.raw}/voa/unpacked/kat_amerikiskhma"
    excluded = []                                   # (id, date, type, reason, words, title, link)
    for t in ("audio", "video", "photo"):
        for f in sorted(glob.glob(f"{root}/{t}/*.json")):
            d = json.load(open(f, encoding="utf-8"))
            excluded.append((article_id(d["url"]), d["time_published"][:10], t, f"not an article: {t} description",
                             nwords("\n".join(d["paragraphs"])), " ".join(tidy(d["title"]).split()), d["url"]))
    docs, vocab = [], collections.Counter()
    for f in sorted(glob.glob(f"{root}/article/*.json")):
        d = json.load(open(f, encoding="utf-8")); pid = article_id(d["url"])
        page = pages.get(pid)
        kept, cut = paragraphs(d, page)
        archive_words = nwords("\n".join(d["paragraphs"]))
        used = [t for _, t in voa_page.page_paragraphs(page)] if page else d["paragraphs"]
        raw_words = nwords("\n".join(used))
        for p in used: vocab.update(KAW.findall(p))
        docs.append({"id": pid, "url": d["url"], "title": " ".join(tidy((page or d)["title"] or d["title"]).split()), "paras": kept,
                     "cut": cut, "raw": raw_words, "archive": archive_words, "source": "site" if page else "archive", "o": origin[pid]})
    docs.sort(key=lambda x: int(x["id"]))
    glue = glue_counter(vocab)
    seen = collections.Counter()
    for d in docs: seen.update({MASK.sub("0", p) for p in d["paras"]})
    for d in docs:
        kept = [p for p in d["paras"] if seen[MASK.sub("0", p)] < 10]
        d["cut"]["line in 10 or more articles"] += nwords("\n".join(d["paras"])) - nwords("\n".join(kept))
        d["paras"] = kept; d["text"] = "\n\n".join(kept); d["words"] = nwords(d["text"])
        o = d["o"]; m = LEGACY.search(d["url"]); ym = f"{m.group(1)}-{m.group(2)}" if m and m.group(1) else ""
        if o["agency"]: d["status"] = f"dropped: agency or RFE/RL material ({o['agency']}, {o['agency_rule']})"
        elif d["source"] == "archive" and ym and BATCH[0] <= ym <= BATCH[1]: d["status"] = "dropped: damaged batch of June 2008 to May 2010 (glued words)"
        elif d["source"] == "archive" and LEGACY2.search(d["url"]) and glue(d["text"]) >= 2: d["status"] = "dropped: glued words (2 or more), article moved in 2010"
        elif d["words"] < a.min_words: d["status"] = f"dropped: under {a.min_words} Georgian words"
        else: d["status"] = "kept"
    # duplicates among the articles still kept: longer text first, then the older article
    live = sorted((d for d in docs if d["status"] == "kept"), key=lambda x: (-x["words"], int(x["id"])))
    exact, index, sets = {}, collections.defaultdict(list), {}
    for d in live:
        h = hashlib.sha1(re.sub(r"\W+", "", d["text"]).encode()).hexdigest()
        if h in exact:
            d["status"] = f"dropped: exact duplicate of {exact[h]}"; continue
        s = shingles(d["text"]); cand = collections.Counter()
        for x in s:
            if x % 4 == 0:
                for other in index.get(x, ()): cand[other] += 1
        dup = next((o for o, c in cand.most_common(5) if len(s & sets[o]) >= 0.8 * len(s)), None)
        if dup:
            d["status"] = f"dropped: near duplicate of {dup}"; continue
        exact[h] = d["id"]; sets[d["id"]] = s
        for x in s:
            if x % 4 == 0: index[x].append(d["id"])
    tot = collections.Counter(); cuts = collections.Counter(); years = collections.Counter()
    with open(f"{a.out}/clean_stats.tsv", "w", encoding="utf-8") as rep:
        rep.write("id\tdate\tstatus\tparas\twords\trepeated_words_dropped\ttitle\tlink\tbucket\trule\tevidence\tall_rules\t"
                  "agency_cited\tsection\tauthors\traw_words\ttext_source\tarchive_words\n")
        for d in docs:
            o = d["o"]; st = d["status"]
            if st == "kept":
                head = [d["title"]] if is_georgian(d["title"]) and not (d["paras"] and d["paras"][0].startswith(d["title"])) else []
                open(f"{a.out}/{d['id']}.txt", "w", encoding="utf-8").write("\n\n".join(head + d["paras"]) + "\n")
                tot[("kept", o["bucket"])] += 1; tot[("kept", o["bucket"], "w")] += d["words"]
                tot[("src", o["bucket"], d["source"])] += 1; tot[("src", o["bucket"], d["source"], "w")] += d["words"]
                years[(o["date"][:4], o["bucket"])] += 1; years[(o["date"][:4], o["bucket"], "w")] += d["words"]
                for k, v in d["cut"].items(): cuts[k] += v
            else:
                key = re.sub(r" of \d+$", "", st)
                tot[("dropped", key)] += 1; tot[("dropped", key, "w")] += d["raw"]
                excluded.append((d["id"], o["date"], "article", st, d["raw"], d["title"], d["url"]))
            rep.write("\t".join([d["id"], o["date"], st, str(len(d["paras"])), str(d["words"]),
                                 str(d["cut"]["line in 10 or more articles"]), d["title"], d["url"], o["bucket"], o["rule"],
                                 o["evidence"], o["all_rules"], o["agency_cited"], o["section"], o["authors"], str(d["raw"]), d["source"], str(d["archive"])]) + "\n")
    for e in excluded:
        if e[2] != "article": tot[("dropped", e[3])] += 1; tot[("dropped", e[3], "w")] += e[4]
    with open(a.excluded, "w", encoding="utf-8") as o:
        o.write("id\tdate\ttype\treason\tgeorgian_words_in_archive\ttitle\tlink\n")
        for e in sorted(excluded, key=lambda e: (e[2] != "article", int(e[0]))): o.write("\t".join(str(x) for x in e) + "\n")
    with open(f"{a.out}/SUMMARY.tsv", "w", encoding="utf-8") as o:
        o.write("part\titem\tdocuments\tgeorgian_words\n")
        for b in ("original", "translated", "unknown"):
            o.write(f"kept\tbucket: {b}\t{tot[('kept', b)]}\t{tot[('kept', b, 'w')]}\n")
        o.write(f"kept\tall buckets\t{sum(tot[('kept', b)] for b in ('original', 'translated', 'unknown'))}\t"
                f"{sum(tot[('kept', b, 'w')] for b in ('original', 'translated', 'unknown'))}\n")
        for b in ("original", "translated", "unknown"):
            for src in ("site", "archive"):
                o.write(f"kept, text from the {src}\tbucket: {b}\t{tot[('src', b, src)]}\t{tot[('src', b, src, 'w')]}\n")
        for k in sorted(k for k in tot if k[0] == "dropped" and len(k) == 2):
            o.write(f"excluded document (words of the text used)\t{k[1].replace('dropped: ', '')}\t{tot[k]}\t{tot[k + ('w',)]}\n")
        for k, v in sorted(cuts.items()):
            o.write(f"removed inside kept articles\t{k}\t\t{v}\n")
        for y in sorted({k[0] for k in years}):
            for b in ("original", "translated", "unknown"):
                o.write(f"kept, year {y}\tbucket: {b}\t{years[(y, b)]}\t{years[(y, b, 'w')]}\n")
    print(open(f"{a.out}/SUMMARY.tsv", encoding="utf-8").read())
    print("most repeated lines:", [(k[:50], v) for k, v in seen.most_common(8)])

if __name__ == "__main__":
    main()
