"""harsha-desaraju/telugu-ocr-model on line crops from ANY detector, with per-line confidence.
Boxes: <boxes>/<book>/<page>.json = [{"bbox":[l,t,r,b], ...}] (det_*.py) or the pilot's Tesseract line files.
Steps: (1) boxes on the same text row are merged into one line (--group rows: only boxes that do not overlap horizontally,
           for line-level detectors; --group rowsany: any boxes on the row, for word-level detectors), rows ordered top to bottom;
       (2) crop with padding (--pad = fraction of line height; --padx extra horizontal fraction);
       (3) optional binarisation (--bin sauvola|otsu) ;
       (4) a crop wider than the model limit (2048 px at height 64) is cut at the emptiest column near its middle;
       (5) decode (joint = the card's default; ctc = fast) and record confidence:
           attn = mean attention log-prob per akshara of the chosen hypothesis, ctc = CTC log-prob per akshara,
           margin = combined-score gap to the runner-up hypothesis, agree = CTC-greedy text equals the chosen text,
           fmin = lowest per-frame max probability of the CTC head on non-blank frames.
Output line: {"bbox", "words": [[w,-1],...], "conf": {...}, "ctc": "<ctc greedy text>"}.
Usage: run_hf2.py <benchdir> <boxes_dir> <outdir> <model_dir> [--decode joint|ctc] [--pad .12] [--padx 0] [--bin none]
                  [--group rows|none] [--device mps] [--shard i n] [--pages list] [--boxscale k]"""
import argparse, json, os, sys, time
import numpy as np, torch
from PIL import Image
from transformers import AutoModel, AutoTokenizer
ap = argparse.ArgumentParser(); ap.add_argument("bench"); ap.add_argument("boxes"); ap.add_argument("out"); ap.add_argument("mdir")
ap.add_argument("--decode", default="joint"); ap.add_argument("--pad", type=float, default=0.12); ap.add_argument("--padx", type=float, default=0.0)
ap.add_argument("--bin", default="none"); ap.add_argument("--group", default="rows"); ap.add_argument("--device", default="mps")
ap.add_argument("--shard", type=int, nargs=2, default=[0, 1]); ap.add_argument("--pages", default=""); ap.add_argument("--boxscale", type=float, default=1.0)
ap.add_argument("--minconf", type=float, default=0.0)
a = ap.parse_args()
torch.set_num_threads(2)
model = AutoModel.from_pretrained(a.mdir, trust_remote_code=True).eval().to(a.device)
tok = AutoTokenizer.from_pretrained(a.mdir, trust_remote_code=True)
mod = sys.modules[type(model).__module__]
bench = json.load(open(f"{a.bench}/bench.json"))
jobs = [(b, p) for b, m in sorted(bench.items()) for p in sorted(m["pages"])]
if a.pages:
    keep = set(l.strip() for l in open(a.pages) if l.strip()); jobs = [j for j in jobs if f"{j[0]}/{j[1]}" in keep]
MAXR = 2048 / 64 * 0.97

def rows(boxes):
    """Merge detector boxes that sit on the same text row; return row boxes top to bottom."""
    bs = sorted(boxes, key=lambda b: (b[1] + b[3]) / 2); out = []
    for b in bs:
        cy = (b[1] + b[3]) / 2; h = b[3] - b[1]; best = None
        for r in out[-6:]:
            ov = min(r[3], b[3]) - max(r[1], b[1])
            if ov > 0.5 * min(h, r[3] - r[1]) and r[1] <= cy <= r[3] and (a.group == 'rowsany' or b[0] >= r[2] - 0.3 * h or b[2] <= r[0] + 0.3 * h): best = r
        if best is None: out.append(list(b))
        else: best[0] = min(best[0], b[0]); best[2] = max(best[2], b[2]); best[1] = min(best[1], b[1]); best[3] = max(best[3], b[3])
    return sorted(out, key=lambda r: ((r[1] + r[3]) / 2, r[0]))

