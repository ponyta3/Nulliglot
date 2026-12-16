"""Run harsha-desaraju/telugu-ocr-model on line crops. The model is line-level, so lines come from Tesseract's
layout analysis (line boxes of an earlier run_tess.py output). A line too wide for the model (over 2048 px at
height 64) is cut at the widest word gap nearest its middle.
Env BOXSCALE=k: the line boxes come from a page copy 1/k the size; they are scaled up and cut from <benchdir> images.
Usage: run_hf_lines.py <benchdir> <tess_lines_dir> <outdir> <model_dir> <decode: joint|ctc> <device> [shard i n]"""
import json, os, sys, time
import torch
from PIL import Image
from transformers import AutoModel, AutoTokenizer
bdir, ldir, out, mdir, decode, dev = sys.argv[1:7]
shard = (int(sys.argv[8]), int(sys.argv[9])) if len(sys.argv) > 7 else (0, 1)
torch.set_num_threads(2)
BOXSCALE = float(os.environ.get("BOXSCALE", "1"))
model = AutoModel.from_pretrained(mdir, trust_remote_code=True).eval().to(dev)
tok = AutoTokenizer.from_pretrained(mdir, trust_remote_code=True)
bench = json.load(open(f"{bdir}/bench.json"))
jobs = [(b, p) for b, m in sorted(bench.items()) for p in sorted(m["pages"])]
MAXR = 2048 / 64 * 0.97

def pieces(line, W, H):
    l, t, r, b = line["bbox"]; pad = max(4, round(0.12 * (b - t)))
    box = [max(0, l - pad), max(0, t - pad), min(W, r + pad), min(H, b + pad)]
    def cut(ws, box):
        if (box[2] - box[0]) / max(1, box[3] - box[1]) <= MAXR or len(ws) < 2: return [box]
        mid = (box[0] + box[2]) / 2
        gaps = sorted(range(1, len(ws)), key=lambda i: abs((ws[i - 1][4] + ws[i][2]) / 2 - mid))
        i = gaps[0]; x = round((ws[i - 1][4] + ws[i][2]) / 2)
        return cut(ws[:i], [box[0], box[1], x, box[3]]) + cut(ws[i:], [x, box[1], box[2], box[3]])
    return cut(sorted(line["words"], key=lambda w: w[2]), box)

t0 = time.time(); nl = ns = ne = 0
for k, (b, p) in enumerate(jobs):
    if k % shard[1] != shard[0]: continue
    dst = f"{out}/{b}/{p}.json"
    if os.path.exists(dst): continue
    im = Image.open(next(f"{bdir}/{b}/{p}.{e}" for e in ("png", "jpg") if os.path.exists(f"{bdir}/{b}/{p}.{e}"))).convert("L"); res = []
    for line in json.load(open(f"{ldir}/{b}/{p}.json")):
        if BOXSCALE != 1:          # line boxes found on a smaller copy of the page; crops are still cut from the full image
            line["bbox"] = [round(v * BOXSCALE) for v in line["bbox"]]
            line["words"] = [[w[0], w[1]] + [round(v * BOXSCALE) for v in w[2:6]] for w in line["words"]]
        l, t, r, bt = line["bbox"]
        if bt - t < 8 or r - l < 8: continue
        boxes = pieces(line, *im.size); ns += len(boxes) > 1
        with torch.no_grad():
            txt = model.transcribe([im.crop(bx) for bx in boxes], tok, decode=decode)
        ne += sum(1 for x in txt if not x); nl += 1
        res.append({"bbox": line["bbox"], "words": [[w, -1] for w in " ".join(txt).split()], "pieces": len(boxes)})
    os.makedirs(os.path.dirname(dst), exist_ok=True); json.dump(res, open(dst, "w"), ensure_ascii=False)
print(out, "shard", shard, "lines", nl, "split lines", ns, "empty outputs", ne, f"{time.time()-t0:.0f}s", flush=True)
