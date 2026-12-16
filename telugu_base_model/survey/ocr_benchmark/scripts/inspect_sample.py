"""Draw a random sample of counted errors (split-tolerant error regions) for one system and cut the scan line for each,
so the mismatch can be judged against the image. Writes <outdir>/sheet_NN.png (numbered line crops) and sample.tsv.
Usage: inspect_sample.py <benchdir> <ocr_system_dir> <outdir> <n> <seed> [one_per_book_first]"""
import json, os, random, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from textnorm import toks
from score import score_page
bdir, sdir, out, n, seed = sys.argv[1:6]; n = int(n); random.seed(int(seed)); os.makedirs(out, exist_ok=True)
bench = json.load(open(f"{bdir}/bench.json")); pool = []
for b, m in sorted(bench.items()):
    for p in sorted(m["pages"]):
        f = f"{sdir}/{b}/{p}.json"
        if not os.path.exists(f): continue
        lines = json.load(open(f)); hyp = []; where = []
        for li, l in enumerate(lines):
            for t in toks(" ".join(w[0] for w in l["words"])): hyp.append(t); where.append(li)
        ref = toks(open(f"{bdir}/{b}/{p}.gt.txt", encoding="utf8").read())
        # recover region positions: rerun the alignment and walk the regions in order
        from rapidfuzz.distance import Levenshtein as L
        ops = [(o.tag, o.src_start, o.src_end, o.dest_start, o.dest_end) for o in L.opcodes(ref, hyp)]
        while ops and ops[0][0] == "insert": ops.pop(0)
        while ops and ops[-1][0] == "insert": ops.pop()
        _, regions = score_page(ref, hyp, True)
        k = 0; ri = 0
        while k < len(ops):
            if ops[k][0] == "equal": k += 1; continue
            k2 = k
            while k2 < len(ops) and ops[k2][0] != "equal": k2 += 1
            i1, j1, i2, j2 = ops[k][1], ops[k][3], ops[k2 - 1][2], ops[k2 - 1][4]
            if ri < len(regions) and regions[ri][2] > 0 and j1 < len(where) and i2 - i1 <= 4 and j2 - j1 <= 4:
                li = where[min(j1, len(where) - 1)]; li2 = where[min(max(j1, j2 - 1), len(where) - 1)]
                ctx = " ".join(ref[max(0, i1 - 2):i1]) + " [" + " ".join(ref[i1:i2]) + "] " + " ".join(ref[i2:i2 + 2])
                pool.append(dict(book=b, page=p, ref=" ".join(ref[i1:i2]), hyp=" ".join(hyp[j1:j2]), ctx=ctx, cost=regions[ri][2],
                                 bbox=[min(lines[li]["bbox"][0], lines[li2]["bbox"][0]), lines[li]["bbox"][1], max(lines[li]["bbox"][2], lines[li2]["bbox"][2]), lines[li2]["bbox"][3]],
                                 hypline=" ".join(w[0] for l in lines[li:li2 + 1] for w in l["words"])))
            ri += 1; k = k2
random.shuffle(pool)
pick = []; seenb = set()
for x in pool:                                   # first one per book, then fill at random
    if x["book"] not in seenb and len(pick) < n: pick.append(x); seenb.add(x["book"])
for x in pool:
    if len(pick) >= n: break
    if x not in pick: pick.append(x)
print("pool of error regions", len(pool), "sampled", len(pick), "books", len({x["book"] for x in pick}))
with open(f"{out}/sample.tsv", "w", encoding="utf8") as o:
    o.write("no\tbook\tyear\tpage\tground_truth\tocr\tcontext_gt\tocr_line\n")
    sheet = []; 
    for i, x in enumerate(pick, 1):
        o.write(f"{i}\t{x['book']}\t{bench[x['book']]['year']}\t{x['page']}\t{x['ref']}\t{x['hyp']}\t{x['ctx']}\t{x['hypline']}\n")
        im = Image.open(f"{bdir}/{x['book']}/{x['page']}.jpg").convert("L"); l, t, r, b = x["bbox"]; pad = 25
        c = im.crop((max(0, l - pad), max(0, t - pad), min(im.width, r + pad), min(im.height, b + pad)))
        c = c.resize((1500, max(20, round(c.height * 1500 / c.width))), Image.LANCZOS)
        lab = Image.new("L", (1600, c.height + 8), 255); lab.paste(c, (100, 4)); ImageDraw.Draw(lab).text((8, c.height // 2 - 5), f"#{i}", fill=0)
        sheet.append(lab)
        if len(sheet) == 8 or i == len(pick):
            H = sum(s.height for s in sheet); S = Image.new("L", (1600, H), 255); y = 0
            for s in sheet: S.paste(s, (0, y)); y += s.height
            S.save(f"{out}/sheet_{(i - 1) // 8 + 1:02d}.png"); sheet = []
