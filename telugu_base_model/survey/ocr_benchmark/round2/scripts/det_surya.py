"""Text-line boxes from Surya's line detector (surya-ocr 0.17.1 DetectionPredictor; weights from Datalab, multilingual).
Output <out>/<book>/<page>.json = [{"bbox":[l,t,r,b], "conf":c}, ...] in full-image pixels.
Usage: det_surya.py <benchdir> <outdir>"""
import json, os, sys, time
from PIL import Image
from surya.detection import DetectionPredictor
bdir, out = sys.argv[1:3]; bench = json.load(open(f"{bdir}/bench.json")); det = DetectionPredictor(); t0 = time.time(); n = 0
jobs = [(b, p) for b, m in sorted(bench.items()) for p in sorted(m["pages"]) if not os.path.exists(f"{out}/{b}/{p}.json")]
for i in range(0, len(jobs), 8):
    ch = jobs[i:i + 8]
    ims = [Image.open(next(f"{bdir}/{b}/{p}.{e}" for e in ("png", "jpg") if os.path.exists(f"{bdir}/{b}/{p}.{e}"))).convert("RGB") for b, p in ch]
    for (b, p), r in zip(ch, det(ims)):
        os.makedirs(f"{out}/{b}", exist_ok=True)
        json.dump([{"bbox": [round(v) for v in x.bbox], "conf": float(x.confidence or 0)} for x in r.bboxes], open(f"{out}/{b}/{p}.json", "w")); n += 1
print("surya det pages", n, f"{time.time()-t0:.0f}s")
