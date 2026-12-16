"""For sampled items only: one metadata call + two ranged reads of the existing OCR text (front 8 KB, middle 48 KB). Usage: fetch_sample.py sample_ids.json outdir"""
import json, sys, os, time, urllib.request, urllib.parse
ids = list(json.load(open(sys.argv[1]))); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
UA = {"User-Agent": "corpus-survey/1.0"}
def get(url, rng=None):
    h = dict(UA)
    if rng: h["Range"] = "bytes=%d-%d" % rng
    for a in range(4):
        try: return urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=90).read()
        except Exception as e:
            code = getattr(e, "code", None); print("ERR", url[-60:], code, repr(e)[:60], flush=True)
            if code in (404, 403, 416): return None
            time.sleep(60 * (a + 1) if code in (429, 503) else 8)
    return None
n = 0
for i in ids:
    f = f"{out}/{i}.json"
    if os.path.exists(f): continue
    b = get("https://archive.org/metadata/" + i)
    if not b: continue
    j = json.loads(b); m = j.get("metadata", {})
    rec = dict(id=i, title=m.get("title"), creator=m.get("creator"), date=m.get("date"), description=m.get("description"), publisher=m.get("publisher"), ocr=m.get("ocr"), ocr_lang=m.get("ocr_parameters"),
               script=m.get("ocr_detected_script"), imagecount=m.get("imagecount"), files={})
    txt = None
    for x in j.get("files", []):
        nm = x["name"]
        for suf in ("_djvu.txt", "_scandata.xml", "_hocr_pageindex.json.gz", "_page_numbers.json"):
            if nm.endswith(suf): rec["files"][suf] = [nm, int(x.get("size", 0))]
        if nm.endswith("_djvu.txt"): txt = (nm, int(x.get("size", 0)))
    if txt and txt[1] > 0:
        u = "https://archive.org/download/%s/%s" % (i, urllib.parse.quote(txt[0]))
        h = get(u, (0, min(txt[1], 12000) - 1)); time.sleep(0.4)
        mid = max(0, txt[1] // 2 - 24000); mm = get(u, (mid, min(txt[1], mid + 48000) - 1))
        if h: open(f"{out}/{i}.head.txt", "wb").write(h)
        if mm: open(f"{out}/{i}.mid.txt", "wb").write(mm)
    json.dump(rec, open(f, "w", encoding="utf8"), ensure_ascii=False); n += 1
    if n % 25 == 0: print(n, flush=True)
    time.sleep(0.6)
print("done", n)
