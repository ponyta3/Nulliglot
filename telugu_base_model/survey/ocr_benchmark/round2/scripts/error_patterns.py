"""Most frequent error patterns of one system: code-point-level differences inside the word-level error regions
that remain after split-tolerant scoring. Usage: error_patterns.py <benchdir> <ocr_system_dir> [held|seen|all] [topn]"""
import json, os, sys, collections, unicodedata
from rapidfuzz.distance import Levenshtein as L
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from score import score_page, load_hyp
from textnorm import toks
bdir, sdir = sys.argv[1:3]; which = sys.argv[3] if len(sys.argv) > 3 else "all"; topn = int(sys.argv[4]) if len(sys.argv) > 4 else 40
bench = json.load(open(f"{bdir}/bench.json"))
VS = set("ాిీుూృౄెేైొోౌ"); CONS = {chr(c) for c in range(0x0C15, 0x0C3A)}; TDIG = set("౦౧౨౩౪౫౬౭౮౯")
def cls(a, b):
    s = a + b
    if not a.strip() and not b.strip(): return "spacing only"
    if "ఁ" in s: return "arasunna (ఁ) dropped / added / read as ం or other"
    if (set(a) & TDIG or a.isdigit()) and (set(b) & TDIG or b.isdigit() or not b) or (set(b) & TDIG and not a): return "numerals (Telugu vs Arabic digits, or digit misread)"
    if a.replace(" ", "") == b.replace(" ", ""): return "spacing only"
    if "్ర" in a and "్ర" not in b or "్ర" in b and "్ర" not in a or (a == "ర" and "్" in b) : return "subscript ra (్ర) dropped / added"
    if "్" in s and (len(a) != len(b) or any(c in CONS for c in s)): return "conjunct / subscript consonant or virama (్) wrong"
    if a in ("ం", "") and b in ("ం", "") : return "anusvara (ం) dropped / added"
    if set(a) <= VS | {""} and set(b) <= VS | {""}: return "vowel sign wrong / dropped / added"
    if len(a) == 1 and len(b) == 1 and a in CONS and b in CONS: return "consonant confused with another consonant"
    if any(c in VS for c in s) and any(c in CONS for c in s): return "consonant + vowel sign (whole akshara) wrong"
    if all(ord(c) < 128 for c in s): return "Latin letters / ASCII"
    if not a: return "extra letters inserted"
    if not b: return "letters dropped"
    return "other"
pat = collections.Counter(); classes = collections.Counter(); ex = collections.defaultdict(list); nreg = wordins = worddel = 0
for b, m in bench.items():
    if which == "held" and not m["held_out"] or which == "seen" and m["held_out"]: continue
    for p in m["pages"]:
        f = f"{sdir}/{b}/{p}.json"
        if not os.path.exists(f): continue
        ref = toks(open(f"{bdir}/{b}/{p}.gt.txt", encoding="utf8").read()); hyp, _ = load_hyp(f)
        _, regions = score_page(ref, hyp, True)
        for R, H, c in regions:
            if c == 0: continue
            nreg += 1
            if not H: worddel += len(R); classes["whole word(s) missing from OCR"] += 1; continue
            if not R: wordins += len(H); classes["extra word(s) in OCR (not in ground truth)"] += 1; continue
            a, h = " ".join(R), " ".join(H)
            if len(a) > 3 * len(h) + 12 or len(h) > 3 * len(a) + 12: classes["long garbled / misaligned stretch"] += 1; continue
            for o in L.opcodes(a, h):
                if o.tag == "equal": continue
                x, y = a[o.src_start:o.src_end], h[o.dest_start:o.dest_end]
                k = cls(x, y); classes[k] += 1
                if k == "spacing only": continue          # spacing is reported as a class, not ranked as a pattern
                pat[(x, y)] += 1
                if len(ex[(x, y)]) < 3: ex[(x, y)].append(f"{a} → {h}")
tot = sum(classes.values())
print(f"books: {which}; error regions {nreg}; classified differences {tot}\n")
print("| Error class | Count | Share |\n|---|---|---|")
for k, v in classes.most_common(): print(f"| {k} | {v} | {100*v/tot:.1f}% |")
name = lambda s: "∅" if s == "" else "␣" if s == " " else s
print(f"\n| # | Ground truth | OCR | Count | Class | Example (ground truth → OCR) |\n|---|---|---|---|---|---|")
for i, ((x, y), v) in enumerate(pat.most_common(topn), 1):
    print(f"| {i} | {name(x)} | {name(y)} | {v} | {cls(x, y)} | {ex[(x, y)][0]} |")
