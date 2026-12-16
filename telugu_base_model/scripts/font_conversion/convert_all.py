"""Convert every PDF of a folder with the old-font converter and report per file.

    python -I convert_all.py <pdf_dir> <out_dir> [--workers 8]

For each <pdf_dir>/<name>.pdf writes <out_dir>/<name>/pNNNN.txt and pNNNN.json (as convert_pdf.py)
and one row in <out_dir>/convert_stats.tsv:
  pages, Telugu words, text lines per font family (anu, anu7, shree0900, uni, latin, unknown),
  share of Telugu-bearing lines whose font could not be read, and the pages on which a
  Creative Commons notice is printed (with the sentence found).
A file that fails is reported with status "error" and does not stop the run.
"""
import argparse, collections, glob, json, os, re, sys, warnings
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
warnings.filterwarnings("ignore")

TEL_WORD = re.compile(r"[ఀ-౿]+")
NOTICE = re.compile(r"creative\s*commons|creativecommons|\bCC[\s\-]*BY\b|క్రియేటివ్\s*కామన్స్", re.I)
FAMS = ("anu", "anu7", "shree0900", "uni", "latin", "unknown")

def one(job):
    pdf, out = job
    name = os.path.basename(pdf)[:-4]
    try:
        import pymupdf
        from legacy2uni.extract import FontIndex
        from legacy2uni.pipeline import Converter, convert_page, paragraphs
        pymupdf.TOOLS.mupdf_display_errors(False)
        d = f"{out}/{name}"; os.makedirs(d, exist_ok=True)
        doc = pymupdf.open(pdf); conv = Converter(); fidx = FontIndex(doc)
        fam = collections.Counter(); words = 0; notices = []
        for p in range(len(doc)):
            pg = convert_page(conv, doc, p, fidx, doc_id=pdf); paras = paragraphs(pg)
            json.dump(pg, open(f"{d}/p{p:04d}.json", "w"), ensure_ascii=False)
            text = "\n\n".join(paras)
            open(f"{d}/p{p:04d}.txt", "w", encoding="utf8").write(text + "\n")
            words += len(TEL_WORD.findall(text))
            for l in pg["lines"]:
                fam[l["fam"] if l["fam"] in FAMS else "other:" + str(l["fam"])] += 1
                if NOTICE.search(l["text"]): notices.append((p + 1, " ".join(l["text"].split())[:200]))
        json.dump({f"{k[1]}|{k[2]}": v for k, v in conv.cache.items()}, open(f"{d}/fonts.json", "w"), ensure_ascii=False, indent=1)
        return name, "ok", len(doc), words, fam, notices
    except Exception as e:
        return name, f"error: {type(e).__name__}: {e}"[:200], 0, 0, collections.Counter(), []

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pdfs"); ap.add_argument("out"); ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    jobs = [(f, a.out) for f in sorted(glob.glob(f"{a.pdfs}/*.pdf"))]
    tot = collections.Counter()
    with Pool(a.workers) as pool, open(f"{a.out}/convert_stats.tsv", "w", encoding="utf8") as rep:
        rep.write("file\tstatus\tpages\ttelugu_words\t" + "\t".join("lines_" + f for f in FAMS) +
                  "\tlines_other\tunknown_share\tnotice_pages\tnotice_text\n")
        for name, status, pages, words, fam, notices in sorted(pool.imap_unordered(one, jobs)):
            legacy = sum(fam[f] for f in ("anu", "anu7", "shree0900", "uni", "unknown"))
            other = sum(v for k, v in fam.items() if k not in FAMS)
            rep.write(f"{name}\t{status}\t{pages}\t{words}\t" + "\t".join(str(fam[f]) for f in FAMS) +
                      f"\t{other}\t{fam['unknown'] / legacy if legacy else 0:.3f}\t"
                      f"{','.join(str(p) for p, _ in notices)}\t{' || '.join(t for _, t in notices)}\n")
            tot["files"] += 1; tot["files " + status[:5]] += 1; tot["pages"] += pages; tot["telugu words"] += words
            tot["files with a Creative Commons notice"] += bool(notices)
            for f in fam: tot["lines " + f] += fam[f]
    for k, v in sorted(tot.items()): print(k, v)

if __name__ == "__main__":
    main()
