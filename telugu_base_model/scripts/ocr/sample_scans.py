"""Fetch a few pages of poorer scans to try the line cutter on (run with the pdf environment).

    python sample_scans.py <out dir> [--pages 10]

Three public-domain books of the Digital Library of India on the Internet Archive (printed
1911, 1944, 1957) and, if a search finds one, a volume of the Assembly debates of 1952 to 1965.
The PDF of each is downloaded and --pages pages spread through the book are written as PNG
at the resolution of the scan.
"""
import argparse, json, os, time, urllib.parse, urllib.request
import pymupdf
pymupdf.TOOLS.mupdf_display_errors(False)
UA = {"User-Agent": "research-downloader/1.0"}
BOOKS = ["in.ernet.dli.2015.333054", "in.ernet.dli.2015.372394", "in.ernet.dli.2015.329075"]

def get(url, timeout=600):
    for attempt in range(4):
        try: return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout).read()
        except Exception as e: print("retry", url[:90], e, flush=True); time.sleep(30 * (attempt + 1))
    return None

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("out"); ap.add_argument("--pages", type=int, default=10)
    a = ap.parse_args()
    os.makedirs(f"{a.out}/pdf", exist_ok=True); os.makedirs(f"{a.out}/png", exist_ok=True)
    ids = list(BOOKS)
    q = '(legislative assembly debates) AND (andhra OR hyderabad) AND language:(tel OR Telugu) AND year:[1952 TO 1965]'
    r = get("https://archive.org/advancedsearch.php?" + urllib.parse.urlencode(dict(q=q, rows=5, output="json") | {"fl[]": "identifier"}) + "&fl[]=title&fl[]=year", 120)
    if r:
        docs = json.loads(r)["response"]["docs"]; print("debates search:", docs, flush=True)
        if docs: ids.append(docs[0]["identifier"])
    for i in ids:
        pdf = f"{a.out}/pdf/{i}.pdf"
        if not os.path.exists(pdf):
            m = get(f"https://archive.org/metadata/{i}/files", 120)
            if not m: continue
            files = [f for f in json.loads(m)["result"] if f["name"].lower().endswith(".pdf")]
            if not files: print("no PDF in", i); continue
            f = min(files, key=lambda f: int(f.get("size", 0)) if "text" not in f.get("format", "").lower() else 10 ** 12)
            print(i, "file", f["name"], f.get("format"), f.get("size"), flush=True)
            data = get(f"https://archive.org/download/{i}/" + urllib.parse.quote(f["name"]))
            if not data: continue
            open(pdf, "wb").write(data); time.sleep(5)
        doc = pymupdf.open(pdf); n = len(doc)
        for k in range(a.pages):
            p = int(n * (0.15 + 0.7 * k / max(1, a.pages - 1)))
            page = doc[p]; ims = page.get_images(full=True)
            if len(ims) == 1:
                pix = pymupdf.Pixmap(doc, ims[0][0])
                if pix.colorspace is None: pix = page.get_pixmap(dpi=300, colorspace=pymupdf.csGRAY, alpha=False)
                elif pix.n - pix.alpha != 1 or pix.alpha: pix = pymupdf.Pixmap(pymupdf.csGRAY, pix)
            else: pix = page.get_pixmap(dpi=300, colorspace=pymupdf.csGRAY, alpha=False)
            pix.save(f"{a.out}/png/{i}_p{p:04d}.png")
        print(i, n, "pages; last written", pix.width, "x", pix.height, flush=True)

if __name__ == "__main__":
    main()
