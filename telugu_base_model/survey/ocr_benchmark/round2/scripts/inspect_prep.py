"""Draw a stratified random sample of counted errors of system A for checking against the page image.
Strata: era x (A and B agree on the word / they disagree). For each sampled error region the line crop of A is saved
on a contact sheet (6 crops per sheet, numbered) and a TSV row gives ground truth, A's reading and B's reading.
Sampling is over error regions that remain after the adjA normalisation (so digit/arasunna/ళ్ళ conventions are
already excluded) and that have a non-empty A side inside one line (so there is something to look at).
Usage: inspect_prep.py <benchdir> <A_dir> <B_dir> <outdir> <per_stratum_agreed> <per_stratum_disagreed> [seed]"""
import collections, json, os, random, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from align_util import regions, hyp_tokens_by_line, load_bench
from score import load_hyp
from score2 import adjA
from textnorm import toks
bdir, A, B, out, na, nd = sys.argv[1:7]; na = int(na); nd = int(nd); random.seed(int(sys.argv[7]) if len(sys.argv) > 7 else 7)
bench = load_bench(bdir); pool = collections.defaultdict(list)
def adj_keep(ts, owner):
    o = []; w = []
    for t, k in zip(ts, owner):
        a = adjA([t])
        if a: o.append(a[0]); w.append(k)
    return o, w
for b, m in sorted(bench.items()):
    for p in sorted(m["pages"]):
        fa, fb = f"{A}/{b}/{p}.json", f"{B}/{b}/{p}.json"
        if not (os.path.exists(fa) and os.path.exists(fb)): continue
        ta, own, data = hyp_tokens_by_line(fa); a_, o_ = adj_keep(ta, own); b_ = adjA(load_hyp(fb)[0])
        ref = adjA(toks(open(f"{bdir}/{b}/{p}.gt.txt", encoding="utf8").read()))
        ag = [0] * len(a_); bmap = {}
        for tag, i1, i2, j1, j2, c in regions(a_, b_):
            for i in range(i1, i2): ag[i] = tag == "eq"; bmap[i] = (j1, j2)
        for tag, i1, i2, j1, j2, c in regions(ref, a_):
            if tag == "eq" or j2 == j1 or i2 == i1 or j2 - j1 > 4 or i2 - i1 > 4: continue
            if len(set(o_[j1:j2])) != 1: continue
            agreed = all(ag[j1:j2]); bj = [bmap.get(j) for j in range(j1, j2) if bmap.get(j)]
            btxt = " ".join(b_[min(x[0] for x in bj):max(x[1] for x in bj)]) if bj else ""
            ctx = " ".join(ref[max(0, i1 - 3):i1]) + " [[" + " ".join(ref[i1:i2]) + "]] " + " ".join(ref[i2:i2 + 3])
            pool[(m["stratum"], agreed)].append(dict(book=b, page=p, year=m["year"], era=m["stratum"], held=m["held_out"], agreed=agreed, gt=" ".join(ref[i1:i2]),
                                                   a=" ".join(a_[j1:j2]), b=btxt if not agreed else "(same as A)", ctx=ctx, bbox=data[o_[j1]]["bbox"], a_line=" ".join(w[0] for w in data[o_[j1]]["words"])))
sample = []
for (era, agreed), items in sorted(pool.items()):
    random.shuffle(items); k = na if agreed else nd; seen = set(); n = 0
    for it in items:
        if it["book"] in seen and len(items) > 3 * k: continue          # spread over books
        seen.add(it["book"]); sample.append(it); n += 1
        if n >= k: break
print({f"{k[0]}/{'agreed' if k[1] else 'disagreed'}": len(v) for k, v in sorted(pool.items())})
os.makedirs(out, exist_ok=True); random.shuffle(sample)
with open(f"{out}/sample.tsv", "w", encoding="utf8") as f:
    f.write("no\tbook\tyear\tera\theld_out\tpage\tA_and_B_agree\tground_truth\tA\tB\tgt_context\tA_line\n")
    for i, s in enumerate(sample, 1):
        f.write("\t".join(str(x) for x in (i, s["book"], s["year"], s["era"], s["held"], s["page"], s["agreed"], s["gt"], s["a"], s["b"], s["ctx"], s["a_line"])) + "\n")
W = 2200
for k in range(0, len(sample), 4):
    crops = []
    for i, s in enumerate(sample[k:k + 4], k + 1):
        im = Image.open(next(f"{bdir}/{s['book']}/{s['page']}.{e}" for e in ("png", "jpg") if os.path.exists(f"{bdir}/{s['book']}/{s['page']}.{e}"))).convert("L")
        l, t, r, bt = s["bbox"]; h = bt - t; c = im.crop((max(0, l - 20), max(0, t - h // 3), min(im.size[0], r + 20), min(im.size[1], bt + h // 3)))
        sc = min(W / c.size[0], 230 / c.size[1]); c = c.resize((max(1, round(c.size[0] * sc)), max(1, round(c.size[1] * sc))), Image.LANCZOS)
        crops.append((i, c))
    sheet = Image.new("L", (W + 80, sum(c.size[1] + 24 for _, c in crops) + 10), 255); d = ImageDraw.Draw(sheet); y = 6
    for i, c in crops:
        d.text((6, y + 4), str(i), fill=0, font_size=40); sheet.paste(c, (80, y)); y += c.size[1] + 24
    sheet.save(f"{out}/sheet_{k//4+1:02d}.png")
print("sampled", len(sample), "sheets", (len(sample) + 3) // 4)
