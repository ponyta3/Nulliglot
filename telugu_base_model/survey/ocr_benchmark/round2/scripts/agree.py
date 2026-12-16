"""Precision / coverage of (a) word-level agreement between two independent OCR systems and (b) the line model's own
confidence. System A is the text that would be kept (the HF line model, which has lines and confidences); B only votes.

Definitions (per view: raw, or adjA = digits / arasunna / ళ్ళ normalised on all three texts):
  judged word   = an A word inside the span aligned to the ground truth (A's free leading/trailing words - running
                  headers, page numbers - cannot be judged and are left out of both numerator and denominator).
  wrong word    = judged A word inside a split-tolerant error region against the ground truth (align_util.word_status).
                  This is a precision error rate: wrong kept words / kept words. Words A missed entirely are reported
                  separately as "reference recall".
  agreed word   = A word inside an equal (or free-regrouping) region of the A-vs-B word alignment.
Outputs: word-level agreed/disagreed error; line-level filters (keep a line when >= tau of its words are agreed);
confidence sweeps (keep the most confident lines first) by era; page-level sweep.
Usage: agree.py <benchdir> <A_dir> <B_dir> <out.json> [--pages list]"""
import collections, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from align_util import regions, word_status, hyp_tokens_by_line, load_bench
from score import load_hyp
from score2 import adjA
from textnorm import toks
bdir, A, B, outf = sys.argv[1:5]
pages = None
for x in sys.argv[5:]:
    if x.startswith("--pages="): pages = set(l.strip() for l in open(x[8:]) if l.strip())
bench = load_bench(bdir)
ERAS = ["pre-1930", "1930s", "1940s", "1950s", "1960s", "1970-89", "1990+"]
def adj_keep(ts, owner):
    """adjA on tokens, keeping the owner of each surviving token."""
    o = []; w = []
    for t, k in zip(ts, owner):
        a = adjA([t])
        if a: o.append(a[0]); w.append(k)
    return o, w
LINES = {"raw": [], "adjA": []}       # one record per A line
WORDS = {"raw": collections.defaultdict(collections.Counter), "adjA": collections.defaultdict(collections.Counter)}
PAGES = {"raw": [], "adjA": []}
for b, m in sorted(bench.items()):
    era = m["stratum"]
    for p in sorted(m["pages"]):
        fa, fb = f"{A}/{b}/{p}.json", f"{B}/{b}/{p}.json"
        if not (os.path.exists(fa) and os.path.exists(fb)) or (pages and f"{b}/{p}" not in pages): continue
        ta, own, data = hyp_tokens_by_line(fa); tb = load_hyp(fb)[0]; ref = toks(open(f"{bdir}/{b}/{p}.gt.txt", encoding="utf8").read())
        for view in ("raw", "adjA"):
            if view == "adjA": a_, o_ = adj_keep(ta, own); b_ = adjA(tb); r_ = adjA(ref)
            else: a_, o_, b_, r_ = ta, own, tb, ref
            rs, hs = word_status(r_, a_)                    # correctness of A words
            ag = [0] * len(a_)
            for tag, i1, i2, j1, j2, c in regions(a_, b_):
                if tag == "eq":
                    for i in range(i1, i2): ag[i] = 1
            W = WORDS[view][era]; per = collections.defaultdict(lambda: [0, 0, 0, 0])   # line -> judged, wrong, agreed, agreed&wrong
            for k, (h, g) in enumerate(zip(hs, ag)):
                if h < 0: W["free"] += 1; W["free_agreed"] += g; continue
                W["judged"] += 1; W["wrong"] += 1 - h; W["agreed"] += g; W["agreed_wrong"] += g * (1 - h)
                x = per[o_[k]]; x[0] += 1; x[1] += 1 - h; x[2] += g; x[3] += g * (1 - h)
            W["ref"] += len(r_); W["ref_ok"] += sum(rs)
            pj = pw = pa = 0
            for li, (j, w, g, gw) in per.items():
                cf = data[li].get("conf") or {}
                LINES[view].append({"era": era, "book": b, "page": p, "line": li, "n": j, "wrong": w, "agreed": g, "agreed_wrong": gw, "held": m["held_out"],
                                    **{k: cf.get(k) for k in ("attn", "ctc", "margin", "agree", "fmin", "fmean")}})
                pj += j; pw += w; pa += g
            PAGES[view].append({"era": era, "book": b, "page": p, "n": pj, "wrong": pw, "agreed": pa, "ref": len(r_), "ref_ok": sum(rs)})
json.dump({"lines": LINES, "pages": PAGES, "words": {v: {e: dict(c) for e, c in d.items()} for v, d in WORDS.items()}}, open(outf, "w"))
pc = lambda a, b: f"{100*a/b:.1f}" if b else "–"
def tot(d):
    T = collections.Counter()
    for c in d.values(): T.update(c)
    return T
