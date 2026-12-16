"""Tables from score2.py output (raw / adjA / adjB views). Same aggregation as the pilot's report.py: errors and
reference words are summed over pages (micro-average).
Usage: report2.py <bench.json> <scores.json> [more.json ...] [--pages list.txt] [--systems a,b] [--overrides genre.json]"""
import argparse, collections, json, statistics
ap = argparse.ArgumentParser(); ap.add_argument("bench"); ap.add_argument("scores", nargs="+"); ap.add_argument("--pages", default="")
ap.add_argument("--systems", default=""); ap.add_argument("--overrides", default="")
a = ap.parse_args()
bench = json.load(open(a.bench)); sc = {}
for f in a.scores: sc.update(json.load(open(f)))
ov = json.load(open(a.overrides)) if a.overrides else {}
for b, v in bench.items(): v.update(ov.get(b, {})); v["genre"] = v["genre_auto"]
keep = set(l.strip() for l in open(a.pages) if l.strip()) if a.pages else None
systems = a.systems.split(",") if a.systems else list(sc)
ERAS = ["pre-1930", "1930s", "1940s", "1950s", "1960s", "1970-89", "1990+"]
def agg(s, view, pred=lambda v: True):
    T = collections.Counter(); n = 0
    for k, r in sc[s].items():
        if keep and k not in keep: continue
        if pred(bench[k.split("/")[0]]): T.update(r[view]); n += 1
    T["pages"] = n; return T
def w(T, key="err_split"): return f"{100*T[key]/T['n']:.1f}" if T["n"] else "–"
def c(T): return f"{100*T['cd']/T['cn']:.1f}" if T["cn"] else "–"
def one_in(T): return f"1 in {T['n']/T['err_split']:.1f}" if T["err_split"] else "–"
print(f"Pages considered: {'all scored pages' if not keep else str(len(keep)) + ' (fixed subset)'}\n")
print("### Overall\n\n| System | Pages | Ref words | Strict WER raw | Split-tolerant WER raw | CER raw | Strict WER adjA | Split-tolerant WER adjA | CER adjA | Split-tolerant WER adjB | 1 wrong word in N (split, raw) | (split, adjA) |")
print("|---|---|---|---|---|---|---|---|---|---|---|---|")
for s in systems:
    R, A, B = agg(s, "raw"), agg(s, "adjA"), agg(s, "adjB")
    print(f"| {s} | {R['pages']} | {R['n']:,} | {w(R,'err')} | {w(R)} | {c(R)} | {w(A,'err')} | {w(A)} | {c(A)} | {w(B)} | {one_in(R)} | {one_in(A)} |")
for title, key, keys in (("By print era", lambda v: v["stratum"], ERAS), ("By genre", lambda v: v["genre"], ["prose", "mixed", "verse", "drama"]),
                         ("By HF-line-model training exposure", lambda v: "held out" if v["held_out"] else "in HF training set", ["in HF training set", "held out"])):
    cnt = collections.Counter(key(v) for v in bench.values())
    print(f"\n### {title}: split-tolerant WER % raw / adjA, and CER % raw (books in brackets)\n")
    print("| System | " + " | ".join(f"{k} [{cnt[k]}]" for k in keys) + " |"); print("|---|" + "---|" * len(keys))
    for s in systems:
        row = []
        for k in keys:
            R, A = agg(s, "raw", lambda v, k=k: key(v) == k), agg(s, "adjA", lambda v, k=k: key(v) == k)
            row.append(f"{w(R)} / {w(A)} ; {c(R)}" if R["n"] else "–")
        print(f"| {s} | " + " | ".join(row) + " |")
print("\n### Held-out books only, by era: split-tolerant WER % raw / adjA\n")
print("| System | " + " | ".join(ERAS) + " | ALL held-out |"); print("|---|" + "---|" * (len(ERAS) + 1))
for s in systems:
    row = []
    for k in ERAS + [None]:
        pr = (lambda v, k=k: v["held_out"] and (k is None or v["stratum"] == k))
        R, A = agg(s, "raw", pr), agg(s, "adjA", pr); row.append(f"{w(R)} / {w(A)}" if R["n"] else "–")
    print(f"| {s} | " + " | ".join(row) + " |")
print("\n### Per-book spread, split-tolerant WER % adjA: median book / best / worst; books at or under 3.3 % and 5 %\n")
print("| System | Books | Median | Best | Worst | ≤3.3% | ≤5% | Median by era (" + ", ".join(ERAS) + ") |"); print("|---|---|---|---|---|---|---|---|")
for s in systems:
    per = collections.defaultdict(collections.Counter)
    for k, r in sc[s].items():
        if keep and k not in keep: continue
        per[k.split("/")[0]].update(r["adjA"])
    v = sorted(100 * T["err_split"] / T["n"] for T in per.values() if T["n"])
    if not v: continue
    med = []
    for e in ERAS:
        x = [100 * T["err_split"] / T["n"] for b, T in per.items() if bench[b]["stratum"] == e and T["n"]]
        med.append(f"{statistics.median(x):.1f}" if x else "–")
    print(f"| {s} | {len(v)} | {statistics.median(v):.1f} | {v[0]:.1f} | {v[-1]:.1f} | {sum(x <= 3.34 for x in v)} | {sum(x <= 5 for x in v)} | {' / '.join(med)} |")
