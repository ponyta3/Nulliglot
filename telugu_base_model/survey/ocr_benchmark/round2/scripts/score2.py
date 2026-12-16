"""Re-score any OCR output with the pilot's exact scoring (score.py: score_page, load_hyp; textnorm.toks) in three views:
  raw : unchanged pilot scoring (must reproduce the pilot's numbers).
  adjA: "ground-truth-noise-adjusted". Applied identically to reference and OCR tokens, after textnorm.toks:
        (i)   Telugu digits ౦-౯ -> Arabic 0-9;
        (ii)  arasunna ఁ (U+0C01) deleted;
        (iii) ళ్ళ -> ళ్ల (doubled LLA written either way).
  adjB: adjA plus two further conventions seen in the pilot's hand inspection (reported separately, more aggressive):
        (iv)  nakara-pollu ౯ after a Telugu letter -> న్ (old print uses the ౯-shaped sign; Wikisource types న్); done before (i);
        (v)   tokens made only of digits dropped from both sides (verse / footnote / page numbers that Wikisource keeps
              in template fields or moves out of the body).
Usage: score2.py <benchdir> <out.json> <name>=<ocr_system_dir> ..."""
import json, os, re, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from score import score_page, load_hyp
from textnorm import toks
TD = {ord(c): str(i) for i, c in enumerate("౦౧౨౩౪౫౬౭౮౯")}
def adjA(ts):
    out = []
    for t in ts:
        t = t.translate(TD).replace("ఁ", "").replace("ళ్ళ", "ళ్ల")
        if t: out.append(t)
    return out
_POLLU = re.compile(r"(?<=[ఀ-౥])౯")
def adjB(ts):
    out = []
    for t in ts:
        t = _POLLU.sub("న్", t)
        out.append(t)
    return [t for t in adjA(out) if not t.isdigit()]
VIEWS = {"raw": lambda x: x, "adjA": adjA, "adjB": adjB}
if __name__ == "__main__":
    bdir, out = sys.argv[1:3]; bench = json.load(open(f"{bdir}/bench.json")); res = {}
    for spec in sys.argv[3:]:
        name, d = spec.split("=", 1); res[name] = {}
        for b, m in bench.items():
            for p in m["pages"]:
                f = f"{d}/{b}/{p}.json"
                if not os.path.exists(f): continue
                ref = toks(open(f"{bdir}/{b}/{p}.gt.txt", encoding="utf8").read()); hyp, _ = load_hyp(f)
                rec = {}
                for v, fn in VIEWS.items():
                    r, _ = score_page(fn(ref), fn(hyp)); rec[v] = r
                res[name][f"{b}/{p}"] = rec
        line = f"{name:34} pages {len(res[name]):3}"
        for v in VIEWS:
            T = collections.Counter()
            for r in res[name].values(): T.update(r[v])
            if T["n"]: line += f" | {v}: strict {100*T['err']/T['n']:5.1f} split {100*T['err_split']/T['n']:5.1f} CER {100*T['cd']/T['cn']:4.1f}"
        print(line, flush=True)
    json.dump(res, open(out, "w"))
