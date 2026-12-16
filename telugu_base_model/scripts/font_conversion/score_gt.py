"""Converter accuracy against typed ground truth (Telugu Wikisource proofread pages of the same PDF).
Usage: python -I score_gt.py <test_dir> <out.json> [min_level=4] [--ocr]
Converts EVERY page of each PDF that has ground truth, then per page:
  strict WER  = word-level Levenshtein errors / ground-truth words (punctuation-insensitive, NFC), converter words before the
                first / after the last aligned ground-truth word are free (running header, page number: Wikisource keeps
                them outside the body)
  split WER   = same, but a region whose words differ only in where they are split/joined costs nothing
With --ocr the line-OCR output of the 4 test pages (read in the converter's line order) is scored the same way."""
import json, os, sys, collections, warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
warnings.filterwarnings("ignore")
import pymupdf
from rapidfuzz.distance import Levenshtein as L
from textcmp import toks, region_cost, dehyphen, TE
from legacy2uni.extract import FontIndex
from legacy2uni.pipeline import Converter, convert_page, paragraphs
pymupdf.TOOLS.mupdf_display_errors(False)

def score(ref, hyp):
    ops = [(o.tag, o.src_start, o.src_end, o.dest_start, o.dest_end) for o in L.opcodes(ref, hyp)]
    while ops and ops[0][0] == "insert": ops.pop(0)
    while ops and ops[-1][0] == "insert": ops.pop()
    if ops and ops[0][0] == "replace" and ops[0][4] - ops[0][3] > ops[0][2] - ops[0][1]:
        t, i1, i2, j1, j2 = ops[0]; ops[0] = (t, i1, i2, j2 - (i2 - i1), j2)
    if ops and ops[-1][0] == "replace" and ops[-1][4] - ops[-1][3] > ops[-1][2] - ops[-1][1]:
        t, i1, i2, j1, j2 = ops[-1]; ops[-1] = (t, i1, i2, j1, j1 + (i2 - i1))
    strict = split = 0; regs = []; k = 0
    while k < len(ops):
        if ops[k][0] == "equal": k += 1; continue
        k2 = k
        while k2 < len(ops) and ops[k2][0] != "equal": k2 += 1
        i1, j1, i2, j2 = ops[k][1], ops[k][3], ops[k2 - 1][2], ops[k2 - 1][4]
        strict += max(i2 - i1, j2 - j1); c = region_cost(ref[i1:i2], hyp[j1:j2]) if max(i2 - i1, j2 - j1) <= 60 else max(i2 - i1, j2 - j1)
        split += c
        if c: regs.append((" ".join(ref[i1:i2]), " ".join(hyp[j1:j2]), c))
        k = k2
    return strict, split, regs

def main():
    tdir, outf = sys.argv[1:3]; minlv = int(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[3].isdigit() else 4
    ts = json.load(open(f"{tdir}/testset.json")); res = {}; allregs = []
    for key, m in sorted(ts.items()):
        lf = f"{tdir}/{key}/gt/levels.json"
        if not os.path.exists(lf): continue
        lv = {int(k): v for k, v in json.load(open(lf)).items()}
        doc = pymupdf.open(m["pdf"]); conv = Converter(); fidx = FontIndex(doc); T = collections.Counter(); per = {}
        for p in range(0, len(doc), max(1, len(doc) // 25)):            # let the font decisions see the whole document first
            try: convert_page(conv, doc, p, fidx, doc_id=key)
            except Exception: pass
        for p in sorted(lv):
            if lv[p] < minlv or p >= len(doc): continue
            ref = toks(open(f"{tdir}/{key}/gt/p{p:04d}.gt.txt", encoding="utf8").read())
            ref = [t for t in ref]
            if sum(1 for t in ref if TE.search(t)) < 30: continue
            try: pg = convert_page(conv, doc, p, fidx, doc_id=key)
            except Exception as e: T["page_errors"] += 1; continue
            fams = collections.Counter(l["fam"] for l in pg["lines"] for _ in l["text"].split())
            hyp = toks(dehyphen("\n".join(paragraphs(pg)))); st, sp, regs = score(ref, hyp)
            T["pages"] += 1; T["ref_words"] += len(ref); T["strict"] += st; T["split"] += sp
            per[p] = dict(n=len(ref), strict=st, split=sp, fam=fams.most_common(1)[0][0] if fams else None)
            fam = per[p]["fam"]; T[f"words|{fam}"] += len(ref); T[f"split|{fam}"] += sp; T[f"pages|{fam}"] += 1
            for r in regs: allregs.append(dict(key=key, page=p, fam=fam, gt=r[0], conv=r[1], cost=r[2]))
            if "--ocr" in sys.argv and os.path.exists(f"{tdir}/{key}/p{p:04d}.ocr.json"):
                from compare import load_pairs
                pg2, pairs = load_pairs(tdir, key, p); hy2 = toks(dehyphen("\n".join(o for l, o in pairs if o and l.get("role", "body") == "body" or (o and "role" not in l))))
                st2, sp2, _ = score(ref, hy2); T["ocr_pages"] += 1; T["ocr_ref_words"] += len(ref); T["ocr_split"] += sp2; T["ocr_strict"] += st2
                T["conv_split_same_pages"] += sp; T["conv_strict_same_pages"] += st
        res[key] = dict(total=dict(T), pages=per)
        print(f"{key:14} pages {T['pages']:4} gt words {T['ref_words']:7}  strict WER {100*T['strict']/max(1,T['ref_words']):5.2f}%  split-tolerant WER {100*T['split']/max(1,T['ref_words']):5.2f}%"
              + "".join(f"  [{k[6:]}: {T['pages|'+k[6:]]} pages {100*T['split|'+k[6:]]/max(1,v):.2f}%]" for k, v in T.items() if k.startswith("words|"))
              + (f"  | OCR on {T['ocr_pages']} test pages: split WER {100*T['ocr_split']/max(1,T['ocr_ref_words']):.2f}% vs converter {100*T['conv_split_same_pages']/max(1,T['ocr_ref_words']):.2f}%" if T["ocr_pages"] else ""), flush=True)
    json.dump(dict(res=res, regions=allregs), open(outf, "w"), ensure_ascii=False)

if __name__ == "__main__": main()
