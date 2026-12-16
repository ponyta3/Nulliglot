"""Reference-free checks of the converted text of the test pages (and of other text for comparison).
Usage: python -I validity_stats.py <test_dir> <wordlist.json> <out.json> [--split dev|test|all] [--suffix ocr|ia]
Per source and font family:
  ill-formed share  = Telugu tokens with an illegal sequence (legacy2uni.validity.problems), by kind
  in-list type share = distinct converted word types (>=2 letters) that occur in the validated-Wikisource word list
  in-list token share = same, by running words
The same two word-list statistics are computed for (a) validated Wikisource pages held out of the list (clean Unicode,
older literary genre), (b) the line-OCR output and (c) Internet Archive OCR text of the same pages."""
import json, os, sys, glob, collections, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from textcmp import toks, TE, PUA
from legacy2uni.validity import problems
tdir, wlf, outf = sys.argv[1:4]; split = sys.argv[sys.argv.index("--split") + 1] if "--split" in sys.argv else "all"
wl = json.load(open(wlf)); WORDS = wl["words"]
def inlist(tokens):
    tokens = [t for t in tokens if TE.search(t) and len(t) >= 2]; types = set(tokens)
    return dict(tokens=len(tokens), types=len(types), tok_in=sum(1 for t in tokens if t in WORDS) / max(1, len(tokens)),
                type_in=sum(1 for t in types if t in WORDS) / max(1, len(types)))
def wellformed(raw_tokens):
    c = collections.Counter(); bad = 0; n = 0
    for t in raw_tokens:
        if not (TE.search(t) or PUA.search(t)): continue
        n += 1; p = problems(t)
        if p: bad += 1; c.update(set(p))
    return dict(tokens=n, bad=bad, bad_share=bad / max(1, n), kinds=dict(c))
ts = json.load(open(f"{tdir}/testset.json")); G = collections.defaultdict(lambda: dict(conv=[], conv_raw=[], ocr=[], ocr_raw=[], ia=[], ia_raw=[]))
for key, m in sorted(ts.items()):
    pages = m["pages"]
    if len(pages) < 3: continue
    if split == "dev": pages = pages[0::2]
    elif split == "test": pages = pages[1::2]
    for p in pages:
        pg = json.load(open(f"{tdir}/{key}/p{p:04d}.json"))
        for l in pg["lines"]:
            if l["fam"] in ("latin", "uni"): continue
            for g in (("src", m["source"]), ("fam", l["fam"]), ("key", key)):
                G[g]["conv"] += toks(l["text"]); G[g]["conv_raw"] += l["text"].split()
        for suf, name in (("ocr.json", "ocr"), ("ia.txt", "ia")):
            f = f"{tdir}/{key}/p{p:04d}.{suf}"
            if not os.path.exists(f): continue
            txt = " ".join(o["text"] for o in json.load(open(f))) if suf.endswith("json") else open(f, encoding="utf8").read()
            for g in (("src", m["source"]), ("key", key)): G[g][name] += toks(txt); G[g][name + "_raw"] += txt.split()
res = {}
for g, d in sorted(G.items()):
    r = dict(conv_wf=wellformed(d["conv_raw"]), conv_list=inlist(d["conv"]))
    if d["ocr"]: r["ocr_wf"] = wellformed(d["ocr_raw"]); r["ocr_list"] = inlist(d["ocr"])
    if d["ia"]: r["ia_wf"] = wellformed(d["ia_raw"]); r["ia_list"] = inlist(d["ia"])
    res["|".join(g)] = r
held = [t for pg in wl["held"] for t in pg]
res["ref|wikisource validated (held out)"] = dict(conv_wf=wellformed(held), conv_list=inlist(held))
json.dump(res, open(outf, "w"), ensure_ascii=False, indent=1)
print(f"{'group':44} {'tel tok':>7} {'ill-formed%':>11} {'type in list%':>13} {'tok in list%':>12} | OCR ill% type% | IA ill% type%")
for k, r in res.items():
    if k.startswith("key"): continue
    a = r["conv_wf"]; b = r["conv_list"]; x = f"{k[:44]:44} {a['tokens']:7} {100*a['bad_share']:11.2f} {100*b['type_in']:13.1f} {100*b['tok_in']:12.1f}"
    for n in ("ocr", "ia"):
        x += f" | {100*r[n+'_wf']['bad_share']:6.2f} {100*r[n+'_list']['type_in']:5.1f}" if n + "_wf" in r else " |      -     -"
    print(x)
    if a["kinds"]: print("      kinds:", dict(sorted(a["kinds"].items(), key=lambda kv: -kv[1])[:6]))
