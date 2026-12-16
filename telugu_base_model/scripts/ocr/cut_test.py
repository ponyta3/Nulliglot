"""Test of the line cutter on the pages behind the human-checked test lines.

    python cut_test.py --pages <bench_pages dir> --hf <hf dir> --a <reader A run> --b <reader B run> --out <dir>
                       [--top T --bottom B] [--books name,name] [--sheets 12]

Every page is cut into lines (cut_lines.py), every cut line is read by both readers, and each
human-checked line of that page is matched to the cut line whose reading is closest to it.
Reported, per book and in total:
  - recovered: share of checked lines for which some cut line reads within 25% character
    error of the checked text (a line that was cut out as one whole line);
  - inside a longer line / split: unrecovered lines whose text is found inside a longer cut
    line (two lines cut as one, or the test set's own image holds only part of the printed
    line), or of which only a part is found;
  - character and word error of each reader on our cut lines, next to the same reader's
    error on the test set's own line images (same lines);
  - lines cut per page, and how often the two readers agree on a cut line.
Writes <out>/cut_test.json, <out>/cut_lines.tsv and picture sheets of some pages for the eye.
"""
import argparse, collections, io, json, os, re
import numpy as np
import pyarrow.parquet as pq
from multiprocessing import Pool
from PIL import Image
import torch
import cut_lines
from ocr_common import MAX_WIDTH, edits, norm_label, telugu_only, to_array, load_line
from agree_test import read

def infix(short, long_):
    """Fewest edits to turn `short` into some stretch of `long_`."""
    prev = [0] * (len(long_) + 1)
    for i, x in enumerate(short, 1):
        cur = [i]
        for j, y in enumerate(long_, 1): cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (x != y)))
        prev = cur
    return min(prev)

def cut_one(job):
    path, top, bottom, mask, whiten = job
    cut_lines.TOP, cut_lines.BOTTOM, cut_lines.MASK, cut_lines.WHITEN = top, bottom, mask, whiten
    try:
        lines, info = cut_lines.cut_page(cut_lines.load_page(path))
    except Exception as e:
        return path, [], dict(error=f"{type(e).__name__}: {e}")
    return path, [(np.asarray(L["image"]), L["box"], L["col"]) for L in lines], info

