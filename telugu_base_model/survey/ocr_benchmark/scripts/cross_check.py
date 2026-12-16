"""Ground-truth noise estimate without looking at images: for every counted error of system A (split-tolerant
error region), did an independent system B read the same letters as A at that place? If two unrelated engines agree
with each other and disagree with Wikisource, the Wikisource text is the likelier one to differ from the scan.
Usage: cross_check.py <benchdir> <ocr_root> <A> <B> [held|seen|all]"""
import json, os, sys, collections
from rapidfuzz.distance import Levenshtein as L
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from score import score_page, load_hyp
from textnorm import toks
bdir, root, A, B = sys.argv[1:5]; which = sys.argv[5] if len(sys.argv) > 5 else "all"
bench = json.load(open(f"{bdir}/bench.json"))
def trim(ops):
    ops = [(o.tag, o.src_start, o.src_end, o.dest_start, o.dest_end) for o in ops]
    while ops and ops[0][0] == "insert": ops.pop(0)
    while ops and ops[-1][0] == "insert": ops.pop()
    return ops
def r2h(ops, n):
    m = [None] * (n + 1)
    for tag, i1, i2, j1, j2 in ops:
        for i in range(i1, i2 + 1):
            v = j1 + (i - i1) if tag == "equal" else (j1 if i == i1 else j2 if i == i2 else None)
            if v is not None and (m[i] is None or tag == "equal"): m[i] = v
    return m
T = collections.Counter(); per = collections.defaultdict(collections.Counter)
for b, mta in bench.items():
    if which == "held" and not mta["held_out"] or which == "seen" and mta["held_out"]: continue
    for p in mta["pages"]:
        fa, fb = f"{root}/{A}/{b}/{p}.json", f"{root}/{B}/{b}/{p}.json"
        if not (os.path.exists(fa) and os.path.exists(fb)): continue
        ref = toks(open(f"{bdir}/{b}/{p}.gt.txt", encoding="utf8").read()); ha, _ = load_hyp(fa); hb, _ = load_hyp(fb)
        oa = trim(L.opcodes(ref, ha)); mb = r2h(trim(L.opcodes(ref, hb)), len(ref))
        _, regions = score_page(ref, ha, True)
        k = 0; ri = 0
        while k < len(oa):
            if oa[k][0] == "equal": k += 1; continue
            k2 = k
            while k2 < len(oa) and oa[k2][0] != "equal": k2 += 1
            i1, j1, i2, j2 = oa[k][1], oa[k][3], oa[k2 - 1][2], oa[k2 - 1][4]
            c = regions[ri][2]; ri += 1; k = k2
            if c == 0: continue
            T["regions"] += 1; T["errors"] += c; per[b]["errors"] += c
            if mb[i1] is None or mb[i2] is None: T["B unaligned"] += c; continue
            sa, sb, sr = "".join(ha[j1:j2]), "".join(hb[mb[i1]:mb[i2]]), "".join(ref[i1:i2])
            if sa == sb and sa: T["B agrees with A against Wikisource"] += c; per[b]["agree"] += c
            elif sb == sr: T["B agrees with Wikisource against A"] += c
            else: T["all three differ"] += c
print(f"A={A} B={B} books={which}")
for k, v in T.items(): print(f"  {k}: {v}" + (f" ({100*v/T['errors']:.1f}% of A's counted word errors)" if k not in ("regions", "errors") else ""))
