"""Checks of the cross-script duplicate matching (Universal Library vs DLI table).
1) prints random matched pairs per basis with folded keys, 2) recall probe: for a random sample of items NOT flagged as DLI duplicates,
the most similar DLI title among DLI items with the same page count (+-1). Usage: ul_dupcheck.py workdir surveydir"""
import json, sys, os, csv, random, difflib, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ul_translit import ftokens, k2
W, S = sys.argv[1:3]
out = json.load(open(W + "/ul_items.json", encoding="utf8"))
D = {}; BYP = collections.defaultdict(list)
for r in csv.DictReader(open(S + "/pd_book_pool/dli_items_status.tsv", encoding="utf8"), delimiter="\t"):
    k = "".join(k2(x) for x in ftokens(r["title"])); a = "".join(k2(x) for x in ftokens(r["creator"]))
    D[r["identifier"]] = (k, a, r["pages"], r["year"])
    if r["pages"].isdigit(): BYP[int(r["pages"])].append((k, a, r["identifier"]))
random.seed(7)
byb = collections.defaultdict(list)
for o in out:
    if o["dli_dup"]: byb[o["dli_basis"].split(" (0")[0]].append(o)
for b, L in byb.items():
    print("==", b, len(L))
    for o in random.sample(L, min(6, len(L))):
        d = D[o["dli_dup"]]; print("  UL %s | %s | p%s y%s  <->  DLI %s | %s | p%s y%s" % (o["tkey"][:38], "".join(o["atoks"])[:26], o["pages"], o["year_raw"], d[0][:38], d[1][:26], d[2], d[3]))
# agreement of page counts and years inside matched pairs
for b, L in byb.items():
    pp = [(o["pages"], int(D[o["dli_dup"]][2])) for o in L if o["pages"] and D[o["dli_dup"]][2].isdigit()]
    yy = [(o["year_raw"], int(D[o["dli_dup"]][3])) for o in L if o["year_raw"] and D[o["dli_dup"]][3].isdigit()]
    print("%-40s pairs %5d | pages known both %5d, equal +-1: %5d, within 15%%: %5d | year known both %5d, equal: %5d" % (b, len(L), len(pp), sum(abs(a - c) <= 1 for a, c in pp), sum(abs(a - c) <= 0.15 * max(a, c) for a, c in pp), len(yy), sum(a == c for a, c in yy)))
nd = [o for o in out if not o["dli_dup"] and o["pages"] and len(o["tkey"].split("|")[0]) >= 6]
smp = random.sample(nd, 400); hits = []
for o in smp:
    kt = o["tkey"].split("|")[0]; best = (0, None)
    for dp in (-1, 0, 1):
        for k, a, i in BYP.get(o["pages"] + dp, ()):
            r = difflib.SequenceMatcher(None, kt, k).ratio()
            if r > best[0]: best = (r, (k, a, i))
    if best[0] >= 0.55: hits.append((round(best[0], 2), kt, "".join(o["atoks"]), o["pages"], o["year_raw"], best[1]))
print("recall probe: %d of %d sampled non-duplicates have a DLI item with the same page count (+-1) and title similarity >= 0.55" % (len(hits), len(smp)))
for h in sorted(hits, reverse=True)[:25]: print("  ", h)
