"""Fetch the page scans behind the human-checked test lines (for testing the line cutter).

    <ocr-env>/python bench_pages.py list  <hf dir> <out dir>       writes <out>/pages.tsv (book, page number)
    <pdf-env>/python bench_pages.py fetch <out dir>                downloads the books from Wikimedia Commons
                                                                    and writes the pages as PNG files

The test set names a page as <book>_pNNNN. Whether NNNN counts from 0 or 1 is not documented, so
each page is written twice: <book>_pNNNN_o0.png (NNNN counted from 0) and _o1.png (from 1);
cut_test.py keeps whichever fits the reference text. A scanned page is written at the
resolution of the scan; a page that is not one image is drawn at 300 dpi.
"""
import os, re, sys, time, urllib.parse, urllib.request

FILES = {
    "2015_385293_Paarijaata_Paharanamu": "2015.385293.Paarijaata-Paharanamu.pdf",
    "Manimalikalu": "Manimalikalu.pdf",
    "The_Verses_Of_Vemana_1911": "The_Verses_Of_Vemana_(1911).pdf",
    "Thobithu": "Thobithu.pdf",
    "Thraitha_Sakha_Panchangam_Total": "Thraitha_Sakha_Panchangam_Total.pdf",
    "Tulasyupakhyanamu_Chilakapati_Venkataramanija_Sarma_1902": "Tulasyupakhyanamu_Chilakapati_Venkataramanija_Sarma_1902.pdf",
    "Upanyaasapayoonidhi_1911": "Upanyaasapayoonidhi_(1911).pdf",
    "Uttara_Ramayanamu_Kankanti_Paparaju": "Uttara_Ramayanamu_Kankanti_Paparaju.pdf",
    "Varavikrayamu_1921": "Varavikrayamu_-1921.pdf",
    "Vasistha_Ramayanamu_dvipada_kavyamu": "Vasistha_Ramayanamu_dvipada_kavyamu.pdf",
    "Vavilala_Somayajulu_Sahityam_1": "Vavilala_Somayajulu_Sahityam-1.pdf",
    "Vavilala_Somayajulu_Sahityam_2_Natakalu": "Vavilala_Somayajulu_Sahityam-2_Natakalu.pdf",
    "Vavilala_Somayajulu_Sahityam_3_Anuvadalu_Bala_Sahityam": "Vavilala_Somayajulu_Sahityam-3_-_Anuvadalu,_Bala_Sahityam.pdf",
    "Vavilala_Somayajulu_Sahityam_4_Vyasalu": "Vavilala_Somayajulu_Sahityam-4_Vyasalu.pdf",
}
UA = {"User-Agent": "research-downloader/1.0"}

def list_pages(hf, out):
    import pyarrow.parquet as pq
    os.makedirs(out, exist_ok=True)
    t = pq.read_table(f"{hf}/telugu-line-ocr-bench/data/test-00000-of-00001.parquet", columns=["slug", "source_file"]).to_pylist()
    pages = sorted({(r["source_file"], int(re.search(r"_p(\d+)$", r["slug"]).group(1))) for r in t})
    with open(f"{out}/pages.tsv", "w") as o:
        for b, p in pages: o.write(f"{b}\t{p}\n")
    print(len(pages), "pages of", len({b for b, _ in pages}), "books")

def fetch(out):
    import pymupdf
    pymupdf.TOOLS.mupdf_display_errors(False)
    os.makedirs(f"{out}/pdf", exist_ok=True); os.makedirs(f"{out}/png", exist_ok=True)
    want = {}
    for l in open(f"{out}/pages.tsv"):
        b, p = l.split("\t"); want.setdefault(b, []).append(int(p))
    for b, pages in sorted(want.items()):
        if b not in FILES: print("no file known for", b, len(pages), "pages"); continue
        pdf = f"{out}/pdf/{b}.pdf"
        if not os.path.exists(pdf):
            url = "https://commons.wikimedia.org/wiki/Special:FilePath/" + urllib.parse.quote(FILES[b])
            for attempt in range(4):
                try:
                    data = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=300).read()
                    open(pdf + ".part", "wb").write(data); os.replace(pdf + ".part", pdf); break
                except Exception as e:
                    print("retry", b, e, flush=True); time.sleep(30 * (attempt + 1))
            time.sleep(5)
        if not os.path.exists(pdf): print("FAILED", b); continue
        doc = pymupdf.open(pdf); n = 0
        for p in pages:
            for off in (0, 1):
                i = p - off
                if not 0 <= i < len(doc): continue
                page = doc[i]; ims = page.get_images(full=True)
                if len(ims) == 1 and not page.get_text("words"):
                    pix = pymupdf.Pixmap(doc, ims[0][0])
                    if pix.colorspace is None or pix.n - pix.alpha != 1 or pix.alpha: pix = pymupdf.Pixmap(pymupdf.csGRAY, pix) if pix.colorspace else page.get_pixmap(dpi=300, colorspace=pymupdf.csGRAY, alpha=False)
                    kind = "scan"
                else:
                    pix = page.get_pixmap(dpi=300, colorspace=pymupdf.csGRAY, alpha=False); kind = "drawn"
                pix.save(f"{out}/png/{b}_p{p:04d}_o{off}.png"); n += 1
        print(b, len(doc), "pages in file,", n, "written, last kind", kind, pix.width, "x", pix.height, flush=True)

def fetch_djvu(out, book="TeluguVariJanapadaKalarupalu", width=1920):
    """This book is a DjVu file kept on Telugu Wikisource itself; its pages are fetched as the page pictures
    that Wikisource serves (1920 pixels wide, one request every 3 seconds)."""
    os.makedirs(f"{out}/png", exist_ok=True)
    base = f"https://thumb.wikimedia.org/wikisource/te/thumb/c/c4/{book}.djvu/page%d-{width}px-{book}.djvu.jpg"
    pages = [int(l.split("\t")[1]) for l in open(f"{out}/pages.tsv") if l.split("\t")[0] == book]
    got = 0
    for p in pages:
        for off in (0, 1):
            f = f"{out}/png/{book}_p{p:04d}_o{off}.jpg"
            if os.path.exists(f) or p + 1 - off < 1: continue
            for attempt in range(5):
                try:
                    data = urllib.request.urlopen(urllib.request.Request(base % (p + 1 - off), headers=UA), timeout=120).read()
                    open(f, "wb").write(data); got += 1; break
                except Exception as e:
                    print("retry", p, off, e, flush=True); time.sleep(60 * (attempt + 1))
            time.sleep(3)
    print(book, got, "page pictures fetched", flush=True)

if __name__ == "__main__":
    if sys.argv[1] == "list": list_pages(sys.argv[2], sys.argv[3])
    elif sys.argv[1] == "djvu": fetch_djvu(sys.argv[2])
    else: fetch(sys.argv[2])
