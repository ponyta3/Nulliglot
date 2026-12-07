#!/usr/bin/env python3
"""Read the Hindi Allahabad High Court orders with a Hindi-only OCR model.

  python ocr_allahabad.py <raw_dir> [--jobs 8] [--limit N]

Why OCR: the PDFs are typed, not scanned, but their text layer stores the Devanagari
letters in the wrong order (condition 5). Each page is drawn at 300 dpi and read with
Tesseract and its Hindi model (tessdata_best hin.traineddata). That model is trained for
Hindi only; no multilingual model is used (condition 2). Latin-script lines (the case
header) come out as noise and are removed by clean_allahabad.py.

Reads   <raw_dir>/allahabad/orders.tsv (rows with hindi=1), <raw_dir>/allahabad/pdf/<year>/<file>.pdf
Writes  <raw_dir>/allahabad/ocr/<year>/<file>.txt   pages separated by a form feed
The model file is fetched once into <raw_dir>/tessdata/. Files already read are skipped.
Needs pymupdf and the tesseract program.
"""
import argparse
import csv
import hashlib
import os
import subprocess
import sys
import tempfile
import urllib.request
from multiprocessing import Pool

import pymupdf

MODEL_URL = "https://github.com/tesseract-ocr/tessdata_best/raw/main/hin.traineddata"
DPI = 300


def model(raw):
    d = os.path.join(raw, "tessdata")
    path = os.path.join(d, "hin.traineddata")
    if not os.path.exists(path):
        os.makedirs(d, exist_ok=True)
        req = urllib.request.Request(MODEL_URL, headers={"User-Agent": "research-downloader/1.0"})
        with urllib.request.urlopen(req, timeout=600) as r, open(path, "wb") as f:
            f.write(r.read())
    print("OCR model sha256:", hashlib.sha256(open(path, "rb").read()).hexdigest(), flush=True)
    return d


def one(job):
    pdf, out, tess = job
    if os.path.exists(out):
        return 0
    try:
        doc = pymupdf.open(pdf)
        pages = []
        with tempfile.TemporaryDirectory() as d:
            png = os.path.join(d, "p.png")
            for page in doc:
                page.get_pixmap(dpi=DPI, colorspace=pymupdf.csGRAY).save(png)
                r = subprocess.run(
                    ["tesseract", png, "stdout", "--tessdata-dir", tess, "-l", "hin", "--psm", "6"],
                    capture_output=True, text=True, env={**os.environ, "OMP_THREAD_LIMIT": "1"})
                pages.append(r.stdout)
        with open(out + ".part", "w", encoding="utf-8") as f:
            f.write("\f".join(pages))
        os.replace(out + ".part", out)
        return len(pages)
    except Exception as e:
        print(f"FAILED {pdf}: {e}", flush=True)
        return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("raw"); ap.add_argument("--jobs", type=int, default=8)
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()
    tess = model(a.raw)
    base = os.path.join(a.raw, "allahabad")
    jobs = []
    with open(os.path.join(base, "orders.tsv"), encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            if r["hindi"] != "1":
                continue
            os.makedirs(f"{base}/ocr/{r['year']}", exist_ok=True)
            jobs.append((f"{base}/pdf/{r['year']}/{r['file']}",
                         f"{base}/ocr/{r['year']}/{r['file'][:-4]}.txt", tess))
    if a.limit:
        jobs = jobs[:a.limit]
    print(f"orders to read: {len(jobs)}", flush=True)
    pages = 0
    with Pool(a.jobs) as pool:
        for k, n in enumerate(pool.imap_unordered(one, jobs, chunksize=4), 1):
            pages += n
            if k % 1000 == 0:
                print(f"  {k} of {len(jobs)} orders, {pages} pages read now", flush=True)
    print(f"done: {len(jobs)} orders, {pages} pages read in this run")


if __name__ == "__main__":
    main()
