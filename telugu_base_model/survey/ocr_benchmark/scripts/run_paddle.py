"""PaddleOCR 3.x (Apache-2.0) Telugu recognition model on the same Tesseract line crops as the HF model.
Usage: run_paddle.py <benchdir> <tess_lines_dir> <outdir> <rec_model_name>"""
import json, os, sys, time
import numpy as np
from PIL import Image
from paddleocr import TextRecognition
bdir, ldir, out, name = sys.argv[1:5]
rec = TextRecognition(model_name=name)
bench = json.load(open(f"{bdir}/bench.json")); t0 = time.time()
for b, m in sorted(bench.items()):
    for p in sorted(m["pages"]):
        dst = f"{out}/{b}/{p}.json"
        if os.path.exists(dst): continue
        im = Image.open(next(f"{bdir}/{b}/{p}.{e}" for e in ("png", "jpg") if os.path.exists(f"{bdir}/{b}/{p}.{e}"))).convert("RGB")
        lines = [l for l in json.load(open(f"{ldir}/{b}/{p}.json")) if l["bbox"][3] - l["bbox"][1] >= 8 and l["bbox"][2] - l["bbox"][0] >= 8]
        crops = []
        for line in lines:
            l, t, r, bt = line["bbox"]; pad = max(4, round(0.12 * (bt - t)))
            c = im.crop((max(0, l - pad), max(0, t - pad), min(im.width, r + pad), min(im.height, bt + pad)))
            if c.height > 96: c = c.resize((round(c.width * 96 / c.height), 96), Image.LANCZOS)
            crops.append(np.array(c)[:, :, ::-1].copy())
        res = []
        if crops:
            outp = rec.predict(input=crops, batch_size=8)
            for line, o in zip(lines, outp):
                res.append({"bbox": line["bbox"], "words": [[w, float(o["rec_score"])] for w in o["rec_text"].split()]})
        os.makedirs(os.path.dirname(dst), exist_ok=True); json.dump(res, open(dst, "w"), ensure_ascii=False)
    print(b, f"{time.time()-t0:.0f}s", flush=True)
