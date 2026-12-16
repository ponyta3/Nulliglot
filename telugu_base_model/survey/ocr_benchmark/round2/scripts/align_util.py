"""Word-by-word status from the pilot's alignment (same opcodes, same free leading/trailing OCR words, same
split-tolerant regrouping as score.score_page), so per-word statistics add up to the split-tolerant WER numerator."""
import json, os, sys
from rapidfuzz.distance import Levenshtein as L
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from score import region_cost, load_hyp
from textnorm import toks, dehyphen

def regions(ref, hyp):
    """Yield (tag, i1, i2, j1, j2, cost): tag 'eq' or 'err'; hyp words outside all regions are the free header/footer."""
    ops = [(o.tag, o.src_start, o.src_end, o.dest_start, o.dest_end) for o in L.opcodes(ref, hyp)]
    while ops and ops[0][0] == "insert": ops.pop(0)
    while ops and ops[-1][0] == "insert": ops.pop()
    if ops and ops[0][0] == "replace" and ops[0][4] - ops[0][3] > ops[0][2] - ops[0][1]:
        t, i1, i2, j1, j2 = ops[0]; ops[0] = (t, i1, i2, j2 - (i2 - i1), j2)
    if ops and ops[-1][0] == "replace" and ops[-1][4] - ops[-1][3] > ops[-1][2] - ops[-1][1]:
        t, i1, i2, j1, j2 = ops[-1]; ops[-1] = (t, i1, i2, j1, j1 + (i2 - i1))
    out = []; k = 0
    while k < len(ops):
        if ops[k][0] == "equal":
            out.append(("eq",) + ops[k][1:] + (0,)); k += 1; continue
        k2 = k
        while k2 < len(ops) and ops[k2][0] != "equal": k2 += 1
        i1, j1, i2, j2 = ops[k][1], ops[k][3], ops[k2 - 1][2], ops[k2 - 1][4]
        nr, nh = i2 - i1, j2 - j1
        c = region_cost(ref[i1:i2], hyp[j1:j2]) if nr <= 60 and nh <= 60 else max(nr, nh)
        out.append(("eq" if c == 0 else "err", i1, i2, j1, j2, c)); k = k2
    return out

def word_status(ref, hyp):
    """ref_ok[i], hyp_ok[j] in {1 correct, 0 in an error region}; hyp_ok[j] = -1 for free leading/trailing words."""
    rs = [0] * len(ref); hs = [-1] * len(hyp)
    for tag, i1, i2, j1, j2, c in regions(ref, hyp):
        v = 1 if tag == "eq" else 0
        for i in range(i1, i2): rs[i] = v
        for j in range(j1, j2): hs[j] = v
    return rs, hs

def hyp_tokens_by_line(path):
    """Tokens of an OCR page exactly as score.load_hyp makes them, each with the index of the line it came from.
    A word hyphenated across a line end (joined by textnorm.dehyphen) belongs to the earlier line."""
    import re
    data = json.load(open(path)); texts = [" ".join(w[0] for w in l["words"]) for l in data]
    out = []; owner = []; carry = None
    for k, t in enumerate(texts):
        ts = toks(t)
        if carry is not None and ts:
            out[-1] = toks(carry + ts[0])[0] if toks(carry + ts[0]) else out[-1]; ts = ts[1:]
        carry = None
        for x in ts: out.append(x); owner.append(k)
        if k + 1 < len(texts) and re.search(r"[\u0c00-\u0c7f][-\u2010\u2011\u00ad=]+[ \t]*$", t) and re.match(r"[ \t]*[\u0c00-\u0c7f]", texts[k + 1]) and out:
            carry = out[-1]
    ref = load_hyp(path)[0]
    if out != ref:      # rare tokenisation corner: fall back to proportional ownership so counts still add up
        owner = [owner[min(len(owner) - 1, round(i * len(owner) / max(1, len(ref))))] if owner else 0 for i in range(len(ref))]; out = ref
    return out, owner, data

def load_bench(bdir):
    """bench.json with the pilot's manual corrections (data/overrides.json: one year/era, one genre) applied, as report.py does."""
    bench = json.load(open(f"{bdir}/bench.json")); ov = os.path.join(os.path.dirname(os.path.abspath(bdir)), "overrides.json")
    if os.path.exists(ov):
        for b, v in json.load(open(ov)).items(): bench[b].update(v)
    return bench
