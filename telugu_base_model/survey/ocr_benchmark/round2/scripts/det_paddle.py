"""Text boxes from PaddleOCR's PP-OCRv5_server_det text detector (Apache-2.0, script-agnostic).
Output as det_surya.py. Usage: det_paddle.py <benchdir> <outdir> [model_name]"""
import json, os, sys, time
import numpy as np
from paddleocr import TextDetection
bdir, out = sys.argv[1:3]; name = sys.argv[3] if len(sys.argv) > 3 else "PP-OCRv5_server_det"
bench = json.load(open(f"{bdir}/bench.json")); det = TextDetection(model_name=name, limit_side_len=1920, limit_type="max"); t0 = time.time(); n = 0
for b, m in sorted(bench.items()):
    for p in sorted(m["pages"]):
        dst = f"{out}/{b}/{p}.json"
        if os.path.exists(dst): continue
        f = next(f"{bdir}/{b}/{p}.{e}" for e in ("png", "jpg") if os.path.exists(f"{bdir}/{b}/{p}.{e}"))
        r = det.predict(f, batch_size=1)[0]; res = []
        for poly, sc in zip(r["dt_polys"], r["dt_scores"]):
            a = np.array(poly); res.append({"bbox": [int(a[:, 0].min()), int(a[:, 1].min()), int(a[:, 0].max()), int(a[:, 1].max())], "conf": float(sc)})
        os.makedirs(os.path.dirname(dst), exist_ok=True); json.dump(res, open(dst, "w")); n += 1
print("paddle det pages", n, f"{time.time()-t0:.0f}s")
