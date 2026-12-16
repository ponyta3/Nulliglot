"""Per page, keep the candidate output with the most Telugu letters (no ground truth used): a simple guard against
pages where one line segmentation finds almost nothing. Usage: pick_longest.py <benchdir> <outdir> <cand_dir> [...]"""
import json, os, re, sys, collections
bdir, out, cands = sys.argv[1], sys.argv[2], sys.argv[3:]
bench = json.load(open(f"{bdir}/bench.json")); used = collections.Counter()
for b, m in bench.items():
    for p in m["pages"]:
        best = None
        for c in cands:
            f = f"{c}/{b}/{p}.json"
            if not os.path.exists(f): continue
            j = json.load(open(f)); n = len(re.findall(r"[ఀ-౿]", " ".join(w[0] for l in j for w in l["words"])))
            if best is None or n > best[0] * 1.03: best = (n, c, j)          # later candidates must be clearly longer
        if best:
            os.makedirs(f"{out}/{b}", exist_ok=True); json.dump(best[2], open(f"{out}/{b}/{p}.json", "w"), ensure_ascii=False); used[best[1]] += 1
print(out, dict(used))
