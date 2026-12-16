"""Pick hand-check and genre/size samples (fixed seed). Usage: pick_samples.py datadir"""
import json, sys, random, collections
d = sys.argv[1]; random.seed(20261129)
I = json.load(open(d + "/items1.json", encoding="utf8"))
S = collections.defaultdict(list)
pdc = [o for o in I if o["status"] == "PD-confident" and o["has_txt"]]; pdp = [o for o in I if o["status"] == "PD-probable" and o["has_txt"]]
for o in random.sample(pdc, 30): S[o["id"]].append("check-confident")
for o in random.sample(pdp, 30): S[o["id"]].append("check-probable")
noc = [o for o in I if o["status"] == "no-creator" and o["year"] and o["year"] <= 1965 and o["has_txt"]]
for o in random.sample(noc, 40): S[o["id"]].append("nocreator")
Q = dict(unclassified=40, verse=28, prose2=22, **{"transl-title": 16, "transl-role": 14, "latin-title": 4}, drama=14, prose=18, charitra=20, reference=8)
pd = [o for o in I if o["status"].startswith("PD") and o["has_txt"] and o["kclass"] != "periodical"]
for k, n in Q.items():
    pool = [o for o in pd if o["kclass"] == k]
    for o in random.sample(pool, min(n, len(pool))): S[o["id"]].append("genre")
json.dump(S, open(d + "/sample_ids.json", "w"), indent=0)
print(len(S), collections.Counter(t for v in S.values() for t in v))
