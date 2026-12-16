"""Telugu text of two Google datasets written by people directly in Telugu: download and clean.

    python clean_rxr_xm3600.py <raw_dir> <clean_dir>

Room-Across-Room (RxR): walking directions through a house, spoken and then written down by the
same native speaker. Not translated. Annotations under CC BY (README of
github.com/google-research-datasets/RxR). The five "guide" files hold English, Hindi and Telugu;
only records with language "te-IN" are read. Every walking path has two or three Telugu
directions by different people. The text is very repetitive (13,000 different word forms in 2.3
million words), so ONE direction per path is kept: the one with the lowest instruction_id.
A path is named by path_id; the two public test files have no path_id, there a path is named by
house (scan), starting point and starting heading.

Crossmodal-3600 (XM3600): captions of 3,600 photographs, written in Telugu from the picture.
CC BY 4.0, Google. Only the "te" captions of captions.jsonl are read (the machine-translated
caption files offered on the same site are not downloaded). Each different caption is kept once.

Both: spaces and invisible characters are tidied (textutil.tidy); a text is dropped when it is
not Telugu (textutil.is_telugu, 90% of words), when more than 10% of its words are malformed, or
when the same text was already written.

Writes
  <raw_dir>/rxr/*.jsonl.gz, <raw_dir>/xm3600/captions.zip      (skipped when already there)
  <clean_dir>/rxr/rxr_<split>.txt       one direction per paragraph, a blank line between
  <clean_dir>/xm3600/captions.txt       one caption per line
  <clean_dir>/rxr/clean_stats.tsv, <clean_dir>/xm3600/clean_stats.tsv
"""
import collections, gzip, io, json, os, sys, time, urllib.request, zipfile
from textutil import tidy, is_telugu, badshape_share

UA = {"User-Agent": "research-downloader/1.0"}
RXR = "https://storage.googleapis.com/rxr-data/"
RXR_FILES = ["rxr_train_guide.jsonl.gz", "rxr_val_seen_guide.jsonl.gz", "rxr_val_unseen_guide.jsonl.gz",
             "rxr_test_standard_public_guide.jsonl.gz", "rxr_test_challenge_public_guide.jsonl.gz"]
XM = "https://google.github.io/crossmodal-3600/web-data/captions.zip"

def fetch(url, path):
    if os.path.exists(path) and os.path.getsize(path) > 0: return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    for attempt in range(4):
        try:
            data = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=600).read()
            open(path + ".part", "wb").write(data); os.replace(path + ".part", path)
            print("fetched", url, len(data), flush=True); return
        except Exception as e:
            print("retry", url, e, flush=True); time.sleep(30 * (attempt + 1))
    sys.exit("cannot fetch " + url)

def check(text, seen, c):
    """Tidied text when it is to be kept, else None; counts the reason in c."""
    t = tidy(" ".join(text.split()))
    if not t: c["dropped: empty"] += 1; return None
    if not is_telugu(t): c["dropped: not Telugu"] += 1; return None
    if badshape_share(t) > 0.10: c["dropped: malformed"] += 1; return None
    if t in seen: c["dropped: same text already written"] += 1; return None
    seen.add(t); return t

def stats(path, rows):
    cols = sorted({k for _, c in rows for k in c})
    with open(path, "w", encoding="utf-8") as o:
        o.write("file\t" + "\t".join(k.replace(" ", "_").replace(":", "") for k in cols) + "\n")
        for name, c in rows: o.write(name + "\t" + "\t".join(str(c[k]) for k in cols) + "\n")
        tot = collections.Counter()
        for _, c in rows: tot.update(c)
        if len(rows) > 1: o.write("total\t" + "\t".join(str(tot[k]) for k in cols) + "\n")
    print(open(path, encoding="utf-8").read(), flush=True)

def rxr(raw, out):
    os.makedirs(out, exist_ok=True); seen = set(); rows = []
    for name in RXR_FILES:
        fetch(RXR + name, f"{raw}/{name}")
        c = collections.Counter(); paths = {}
        for line in gzip.open(f"{raw}/{name}", "rt", encoding="utf-8"):
            r = json.loads(line)
            if r["language"] != "te-IN": continue
            c["directions read"] += 1; c["words read"] += len(r["instruction"].split())
            key = r["path_id"] if "path_id" in r else (r["scan"], tuple(r["path"]), round(r["heading"], 4))
            if key not in paths or r["instruction_id"] < paths[key][0]: paths[key] = (r["instruction_id"], r["instruction"])
        c["paths"] = len(paths); kept = []
        for _, text in sorted(paths.values()):
            t = check(text, seen, c)
            if t: kept.append(t); c["directions kept"] += 1; c["words kept"] += len(t.split())
        split = name[len("rxr_"):-len("_guide.jsonl.gz")].replace("_public", "")
        open(f"{out}/rxr_{split}.txt", "w", encoding="utf-8").write("\n\n".join(kept) + "\n")
        rows.append((f"rxr_{split}", c))
    stats(f"{out}/clean_stats.tsv", rows)

def xm3600(raw, out):
    os.makedirs(out, exist_ok=True); fetch(XM, f"{raw}/captions.zip")
    c = collections.Counter(); seen = set(); kept = []
    with zipfile.ZipFile(f"{raw}/captions.zip") as z:
        for line in io.TextIOWrapper(z.open("captions.jsonl"), encoding="utf-8"):
            r = json.loads(line); c["pictures"] += 1
            for cap in r.get("te", {}).get("caption", []):
                c["captions read"] += 1; c["words read"] += len(cap.split())
                t = check(cap, seen, c)
                if t: kept.append(t); c["captions kept"] += 1; c["words kept"] += len(t.split())
    open(f"{out}/captions.txt", "w", encoding="utf-8").write("\n".join(kept) + "\n")
    stats(f"{out}/clean_stats.tsv", [("captions", c)])

if __name__ == "__main__":
    raw, clean = sys.argv[1:3]
    rxr(f"{raw}/rxr", f"{clean}/rxr")
    xm3600(f"{raw}/xm3600", f"{clean}/xm3600")
