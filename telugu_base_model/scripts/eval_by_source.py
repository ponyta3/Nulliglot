"""Score a trained model on the validation split (or, at the very end, the test split) per source.

    python eval_by_source.py <model_dir> <tokens_dir> <splits_dir> <final_dir> <out.tsv>
                             [--split val] [--context 1024] [--stride 512] [--batch 16] [--limit-docs N]

Why (Telugu, 17 Dec 2026): the validation split is drawn by document, and two long books hold 41%
of its words (one book 26% of the test split). The val_loss that pretrain.py reports is weighted
by tokens, so it leans on those books. This script gives the loss of every source on its own and
their plain average, in which each source counts once; models are compared on both.

Each document is scored on its own: windows of --context tokens that start at the document's
begin-of-text token and move on by --stride tokens; a token is scored once, in the first window in
which it has at least context - stride tokens before it (or all of the document before it). So
these numbers are a little lower than pretrain.py's val_loss, whose windows also cross document
borders.

The documents are found in the token files without a list: prepare_tokens.py writes them in the
order of the sorted split list shuffled with random.Random(f"{seed}-{split}"); the order is rebuilt
the same way and checked against the token counts of every document.

Output <out.tsv>: one row per source (documents, tokens, characters, loss, perplexity, bits per
character), then ALL (weighted by tokens) and MEAN_OF_SOURCES (each source counted once), and
LARGEST_DOCUMENT_SHARE. The test split must only be scored once, for the final model.
"""
import argparse, json, math, os, random
import numpy as np, torch
from tokenizers import Tokenizer
from transformers import AutoModelForCausalLM


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("model_dir"); ap.add_argument("tokens_dir"); ap.add_argument("splits_dir")
    ap.add_argument("final_dir"); ap.add_argument("out")
    ap.add_argument("--split", default="val"); ap.add_argument("--context", type=int, default=1024)
    ap.add_argument("--stride", type=int, default=512); ap.add_argument("--batch", type=int, default=16)
    ap.add_argument("--limit-docs", type=int, default=0); ap.add_argument("--device", default="auto")
    a = ap.parse_args()
    meta = json.load(open(os.path.join(a.tokens_dir, "meta.json")))
    rels = sorted(x for x in open(os.path.join(a.splits_dir, a.split + ".txt"), encoding="utf-8").read().split("\n") if x)
    random.Random(f"{meta['seed']}-{a.split}").shuffle(rels)
    if a.limit_docs: rels = rels[:a.limit_docs]
    data = np.fromfile(os.path.join(a.tokens_dir, a.split + ".bin"), dtype=np.uint16)
    idx = np.load(os.path.join(a.tokens_dir, a.split + ".idx.npy"))
    assert len(rels) == len(idx) - 1, (len(rels), len(idx) - 1)
    norm = Tokenizer.from_file(os.path.join(meta["tokenizer"] if os.path.isdir(meta["tokenizer"]) else a.model_dir,
                                            "tokenizer.json")).normalizer.normalize_str
    dev = ("cuda" if torch.cuda.is_available() else "cpu") if a.device == "auto" else a.device
    net = AutoModelForCausalLM.from_pretrained(a.model_dir, dtype=torch.bfloat16 if dev == "cuda" else torch.float32).to(dev).eval()
    C, S = a.context, a.stride
    jobs = []                                        # (doc number, window ids, first scored position)
    chars = []
    for k, rel in enumerate(rels):
        d = data[idx[k]:idx[k + 1]].astype(np.int64)
        chars.append(len(norm(open(os.path.join(a.final_dir, rel), encoding="utf-8").read().strip())))
        start = 0
        while True:
            w = d[start:start + C]
            first = 1 if start == 0 else C - S       # positions (in the window) whose next token is scored
            jobs.append((k, w, first))
            if start + C >= len(d): break
            start += S
    nll = np.zeros(len(rels)); ntok = np.zeros(len(rels), dtype=np.int64)
    jobs.sort(key=lambda j: -len(j[1]))              # similar lengths together: less padding
    with torch.no_grad():
        for i in range(0, len(jobs), a.batch):
            b = jobs[i:i + a.batch]; L = max(len(w) for _, w, _ in b)
            x = torch.zeros(len(b), L, dtype=torch.long); m = torch.zeros(len(b), L, dtype=torch.long)
            for r, (_, w, _) in enumerate(b): x[r, :len(w)] = torch.from_numpy(w); m[r, :len(w)] = 1
            logits = net(input_ids=x.to(dev), attention_mask=m.to(dev)).logits.float()
            lp = torch.log_softmax(logits[:, :-1], -1).gather(-1, x[:, 1:].to(dev).unsqueeze(-1)).squeeze(-1).cpu().numpy()
            for r, (k, w, first) in enumerate(b):
                s = -lp[r, first - 1:len(w) - 1]     # predictions of tokens first .. len(w)-1
                nll[k] += s.sum(); ntok[k] += s.size
    src = {}
    for k, rel in enumerate(rels):
        e = src.setdefault(rel.split("/")[0], [0, 0, 0, 0.0, 0])
        e[0] += 1; e[1] += int(ntok[k]); e[2] += chars[k]; e[3] += nll[k]; e[4] = max(e[4], int(ntok[k]))
    rows = ["source\tdocuments\ttokens\tcharacters\tloss\tperplexity\tbits_per_character\tlargest_document_share"]
    def row(name, d, t, c, n, big):
        l = n / t; return f"{name}\t{d}\t{t}\t{c}\t{l:.4f}\t{math.exp(l):.2f}\t{n / math.log(2) / c:.4f}\t{big / t:.3f}"
    for s in sorted(src, key=lambda s: -src[s][1]): rows.append(row(s, *src[s]))
    T = [sum(v[i] for v in src.values()) for i in range(4)] + [max(v[4] for v in src.values())]
    rows.append(row("ALL", *T))
    ml = sum(v[3] / v[1] for v in src.values()) / len(src); mb = sum(v[3] / math.log(2) / v[2] for v in src.values()) / len(src)
    rows.append(f"MEAN_OF_SOURCES\t{len(src)} sources\t\t\t{ml:.4f}\t{math.exp(ml):.2f}\t{mb:.4f}\t")
    open(a.out, "w").write("\n".join(rows) + "\n"); print("\n".join(rows))


if __name__ == "__main__":
    main()
