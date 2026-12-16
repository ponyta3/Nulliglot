"""Hand-inspection sheets for converter/OCR disagreement sites.
Usage: python -I inspect_sites.py <test_dir> <three.json> <out_dir> <n_sites> [seed]
Samples sites spread over all PDFs (round-robin over documents), crops each site from the 300 dpi page image with a word of
context on both sides, and writes sheets of 8 crops (sheet_NN.png) plus sites.json / a text listing with the converter, HF and IA
readings. The verdicts are entered by hand into verdicts.json: {"<id>": "C" converter wrong | "O" OCR wrong | "B" both | "L" layout
/ segmentation | "S" source typo or same text, spelling variant | "?"}."""
import json, os, sys, random, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
from textcmp import toks
tdir, tf, out, n = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]); seed = int(sys.argv[5]) if len(sys.argv) > 5 else 7
os.makedirs(out, exist_ok=True); K = 300 / 72; random.seed(seed)
d = json.load(open(tf)); by = collections.defaultdict(list)
for s in d["sites"]:
    if s["fam"] in ("unknown",): continue
    by[s["key"]].append(s)
for v in by.values(): random.shuffle(v)
keys = sorted(by); pick = []
while len(pick) < n and any(by.values()):
    for k in keys:
        if by[k] and len(pick) < n: pick.append(by[k].pop())
pages = {}; imgs = {}; listing = []
for idx, s in enumerate(pick):
    k = (s["key"], s["page"])
    if k not in pages:
        pages[k] = json.load(open(f"{tdir}/{s['key']}/p{s['page']:04d}.json")); imgs[k] = Image.open(f"{tdir}/{s['key']}/p{s['page']:04d}.png")
    l = pages[k]["lines"][s["line"]]; wmap = []
    for wi, w in enumerate(l["words"]): wmap += [wi] * len(toks(w["t"]))
    i1, i2 = s["i"]; a = wmap[max(0, min(i1, len(wmap) - 1) - (1 if i1 == i2 else 0))] if wmap else 0; b = wmap[min(len(wmap) - 1, max(i2 - 1, i1))] if wmap else 0
    a2 = max(0, a - 1); b2 = min(len(l["words"]) - 1, b + 1); ws = l["words"][a2:b2 + 1]
    box = [min(w["x0"] for w in ws) * K - 12, l["bbox"][1] * K - 14, max(w["x1"] for w in ws) * K + 12, l["bbox"][3] * K + 14]
    crop = imgs[k].crop([int(v) for v in box]).convert("L")
    # mark the disputed words with a line underneath
    dr = ImageDraw.Draw(crop); xs = [l["words"][j] for j in range(a, b + 1)]
    dr.line([(min(w["x0"] for w in xs) * K - box[0], crop.height - 4), (max(w["x1"] for w in xs) * K - box[0], crop.height - 4)], fill=0, width=3)
    s["id"] = idx; s["crop"] = crop; s["context"] = " ".join(w["t"] for w in ws); s["raw"] = [w["raw"] for w in xs]
    listing.append(s)
for sh in range(0, len(listing), 8):
    part = listing[sh:sh + 8]; W = min(1500, max(c["crop"].width for c in part) + 70); rows = []
    for c in part:
        im = c["crop"]
        if im.width > W - 70: im = im.resize((W - 70, int(im.height * (W - 70) / im.width)))
        rows.append(im)
    H = sum(r.height + 14 for r in rows); sheet = Image.new("L", (W, H), 255); dr = ImageDraw.Draw(sheet); y = 0
    for c, r in zip(part, rows):
        dr.text((6, y + r.height // 2 - 6), str(c["id"]), fill=0); sheet.paste(r, (64, y)); y += r.height + 14
        dr.line([(0, y - 7), (W, y - 7)], fill=180)
    sheet.save(f"{out}/sheet_{sh // 8:02d}.png")
for c in listing: c.pop("crop")
json.dump(listing, open(f"{out}/sites.json", "w"), ensure_ascii=False, indent=1)
with open(f"{out}/listing.txt", "w", encoding="utf8") as f:
    for c in listing:
        f.write(f"{c['id']:3} {c['key']:13} p{c['page']} {c['fam'][:6]:6} conv[{c['conv']}] hf[{c['hf']}] ia[{c['ia']}] {c['ia_state']} | ctx: {c['context']}\n")
print(len(listing), "sites,", (len(listing) + 7) // 8, "sheets ->", out)