def score(pairs):
    """Character error, word error, exact lines; cer_inside ignores extra text before or after the checked text
    (a verse number or list number that stands on the page but not in the checked line)."""
    ce = sum(edits(h, r) for h, r in pairs); cn = sum(len(r) for _, r in pairs); ci = sum(infix(r, h) for h, r in pairs)
    we = sum(edits(h.split(), r.split()) for h, r in pairs); wn = sum(len(r.split()) for _, r in pairs)
    return dict(lines=len(pairs), cer=round(100 * ce / max(1, cn), 3), cer_inside=round(100 * ci / max(1, cn), 3), wer=round(100 * we / max(1, wn), 3),
                exact=round(100 * sum(h == r for h, r in pairs) / max(1, len(pairs)), 2))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pages", required=True); ap.add_argument("--hf", required=True); ap.add_argument("--a", required=True)
    ap.add_argument("--b", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--top", type=float, default=cut_lines.TOP); ap.add_argument("--bottom", type=float, default=cut_lines.BOTTOM)
    ap.add_argument("--mask", type=int, default=1); ap.add_argument("--whiten", type=int, default=1)
    ap.add_argument("--books"); ap.add_argument("--sheets", type=int, default=12); ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    rows = pq.read_table(f"{a.hf}/telugu-line-ocr-bench/data/test-00000-of-00001.parquet").to_pylist()
    refs = collections.defaultdict(list)                     # (book, page) -> [(ref text, crop array)]
    for r in rows:
        ref = norm_label(r["text"]); im = load_line(r["image"]["bytes"])
        if im is None or not ref or not telugu_only(ref): continue
        refs[(r["source_file"], int(re.search(r"_p(\d+)$", r["slug"]).group(1)))].append((ref, to_array(im)))
    if a.books: refs = {k: v for k, v in refs.items() if k[0] in a.books.split(",")}
    jobs = []; files = {}
    for (b, p) in sorted(refs):
        for off in (0, 1):
            for ext in ("png", "jpg"):
                f = f"{a.pages}/png/{b}_p{p:04d}_o{off}.{ext}"
                if os.path.exists(f): jobs.append((f, a.top, a.bottom, bool(a.mask), bool(a.whiten))); files[(b, p, off)] = f
    print(len(refs), "pages with checked lines;", len(jobs), "page images to cut", flush=True)
    cuts = {}; infos = {}
    with Pool(a.workers) as pool:
        for path, lines, info in pool.imap_unordered(cut_one, jobs, chunksize=4):
            cuts[path] = lines; infos[path] = info
    bad = {p: i["error"] for p, i in infos.items() if "error" in i}
    print("pages that failed in the cutter:", len(bad), list(bad.items())[:5], flush=True)
    items = []; key = []; wide = 0
    for path in sorted(cuts):
        for k, (arr, box, col) in enumerate(cuts[path]):
            if arr.shape[1] > MAX_WIDTH: wide += 1; continue
            items.append((1.0 - arr.astype(np.float32) / 255.0, "")); key.append((path, k))
    print(len(items), "cut lines to read;", wide, "too wide", flush=True)
    ha, _ = read(a.a, items, dev); hb, _ = read(a.b, items, dev)
    bench = [(arr, ref) for k in sorted(refs) for ref, arr in refs[k]]
    ba, _ = read(a.a, bench, dev); bb, _ = read(a.b, bench, dev)
    bench_read = {}; n = 0
    for k in sorted(refs):
        for ref, _ in refs[k]: bench_read[(k, ref)] = (ba[n], bb[n]); n += 1
    by_page = collections.defaultdict(list)
    for (path, k), x, y in zip(key, ha, hb): by_page[path].append((k, x, y))
    # per page and numbering: match every checked line to its best cut line
    def match(path, page_refs):
        out = []
        for ref, _ in page_refs:
            best = None
            for k, x, y in by_page.get(path, []):
                d = min(edits(x, ref), edits(y, ref)) / max(1, len(ref))
                if best is None or d < best[0]: best = (d, k, x, y)
            out.append((ref, best))
        return out
    per_book = collections.defaultdict(lambda: {0: [], 1: []})
    for (b, p), page_refs in sorted(refs.items()):
        for off in (0, 1):
            path = files.get((b, p, off))
            if path in cuts: per_book[b][off].append(((b, p), path, match(path, page_refs)))
    res = {}; tot = collections.defaultdict(list); counts = collections.Counter(); linecount = []
    tsv = open(f"{a.out}/cut_lines.tsv", "w", encoding="utf-8")
    tsv.write("book\tpage\tstatus\tdistance\treference\tcut_a\tcut_b\tbench_a\tbench_b\n")
    chosen = {}
    for b, offs in sorted(per_book.items()):
        rec = {o: sum(1 for _, _, m in offs[o] for ref, best in m if best and best[0] <= 0.25) for o in (0, 1)}
        o = max(rec, key=rec.get); chosen[b] = o
        book = collections.defaultdict(list); c = collections.Counter()
        for (bk, p), path, m in offs[o]:
            linecount.append(len(cuts[path]))
            agree = sum(1 for k, x, y in by_page.get(path, []) if x == y and x); c["cut"] += len(by_page.get(path, [])); c["agreed"] += agree
            for ref, best in m:
                xa, xb = bench_read[((bk, p), ref)]
                c["checked"] += 1
                if best and best[0] <= 0.25:
                    status = "recovered"
                    book["cut_a"].append((best[2], ref)); book["cut_b"].append((best[3], ref))
                    book["bench_a"].append((xa, ref)); book["bench_b"].append((xb, ref))
                else:
                    longer = [(infix(ref, x) / max(1, len(ref)), x) for k, x, y in by_page.get(path, []) if len(x) > 1.3 * len(ref)]
                    part = [(infix(x, ref) / max(1, len(x)), x) for k, x, y in by_page.get(path, []) if 4 <= len(x) < 0.85 * len(ref)]
                    if longer and min(longer)[0] <= 0.25: status = "inside a longer line"
                    elif part and min(part)[0] <= 0.2: status = "split"
                    else: status = "missing"
                c[status] += 1
                tsv.write(f"{bk}\t{p}\t{status}\t{best[0] if best else 1:.3f}\t{ref}\t{best[2] if best else ''}\t{best[3] if best else ''}\t{xa}\t{xb}\n")
        r = dict(numbering=o, pages=len(offs[o]), recovered_other_numbering=rec[1 - o], **c)
        for k2 in ("cut_a", "bench_a", "cut_b", "bench_b"): r[k2] = score(book[k2]); tot[k2] += book[k2]
        counts.update(c); res[b] = r
        print(b, json.dumps(r, ensure_ascii=False), flush=True)
    total = dict(**counts, recovered_share=round(100 * counts["recovered"] / max(1, counts["checked"]), 2),
                 agreed_share_of_cut_lines=round(100 * counts["agreed"] / max(1, counts["cut"]), 2),
                 lines_per_page=dict(median=float(np.median(linecount)), p10=float(np.percentile(linecount, 10)), p90=float(np.percentile(linecount, 90))),
                 top=a.top, bottom=a.bottom)
    for k2 in ("cut_a", "bench_a", "cut_b", "bench_b"): total[k2] = score(tot[k2])
    res["TOTAL"] = total
    print("TOTAL", json.dumps(total, ensure_ascii=False), flush=True)
    json.dump(res, open(f"{a.out}/cut_test.json", "w"), indent=1, ensure_ascii=False)
    angles = [abs(infos[p].get("angle", 0)) for _, offs in per_book.items() for o in [chosen[_]] for _k, p, _m in offs[o]]
    print("skew found: median", np.median(angles), "max", max(angles), "two-column pages", sum(1 for b, offs in per_book.items() for _k, p, _m in offs[chosen[b]] if infos[p].get("columns") == 2))
    # picture sheets: the cut lines of some pages one under another, and the page with the boxes
    import cv2
    pick = []
    for b, offs in sorted(per_book.items()):
        pg = offs[chosen[b]]; pick += [pg[i][1] for i in sorted({0, len(pg) // 2})]
    for path in pick[:a.sheets]:
        lines, info = cut_lines.cut_page(cut_lines.load_page(path), debug=True)
        name = os.path.basename(path)[:-4]
        vis = info["debug"]; s = 1400.0 / max(vis.shape[:2])
        cv2.imwrite(f"{a.out}/{name}_page.jpg", cv2.resize(vis, None, fx=s, fy=s, interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 80])
        ims = [L["image"] for L in lines[:26]]
        if not ims: continue
        W = min(1500, max(i.width for i in ims)); sheet = Image.new("L", (W, len(ims) * 70), 128)
        for k, im in enumerate(ims): sheet.paste(im, (0, k * 70))
        sheet.save(f"{a.out}/{name}_lines.png")

if __name__ == "__main__":
    main()
