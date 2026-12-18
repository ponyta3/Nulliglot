"""How often the two readers agree, and how accurate the agreed text is.

    python agree_test.py --a <run dir of reader A> --b <run dir of reader B> --hf <hf dir> --index <index dir> --out <dir>

Both readers read the same line images: the hand-checked Parliament test lines (if they exist yet) and the validation lines
(books kept out of training). A line is "agreed" when the two readings are the same string.
Reported per set: each reader's own error, the share of lines and of words that are agreed,
and the character error, word error and exact-line share of the agreed lines against the
reference text. Writes <out>/agree.json and <out>/agree_<set>.tsv (one row per line).
"""
import argparse, json, os
import torch
from ocr_common import HEIGHT, edits
from train_ocr import READERS, Encoder, build, fixed_set, pack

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
        best = logits.argmax(-1).cpu().tolist()
        for i, (_, k) in enumerate(batch): out[k] = enc.decode(best[i][:int(n[i])])
    return out, ck["step"]

def score(pairs):
    """pairs: (reading, reference). Character error, word error, exact lines (all in %)."""
    ce = sum(edits(h, r) for h, r in pairs); cn = sum(len(r) for _, r in pairs)
    we = sum(edits(h.split(), r.split()) for h, r in pairs); wn = sum(len(r.split()) for _, r in pairs)
    return dict(lines=len(pairs), words=wn, cer=round(100 * ce / max(1, cn), 3), wer=round(100 * we / max(1, wn), 3),
                exact=round(100 * sum(h == r for h, r in pairs) / max(1, len(pairs)), 2))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--a", required=True); ap.add_argument("--b", required=True); ap.add_argument("--hf", required=True)
    ap.add_argument("--index", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--val-lines", type=int, default=4000)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    res = {}
    for which in ("test", "val"):
        data = fixed_set(a.hf, a.index, None, which, a.val_lines)
        if not data: print(which, "no lines"); continue
        ha, sa = read(a.a, data, dev); hb, sb = read(a.b, data, dev)
        refs = [r for _, r in data]
        agreed = [(x, r) for x, y, r in zip(ha, hb, refs) if x == y and x]
        r = dict(reader_a=score(list(zip(ha, refs))), reader_b=score(list(zip(hb, refs))), agreed=score(agreed),
                 steps=dict(a=sa, b=sb))
        r["agreed_share_lines"] = round(100 * len(agreed) / len(data), 2)
        r["agreed_share_words"] = round(100 * r["agreed"]["words"] / r["reader_a"]["words"], 2)
        res[which] = r
        with open(f"{a.out}/agree_{which}.tsv", "w", encoding="utf-8") as o:
            o.write("agreed\ta_correct\tb_correct\treference\treader_a\treader_b\n")
            for x, y, ref in zip(ha, hb, refs):
                o.write(f"{int(x == y and bool(x))}\t{int(x == ref)}\t{int(y == ref)}\t{ref}\t{x}\t{y}\n")
        print(which, json.dumps(r, ensure_ascii=False))
    json.dump(res, open(f"{a.out}/agree.json", "w"), indent=1)

if __name__ == "__main__":
    main()
