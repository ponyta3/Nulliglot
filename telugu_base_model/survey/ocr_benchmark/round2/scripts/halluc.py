"""Hallucination / omission profile of an OCR system, separated from character-level slips.
All counts come from the pilot's alignment (align_util.regions) after the adjA normalisation (digits, arasunna, ళ్ళ),
so ground-truth conventions are not counted as inventions.

Per error region (reference words R, OCR words H, after free regrouping):
  * words are paired inside the region by a second word-level alignment on character similarity;
  * pair with normalised character distance <= 0.34      -> "character slip"   (visibly the same word, a few signs wrong)
      - and the OCR word is a known Telugu word            -> "slip into a real word" (silent: looks valid)
  * pair with distance > 0.34                             -> "word replaced"
      - and the OCR word is a known Telugu word not on the page -> "replaced by a real word not on the page" (invention)
  * unpaired OCR words                                    -> "inserted"; known Telugu word not on the page -> "inserted real word"
  * unpaired reference words                              -> "missing"
Known Telugu word = occurs >= 2 times in the proofread Wikisource training lines (hf_train_lines.jsonl.gz), adjA-normalised.
Skips: a run of >= 6 consecutive reference words that are missing/replaced with < 25 % character similarity to what OCR
       put there = "lost stretch". If the stretch is found elsewhere in the OCR page (partial ratio >= 80) it is a
       reading-order error ("moved"), else a "skipped/garbled stretch".
Line recall: share of ground-truth lines (>= 3 words) with at least half their words correct.
Loops: pages where one 4-word sequence occurs >= 4 times in the OCR but < 2 times in the reference, pages stopped by
       the token limit, and pages whose OCR body is > 1.3x the reference length.
Usage: halluc.py <benchdir> <lexicon_lines.jsonl.gz> <name>=<dir> ..."""
import collections, gzip, json, os, sys
from rapidfuzz.distance import Levenshtein as L
from rapidfuzz import fuzz
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from align_util import regions, load_bench
from score import load_hyp
from score2 import adjA
from textnorm import toks, dehyphen, TE

def lexicon(path):
    c = collections.Counter()
    with gzip.open(path, "rt", encoding="utf8") as f:
        for l in f: c.update(adjA(toks(json.loads(l)[3])))
    return {w for w, n in c.items() if n >= 2 and TE.search(w)}

def nd(a, b): return L.distance(a, b) / max(len(a), len(b), 1)

def pair(R, H):
    """Pairs (r, h), unpaired r, unpaired h inside one error region, by a DP on character distance."""
    n, m = len(R), len(H); INF = 1e9
    D = [[INF] * (m + 1) for _ in range(n + 1)]; B = [[None] * (m + 1) for _ in range(n + 1)]; D[0][0] = 0
    for i in range(n + 1):
        for j in range(m + 1):
            d = D[i][j]
            if d >= INF: continue
            if i < n and d + 1 < D[i + 1][j]: D[i + 1][j] = d + 1; B[i + 1][j] = "d"
            if j < m and d + 1 < D[i][j + 1]: D[i][j + 1] = d + 1; B[i][j + 1] = "i"
            if i < n and j < m:
                c = d + 2 * nd(R[i], H[j]) * 0.999
                if c < D[i + 1][j + 1]: D[i + 1][j + 1] = c; B[i + 1][j + 1] = "s"
    i, j = n, m; ps = []; ur = []; uh = []
    while i or j:
        b = B[i][j]
        if b == "s": ps.append((i - 1, j - 1)); i -= 1; j -= 1
        elif b == "d": ur.append(i - 1); i -= 1
        else: uh.append(j - 1); j -= 1
    return ps[::-1], ur[::-1], uh[::-1]

