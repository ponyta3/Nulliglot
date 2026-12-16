"""Run one Tesseract configuration over every benchmark page. Output <outdir>/<book>/<page>.json = list of lines,
each {"bbox":[l,t,r,b], "words":[[text, conf, l, t, r, b], ...]}.
Usage: run_tess.py <benchdir> <outdir> <tessdata_dir> <lang> <psm> [sauvola]"""
import csv, io, json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
bdir, out, tessdata, lang, psm = sys.argv[1:6]; sau = len(sys.argv) > 6
bench = json.load(open(f"{bdir}/bench.json"))
def one(job):
    b, p, dpi = job
    dst = f"{out}/{b}/{p}.json"
    if os.path.exists(dst): return
    img = next(f"{bdir}/{b}/{p}.{e}" for e in ("png", "jpg") if os.path.exists(f"{bdir}/{b}/{p}.{e}"))
    cmd = ["tesseract", img, "stdout", "--tessdata-dir", tessdata, "-l", lang, "--psm", psm, "--dpi", str(min(600, max(70, dpi)))]
    if sau: cmd += ["-c", "thresholding_method=2"]
    cmd += ["-c", "tessedit_create_tsv=1"]
    r = subprocess.run(cmd, capture_output=True, text=True, env=dict(os.environ, OMP_THREAD_LIMIT="1"))
    lines = {}
    for row in csv.reader(io.StringIO(r.stdout), delimiter="\t", quoting=csv.QUOTE_NONE):
        if len(row) < 12 or row[0] != "5" or not row[11].strip(): continue
        k = (int(row[2]), int(row[3]), int(row[4])); l, t, w, h = map(int, row[6:10])
        lines.setdefault(k, []).append([row[11], float(row[10]), l, t, l + w, t + h])
    res = [{"bbox": [min(w[2] for w in ws), min(w[3] for w in ws), max(w[4] for w in ws), max(w[5] for w in ws)], "words": ws} for k, ws in sorted(lines.items())]
    os.makedirs(os.path.dirname(dst), exist_ok=True); json.dump(res, open(dst, "w"), ensure_ascii=False)
jobs = [(b, p, v.get("dpi") or round(v["w"] / 6.4)) for b, m in bench.items() for p, v in m["pages"].items()]
with ThreadPoolExecutor(12) as ex: list(ex.map(one, jobs))
print(out, "pages", len(jobs))
