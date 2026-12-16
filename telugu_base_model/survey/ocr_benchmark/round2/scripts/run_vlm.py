"""Full-page OCR with a generative vision-language model served locally by llama.cpp (llama-server, OpenAI API).
Nothing leaves this machine: the server is on 127.0.0.1.
Output per page: <out>/<book>/<page>.json in the pilot's format (list of lines, each {"words": [[w, -1], ...]}),
plus <out>/<book>/<page>.raw.txt (untouched model output) and <out>/<book>/<page>.meta.json (seconds, tokens, finish).
Usage: run_vlm.py <benchdir> <outdir> <port> <prompt_key> [--long N] [--width N] [--pages list.txt] [--workers K]
                  [--max_tokens N] [--rep 1.0]"""
import argparse, base64, io, json, os, re, sys, time, urllib.request, concurrent.futures as cf, html
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vlm_prompts import PROMPTS
from vlm_clean import to_lines

ap = argparse.ArgumentParser()
ap.add_argument("bench"); ap.add_argument("out"); ap.add_argument("port"); ap.add_argument("prompt")
ap.add_argument("--long", type=int, default=0); ap.add_argument("--width", type=int, default=0)
ap.add_argument("--pages", default=""); ap.add_argument("--workers", type=int, default=2)
ap.add_argument("--max_tokens", type=int, default=6000); ap.add_argument("--rep", type=float, default=0)
ap.add_argument("--limit", type=int, default=0)
a = ap.parse_args()
bench = json.load(open(f"{a.bench}/bench.json"))
jobs = [(b, p) for b, m in sorted(bench.items()) for p in sorted(m["pages"])]
if a.pages:
    keep = set(l.strip() for l in open(a.pages) if l.strip()); jobs = [j for j in jobs if f"{j[0]}/{j[1]}" in keep]
if a.limit: jobs = jobs[:a.limit]
system, user, img_first = PROMPTS[a.prompt]

def image_b64(b, p):
    f = next(f"{a.bench}/{b}/{p}.{e}" for e in ("png", "jpg") if os.path.exists(f"{a.bench}/{b}/{p}.{e}"))
    im = Image.open(f).convert("RGB"); w, h = im.size
    if a.width: s = a.width / w
    elif a.long: s = a.long / max(w, h)
    else: s = 1
    if s < 1: im = im.resize((round(w * s), round(h * s)), Image.LANCZOS)
    buf = io.BytesIO(); im.save(buf, "PNG")
    return base64.b64encode(buf.getvalue()).decode(), im.size

def one(job):
    b, p = job; dst = f"{a.out}/{b}/{p}"
    if os.path.exists(dst + ".json"): return None
    b64, size = image_b64(b, p)
    img = {"type": "image_url", "image_url": {"url": "data:image/png;base64," + b64}}
    content = [img] if img_first else []
    if user: content.append({"type": "text", "text": user})
    if not img_first: content.append(img)
    msgs = ([{"role": "system", "content": system}] if system else []) + [{"role": "user", "content": content}]
    body = {"model": "m", "messages": msgs, "temperature": 0, "max_tokens": a.max_tokens, "cache_prompt": False}
    if a.rep: body["repeat_penalty"] = a.rep
    t = time.time()
    req = urllib.request.Request(f"http://127.0.0.1:{a.port}/v1/chat/completions", json.dumps(body).encode(), {"Content-Type": "application/json"})
    try:
        r = json.load(urllib.request.urlopen(req, timeout=1800))
    except Exception as e:
        return (b, p, "ERR " + repr(e)[:200])
    dt = time.time() - t; ch = r["choices"][0]; raw = ch["message"].get("content") or ch["message"].get("reasoning_content") or ""
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    open(dst + ".raw.txt", "w", encoding="utf8").write(raw)
    json.dump({"sec": dt, "finish": ch.get("finish_reason"), "usage": r.get("usage"), "timings": r.get("timings"), "img": size}, open(dst + ".meta.json", "w"))
    json.dump([{"words": [[w, -1] for w in l.split()]} for l in to_lines(raw)], open(dst + ".json", "w"), ensure_ascii=False)
    return (b, p, f"{dt:.1f}s {ch.get('finish_reason')} {r.get('usage', {}).get('completion_tokens')}tok")

t0 = time.time(); n = 0
with cf.ThreadPoolExecutor(a.workers) as ex:
    for r in ex.map(one, jobs):
        if r: n += 1; print(*r, flush=True)
print(f"done {n} pages in {time.time()-t0:.0f}s wall, workers {a.workers}", flush=True)
