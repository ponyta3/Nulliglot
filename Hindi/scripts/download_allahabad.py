#!/usr/bin/env python3
"""Download the Allahabad High Court orders and judgments that are written in Hindi.

  python download_allahabad.py <raw_dir> [--years 2019-2026] [--jobs 8] [--list-only]

Source: the public bucket indian-high-court-judgments (AWS Open Data), which holds the
PDF files of the eCourts judgments site with one metadata table per year and bench.
Court judgments may be reproduced by anyone (Indian Copyright Act, s.52(1)(q)(iv)).

Steps
  1. metadata table of each year and bench  -> <raw_dir>/allahabad/metadata/<year>_<bench>.parquet
  2. candidates: orders whose metadata text (the first 300 characters of the order) has
     Devanagari words, plus every order of a judge with at least 50 such orders in the
     year (the metadata text often stops at the English case header, before the Hindi
     part begins, so most Hindi orders of such a judge show no Devanagari there)
  3. the PDF of each candidate              -> <raw_dir>/allahabad/pdf/<year>/<file>.pdf
  4. <raw_dir>/allahabad/orders.tsv: year, bench, file, cnr, judge, date, pages, and the
     number of Devanagari and Latin letters in the PDF text layer; hindi=1 when the
     Devanagari letters are the majority and at least 300 (letters, not words: the layer
     often has no spaces). Only hindi=1 files are read by ocr_allahabad.py.

The text layer of these PDFs is not used as text: its Devanagari letters are stored in
the wrong order (condition 5). It is only used to tell a Hindi order from an English one.
Files already on disk are not fetched again. Needs pandas, pyarrow and pymupdf.
"""
import argparse
import os
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor

import pandas as pd
import pymupdf

BUCKET = "https://indian-high-court-judgments.s3.amazonaws.com"
COURT = "court=9_13"                      # Allahabad High Court (both benches)
UA = "research-downloader/1.0"
DEV = re.compile("[\u0900-\u097f]+")
DEVC = re.compile("[\u0900-\u097f]")
LATC = re.compile("[A-Za-z]")
MIN_DEV = 3                               # Devanagari words in the metadata text
JUDGE_MIN = 50                            # such orders in a year: a judge who writes in Hindi


def fetch(url, tries=4):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=900) as r:
                return r.read()
        except Exception:
            if k == tries - 1:
                raise


def benches(year):
    url = f"{BUCKET}/?list-type=2&delimiter=/&prefix=metadata/parquet/year={year}/{COURT}/"
    root = ET.fromstring(fetch(url))
    ns = {"s": "http://s3.amazonaws.com/doc/2006-03-01/"}
    return [p.text.rstrip("/").split("bench=")[1] for p in root.findall("s:CommonPrefixes/s:Prefix", ns)]


def candidates(raw, years):
    rows = []
    os.makedirs(f"{raw}/metadata", exist_ok=True)
    for year in years:
        for bench in benches(year):
            path = f"{raw}/metadata/{year}_{bench}.parquet"
            if not os.path.exists(path):
                data = fetch(f"{BUCKET}/metadata/parquet/year={year}/{COURT}/bench={bench}/metadata.parquet")
                with open(path + ".part", "wb") as f:
                    f.write(data)
                os.replace(path + ".part", path)
            df = pd.read_parquet(path, columns=["description", "pdf_link", "judge", "cnr", "decision_date"])
            df["ndev"] = df.description.fillna("").map(lambda s: len(DEV.findall(s)))
            df["year"], df["bench"] = year, bench
            df["file"] = df.pdf_link.fillna("").map(lambda s: s.rsplit("/", 1)[-1])
            hit = df.ndev >= MIN_DEV
            by = df[df.judge.fillna("") != ""].assign(hit=hit).groupby("judge").hit.agg(["sum", "count"])
            judges = set(by[by["sum"] >= JUDGE_MIN].index)
            take = df[(hit | df.judge.isin(judges)) & df.file.str.endswith(".pdf")]
            print(f"{year} {bench}: {len(df)} orders, {int(hit.sum())} with Devanagari in the metadata, "
                  f"{len(judges)} judges writing in Hindi, {len(take)} candidates", flush=True)
            rows.append(take[["year", "bench", "file", "cnr", "judge", "decision_date"]])
    return pd.concat(rows).drop_duplicates(["year", "bench", "file"])


def one(args):
    raw, year, bench, name = args
    path = f"{raw}/pdf/{year}/{name}"
    try:
        if not os.path.exists(path):
            data = fetch(f"{BUCKET}/data/pdf/year={year}/{COURT}/bench={bench}/{name}")
            with open(path + ".part", "wb") as f:
                f.write(data)
            os.replace(path + ".part", path)
        doc = pymupdf.open(path)
        text = "".join(p.get_text() for p in doc)
        return len(doc), len(DEVC.findall(text)), len(LATC.findall(text))
    except Exception as e:
        return 0, 0, 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("raw"); ap.add_argument("--years", default="2019-2026")
    ap.add_argument("--jobs", type=int, default=8); ap.add_argument("--list-only", action="store_true")
    a = ap.parse_args()
    raw = os.path.join(a.raw, "allahabad")
    y0, y1 = (int(x) for x in a.years.split("-"))
    cand = candidates(raw, range(y0, y1 + 1))
    print(f"candidates: {len(cand)}", flush=True)
    if a.list_only:
        cand.to_csv(f"{raw}/candidates.tsv", sep="\t", index=False)
        return
    for year in sorted(set(cand.year)):
        os.makedirs(f"{raw}/pdf/{year}", exist_ok=True)
    jobs = [(raw, r.year, r.bench, r.file) for r in cand.itertuples()]
    out = []
    with ThreadPoolExecutor(a.jobs) as ex:
        for k, res in enumerate(ex.map(one, jobs), 1):
            out.append(res)
            if k % 2000 == 0:
                print(f"  {k} of {len(jobs)} files", flush=True)
    cand["pages"] = [r[0] for r in out]
    cand["dev_letters"] = [r[1] for r in out]
    cand["latin_letters"] = [r[2] for r in out]
    cand["hindi"] = ((cand.dev_letters > cand.latin_letters) & (cand.dev_letters >= 300)).astype(int)
    cand.to_csv(f"{raw}/orders.tsv", sep="\t", index=False)
    h = cand[cand.hindi == 1]
    print(f"files {len(cand)}, unreadable {int((cand.pages == 0).sum())}, Hindi {len(h)}, "
          f"Hindi pages {int(h.pages.sum())}")
    print(h.groupby("year").agg(orders=("file", "count"), pages=("pages", "sum")).to_string())


if __name__ == "__main__":
    main()
