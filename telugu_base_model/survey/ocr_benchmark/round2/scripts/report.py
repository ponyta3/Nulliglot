"""Aggregate scores into markdown tables.
Usage: report.py <bench.json> <scores.json> [--exclude b01,b02] [--overrides genre.json] [--systems a,b,c]"""
import json, sys, collections, statistics, argparse
ap = argparse.ArgumentParser(); ap.add_argument("bench"); ap.add_argument("scores"); ap.add_argument("--exclude", default="")
ap.add_argument("--overrides", default=""); ap.add_argument("--systems", default=""); ap.add_argument("--detail", default="")
a = ap.parse_args()
bench = json.load(open(a.bench)); sc = json.load(open(a.scores)); excl = set(filter(None, a.exclude.split(",")))
ov = json.load(open(a.overrides)) if a.overrides else {}
for b, v in bench.items(): v.update(ov.get(b, {})); v["genre"] = v["genre_auto"]
systems = a.systems.split(",") if a.systems else sorted(sc)
ERA = lambda v: {"1970-89": "1970-89", "1990+": "1990 on"}.get(v["stratum"], v["stratum"])
ERAS = ["pre-1930", "1930s", "1940s", "1950s", "1960s", "1970-89", "1990 on"]
def agg(recs):
    T = collections.Counter()
    for r in recs: T.update(r)
    return T
def fmt(T):
    if not T["n"]: return "–"
    w = 100 * T["err_split"] / T["n"]
    return f"{100*T['err']/T['n']:.1f} / {w:.1f} / {100*T['cd']/T['cn']:.1f}"
def one_in(x): return f"1 in {1/x:.1f}" if x > 0 else "–"
def books(s, pred=lambda v: True):
    out = {}
    for b, v in bench.items():
        if b in excl or not pred(v): continue
        recs = [r for k, r in sc[s].items() if k.split("/")[0] == b]
        if recs: out[b] = agg(recs)
    return out
print(f"Books {len([b for b in bench if b not in excl])}, pages {sum(len(v['pages']) for b, v in bench.items() if b not in excl)}; excluded: {sorted(excl) or 'none'}\n")
print("### Overall (strict WER % / split-tolerant WER % / CER %)\n")
print("| System | Pages | Ref words | Strict WER | Split-tolerant WER | CER | 1 wrong word in N (strict) | 1 in N (split-tolerant) | Tamil-pilot-style real mistakes | 1 in N (Tamil-style) |")
print("|---|---|---|---|---|---|---|---|---|---|")
for s in systems:
    B = books(s); T = agg(B.values())
    if not T["n"]: continue
    np_ = sum(1 for k in sc[s] if k.split("/")[0] not in excl)
    tm = (T["tw"] - T["tok"] - T["tsp"]) / max(1, T["tw"])
    print(f"| {s} | {np_} | {T['n']:,} | {100*T['err']/T['n']:.1f} | {100*T['err_split']/T['n']:.1f} | {100*T['cd']/T['cn']:.1f} | {one_in(T['err']/T['n'])} | {one_in(T['err_split']/T['n'])} | {100*tm:.1f}% | {one_in(tm)} |")
for title, key, keys in (("By print era", ERA, ERAS), ("By genre", lambda v: v["genre"], ["prose", "mixed", "verse", "drama"]),
                         ("By HF-model training exposure", lambda v: "held out" if v["held_out"] else "in HF training set", ["in HF training set", "held out"])):
    print(f"\n### {title} (strict WER % / split-tolerant WER % / CER %; books in brackets)\n")
    cnt = collections.Counter(key(v) for b, v in bench.items() if b not in excl)
    print("| System | " + " | ".join(f"{k} [{cnt[k]}]" for k in keys) + " |"); print("|---|" + "---|" * len(keys))
    for s in systems:
        print(f"| {s} | " + " | ".join(fmt(agg(books(s, lambda v, k=k: key(v) == k).values())) for k in keys) + " |")
print("\n### Per-book spread of split-tolerant WER % (median / best / worst book), and mean of books\n")
print("| System | Books | Median | Best | Worst | Mean | Books at or under 3.3% (1 in 30) |"); print("|---|---|---|---|---|---|---|")
for s in systems:
    B = books(s); v = sorted(100 * T["err_split"] / T["n"] for T in B.values())
    if v: print(f"| {s} | {len(v)} | {statistics.median(v):.1f} | {v[0]:.1f} | {v[-1]:.1f} | {statistics.mean(v):.1f} | {sum(x <= 3.34 for x in v)} |")
print("\n### Median book by era, split-tolerant WER % (best – worst)\n")
print("| System | " + " | ".join(ERAS) + " |"); print("|---|" + "---|" * len(ERAS))
for s in systems:
    row = []
    for k in ERAS:
        v = sorted(100 * T["err_split"] / T["n"] for T in books(s, lambda v, k=k: ERA(v) == k).values())
        row.append(f"{statistics.median(v):.1f} ({v[0]:.1f}–{v[-1]:.1f})" if v else "–")
    print(f"| {s} | " + " | ".join(row) + " |")
if a.detail:
    print(f"\n### Per book, {a.detail}\n\n| Book | Era | Year | Genre | HF exposure | Strict | Split-tolerant | CER |\n|---|---|---|---|---|---|---|---|")
    for b, T in sorted(books(a.detail).items()):
        v = bench[b]; print(f"| {b} | {ERA(v)} | {v['year']} | {v['genre']} | {'held out' if v['held_out'] else 'seen'} | {100*T['err']/T['n']:.1f} | {100*T['err_split']/T['n']:.1f} | {100*T['cd']/T['cn']:.1f} |")
