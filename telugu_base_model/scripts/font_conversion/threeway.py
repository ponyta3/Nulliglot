"""Three-way comparison on the same pages: font conversion vs line OCR (HF model on 300 dpi renders) vs Internet Archive OCR text.
Usage: python -I threeway.py <test_dir> <out.json> [--split dev|test|all]
Unit = one converted word that contains Telugu, on lines read with a legacy table.
  vs HF : the OCR line with the same box.           vs IA : the IA OCR line of that page that best matches the converted line
          (IA has its own line segmentation; extra IA words before/after the matched stretch are free).
Each converted word is 'agree' or 'differ' against each OCR; a difference that is only a word split/join counts as agree.
Tallies: all three agree | conv=HF, IA differs | conv=IA, HF differs | conv differs from both (then: do HF and IA agree with each other?)."""
import json, os, sys, collections, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rapidfuzz import fuzz, process
from textcmp import toks, regions, TE, PUA
from compare import load_pairs

def flags(ct, ot, free_edges=False):
    """Per converted token: True if it lies in a disagreement region (cost > 0). Also returns the hyp tokens aligned to each region."""
    bad = [False] * len(ct); regs = []
    R = regions(ct, ot)
    for n, (i1, i2, j1, j2, c) in enumerate(R):
        if c == 0: continue
        if free_edges and i1 == i2 and (j1 == 0 or j2 == len(ot)): continue       # extra OCR words outside the matched stretch
        for i in range(i1, i2): bad[i] = True
        regs.append((i1, i2, " ".join(ot[j1:j2])))
    return bad, regs

def main():
    tdir, outf = sys.argv[1:3]; split = sys.argv[sys.argv.index("--split") + 1] if "--split" in sys.argv else "all"
    ts = json.load(open(f"{tdir}/testset.json")); T = collections.defaultdict(collections.Counter); sites = []
    for key, m in sorted(ts.items()):
        pages = m["pages"]
        if len(pages) < 3: continue
        pages = pages[0::2] if split == "dev" else pages[1::2] if split == "test" else pages
        for p in pages:
            if not os.path.exists(f"{tdir}/{key}/p{p:04d}.ocr.json"): continue
            pg, pairs = load_pairs(tdir, key, p); iaf = f"{tdir}/{key}/p{p:04d}.ia.txt"
            ia_lines = [toks(x) for x in open(iaf, encoding="utf8").read().split("\n")] if os.path.exists(iaf) else None
            if ia_lines is not None:
                ia_lines = [x for x in ia_lines if x]; ia_join = [" ".join(x) for x in ia_lines]
            for li, (l, ot) in enumerate(pairs):
                fam = l["fam"]
                if fam in ("latin", "uni"): continue
                ct = toks(l["text"]); tel = [bool(TE.search(t) or PUA.search(t)) for t in ct]
                if not any(tel) or ot is None: continue
                hf = toks(ot); bh, rh = flags(ct, hf)
                bi = None
                if ia_lines:
                    best = process.extractOne(" ".join(ct), ia_join, scorer=fuzz.partial_ratio)
                    if best and best[1] >= 55:
                        # the IA line may hold two columns: keep the IA stretch aligned to this line
                        bi, ri = flags(ct, ia_lines[best[2]], free_edges=True)
                        if sum(bi) > 0.8 * len(ct) and best[1] < 75: bi = [True] * len(ct); ri = [(0, len(ct), "")]
                    else: bi = [True] * len(ct); ri = [(0, len(ct), "<no IA line>")]
                for g in (("fam", fam), ("src", m["source"]), ("key", key)):
                    c = T[g]
                    for i, t in enumerate(ct):
                        if not tel[i]: continue
                        c["words"] += 1; c["hf_dis"] += bh[i]
                        if bi is not None:
                            c["words_ia"] += 1; c["ia_dis"] += bi[i]
                            c["all_agree"] += (not bh[i] and not bi[i]); c["only_ia_differs"] += (not bh[i] and bi[i])
                            c["only_hf_differs"] += (bh[i] and not bi[i]); c["both_differ"] += (bh[i] and bi[i])
                for i1, i2, h in rh:
                    if not any(tel[i1:i2]) and not TE.search(h): continue
                    ia_txt = None; both_same = None
                    if bi is not None:
                        ia_txt = next((x for a, b, x in ri if a < max(i2, i1 + 1) and b > i1 - (i1 == i2)), None)
                        if ia_txt is None: ia_state = "ia=conv"
                        else: ia_state = "ia=hf" if "".join(ia_txt.split()) == "".join(h.split()) else "ia=other"
                    else: ia_state = "no-ia"
                    sites.append(dict(key=key, page=p, line=li, fam=fam, src=m["source"], i=[i1, i2], conv=" ".join(ct[i1:i2]), hf=h, ia=ia_txt, ia_state=ia_state))
                    for g in (("fam", fam), ("src", m["source"])): T[g]["site_" + ia_state] += 1
    json.dump(dict(split=split, tally={"|".join(k): dict(v) for k, v in T.items()}, sites=sites), open(outf, "w"), ensure_ascii=False)
    print(f"{'group':40} {'words':>6} {'conv!=HF%':>9} | {'words w/ IA':>11} {'conv!=IA%':>9} {'all agree%':>10} {'only IA differs%':>16} {'only HF differs%':>16} {'conv vs both%':>13} | HF-sites: ia=conv ia=hf ia=other")
    for k, c in sorted(T.items()):
        if k[0] == "key": continue
        w = c["words"]; wi = max(1, c["words_ia"])
        print(f"{'|'.join(k)[:40]:40} {w:6} {100*c['hf_dis']/max(1,w):9.2f} | {c['words_ia']:11} {100*c['ia_dis']/wi:9.2f} {100*c['all_agree']/wi:10.2f} {100*c['only_ia_differs']/wi:16.2f} {100*c['only_hf_differs']/wi:16.2f} {100*c['both_differ']/wi:13.2f} | {c['site_ia=conv']:7} {c['site_ia=hf']:5} {c['site_ia=other']:8}")

if __name__ == "__main__": main()
