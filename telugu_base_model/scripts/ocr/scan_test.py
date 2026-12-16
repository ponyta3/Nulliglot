"""Run the line cutter and both readers on a folder of page images that have no reference text.

    python scan_test.py --pages <dir of images> --a <reader A run> --b <reader B run> --out <dir>

Per book (file name up to _pNNNN): lines cut per page, skew, letter height, and the share of
cut lines on which the two readers give the same text. Writes scan_test.json, readings.tsv and
picture sheets (page with boxes, cut lines) of two pages per book.
"""
import argparse, collections, glob, json, os, re
import numpy as np
from multiprocessing import Pool
from PIL import Image
import torch
import cut_lines
from ocr_common import MAX_WIDTH
from agree_test import read

def cut_one(path):
    try: lines, info = cut_lines.cut_page(cut_lines.load_page(path))
    except Exception as e: return path, [], dict(error=f"{type(e).__name__}: {e}")
    return path, [np.asarray(L["image"]) for L in lines], info

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pages", required=True); ap.add_argument("--a", required=True); ap.add_argument("--b", required=True)
    ap.add_argument("--out", required=True); ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
    files = sorted(f for f in glob.glob(f"{a.pages}/*") if f.lower().endswith((".png", ".jpg", ".jp2", ".tif")))
    with Pool(a.workers) as pool: done = pool.map(cut_one, files)
    items, key, infos = [], [], {}
    for path, lines, info in done:
        infos[path] = info
        for k, arr in enumerate(lines):
            if arr.shape[1] <= MAX_WIDTH: items.append((1.0 - arr.astype(np.float32) / 255.0, "")); key.append((path, k))
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    ha, _ = read(a.a, items, dev); hb, _ = read(a.b, items, dev)
    book = lambda p: re.sub(r"_p\d+(_o\d)?$", "", os.path.basename(p).rsplit(".", 1)[0])
    st = collections.defaultdict(lambda: collections.Counter()); per = collections.defaultdict(list)
    with open(f"{a.out}/readings.tsv", "w", encoding="utf-8") as o:
        o.write("page\tline\tagreed\treader_a\treader_b\n")
        for (path, k), x, y in zip(key, ha, hb):
            b = book(path); st[b]["lines"] += 1; st[b]["agreed"] += x == y and bool(x); st[b]["chars"] += len(x); st[b]["agreed_chars"] += len(x) * (x == y)
            o.write(f"{os.path.basename(path)}\t{k}\t{int(x == y)}\t{x}\t{y}\n")
    for path, info in infos.items(): per[book(path)].append(info)
    res = {}
    for b, infs in sorted(per.items()):
        n = [i.get("lines", 0) for i in infs]
        res[b] = dict(pages=len(infs), errors=sum("error" in i for i in infs), lines_per_page=[int(min(n)), float(np.median(n)), int(max(n))],
                      skew=[round(float(np.median([abs(i.get("angle", 0)) for i in infs])), 2), round(max(abs(i.get("angle", 0)) for i in infs), 2)],
                      letter_height=float(np.median([i.get("char", 0) for i in infs])), two_column_pages=sum(i.get("columns") == 2 for i in infs),
                      lines=st[b]["lines"], agreed_lines=round(100 * st[b]["agreed"] / max(1, st[b]["lines"]), 1),
                      agreed_chars=round(100 * st[b]["agreed_chars"] / max(1, st[b]["chars"]), 1))
        print(b, json.dumps(res[b]), flush=True)
    json.dump(res, open(f"{a.out}/scan_test.json", "w"), indent=1)
    import cv2
    seen = collections.Counter()
    for path in files:
        b = book(path); seen[b] += 1
        if seen[b] not in (2, 6): continue
        lines, info = cut_lines.cut_page(cut_lines.load_page(path), debug=True)
        name = os.path.basename(path).rsplit(".", 1)[0]; vis = info["debug"]; s = 1400.0 / max(vis.shape[:2])
        cv2.imwrite(f"{a.out}/{name}_page.jpg", cv2.resize(vis, None, fx=s, fy=s, interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 80])
        ims = [L["image"] for L in lines[:26]]
        if not ims: continue
        W = min(1500, max(i.width for i in ims)); sheet = Image.new("L", (W, len(ims) * 70), 128)
        for k, im in enumerate(ims): sheet.paste(im, (0, k * 70))
        sheet.save(f"{a.out}/{name}_lines.png")

if __name__ == "__main__":
    main()
