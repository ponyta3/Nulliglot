"""Score OCR systems against cleaned Wikisource ground truth.
Usage: score.py <benchdir> <ocr_root> <out.json> [system ...]

Per page, after NFC, zero-width removal and punctuation -> space (textnorm.toks):
  strict WER   = (substitutions + deletions + insertions) / reference words, from a word-level Levenshtein alignment.
                 OCR words before the first / after the last reference-aligned word are free (running header, page
                 number, footnotes: Wikisource keeps these outside the body text).
  split WER    = same, but inside every error region a group of 1-3 reference words whose letters equal a group of
                 1-3 OCR words costs nothing (word split/joined at a line end or a spacing difference).
  CER          = character Levenshtein distance over the aligned span / reference characters (single spaces kept).
  tamil-style  = the Tamil pilot's convention (ocr_bench_score.py): of OCR words not at a line edge, the share that
                 is neither a word of the proofread page nor (3+ letters) a substring of its letter stream.
A line-end hyphen joins the word in both reference and OCR (textnorm.dehyphen)."""
import json, os, re, sys, collections, unicodedata
from rapidfuzz.distance import Levenshtein as L
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from textnorm import toks, dehyphen, norm, TE

def region_cost(R, H):
    """Edit cost between word lists with free m:n regrouping (m,n <= 3) when the letters are identical."""
    n, m = len(R), len(H); INF = 10 ** 9
    D = [[INF] * (m + 1) for _ in range(n + 1)]; D[0][0] = 0
    for i in range(n + 1):
        for j in range(m + 1):
            d = D[i][j]
            if d >= INF: continue
            if i < n and D[i + 1][j] > d + 1: D[i + 1][j] = d + 1
            if j < m and D[i][j + 1] > d + 1: D[i][j + 1] = d + 1
            if i < n and j < m:
                c = d + (R[i] != H[j])
                if D[i + 1][j + 1] > c: D[i + 1][j + 1] = c
                for a in (1, 2, 3):
                    if i + a > n: break
                    ra = "".join(R[i:i + a])
                    for b in (1, 2, 3):
                        if j + b > m or (a == 1 and b == 1): continue
                        if ra == "".join(H[j:j + b]) and D[i + a][j + b] > d: D[i + a][j + b] = d
    return D[n][m]

def score_page(ref, hyp, want_pairs=False):
    ops = L.opcodes(ref, hyp)
    ops = [(o.tag, o.src_start, o.src_end, o.dest_start, o.dest_end) for o in ops]
    # free leading / trailing OCR-only words
    while ops and ops[0][0] == "insert": ops.pop(0)
    while ops and ops[-1][0] == "insert": ops.pop()
    if ops and ops[0][0] == "replace" and ops[0][4] - ops[0][3] > ops[0][2] - ops[0][1]:      # header glued to a wrong first word
        t, i1, i2, j1, j2 = ops[0]; ops[0] = (t, i1, i2, j2 - (i2 - i1), j2)
    if ops and ops[-1][0] == "replace" and ops[-1][4] - ops[-1][3] > ops[-1][2] - ops[-1][1]:
        t, i1, i2, j1, j2 = ops[-1]; ops[-1] = (t, i1, i2, j1, j1 + (i2 - i1))
    S = D = I = 0; split = 0; pairs = []; regions = []
    k = 0
    while k < len(ops):
        if ops[k][0] == "equal": k += 1; continue
        k2 = k
        while k2 < len(ops) and ops[k2][0] != "equal": k2 += 1
        i1, j1, i2, j2 = ops[k][1], ops[k][3], ops[k2 - 1][2], ops[k2 - 1][4]
        nr, nh = i2 - i1, j2 - j1
        S += min(nr, nh); D += max(0, nr - nh); I += max(0, nh - nr)
        c = region_cost(ref[i1:i2], hyp[j1:j2]) if nr <= 60 and nh <= 60 else max(nr, nh)
        split += c
        if want_pairs: regions.append((ref[i1:i2], hyp[j1:j2], c))
        k = k2
    hs = ops[0][3] if ops else 0; he = ops[-1][4] if ops else 0
    rs, hs_ = " ".join(ref), " ".join(hyp[hs:he])
    return dict(n=len(ref), sub=S, dele=D, ins=I, err=S + D + I, err_split=split, cd=L.distance(rs, hs_), cn=len(rs),
                hyp_used=he - hs, hyp_total=len(hyp)), regions

def tamil_style(ref_tokens, lines):
    truth = set(ref_tokens); stream = "".join(ref_tokens)
    ls = [l for l in lines if l]
    for end in (0, -1):
        if len(ls) > 3 and len("".join(ls[end])) < 30: ls = ls[1:] if end == 0 else ls[:-1]
    w = ok = sp = 0
    for l in ls:
        for x in l[1:-1]:
            for t in toks(x):
                if not TE.search(t): continue
                w += 1
                if t in truth: ok += 1
                elif len(t) >= 3 and t in stream: sp += 1
    return w, ok, sp

def load_hyp(path):
    lines = [[w[0] for w in l["words"]] for l in json.load(open(path))]
    text = dehyphen("\n".join(" ".join(l) for l in lines))
    return toks(text), lines

if __name__ == "__main__":
    bdir, root, out = sys.argv[1:4]
    systems = sys.argv[4:] or sorted(d for d in os.listdir(root) if os.path.isdir(f"{root}/{d}"))
    bench = json.load(open(f"{bdir}/bench.json")); res = {}
    for s in systems:
        res[s] = {}
        for b, m in bench.items():
            for p in m["pages"]:
                f = f"{root}/{s}/{b}/{p}.json"
                if not os.path.exists(f): continue
                ref = toks(open(f"{bdir}/{b}/{p}.gt.txt", encoding="utf8").read())
                hyp, lines = load_hyp(f)
                r, _ = score_page(ref, hyp)
                r["tw"], r["tok"], r["tsp"] = tamil_style(ref, lines)
                res[s][f"{b}/{p}"] = r
        T = collections.Counter()
        for r in res[s].values(): T.update({k: v for k, v in r.items()})
        if T["n"]:
            print(f"{s:28} pages {len(res[s]):3} words {T['n']:6}  strict WER {100*T['err']/T['n']:5.1f}%  split-tolerant {100*T['err_split']/T['n']:5.1f}%"
                  f"  CER {100*T['cd']/T['cn']:5.1f}%  tamil-style real mistakes {100*(T['tw']-T['tok']-T['tsp'])/max(1,T['tw']):5.1f}%")
    json.dump(res, open(out, "w"))
