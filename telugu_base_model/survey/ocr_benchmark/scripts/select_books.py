"""Choose candidate benchmark books (stratified by print decade and genre) and their eligible validated pages.
Usage: select_books.py <wsdir> <out_candidates.json>"""
import json, re, sys, os, random, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from textnorm import clean_wiki, toks, TE, BAD_PAGE
d, out = sys.argv[1:3]
rows = [l.rstrip("\n").split("\t") for l in open(f"{d}/index_survey.tsv", encoding="utf8")][1:]
meta = {r[0]: dict(year=int(r[1]), year_raw=r[2], title=r[5], author=r[6], q3=int(r[10]), q4=int(r[11]),
                   poem=float(r[12] or 0)) for r in rows if int(r[11]) >= 20 and r[0].lower().endswith(".pdf") and int(r[1])}
pages = collections.defaultdict(dict)
for l in open(f"{d}/pages.jsonl", encoding="utf8"):
    j = json.loads(l)
    if j["q"] != 4: continue
    name, pg = j["title"].split(":", 1)[1].rsplit("/", 1)
    if name in meta and pg.isdigit(): pages[name][int(pg)] = j["text"]
def stratum(y):
    return "pre-1930" if y < 1930 else f"{y//10*10}s" if y < 1970 else "1970-89" if y < 1990 else "1990+"
cands = collections.defaultdict(list)
for name, m in meta.items():
    ps = sorted(pages[name]); lo, hi = ps[0], ps[-1]; elig = []
    for p in ps:
        raw = pages[name][p]
        if BAD_PAGE.search(raw): continue
        if p < lo + 0.06 * (hi - lo) + 4 or p > hi - 0.04 * (hi - lo) - 2: continue        # front and back matter
        tk = toks(clean_wiki(raw)); te = [w for w in tk if TE.search(w)]
        if len(te) < 80 or len(te) < 0.85 * len(tk): continue                              # short, or lists/numbers/Latin
        elig.append(p)
    if len(elig) < 15: continue
    body = " ".join(pages[name][p] for p in elig)
    poem_pages = sum("<poem" in pages[name][p].lower() for p in elig) / len(elig)
    drama = bool(re.search(r"నాటక|నాటిక|ప్రహసన|రూపక", m["title"] + name)) or len(re.findall(r"\{\{\s*(dialogue|playscript)", body, flags=re.I)) > len(elig)
    # verse by line shape as well: share of short lines inside <poem>
    pw = sum(len(toks(x)) for x in re.findall(r"<poem[^>]*>(.*?)</poem>", body, flags=re.S | re.I)); tw = len(toks(clean_wiki(body)))
    share = pw / max(1, tw)
    genre = "drama" if drama else "verse" if share > 0.6 else "prose" if share < 0.12 else "mixed"
    m.update(genre=genre, poem_word_share=round(share, 2), eligible=elig, stratum=stratum(m["year"]))
    fy = re.findall(r"(?<!\d)(1[89]\d\d|20[0-2]\d)(?!\d)", re.sub(r"^2015[._ ]\d{5,6}", "", name))   # drop the DLI barcode prefix
    m["year_flag"] = "" if not fy or any(abs(int(y) - m["year"]) <= 3 for y in fy) else "filename year " + ",".join(fy)
    cands[m["stratum"]].append(name)
random.seed(795)
order = {}
for s, names in sorted(cands.items()):
    names.sort(); random.shuffle(names)
    seen = set(); o = []
    for n in names:                       # one book per author first, repeats of an author at the end
        a = meta[n]["author"].strip()
        if a and a in seen: continue
        seen.add(a); o.append(n)
    o += [n for n in names if n not in o]
    order[s] = o
    print(s, len(names), collections.Counter(meta[n]["genre"] for n in names))
json.dump({"order": order, "meta": {n: meta[n] for o in order.values() for n in o}}, open(out, "w"), ensure_ascii=False, indent=0)
