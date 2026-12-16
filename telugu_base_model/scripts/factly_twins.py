"""List every Factly Telugu post with its size and whether an English twin was found.

    python factly_twins.py <raw_dir> <out.tsv>

Factly publishes many fact-checks in English and in Telugu. A Telugu post whose English twin
exists is treated as a translation and is not used. The web address of most Telugu posts is
"telugu-" followed by an English headline, so a twin is searched among the non-Telugu posts
published within ten days: same address, or headline words overlapping (Jaccard score).
  score >= 0.35      status "twin"       not used
  score <  0.35      status "no twin"    used
  Telugu address     status "untested"   used (no English headline to compare)
The test cannot find a twin whose English headline is worded differently.
"""
import collections, datetime, glob, json, sys
import textutil as T

RAW, OUT = sys.argv[1], sys.argv[2]
STOP = set("the a an is are was were not no of in to for and as it this that with by on from has have "
           "does did do being shared".split())
day = lambda x: datetime.date.fromisoformat(x["date"][:10])
tok = lambda s: frozenset(w for w in s.split("-") if w not in STOP and w.isascii())

def load(pattern):
    return [x for f in sorted(glob.glob(f"{RAW}/factly/{pattern}")) for x in json.load(open(f))]

byday = collections.defaultdict(list)
for e in load("english_index_*.json"):
    byday[day(e)].append((e["slug"], tok(e["slug"])))

def twin(x):
    s = x["slug"]
    if not s.startswith("telugu-") or len(tok(s[7:])) < 3:
        return None
    s = s[7:]; t = tok(s); best = 0.0
    for k in range(-10, 11):
        for es, et in byday.get(day(x) + datetime.timedelta(days=k), []):
            if es == s or s.startswith(es) or es.startswith(s): return 1.0
            best = max(best, len(t & et) / len(t | et))
    return best

tot = collections.Counter(); n = collections.Counter()
with open(OUT, "w") as o:
    o.write("id\tdate\ttelugu_words\ttwin_score\tstatus\tlink\n")
    for x in load("telugu_*.json"):
        w = sum(T.nwords(p) for p in T.html_paragraphs(x["content"]["rendered"]) if T.is_telugu(p, 0.6))
        t = twin(x)
        st = "untested" if t is None else "twin" if t >= 0.35 else "no twin"
        tot[st] += w; n[st] += 1
        o.write(f"{x['id']}\t{x['date'][:10]}\t{w}\t{'' if t is None else round(t, 2)}\t{st}\t{x['link']}\n")
for st in ("no twin", "untested", "twin"):
    print(f"{st}\t{n[st]} posts\t{tot[st]} Telugu words")
