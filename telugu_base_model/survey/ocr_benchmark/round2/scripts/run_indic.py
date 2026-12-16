"""IndicOCR (Bodhan AI / AI4Bharat; GGUF conversion Hansda/indic-ocr-GGUF) over the benchmark: its own layout detector
(IndicDocLayout, PyTorch) + block recogniser (IndicBlockOCR, local llama-server). Uses the package's own pipeline code
and prompts unchanged; only adds a thread pool for the per-block requests and the benchmark loop.
Usage: run_indic.py <benchdir> <outdir> <model_dir> <server_url> [--pages list] [--device mps|cpu] [--workers 4]"""
import argparse, json, os, sys, time, concurrent.futures as cf
ap = argparse.ArgumentParser(); ap.add_argument("bench"); ap.add_argument("out"); ap.add_argument("mdir"); ap.add_argument("server")
ap.add_argument("--pages", default=""); ap.add_argument("--device", default="cpu"); ap.add_argument("--workers", type=int, default=4)
a = ap.parse_args()
sys.path.insert(0, os.path.abspath(a.mdir)); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from indic_ocr_gguf import GGUFLayout, ServerRecognizer
from idp_offline import IndicBlockOCR, IndicDocLayout
from vlm_clean import to_lines
class PoolRec(ServerRecognizer):
    def transcribe(self, requests):
        with cf.ThreadPoolExecutor(a.workers) as ex: return list(ex.map(self._complete, requests))
bench = json.load(open(f"{a.bench}/bench.json"))
jobs = [(b, p) for b, m in sorted(bench.items()) for p in sorted(m["pages"])]
if a.pages:
    keep = set(l.strip() for l in open(a.pages) if l.strip()); jobs = [j for j in jobs if f"{j[0]}/{j[1]}" in keep]
det = IndicDocLayout(backend=GGUFLayout(os.path.join(a.mdir, "IndicDocLayout-F32.gguf"), a.device))
rec = IndicBlockOCR(backend=PoolRec(a.server, os.path.join(a.mdir, "processor")))
t0 = time.time(); n = 0
for b, p in jobs:
    dst = f"{a.out}/{b}/{p}"
    if os.path.exists(dst + ".json"): continue
    img = next(f"{a.bench}/{b}/{p}.{e}" for e in ("png", "jpg") if os.path.exists(f"{a.bench}/{b}/{p}.{e}"))
    t = time.time(); layout = det.detect(img); t1 = time.time(); page = rec.run(img, layout); t2 = time.time()
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    open(dst + ".raw.txt", "w", encoding="utf8").write(page.markdown or "")
    json.dump({"sec": t2 - t, "sec_layout": t1 - t, "blocks": [bl.as_record() for bl in page.blocks]}, open(dst + ".meta.json", "w"), ensure_ascii=False)
    json.dump([{"words": [[w, -1] for w in l.split()]} for l in to_lines(page.markdown or "")], open(dst + ".json", "w"), ensure_ascii=False)
    n += 1; print(b, p, f"{t2-t:.1f}s layout {t1-t:.1f}s blocks {len(page.blocks)}", flush=True)
print(f"done {n} pages in {time.time()-t0:.0f}s wall", flush=True)
