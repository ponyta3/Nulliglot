"""Agreement plus confidence: how much text is kept and how accurate it is, for a range of limits.

    python filter_test.py --a <run dir A> --b <run dir B> --hf <hf dir> --index <index dir> --out <dir> [--val-lines 20000]

Both readers read the human-checked test lines and the validation lines (books kept out of
training). For every line each reader also gives a confidence: for each character it wrote, the highest
probability it reached on that character; the line's confidence is the lowest of these.
A line is kept when the two readings are the same string and both confidences reach the limit.
For each limit the table gives the share of lines and words kept and, on the kept lines,
  wer        words wrong (as written, spaces and punctuation included)
  wer_np     words wrong after removing punctuation
  letters    letter errors per 100 words, spaces and punctuation ignored
  exact      share of kept lines that match the reference exactly
Writes <out>/filter_<set>.tsv (the table) and <out>/lines_<set>.tsv (every line with both
readings and confidences).
"""
import argparse, os, re
import torch
from ocr_common import HEIGHT, edits
from train_ocr import READERS, Encoder, build, fixed_set, pack

PUNCT = re.compile(r"[^ఀ-౿0-9 ]")
LIMITS = (0.0, 0.5, 0.6, 0.7, 0.8, 0.9, 0.95, 0.98, 0.99, 0.995, 0.999)

@torch.no_grad()
def read(run, data, dev, px=60000):
    ck = torch.load(f"{run}/best.pt", map_location=dev)
    enc = Encoder(ck["vocab"], READERS[ck["reader"]]["kind"])
    model = build(ck["reader"], len(ck["vocab"])).to(dev); model.load_state_dict(ck["model"]); model.eval()
    out = [None] * len(data)
    for batch in pack([(a, i) for i, (a, _) in enumerate(data)], px):
        w = [a.shape[1] for a, _ in batch]; W = (max(w) + 15) // 16 * 16
        x = torch.zeros(len(batch), 1, HEIGHT, W)
        for i, (a, _) in enumerate(batch): x[i, 0, :, :a.shape[1]] = torch.from_numpy(a)
        with torch.autocast(dev.type, enabled=dev.type == "cuda"):
            logits, n = model(x.to(dev), torch.tensor(w, device=dev))
        p, best = logits.float().softmax(-1).max(-1)
        p, best = p.cpu(), best.cpu().tolist()
        for i, (_, k) in enumerate(batch):
            m = int(n[i]); ids = best[i][:m]; pr = p[i, :m].tolist(); peaks = []; prev = 0
            for j, u in enumerate(ids):                 # one peak per written unit (a run of the same non-blank choice)
                if u != 0 and u != prev: peaks.append(pr[j])
                elif u != 0: peaks[-1] = max(peaks[-1], pr[j])
                prev = u
            out[k] = (enc.decode(ids), min(peaks) if peaks else 0.0)
    return out

def score(rows):
    """rows: (reading, reference)."""
    f = lambda t: " ".join(PUNCT.sub(" ", t).split()); g = lambda t: PUNCT.sub("", t).replace(" ", "")
    wn = sum(len(r.split()) for _, r in rows) or 1
    wn2 = sum(len(f(r).split()) for _, r in rows) or 1
    return (wn, 100 * sum(edits(h.split(), r.split()) for h, r in rows) / wn,
            100 * sum(edits(f(h).split(), f(r).split()) for h, r in rows) / wn2,
            100 * sum(edits(g(h), g(r)) for h, r in rows) / wn2,
            100 * sum(h == r for h, r in rows) / max(1, len(rows)))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--a", required=True); ap.add_argument("--b", required=True); ap.add_argument("--hf", required=True)
    ap.add_argument("--index", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--val-lines", type=int, default=20000)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    for which in ("test", "val"):
        data = fixed_set(a.hf, a.index, None, which, a.val_lines)
        ra, rb = read(a.a, data, dev), read(a.b, data, dev)
        refs = [r for _, r in data]; allw = sum(len(r.split()) for r in refs)
        with open(f"{a.out}/lines_{which}.tsv", "w", encoding="utf-8") as o:
            o.write("agreed\tconf_a\tconf_b\treference\treader_a\treader_b\n")
            for (x, ca), (y, cb), ref in zip(ra, rb, refs):
                o.write(f"{int(x == y and bool(x))}\t{ca:.4f}\t{cb:.4f}\t{ref}\t{x}\t{y}\n")
        print(f"== {which}: {len(data)} lines, {allw} words")
        with open(f"{a.out}/filter_{which}.tsv", "w", encoding="utf-8") as o:
            head = "rule\tlimit\tlines_kept_%\twords_kept_%\twer\twer_np\tletters_per_100_words\texact_%"
            o.write(head + "\n"); print(head)
            def line(rule, lim, rows):
                wn, wer, wnp, let, ex = score(rows)
                s = f"{rule}\t{lim}\t{100 * len(rows) / len(data):.1f}\t{100 * wn / allw:.1f}\t{wer:.2f}\t{wnp:.2f}\t{let:.2f}\t{ex:.1f}"
                o.write(s + "\n"); print(s)
            line("reader A alone", "", [(x, r) for (x, _), r in zip(ra, refs)])
            line("reader B alone", "", [(y, r) for (y, _), r in zip(rb, refs)])
            for lim in LIMITS:
                line("agree + confidence", lim, [(x, r) for (x, ca), (y, cb), r in zip(ra, rb, refs)
                                                if x == y and x and min(ca, cb) >= lim])
            for lim in LIMITS[1:]:
                line("A alone + confidence", lim, [(x, r) for (x, ca), r in zip(ra, refs) if x and ca >= lim])

if __name__ == "__main__":
    main()
