"""Agreement between font-converted text and the line OCR, line by line.
Usage: python -I compare.py <test_dir> <out.json> [--split dev|test|all] [--ocr suffix]
dev = 1st and 3rd test page of every PDF (used while repairing tables), test = 2nd and 4th (held out for the reported numbers).
Counts only words that contain Telugu (or an unmapped glyph) on the converter side or on the OCR side.
A disagreement region costs region_cost() words (a word split/joined differently is free)."""
import json, os, sys, glob, collections, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from textcmp import toks, regions, TE, PUA
K = 300 / 72

def load_pairs(tdir, key, p, suffix="ocr"):
    """Pair every converted line with the OCR line whose box overlaps it best. Returns [(line dict, ocr text or None)]."""
    pg = json.load(open(f"{tdir}/{key}/p{p:04d}.json")); f = f"{tdir}/{key}/p{p:04d}.{suffix}.json"
    oc = json.load(open(f)) if os.path.exists(f) else []
    out = []; used = set()
    for l in pg["lines"]:
        b = [v * K for v in l["bbox"]]; best = None; bo = 0
        for j, o in enumerate(oc):
            ob = o["box"]; ix = min(b[2], ob[2]) - max(b[0], ob[0]); iy = min(b[3], ob[3]) - max(b[1], ob[1])
            if ix <= 0 or iy <= 0: continue
            iou = ix * iy / ((b[2] - b[0]) * (b[3] - b[1]) + (ob[2] - ob[0]) * (ob[3] - ob[1]) - ix * iy)
            if iou > bo: bo, best = iou, j
        out.append((l, oc[best]["text"] if best is not None and bo > 0.55 and best not in used else None))
        if best is not None and bo > 0.55: used.add(best)
    return pg, out

def main():
    tdir, outf = sys.argv[1:3]; split = sys.argv[sys.argv.index("--split") + 1] if "--split" in sys.argv else "all"
    suffix = sys.argv[sys.argv.index("--ocr") + 1] if "--ocr" in sys.argv else "ocr"
    ts = json.load(open(f"{tdir}/testset.json")); res = {}; sites = []
    for key, m in sorted(ts.items()):
        pages = m["pages"]
        if len(pages) < 3: continue
        if split == "dev": pages = pages[0::2]
        elif split == "test": pages = pages[1::2]
        R = collections.defaultdict(collections.Counter)
        for p in pages:
            if not os.path.exists(f"{tdir}/{key}/p{p:04d}.{suffix}.json"): continue
            pg, pairs = load_pairs(tdir, key, p, suffix)
            for li, (l, ot) in enumerate(pairs):
                fam = l["fam"]
                if fam in ("latin", "uni"): continue
                ct = toks(l["text"]); nt = sum(1 for t in ct if TE.search(t) or PUA.search(t))
                if not nt: continue
                if ot is None: R[fam]["lines_no_ocr"] += 1; R[fam]["words_no_ocr"] += nt; continue
                o = toks(ot); R[fam]["lines"] += 1; R[fam]["words"] += nt
                R[fam]["unmapped_words"] += sum(1 for t in ct if PUA.search(t))
                agree_line = True
                for i1, i2, j1, j2, c in regions(ct, o):
                    a, b = ct[i1:i2], o[j1:j2]
                    if not any(TE.search(t) or PUA.search(t) for t in a + b): continue
                    if c == 0: R[fam]["split_only"] += 1; continue
                    R[fam]["dis"] += c; agree_line = False
                    sites.append(dict(key=key, page=p, line=li, fam=fam, conv=" ".join(a), ocr=" ".join(b), cost=c, wi=[i1, i2]))
                R[fam]["lines_agree"] += agree_line; R[fam]["words_in_agree_lines"] += nt if agree_line else 0
        res[key] = {f: dict(c) for f, c in R.items()}
    json.dump(dict(split=split, res=res, sites=sites), open(outf, "w"), ensure_ascii=False)
    tot = collections.defaultdict(collections.Counter)
    print(f"{'key':14} {'family':15} {'words':>6} {'disagree':>8} {'rate%':>6} {'unmapped%':>9} {'agree-line word cover%':>12}")
    for key, fams in res.items():
        for f, c in sorted(fams.items()):
            w = c.get("words", 0)
            if not w: continue
            tot[f].update(c); src = ts[key]["source"]; tot["src:" + src + "|" + f].update(c)
            print(f"{key:14} {f:15} {w:6} {c.get('dis',0):8} {100*c.get('dis',0)/w:6.2f} {100*c.get('unmapped_words',0)/w:9.2f} {100*c.get('words_in_agree_lines',0)/w:12.1f}")
    for f, c in sorted(tot.items()):
        w = c["words"]; print(f"{'TOTAL':14} {f[:38]:38} words {w:6} dis {c['dis']:5} rate {100*c['dis']/max(1,w):6.2f}%  unmapped {100*c['unmapped_words']/max(1,w):5.2f}%  agree-line cover {100*c['words_in_agree_lines']/max(1,w):5.1f}%  lines w/o OCR {c['lines_no_ocr']}")

if __name__ == "__main__": main()
