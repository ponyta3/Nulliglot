"""Convert legacy-font Telugu PDF pages to Unicode text.
Usage: python -I convert_pdf.py file.pdf out_dir [--pages 3,7,12 | --all] [--render DPI] [--debug]
Writes out_dir/pNNNN.json (lines with boxes, per-word raw codes), pNNNN.txt (paragraph text, headers/footers dropped)
and with --render also pNNNN.png (page image used for OCR / inspection)."""
import json, os, sys, warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
warnings.filterwarnings("ignore")
import pymupdf
from legacy2uni.extract import FontIndex
from legacy2uni.pipeline import Converter, convert_page, paragraphs
pymupdf.TOOLS.mupdf_display_errors(False)

def main():
    a = sys.argv[1:]; pdf, out = a[0], a[1]; os.makedirs(out, exist_ok=True)
    doc = pymupdf.open(pdf); pages = list(range(len(doc)))
    if "--pages" in a: pages = [int(x) for x in a[a.index("--pages") + 1].split(",")]
    dpi = int(a[a.index("--render") + 1]) if "--render" in a else 0
    conv = Converter(); fidx = FontIndex(doc)
    for p in pages:
        pg = convert_page(conv, doc, p, fidx, doc_id=pdf); paras = paragraphs(pg)
        json.dump(pg, open(f"{out}/p{p:04d}.json", "w"), ensure_ascii=False)
        open(f"{out}/p{p:04d}.txt", "w", encoding="utf8").write("\n\n".join(paras) + "\n")
        if dpi: doc[p].get_pixmap(dpi=dpi, colorspace=pymupdf.csGRAY, alpha=False).save(f"{out}/p{p:04d}.png")
        if "--debug" in a:
            for l in pg["lines"]: print(f"[{l['fam']:6}|{l.get('role','')[:2]}] {l['text']}")
    json.dump({f"{k[1]}|{k[2]}": v for k, v in conv.cache.items()}, open(f"{out}/fonts.json", "w"), ensure_ascii=False, indent=1)

if __name__ == "__main__": main()
