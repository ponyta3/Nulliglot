"""Pick test pages of every test PDF, convert them, render them at 300 dpi and write the per-line crop boxes for OCR.
Usage: python -I make_testset.py <data_dir> [--only key,key] [--reconvert]
  --reconvert : keep the page choice and the images, only redo the conversion (after a table/engine change)
Output: data/test/<key>/{pages.json, pNNNN.json, pNNNN.txt, pNNNN.png}, data/test/testset.json"""
import json, os, re, sys, warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
warnings.filterwarnings("ignore")
import pymupdf
from legacy2uni.extract import FontIndex
from legacy2uni.pipeline import Converter, convert_page, paragraphs
pymupdf.TOOLS.mupdf_display_errors(False)
D = sys.argv[1]; SP = os.path.dirname(D.rstrip("/")) + "/../r2_longtail"
SP = os.path.normpath(os.path.join(D, "..", "..", "r2_longtail"))
EXTRA = {
 "ts2017": dict(source="TS Assembly", year=2017, host="archive.org", item="(telanganalegislature item of 11-03-2017, earlier sample)", pdf=f"{SP}/samp/tg2017.pdf", djvu=None),
 "nas_ia": dict(source="Syed Naseer Ahamed", year=None, host="archive.org", item="(uploader naseerahamedsyed, earlier sample 08)", pdf=f"{SP}/samp2/08_naseerahamedsyed.pdf", djvu=None),
 "tsc_jaya": dict(source="TS Lang&Culture Dept", year=None, host="commons.wikimedia.org", item="File:జయజయోస్తు తెలంగాణ.pdf", pdf=f"{SP}/cm/jaya.pdf", djvu=None),
 "dik_soc": dict(source="DIKSHA AP textbook", year=None, host="diksha.gov.in", item="AP social studies textbook chapter (earlier sample ap_soc_tb_0)", pdf=f"{SP}/dk/ap_soc_tb_0.pdf", djvu=None),
 "dik_tel": dict(source="DIKSHA AP textbook", year=None, host="diksha.gov.in", item="AP Telugu textbook chapter (earlier sample ap_tel_tb_0)", pdf=f"{SP}/dk/ap_tel_tb_0.pdf", djvu=None),
 "dik_sci": dict(source="DIKSHA AP textbook", year=None, host="diksha.gov.in", item="AP science textbook chapter (earlier sample ap_sci_tb_0)", pdf=f"{SP}/dk/ap_sci_tb_0.pdf", djvu=None),
}
NPAGES = 4
TEL = re.compile(r"[ఀ-౿-]")

def main():
    man = json.load(open(f"{D}/manifest.json")); man.update(EXTRA)
    only = set(sys.argv[sys.argv.index("--only") + 1].split(",")) if "--only" in sys.argv else None
    recon = "--reconvert" in sys.argv; out = f"{D}/test"; os.makedirs(out, exist_ok=True); summary = {}
    if os.path.exists(f"{out}/testset.json"): summary = json.load(open(f"{out}/testset.json"))
    for key, m in sorted(man.items()):
        if only and key not in only: continue
        if not os.path.exists(m["pdf"]): continue
        od = f"{out}/{key}"; os.makedirs(od, exist_ok=True)
        try: doc = pymupdf.open(m["pdf"])
        except Exception as e: print(key, "open error", e); continue
        conv = Converter(); fidx = FontIndex(doc); pf = f"{od}/pages.json"
        if recon and os.path.exists(pf): sel = json.load(open(pf))["pages"]; counts = None
        else:
            counts = []
            for p in range(len(doc)):
                try: pg = convert_page(conv, doc, p, fidx, doc_id=key)
                except Exception as e: counts.append(0); continue
                n = sum(len(TEL.findall(l["text"])) for l in pg["lines"] if l["fam"] in conv.T or l["fam"] == "unknown")
                counts.append(n)
            cand = [p for p, n in enumerate(counts) if n >= 500]
            if len(cand) < NPAGES: cand = [p for p, n in enumerate(counts) if n >= 150]
            sel = sorted({cand[int(len(cand) * (2 * i + 1) / (2 * NPAGES))] for i in range(NPAGES)}) if cand else []
            json.dump(dict(pages=sel, counts=counts), open(pf, "w"))
        for p in sel:
            pg = convert_page(conv, doc, p, fidx, doc_id=key); paras = paragraphs(pg)
            json.dump(pg, open(f"{od}/p{p:04d}.json", "w"), ensure_ascii=False)
            open(f"{od}/p{p:04d}.txt", "w", encoding="utf8").write("\n\n".join(paras) + "\n")
            if not os.path.exists(f"{od}/p{p:04d}.png"):
                doc[p].get_pixmap(dpi=300, colorspace=pymupdf.csGRAY, alpha=False).save(f"{od}/p{p:04d}.png")
        fams = {f"{k[1]}": v for k, v in conv.cache.items()}
        summary[key] = dict(source=m["source"], year=m.get("year"), host=m.get("host"), item=m.get("item"), file=m.get("file"), pdf=m["pdf"], djvu=m.get("djvu"),
                            npages=len(doc), pages=sel, legacy_pages=(sum(1 for n in counts if n >= 150) if counts is not None else summary.get(key, {}).get("legacy_pages")), fonts=fams)
        print(key, len(doc), "pages; test pages", sel, "families", sorted(set(fams.values())), flush=True)
        json.dump(summary, open(f"{out}/testset.json", "w"), ensure_ascii=False, indent=1)

if __name__ == "__main__": main()
