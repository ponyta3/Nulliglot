"""Read every text line of the test pages with the Hugging Face line model harsha-desaraju/telugu-ocr-model.
The line boxes come from the PDF glyph geometry (data/test/<key>/pNNNN.json), so OCR and conversion are compared line by line;
only the recognition is independent of the font conversion. Lines wider than the model takes (2048 px at height 64) are cut
at the word gap nearest the middle.
Usage (pilot venv with torch): python run_ocr_lines.py <test_dir> <model_dir> <device> [shard i n] [--tess]
Writes <test_dir>/<key>/pNNNN.ocr.json = [{"i": line index, "text": ...}]"""
import json, os, sys, time, glob
import torch
from PIL import Image
from transformers import AutoModel, AutoTokenizer
tdir, mdir, dev = sys.argv[1:4]
shard = (int(sys.argv[5]), int(sys.argv[6])) if len(sys.argv) > 6 else (0, 1)
torch.set_num_threads(2)
model = AutoModel.from_pretrained(mdir, trust_remote_code=True).eval().to(dev)
tok = AutoTokenizer.from_pretrained(mdir, trust_remote_code=True)
MAXR = 2048 / 64 * 0.97; K = 300 / 72

def pieces(box, words):
    def cut(ws, box):
        if (box[2] - box[0]) / max(1, box[3] - box[1]) <= MAXR or len(ws) < 2: return [box]
        mid = (box[0] + box[2]) / 2
        i = min(range(1, len(ws)), key=lambda i: abs((ws[i - 1][1] + ws[i][0]) / 2 - mid)); x = round((ws[i - 1][1] + ws[i][0]) / 2)
        return cut(ws[:i], [box[0], box[1], x, box[3]]) + cut(ws[i:], [x, box[1], box[2], box[3]])
    return cut(sorted(words), box)

jobs = sorted(glob.glob(f"{tdir}/*/p[0-9][0-9][0-9][0-9].json")); t0 = time.time(); nl = 0
for k, f in enumerate(jobs):
    if k % shard[1] != shard[0]: continue
    dst = f[:-5] + ".ocr.json"
    if os.path.exists(dst): continue
    pg = json.load(open(f)); im = Image.open(f[:-5] + ".png").convert("L"); W, H = im.size; res = []
    for i, l in enumerate(pg["lines"]):
        x0, y0, x1, y1 = [v * K for v in l["bbox"]]
        if y1 - y0 < 10 or x1 - x0 < 10: continue
        pad = max(5, round(0.14 * (y1 - y0)))
        box = [max(0, round(x0 - pad)), max(0, round(y0 - pad)), min(W, round(x1 + pad)), min(H, round(y1 + pad))]
        bxs = pieces(box, [(w["x0"] * K, w["x1"] * K) for w in l["words"]])
        bxs = [b for b in bxs if b[2] - b[0] >= 6 and b[3] - b[1] >= 6] or [box]
        try:
            with torch.no_grad(): txt = model.transcribe([im.crop(b) for b in bxs], tok, decode="joint")
        except Exception as e:
            print("  line failed", f, i, e, flush=True); continue
        res.append(dict(i=i, text=" ".join(txt), box=box)); nl += 1
    json.dump(res, open(dst, "w"), ensure_ascii=False)
    print(f, len(res), f"{time.time()-t0:.0f}s", flush=True)
print("done shard", shard, "lines", nl, f"{time.time()-t0:.0f}s", flush=True)