def analyse(bdir, d, lex, bench, pages=None):
    T = collections.Counter(); per_era = collections.defaultdict(collections.Counter); examples = collections.defaultdict(list)
    for b, m in sorted(bench.items()):
        for p in sorted(m["pages"]):
            f = f"{d}/{b}/{p}.json"
            if not os.path.exists(f) or (pages and f"{b}/{p}" not in pages): continue
            gt = open(f"{bdir}/{b}/{p}.gt.txt", encoding="utf8").read()
            ref = adjA(toks(gt)); hyp = adjA(load_hyp(f)[0]); refset = set(ref); C = collections.Counter()
            C["pages"] = 1; C["ref"] = len(ref)
            ok = [0] * len(ref); lost = [0] * len(ref); hs = he = None
            for tag, i1, i2, j1, j2, c in regions(ref, hyp):
                hs = j1 if hs is None else hs; he = j2
                if tag == "eq":
                    for i in range(i1, i2): ok[i] = 1
                    continue
                R, H = ref[i1:i2], hyp[j1:j2]; C["err_split"] += c
                ps, ur, uh = pair(R, H)
                for i, j in ps:
                    r, h = R[i], H[j]; dist = nd(r, h)
                    if r == h: ok[i1 + i] = 1; continue
                    if dist <= 0.34:
                        C["slip"] += 1
                        if h in lex: C["slip_real"] += 1; len(examples["slip_real"]) < 400 and examples["slip_real"].append((b, p, r, h))
                    else:
                        C["repl"] += 1
                        if dist > 0.75: lost[i1 + i] = 1
                        if h in lex and h not in refset: C["repl_real"] += 1; len(examples["repl_real"]) < 400 and examples["repl_real"].append((b, p, r, h))
                for i in ur: C["missing"] += 1; lost[i1 + i] = 1
                for j in uh:
                    h = H[j]; C["ins"] += 1
                    if h in lex and h not in refset: C["ins_real"] += 1; len(examples["ins_real"]) < 400 and examples["ins_real"].append((b, p, "", h))
            # lost stretches
            hyp_str = " ".join(hyp); i = 0
            while i < len(ref):
                if not lost[i]: i += 1; continue
                k = i
                while k < len(ref) and lost[k]: k += 1
                if k - i >= 6:
                    seg = " ".join(ref[i:k])
                    if fuzz.partial_ratio(seg, hyp_str) >= 80: C["moved_words"] += k - i; C["moved_runs"] += 1
                    else: C["skipped_words"] += k - i; C["skipped_runs"] += 1
                i = k
            # line recall on the ground truth's own lines
            pos = 0
            for line in dehyphen(gt).split("\n"):
                n = len(adjA(toks(line)))
                if n >= 3 and pos + n <= len(ref):
                    C["gt_lines"] += 1; C["gt_lines_ok"] += sum(ok[pos:pos + n]) >= n / 2; C["gt_lines_zero"] += sum(ok[pos:pos + n]) == 0
                pos += n
            # loops
            body = hyp[hs:he] if hs is not None else []
            g = collections.Counter(tuple(hyp[i:i + 4]) for i in range(len(hyp) - 3)); gr = collections.Counter(tuple(ref[i:i + 4]) for i in range(len(ref) - 3))
            loop = any(n >= 4 and gr[k] < 2 for k, n in g.items())
            meta = f"{d}/{b}/{p}.meta.json"; lim = os.path.exists(meta) and json.load(open(meta)).get("finish") == "length"
            C["loop_pages"] += loop; C["limit_pages"] += bool(lim); C["long_pages"] += len(body) > 1.3 * len(ref) + 10
            C["hyp_body"] += len(body); C["hyp_free"] += len(hyp) - len(body)
            if loop or lim: examples["loop"].append((b, p, len(ref), len(hyp)))
            T.update(C); per_era[m["stratum"]].update(C)
    return T, per_era, examples

COLS = [("slip", "char slips"), ("slip_real", "…of which into a real word"), ("repl", "word replaced"), ("repl_real", "…by a real word not on page"),
        ("ins", "inserted words"), ("ins_real", "…real words not on page"), ("missing", "missing words"), ("skipped_words", "words in skipped stretches (≥6)"),
        ("moved_words", "words in moved stretches (≥6)")]
if __name__ == "__main__":
    bdir, lexf = sys.argv[1:3]; bench = load_bench(bdir); lex = lexicon(lexf); out = {}
    print(f"lexicon: {len(lex):,} known Telugu word forms\n")
    specs = [s.split("=", 1) for s in sys.argv[3:] if "=" in s and not s.startswith("--")]
    pages = None
    for a in sys.argv[3:]:
        if a.startswith("--pages="): pages = set(l.strip() for l in open(a[8:]) if l.strip())
    print("Per 1,000 reference words (adjA-normalised):\n")
    print("| System | Pages | Split WER % (adjA) | " + " | ".join(t for _, t in COLS) + " | GT line recall % | GT lines with 0 words right % | Loop pages | Token-limit pages | Over-long pages |")
    print("|---|---|---|" + "---|" * (len(COLS) + 5))
    for name, d in specs:
        T, E, ex = analyse(bdir, d, lex, bench, pages); out[name] = {"total": T, "era": E, "examples": ex}
        if not T["ref"]: continue
        k = 1000 / T["ref"]
        print(f"| {name} | {T['pages']} | {100*T['err_split']/T['ref']:.1f} | " + " | ".join(f"{T[c]*k:.1f}" for c, _ in COLS) +
              f" | {100*T['gt_lines_ok']/max(1,T['gt_lines']):.1f} | {100*T['gt_lines_zero']/max(1,T['gt_lines']):.1f} | {T['loop_pages']} | {T['limit_pages']} | {T['long_pages']} |")
    for name, d in specs:
        print(f"\n{name}: by era, per 1,000 reference words: real-word inventions (replaced+inserted) / silent real-word slips / skipped-stretch words / moved-stretch words; line recall %")
        for era, T in out[name]["era"].items():
            k = 1000 / max(1, T["ref"])
            print(f"  {era:9} {(T['repl_real']+T['ins_real'])*k:5.1f} / {T['slip_real']*k:5.1f} / {T['skipped_words']*k:5.1f} / {T['moved_words']*k:5.1f} ; {100*T['gt_lines_ok']/max(1,T['gt_lines']):.1f}")
    json.dump(out, open(os.environ.get("HALLUC_OUT", "/dev/null"), "w"), ensure_ascii=False)
