"""Surya 2.5 (code Apache-2.0, weights OpenRAIL-M) full-page OCR through its CLI and a local llama.cpp server.
Each output block is stored as one "line". Run with HOME pointed inside the work directory.
Usage: run_surya.py <benchdir> <outdir> <surya_ocr_binary> <tmpdir>"""
import html, json, os, re, shutil, subprocess, sys, time
bdir, out, binary, tmp = sys.argv[1:5]
bench = json.load(open(f"{bdir}/bench.json")); t0 = time.time()
def text(h):
    h = re.sub(r"<br\s*/?>", "\n", h); h = re.sub(r"</(td|th)>", " ", h); h = re.sub(r"<[^>]+>", "", h)
    return html.unescape(h)
for b, m in sorted(bench.items()):
    todo = [p for p in sorted(m["pages"]) if not os.path.exists(f"{out}/{b}/{p}.json")]
    if not todo: continue
    src = f"{tmp}/in/{b}"; dst = f"{tmp}/out/{b}"; shutil.rmtree(src, ignore_errors=True); os.makedirs(src); os.makedirs(dst, exist_ok=True)
    for p in todo:
        f = next(f"{bdir}/{b}/{p}.{e}" for e in ("png", "jpg") if os.path.exists(f"{bdir}/{b}/{p}.{e}"))
        os.symlink(os.path.abspath(f), f"{src}/{p}{os.path.splitext(f)[1]}")
    r = subprocess.run([binary, src, "--output_dir", dst, "--keep_server"], capture_output=True, text=True)
    res = {}
    for root, _, files in os.walk(dst):
        if "results.json" in files: res.update(json.load(open(os.path.join(root, "results.json"))))
    os.makedirs(f"{out}/{b}", exist_ok=True)
    for p in todo:
        if p not in res: print("  missing", b, p, r.stderr[-300:]); continue
        lines = [{"label": bl.get("label"), "conf": bl.get("confidence"), "words": [[w, -1] for w in text(bl.get("html") or "").split()]} for bl in res[p][0]["blocks"]]
        json.dump(lines, open(f"{out}/{b}/{p}.json", "w"), ensure_ascii=False)
    print(b, f"{time.time()-t0:.0f}s", flush=True)
