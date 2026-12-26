#!/usr/bin/env python3
"""Measure a finished base model of Praveen_model on token files it was never trained on.

    python eval_test.py <tokens dir> <model dir> <output json> [--splits val test]

The tokens dir is the one written by prepare_tokens.py (val.bin, test.bin, meta.json). The model
dir is a saved model (for example models/<run>/final). Nothing is trained and no file of the
model is changed.

The loss is measured the same way pretrain.py measures val_loss: the token stream of the split
is cut into back-to-back windows of the model's context length, and every token except the very
first one of the stream is predicted once. So the val number printed here must equal the
val_loss the training run reported for the same model; that is the check that this script and
the model agree. test.bin is the whole filtered FineWeb-2 test split.

Numbers written for each split:
  loss         mean cross-entropy per token (natural log)
  perplexity   exp(loss), per Gemma token
  bits_per_char, bits_per_word   total loss in bits over the characters / words of the split
  word_perplexity                exp(total loss / words), comparable across tokenizers
"""
import argparse, json, math, os, time
import numpy as np
import torch
import torch.nn.functional as F
from transformers import AutoModelForCausalLM


def main():
    p = argparse.ArgumentParser()
    p.add_argument("tokens_dir"); p.add_argument("model_dir"); p.add_argument("out_json")
    p.add_argument("--splits", nargs="+", default=["val", "test"])
    p.add_argument("--batch", type=int, default=8)
    p.add_argument("--max-windows", type=int, default=0, help="for a quick check only; 0 = everything")
    a = p.parse_args()

    meta = json.load(open(os.path.join(a.tokens_dir, "meta.json"), encoding="utf-8"))
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    net = AutoModelForCausalLM.from_pretrained(a.model_dir).to(dev).eval()
    T = net.config.max_position_embeddings
    V = net.config.vocab_size
    assert V == meta["vocab_size"], (V, meta["vocab_size"])
    n_par = sum(q.numel() for q in net.parameters())
    print(f"model {a.model_dir}: {n_par:,} parameters, context {T}, vocabulary {V}, device {dev}", flush=True)

    out = {"model_dir": a.model_dir, "tokens_dir": a.tokens_dir, "parameters": n_par, "context": T,
           "tokenizer_sha256": meta["tokenizer_sha256"], "method": "back-to-back windows of the context length",
           "splits": {}}
    for name in a.splits:
        s = np.fromfile(os.path.join(a.tokens_dir, f"{name}.bin"), dtype=np.uint32)
        info = meta["splits"][name]
        assert len(s) == info["tokens"], (name, len(s), info["tokens"])
        assert int(s.max()) < V
        n = len(s) - 1                                   # predictions in the stream
        starts = np.arange(0, n, T)
        if a.max_windows: starts = starts[:a.max_windows]
        tot, cnt, t0 = 0.0, 0, time.time()
        with torch.no_grad():
            for i in range(0, len(starts), a.batch):
                full = [st for st in starts[i:i + a.batch] if st + T + 1 <= len(s)]
                rest = [st for st in starts[i:i + a.batch] if st + T + 1 > len(s)]
                groups = ([np.stack([s[st:st + T + 1] for st in full])] if full else []) + [s[None, st:] for st in rest]
                for g in groups:
                    b = torch.from_numpy(g.astype(np.int64)).to(dev)
                    with torch.autocast("cuda", dtype=torch.bfloat16, enabled=(dev == "cuda")):
                        logits = net(input_ids=b[:, :-1], use_cache=False).logits
                    tot += F.cross_entropy(logits.float().reshape(-1, V), b[:, 1:].reshape(-1), reduction="sum").item()
                    cnt += b[:, 1:].numel()
                if (i // a.batch) % 500 == 0:
                    print(f"  {name}: {cnt:,} of {n:,} tokens, loss so far {tot / max(1, cnt):.4f}, "
                          f"{cnt / max(1e-9, time.time() - t0):,.0f} tok/s", flush=True)
        whole = (cnt == n)
        r = {"tokens_in_split": int(len(s)), "tokens_predicted": int(cnt), "whole_split": whole,
             "documents": info["documents"], "loss": tot / cnt, "perplexity": math.exp(tot / cnt),
             "seconds": round(time.time() - t0, 1)}
        if whole:
            r["bits_per_char"] = tot / (info["chars"] * math.log(2))
            r["bits_per_word"] = tot / (info["words"] * math.log(2))
            r["word_perplexity"] = math.exp(tot / info["words"])
        out["splits"][name] = r
        print(f"{name}: " + json.dumps(r), flush=True)

    os.makedirs(os.path.dirname(os.path.abspath(a.out_json)), exist_ok=True)
    json.dump(out, open(a.out_json, "w", encoding="utf-8"), indent=1)
    print("written:", a.out_json)


if __name__ == "__main__":
    main()
