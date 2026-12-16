"""EasyOCR (Apache-2.0), Telugu model 'te'. Two modes:
  page : EasyOCR's own CRAFT detection on the full page; boxes grouped into lines by vertical overlap.
  lines: the same Tesseract line boxes as the HF model; EasyOCR detects+reads inside each line crop.
Usage: run_easyocr.py <benchdir> <tess_lines_dir> <outdir> <model_dir> <page|lines> [maxwidth]"""
import json, os, sys, time
import numpy as np
from PIL import Image
import easyocr
bdir, ldir, out, mdir, mode = sys.argv[1:6]; maxw = int(sys.argv[6]) if len(sys.argv) > 6 else 0
rd = easyocr.Reader(["te"], gpu=True, model_storage_directory=mdir, verbose=False)
bench = json.load(open(f"{bdir}/bench.json")); t0 = time.time()
def group(res):
    """res: list of (box4pts, text, conf) -> lines (top-to-bottom, left-to-right)."""
    it = sorted(((min(p[1] for p in b), max(p[1] for p in b), min(p[0] for p in b), t, c) for b, t, c in res), key=lambda x: (x[0] + x[1]) / 2)
    lines = []
    for top, bot, left, t, c in it:
        cy = (top + bot) / 2
        if lines and lines[-1]["top"] <= cy <= lines[-1]["bot"]: lines[-1]["it"].append((left, t, c)); 
        else: lines.append({"top": top, "bot": bot, "it": [(left, t, c)]})
    return [[[w, float(c)] for left, t, c in sorted(l["it"]) for w in t.split()] for l in lines]
for b, m in sorted(bench.items()):
    for p in sorted(m["pages"]):
        dst = f"{out}/{b}/{p}.json"
        if os.path.exists(dst): continue
        im = Image.open(next(f"{bdir}/{b}/{p}.{e}" for e in ("png", "jpg") if os.path.exists(f"{bdir}/{b}/{p}.{e}"))).convert("L")
        res = []
        if mode == "page":
            if maxw and im.width > maxw: im = im.resize((maxw, round(im.height * maxw / im.width)), Image.LANCZOS)
            res = [{"words": ws} for ws in group(rd.readtext(np.array(im), paragraph=False, canvas_size=max(im.size)))]
        else:
            for line in json.load(open(f"{ldir}/{b}/{p}.json")):
                l, t, r, bt = line["bbox"]; pad = max(4, round(0.12 * (bt - t)))
                if bt - t < 8 or r - l < 8: continue
                crop = im.crop((max(0, l - pad), max(0, t - pad), min(im.width, r + pad), min(im.height, bt + pad)))
                if crop.height > 96: crop = crop.resize((round(crop.width * 96 / crop.height), 96), Image.LANCZOS)
                rr = rd.readtext(np.array(crop), paragraph=False)
                ws = [[w, float(c)] for left, t_, c in sorted((min(q[0] for q in bx), t_, c) for bx, t_, c in rr) for w in t_.split()]
                res.append({"bbox": line["bbox"], "words": ws})
        os.makedirs(os.path.dirname(dst), exist_ok=True); json.dump(res, open(dst, "w"), ensure_ascii=False)
    print(b, f"{time.time()-t0:.0f}s", flush=True)
