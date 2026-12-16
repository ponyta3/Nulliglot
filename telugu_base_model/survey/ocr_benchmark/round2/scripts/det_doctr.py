"""Word boxes from docTR's detector (Apache-2.0; db_resnet50 by default). Output as det_surya.py.
Usage: det_doctr.py <benchdir> <outdir> [arch]"""
import json, os, sys, time
import numpy as np
from PIL import Image
from doctr.models import detection_predictor
bdir, out = sys.argv[1:3]; arch = sys.argv[3] if len(sys.argv) > 3 else "db_resnet50"
bench = json.load(open(f"{bdir}/bench.json")); det = detection_predictor(arch, pretrained=True, assume_straight_pages=True); t0 = time.time(); n = 0
for b, m in sorted(bench.items()):
    for p in sorted(m["pages"]):
        dst = f"{out}/{b}/{p}.json"
        if os.path.exists(dst): continue
        f = next(f"{bdir}/{b}/{p}.{e}" for e in ("png", "jpg") if os.path.exists(f"{bdir}/{b}/{p}.{e}"))
        im = Image.open(f).convert("RGB"); W, H = im.size; s = 1920 / W
        arr = np.asarray(im.resize((1920, round(H * s))))
        r = det([arr])[0]; boxes = r["words"] if isinstance(r, dict) else r
        res = [{"bbox": [round(x0 * W), round(y0 * H), round(x1 * W), round(y1 * H)], "conf": float(c)} for x0, y0, x1, y1, c in boxes]
        os.makedirs(os.path.dirname(dst), exist_ok=True); json.dump(res, open(dst, "w")); n += 1
print("doctr det pages", n, f"{time.time()-t0:.0f}s")
