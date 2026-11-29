"""Final test of a pre-trained Tamil base model on the held-out test split.

    python test_model.py <tokens_dir> <model_dir> <out_dir>

<model_dir> is a model folder written by pretrain.py (models/<run>/best). It is loaded with
AutoModelForCausalLM, the way a user of the released model would load it.

The test split was never read during training or when the settings were chosen. This script is
meant to run once, on the model that has been chosen; it stops if <out_dir>/test.json exists.

What it does
1. Measures the validation split again, exactly as pretrain.py did, and compares the loss with
   best.json next to <model_dir>. This shows that the saved model is the one that was measured
   during training. If the two differ by more than 0.01 it stops before reading the test split.
2. Measures the same things on the test split (see pretrain.py for what each one means): loss
   per token, perplexity, bits per character, the loss with 1 to 960 tokens of context, and the
   loss on a passage that follows a copy of itself.
3. Generates text after the openings of the first test documents.

Written to <out_dir>
  test.json          the numbers of steps 1 and 2
  test_samples.txt   the text of step 3
"""
import argparse, json, os, sys
from types import SimpleNamespace
import numpy as np
import torch
from tokenizers import Tokenizer
from pretrain import Meter, sha256, BOS, EOS


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tokens_dir"); ap.add_argument("model_dir"); ap.add_argument("out_dir")
    ap.add_argument("--seed", type=int, default=1, help="the seed of the training run (fixes the measured windows)")
    ap.add_argument("--eval-batch", type=int, default=32)
    ap.add_argument("--samples", type=int, default=8, help="number of test openings to continue")
    ap.add_argument("--sample-tokens", type=int, default=200)
    ap.add_argument("--device", default="auto")
    a = ap.parse_args()

    out_json = os.path.join(a.out_dir, "test.json")
    if os.path.exists(out_json):
        sys.exit(out_json + " exists: the test has already been run on this model; not running it again")

    dev = torch.device(("cuda" if torch.cuda.is_available() else "cpu") if a.device == "auto" else a.device)
    cuda = dev.type == "cuda"
    amp = (lambda: torch.autocast("cuda", dtype=torch.bfloat16)) if cuda else (lambda: torch.autocast("cpu", enabled=False))
    if cuda:
        torch.backends.cuda.matmul.allow_tf32 = True; torch.backends.cudnn.allow_tf32 = True

    # ---- model and tokenizer, as saved by pretrain.py
    import transformers
    from transformers import AutoModelForCausalLM
    transformers.utils.logging.disable_progress_bar()
    meta = json.load(open(os.path.join(a.tokens_dir, "meta.json")))
    tok_file = os.path.join(a.model_dir, "tokenizer.json")
    if sha256(tok_file) != meta["tokenizer_sha256"]:
        sys.exit("the token files were made with a different tokenizer than " + tok_file)
    tok = Tokenizer.from_file(tok_file)
    net = AutoModelForCausalLM.from_pretrained(a.model_dir).to(dev).eval()
    T = net.config.max_position_embeddings
    assert net.config.vocab_size == meta["vocab_size"] == tok.get_vocab_size()
    assert meta["bos"] == BOS and meta["eos"] == EOS
    n_params = sum(p.numel() for p in net.parameters())
    print(f"model {a.model_dir}: {n_params / 1e6:.1f}M parameters, context {T}, device {dev}", flush=True)

    def load(split):
        s = np.fromfile(os.path.join(a.tokens_dir, split + ".bin"), dtype=np.uint16)
        idx = np.load(os.path.join(a.tokens_dir, split + ".idx.npy"))
        assert len(s) == meta["splits"][split]["tokens"] == idx[-1], split
        return s, idx

    train, _ = load("train")
    cfg = SimpleNamespace(context=T, seed=a.seed, eval_batch=a.eval_batch)

    def measure(split):
        s, idx = load(split)
        meter = Meter(cfg, train, s, idx, meta["splits"][split]["chars"], dev, amp)
        r = meter.measure(net); net.eval()
        r = {k.replace("val_", ""): v for k, v in r.items()}      # Meter names its split "val"
        r |= {"tokens": int(len(s)), "documents": int(len(idx) - 1), "context_test_windows": 0 if meter.W is None else len(meter.W)}
        print(split + ": " + " ".join(f"{k} {v:.4f}" if isinstance(v, float) else f"{k} {v}" for k, v in r.items()), flush=True)
        return r, meter

    # ---- 1. validation again: is this the model that was measured during training?
    val, _ = measure("val")
    result = {"model_dir": os.path.abspath(a.model_dir), "parameters": n_params, "context": T, "seed": a.seed,
              "tokenizer_sha256": meta["tokenizer_sha256"], "val": val}
    best_file = os.path.join(os.path.dirname(os.path.abspath(a.model_dir)), "best.json")
    if os.path.exists(best_file):
        saved = json.load(open(best_file))["val_loss"]
        result["val_loss_during_training"] = saved
        print(f"validation loss now {val['loss']:.4f}, during training {saved:.4f}", flush=True)
        if abs(val["loss"] - saved) > 0.01:
            sys.exit("the two differ by more than 0.01; the test split has not been read. Stopping.")
    else:
        print("no best.json next to the model; the validation loss is not compared", flush=True)

    # ---- 2. the test split
    test, meter = measure("test")
    result["test"] = test

    # ---- 3. text after test openings
    s, idx = load("test")
    meter.prompts = [s[b + 1:b + 17].astype(np.int64) for b, e in zip(idx[:-1], idx[1:]) if e - b >= 18][:a.samples]
    samples = meter.samples(net, tok, n_new=a.sample_tokens)

    os.makedirs(a.out_dir, exist_ok=True)
    with open(os.path.join(a.out_dir, "test_samples.txt"), "w", encoding="utf-8") as o:
        o.write(f"Text generated after the openings of the first {len(samples)} test documents "
                f"(temperature 0.8, top-p 0.9, up to {a.sample_tokens} tokens). [ ] marks the opening.\n\n")
        for p, g in samples: o.write(f"[{p}]{g}\n---\n")
    json.dump(result, open(out_json, "w"), indent=1)
    print(f"written: {out_json} and test_samples.txt ({len(samples)} samples)", flush=True)


if __name__ == "__main__":
    main()
