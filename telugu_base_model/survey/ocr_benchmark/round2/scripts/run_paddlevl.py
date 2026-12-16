"""PaddleOCR-VL-1.6 through its official pipeline (PP-DocLayoutV3 layout on CPU + the VLM served by local llama-server).
Usage: run_paddlevl.py <benchdir> <outdir> <server_url/v1> [--pages list] [--width N]"""
import argparse, json, os, sys, time, tempfile
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vlm_clean import to_lines
from paddleocr import PaddleOCRVL
ap = argparse.ArgumentParser(); ap.add_argument("bench"); ap.add_argument("out"); ap.add_argument("url"); ap.add_argument("--pages", default=""); ap.add_argument("--width", type=int, default=1920)
a = ap.parse_args()
pipe = PaddleOCRVL(pipeline_version="v1.6", vl_rec_backend="llama-cpp-server", vl_rec_server_url=a.url, vl_rec_max_concurrency=4)
bench = json.load(open(f"{a.bench}/bench.json")); jobs = [(b, p) for b, m in sorted(bench.items()) for p in sorted(m["pages"])]
if a.pages:
    keep = set(l.strip() for l in open(a.pages) if l.strip()); jobs = [j for j in jobs if f"{j[0]}/{j[1]}" in keep]
t0 = time.time(); n = 0; tmp = tempfile.mkdtemp()
for b, p in jobs:
    dst = f"{a.out}/{b}/{p}"
    if os.path.exists(dst + ".json"): continue
    f = next(f"{a.bench}/{b}/{p}.{e}" for e in ("png", "jpg") if os.path.exists(f"{a.bench}/{b}/{p}.{e}"))
    im = Image.open(f).convert("RGB"); w, h = im.size; im = im.resize((a.width, round(h * a.width / w)), Image.LANCZOS); tf = f"{tmp}/x.png"; im.save(tf)
    t = time.time(); res = list(pipe.predict(tf))[0]; dt = time.time() - t
    md = res.markdown["markdown_texts"] if hasattr(res, "markdown") else ""
    os.makedirs(os.path.dirname(dst), exist_ok=True); open(dst + ".raw.txt", "w", encoding="utf8").write(md)
    json.dump({"sec": dt}, open(dst + ".meta.json", "w"))
    json.dump([{"words": [[x, -1] for x in l.split()]} for l in to_lines(md)], open(dst + ".json", "w"), ensure_ascii=False); n += 1
    print(b, p, f"{dt:.1f}s", flush=True)
print(f"done {n} pages in {time.time()-t0:.0f}s wall")