def binarise(im):
    if a.bin == "none": return im
    g = np.asarray(im, dtype=np.uint8)
    if a.bin == "otsu":
        from skimage.filters import threshold_otsu
        t = threshold_otsu(g) if g.max() > g.min() else 128
    else:
        from skimage.filters import threshold_sauvola
        w = max(15, (g.shape[0] // 2) | 1); t = threshold_sauvola(g, window_size=w, k=0.2)
    return Image.fromarray(((g > t) * 255).astype(np.uint8))

def cut(im):
    """Split an over-wide crop at the emptiest column in its middle 40 %."""
    w, h = im.size
    if w / max(1, h) <= MAXR: return [im]
    g = 255 - np.asarray(im, dtype=np.float32); col = g.sum(0); k = max(3, h // 6)
    sm = np.convolve(col, np.ones(k) / k, mode="same"); lo, hi = int(w * 0.3), int(w * 0.7)
    x = lo + int(sm[lo:hi].argmin())
    return cut(im.crop((0, 0, x, h))) + cut(im.crop((x, 0, w, h)))

@torch.no_grad()
def read(img):
    if not model.fits(img): return "", "", None
    pix = model.preprocess(img).unsqueeze(0).to(a.device)
    enc_raw, _ = model.model.encoder_model.encode(pix, None)
    blank = model.model.encoder_model.blank_id
    lp = model.model.encoder_model.ctc_head(enc_raw)[0].float().log_softmax(-1).cpu()
    gids = mod.ctc_greedy_ids(lp, blank); ctc_text = tok.decode(gids, skip_special_tokens=True).strip()
    mx, am = lp.max(-1); nb = mx[am != blank]
    fmin = float(nb.min().exp()) if len(nb) else 1.0; fmean = float(nb.exp().mean()) if len(nb) else 1.0
    if a.decode == "ctc":
        return ctc_text, ctc_text, {"fmin": fmin, "fmean": fmean, "n": len(gids)}
    bridged = model.model.enc_to_dec(enc_raw)
    nbest = mod.beam_search(model.model, bridged, tok.bos_token_id, tok.eos_token_id, 5, 200)
    attn = torch.tensor([h["logp"] for h in nbest])
    cs = mod.ctc_hyp_logprobs(lp, [h["ids"] for h in nbest], blank)
    comb = 0.3 * cs + 0.7 * attn
    if torch.isinf(comb).all(): comb = attn
    order = comb.argsort(descending=True); i = int(order[0]); n = len(nbest[i]["ids"]) + 1
    margin = float(comb[i] - comb[int(order[1])]) if len(order) > 1 and not torch.isinf(comb[int(order[1])]) else 99.0
    text = tok.decode(nbest[i]["ids"], skip_special_tokens=True).strip()
    cv = float(cs[i]) / n if not torch.isinf(cs[i]) else -99.0
    return text, ctc_text, {"attn": float(attn[i]) / n, "ctc": cv, "margin": margin, "agree": text.replace(" ", "") == ctc_text.replace(" ", ""),
                            "fmin": fmin, "fmean": fmean, "n": n - 1}

t0 = time.time(); nl = ns = 0
for k, (b, p) in enumerate(jobs):
    if k % a.shard[1] != a.shard[0]: continue
    dst = f"{a.out}/{b}/{p}.json"
    if os.path.exists(dst): continue
    im = Image.open(next(f"{a.bench}/{b}/{p}.{e}" for e in ("png", "jpg") if os.path.exists(f"{a.bench}/{b}/{p}.{e}"))).convert("L"); W, H = im.size
    raw = json.load(open(f"{a.boxes}/{b}/{p}.json"))
    boxes = [[v * a.boxscale for v in x["bbox"]] for x in raw if x.get("conf", 1) >= a.minconf or "words" in x]
    boxes = [x for x in boxes if x[3] - x[1] >= 8 and x[2] - x[0] >= 8]
    lines = rows(boxes) if a.group in ("rows", "rowsany") else boxes
    res = []
    for l, t, r, bt in lines:
        h = bt - t; py = max(4, round(a.pad * h)); px = py + round(a.padx * h)
        box = [max(0, round(l - px)), max(0, round(t - py)), min(W, round(r + px)), min(H, round(bt + py))]
        parts = cut(binarise(im.crop(box))); ns += len(parts) > 1
        outs = [read(c) for c in parts]
        text = " ".join(o[0] for o in outs); cf = [o[2] for o in outs if o[2]]
        conf = {}
        if cf:
            for key in cf[0]:
                v = [c[key] for c in cf]
                conf[key] = (all(v) if key == "agree" else sum(v) if key == "n" else min(v))
        res.append({"bbox": box, "words": [[w, -1] for w in text.split()], "conf": conf, "ctc": " ".join(o[1] for o in outs), "pieces": len(parts)}); nl += 1
    os.makedirs(os.path.dirname(dst), exist_ok=True); json.dump(res, open(dst, "w"), ensure_ascii=False)
print(a.out, "shard", a.shard, "lines", nl, "split", ns, f"{time.time()-t0:.0f}s", flush=True)
