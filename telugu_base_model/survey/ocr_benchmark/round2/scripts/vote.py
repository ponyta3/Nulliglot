"""Three-system word vote (ROVER-style, pivot = system A). B and C are each aligned to A at word level; inside every
non-equal region words are paired by character similarity (halluc.pair).
  * A word kept unless B and C both propose the SAME different word for it -> replaced;
  * a word that B and C both insert at the same gap (same word) -> inserted;
  * an A word that neither B nor C has any counterpart for -> dropped (only with --drop).
Writes pages in the pilot's OCR format so score2.py scores the result like any other system.
Usage: vote.py <A_dir> <B_dir> <C_dir> <out_dir> <benchdir> [--drop]"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from align_util import regions
from halluc import pair
from score import load_hyp
A, B, C, out, bdir = sys.argv[1:6]; drop = "--drop" in sys.argv
bench = json.load(open(f"{bdir}/bench.json")); stats = dict(pages=0, words=0, replaced=0, inserted=0, dropped=0)
def proposals(a, x):
    """For system x against pivot a: sub[i] = x's word paired with a[i] (or None if x has nothing there), ins[g] = words x puts in gap g."""
    sub = {}; ins = {}; seen = [False] * len(a)
    for tag, i1, i2, j1, j2, c in regions(a, x):
        if tag == "eq" and i2 - i1 == j2 - j1:
            for k in range(i2 - i1): sub[i1 + k] = x[j1 + k]; seen[i1 + k] = True
            continue
        if tag == "eq":                       # free regrouping (spacing only): treat as agreement with A
            for i in range(i1, i2): sub[i] = a[i]; seen[i] = True
            continue
        ps, ur, uh = pair(a[i1:i2], x[j1:j2])
        for i, j in ps: sub[i1 + i] = x[j1 + j]; seen[i1 + i] = True
        for i in ur: sub[i1 + i] = None; seen[i1 + i] = True
        pj = {j: i for i, j in ps}
        for j in uh:                          # gap index = position before the next paired A word
            nxt = min([pj[q] for q in pj if q > j], default=i2 - i1) + i1
            ins.setdefault(nxt, []).append(x[j1 + j])
    return sub, ins, seen
for b, m in sorted(bench.items()):
    for p in sorted(m["pages"]):
        fs = [f"{d}/{b}/{p}.json" for d in (A, B, C)]
        if not all(os.path.exists(f) for f in fs): continue
        a, x, y = (load_hyp(f)[0] for f in fs)
        sb, ib, nb = proposals(a, x); sc, ic, nc = proposals(a, y); res = []
        for i, w in enumerate(a):
            gb, gc = ib.get(i, []), ic.get(i, [])
            if gb and gb == gc: res += gb; stats["inserted"] += len(gb)
            if nb[i] and nc[i]:
                pb, pc_ = sb.get(i), sc.get(i)
                if pb is None and pc_ is None:
                    if drop: stats["dropped"] += 1; continue
                elif pb == pc_ and pb != w and pb is not None: res.append(pb); stats["replaced"] += 1; continue
            res.append(w)
        gb, gc = ib.get(len(a), []), ic.get(len(a), [])
        if gb and gb == gc: res += gb; stats["inserted"] += len(gb)
        os.makedirs(f"{out}/{b}", exist_ok=True)
        json.dump([{"words": [[w, -1] for w in res]}], open(f"{out}/{b}/{p}.json", "w"), ensure_ascii=False)
        stats["pages"] += 1; stats["words"] += len(a)
print(out, stats)
