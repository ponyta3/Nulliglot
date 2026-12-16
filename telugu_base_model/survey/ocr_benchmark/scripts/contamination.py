"""Which benchmark/candidate pages were in the HF model's Wikisource training lines? Text-level check:
share of a page's ground-truth 3-word sequences that occur in training lines (all lines / accepted lines).
Usage: contamination.py <hf_train_lines.jsonl.gz> <candidates.json> <wsdir> <out.json>"""
import gzip, json, sys, os, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from textnorm import clean_wiki, toks
src, cf, wsdir, out = sys.argv[1:5]
allsh = set(); accsh = set()
for l in gzip.open(src, "rt", encoding="utf8"):
    sf, pg, acc, text = json.loads(l); t = toks(text)
    for i in range(len(t) - 2):
        h = hash((t[i], t[i + 1], t[i + 2])); allsh.add(h)
        if acc: accsh.add(h)
print("training shingles", len(allsh), len(accsh), flush=True)
C = json.load(open(cf)); meta = C["meta"]; res = {}
el = {n: set(m["eligible"]) for n, m in meta.items()}
for l in open(f"{wsdir}/pages.jsonl", encoding="utf8"):
    j = json.loads(l)
    if j["q"] != 4: continue
    name, pg = j["title"].split(":", 1)[1].rsplit("/", 1)
    if name not in el or not pg.isdigit() or int(pg) not in el[name]: continue
    t = toks(clean_wiki(j["text"])); sh = [hash((t[i], t[i + 1], t[i + 2])) for i in range(len(t) - 2)]
    if not sh: continue
    res.setdefault(name, {})[pg] = [round(sum(h in allsh for h in sh) / len(sh), 3), round(sum(h in accsh for h in sh) / len(sh), 3)]
json.dump(res, open(out, "w"), ensure_ascii=False)
import statistics
for s, order in C["order"].items():
    cl = [n for n in order if statistics.median(v[0] for v in res[n].values()) < 0.05]
    print(s, "books", len(order), "held out (median page overlap < 5%)", len(cl), collections.Counter(meta[n]["genre"] for n in cl))
