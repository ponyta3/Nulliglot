"""Read scanned books with the two readers: every page is cut into lines and every line is read twice.

    python ocr_books.py --pdf <dir of PDFs> --a <reader A run> --b <reader B run> --out <dir>
                        [--workers 8] [--only <identifier>]

For each <dir>/<book>.pdf writes <out>/<book>.lines.tsv, one row per cut line in reading order:
  page (from 1), line, column, box in the straightened page (x0,y0,x1,y1), width of the line
  image, agreed (1 when both readers give the same non-empty text), confidence of reader A and
  of reader B (the lowest per-character peak probability), text of reader A, text of reader B.
Nothing is filtered here: the text of a book is put together later from these files, so the
rule for keeping a line can change without reading the pages again.
A book whose lines file exists is skipped. Per book, one row goes to <out>/books.tsv:
  pages, pages that failed, lines, lines too wide to read, agreed lines, words in agreed lines,
  words in all lines (reader A), median lines per page, median letter height, two-column pages.
Pages are taken from the PDF as the scan image itself where the page holds exactly one image,
otherwise drawn at 300 dpi.
"""
import argparse, glob, os, time
import numpy as np
from multiprocessing import Pool
import torch
import cut_lines
from ocr_common import MAX_WIDTH
from filter_test import read

def page_image(doc, p):
    import pymupdf
    page = doc[p]; ims = page.get_images(full=True)
    if len(ims) == 1:
        pix = pymupdf.Pixmap(doc, ims[0][0])
        if pix.colorspace is None: pix = page.get_pixmap(dpi=300, colorspace=pymupdf.csGRAY, alpha=False)
        elif pix.n - pix.alpha != 1 or pix.alpha: pix = pymupdf.Pixmap(pymupdf.csGRAY, pix)
    else:
        pix = page.get_pixmap(dpi=300, colorspace=pymupdf.csGRAY, alpha=False)
    return np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.stride)[:, :pix.width].copy()

def cut_range(job):
    """Cut pages lo..hi of one PDF. Returns a list of (page, lines or None, info)."""
    import pymupdf
    pymupdf.TOOLS.mupdf_display_errors(False)
    pdf, lo, hi = job; out = []
    doc = pymupdf.open(pdf)
    for p in range(lo, hi):
        try:
            lines, info = cut_lines.cut_page(page_image(doc, p))
            out.append((p, [(np.asarray(L["image"]), L["box"], L["col"]) for L in lines],
                        dict(char=info.get("char", 0), columns=info.get("columns", 1))))
        except Exception as e:
            out.append((p, None, dict(error=f"{type(e).__name__}: {e}"[:200])))
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pdf", required=True); ap.add_argument("--a", required=True); ap.add_argument("--b", required=True)
    ap.add_argument("--out", required=True); ap.add_argument("--workers", type=int, default=8); ap.add_argument("--only")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    import pymupdf
    pymupdf.TOOLS.mupdf_display_errors(False)
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    head = ("book\tpages\tpages_failed\tlines\tlines_too_wide\tagreed_lines\tagreed_words\tall_words\t"
            "median_lines_per_page\tmedian_letter_height\ttwo_column_pages\tseconds\n")
    if not os.path.exists(f"{a.out}/books.tsv"): open(f"{a.out}/books.tsv", "w").write(head)
    with Pool(a.workers) as pool:
        for pdf in sorted(glob.glob(f"{a.pdf}/*.pdf")):
            book = os.path.basename(pdf)[:-4]
            if a.only and book != a.only: continue
            dst = f"{a.out}/{book}.lines.tsv"
            if os.path.exists(dst): continue
            t0 = time.time()
            try: n = len(pymupdf.open(pdf))
            except Exception as e:
                print(book, "cannot open:", e, flush=True); continue
            step = max(1, min(8, n // (a.workers * 2) or 1))
            pages = sorted(x for part in pool.imap_unordered(cut_range, [(pdf, i, min(n, i + step)) for i in range(0, n, step)]) for x in part)
            items, key, wide = [], [], 0
            for p, lines, info in pages:
                for k, (arr, box, col) in enumerate(lines or []):
                    if arr.shape[1] > MAX_WIDTH: wide += 1; continue
                    items.append((1.0 - arr.astype(np.float32) / 255.0, "")); key.append((p, k, col, box, arr.shape[1]))
            ra = read(a.a, items, dev) if items else []; rb = read(a.b, items, dev) if items else []
            agreed = words = allw = 0
            with open(dst + ".part", "w", encoding="utf-8") as o:
                o.write("page\tline\tcolumn\tbox\twidth\tagreed\tconf_a\tconf_b\treader_a\treader_b\n")
                for (p, k, col, box, w), (x, ca), (y, cb) in zip(key, ra, rb):
                    ok = int(x == y and bool(x)); agreed += ok; allw += len(x.split()); words += len(x.split()) * ok
                    o.write(f"{p + 1}\t{k}\t{col}\t{','.join(str(int(v)) for v in box)}\t{w}\t{ok}\t{ca:.4f}\t{cb:.4f}\t{x}\t{y}\n")
            os.replace(dst + ".part", dst)
            good = [(lines, info) for _, lines, info in pages if lines is not None]
            row = (f"{book}\t{n}\t{len(pages) - len(good)}\t{len(key)}\t{wide}\t{agreed}\t{words}\t{allw}\t"
                   f"{float(np.median([len(l) for l, _ in good])) if good else 0:.0f}\t"
                   f"{float(np.median([i['char'] for _, i in good])) if good else 0:.0f}\t"
                   f"{sum(i['columns'] == 2 for _, i in good)}\t{time.time() - t0:.0f}\n")
            open(f"{a.out}/books.tsv", "a").write(row); print(row.strip(), flush=True)

if __name__ == "__main__":
    main()