for view in ("raw", "adjA"):
    print(f"\n## View: {view}\n\n### Word-level agreement between the two systems (kept text = system A)\n")
    print("| Era | Judged A words | A error % (all) | Agreed share % | Error % on agreed words | Error % on disagreed words | Share of all A errors that sit in agreed words % | Reference words recovered by agreed-and-correct words % |")
    print("|---|---|---|---|---|---|---|---|")
    for era in ERAS + ["ALL"]:
        W = tot(WORDS[view]) if era == "ALL" else WORDS[view].get(era, collections.Counter())
        if not W["judged"]: continue
        dis = W["judged"] - W["agreed"]; dw = W["wrong"] - W["agreed_wrong"]
        print(f"| {era} | {W['judged']:,} | {pc(W['wrong'], W['judged'])} | {pc(W['agreed'], W['judged'])} | {pc(W['agreed_wrong'], W['agreed'])} | {pc(dw, dis)} | {pc(W['agreed_wrong'], W['wrong'])} | {pc(W['agreed'] - W['agreed_wrong'], W['ref'])} |")
    L_ = [l for l in LINES[view] if l["n"]]
    print("\n### Line-level filter on agreement: keep a line when at least tau of its words are agreed (kept words % of judged words / error % of kept words)\n")
    taus = [1.0, 0.9, 0.8, 0.0]
    print("| Era | " + " | ".join(f"tau={t}" if t else "all lines" for t in taus) + " |"); print("|---|" + "---|" * len(taus))
    for era in ERAS + ["ALL"]:
        ls = [l for l in L_ if era == "ALL" or l["era"] == era]; N = sum(l["n"] for l in ls)
        if not N: continue
        row = []
        for t in taus:
            k = [l for l in ls if l["agreed"] >= t * l["n"]]; n = sum(l["n"] for l in k)
            row.append(f"{pc(n, N)} / {pc(sum(l['wrong'] for l in k), n)}")
        print(f"| {era} | " + " | ".join(row) + " |")
    def sweep(ls, key, covs=(0.3, 0.5, 0.7, 0.9, 1.0), targets=(3.3, 5.0)):
        ls = sorted(ls, key=key, reverse=True); N = sum(l["n"] for l in ls); out = []; n = w = 0; ci = 0; best = {t: 0.0 for t in targets}
        for l in ls:
            n += l["n"]; w += l["wrong"]
            for t in targets:
                if n >= 0.05 * N and 100 * w / n <= t: best[t] = n / N
            while ci < len(covs) and n >= covs[ci] * N - 1e-9: out.append(100 * w / n); ci += 1
        return out, best
    metrics = [("attn (decoder log-prob per akshara)", lambda l: l["attn"] if l["attn"] is not None else -9),
               ("ctc (CTC log-prob per akshara)", lambda l: l["ctc"] if l["ctc"] is not None else -99),
               ("fmin (weakest CTC frame)", lambda l: l["fmin"] if l["fmin"] is not None else 0),
               ("agreement share with system B", lambda l: l["agreed"] / l["n"]),
               ("combined: agreement share, then attn", lambda l: (round(l["agreed"] / l["n"], 2), l["attn"] if l["attn"] is not None else -9)),
               ("oracle (true line error, for reference)", lambda l: -l["wrong"] / l["n"])]
    if not any(l["attn"] is not None for l in L_): metrics = [m_ for m_ in metrics if "attn" not in m_[0] and "ctc (" not in m_[0]]
    for name, key in metrics:
        print(f"\n### Confidence filter: lines ranked by {name}; error % of the kept words at 30 / 50 / 70 / 90 / 100 % of words kept; largest share of words that can be kept at <= 3.3 % and <= 5 % error\n")
        print("| Era | 30% | 50% | 70% | 90% | 100% | max kept at ≤3.3% | max kept at ≤5% |"); print("|---|---|---|---|---|---|---|---|")
        for era in ERAS + ["ALL", "held-out books"]:
            ls = [l for l in L_ if era == "ALL" or l["era"] == era or (era == "held-out books" and l["held"])]
            if not ls: continue
            o, best = sweep(ls, key)
            print(f"| {era} | " + " | ".join(f"{x:.1f}" for x in o) + f" | {100*best[3.3]:.0f}% | {100*best[5.0]:.0f}% |")
    print("\n### Page-level filter: pages ranked by agreement share with system B; error % of kept words at 30 / 50 / 70 / 100 % of pages\n")
    print("| Era | pages | 30% | 50% | 70% | 100% |"); print("|---|---|---|---|---|---|")
    for era in ERAS + ["ALL"]:
        ps = sorted([q for q in PAGES[view] if (era == "ALL" or q["era"] == era) and q["n"]], key=lambda q: q["agreed"] / q["n"], reverse=True)
        if not ps: continue
        row = []
        for c in (0.3, 0.5, 0.7, 1.0):
            k = ps[:max(1, round(c * len(ps)))]; row.append(pc(sum(q["wrong"] for q in k), sum(q["n"] for q in k)))
        print(f"| {era} | {len(ps)} | " + " | ".join(row) + " |")
