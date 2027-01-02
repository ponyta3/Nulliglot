#!/usr/bin/env python3
"""Bits per character of a causal language model on sentence sets such as FLORES devtest.

    python eval_flores.py <model dir> <output json> --text <name>=<file> [--text <name>=<file> ...]

Works for the base models of Praveen_model and for any other causal model that loads with
transformers (for example a Goldfish model), so that several models can be measured on exactly
the same sentences. Nothing is trained and no file of the model is changed.

A text file is either plain text with one sentence per line (FLORES-200: tam_Taml.devtest) or
JSON lines with the sentence in the field "text" (FLORES+: tam_Taml.jsonl).

How a sentence is scored:
  - the sentence is tokenized with the model's own tokenizer, without special tokens;
  - the start token the tokenizer itself puts in front of a text is put in front (<bos> for the
    Gemma tokenizer, [CLS] for Goldfish), because that is how each model saw text in training;
  - every token of the sentence is predicted once, each sentence by itself. The start token is
    not scored and no end token is scored, so the loss covers exactly the characters of the
    sentence, whatever the tokenizer.

Numbers written for each text:
  bits_per_char     total loss in bits / characters (Unicode code points) of all sentences.
                    Does not depend on the tokenizer, so models can be compared.
  bits_per_byte     the same over UTF-8 bytes (a Tamil letter is 3 bytes, a Latin letter 1), for
                    comparing across scripts
  loss, perplexity  per token of this model's tokenizer; not comparable between tokenizers
  bits_per_sentence total loss in bits / number of sentences. FLORES holds the same sentences in
                    every language, so this compares languages on the same content
  tokens_per_char   how finely the tokenizer cuts the text
"""
import argparse, hashlib, json, math, os, time
import torch
import torch.nn.functional as F
from transformers import AutoModelForCausalLM, AutoTokenizer


def read_sentences(path):
    out = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            if not line.strip():
                continue
            out.append(json.loads(line)["text"] if path.endswith(".jsonl") else line)
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("model_dir"); p.add_argument("out_json")
    p.add_argument("--text", action="append", required=True, help="name=file, may be given several times")
    p.add_argument("--batch", type=int, default=32)
    a = p.parse_args()

    dev = "cuda" if torch.cuda.is_available() else "cpu"
    try:
        tok = AutoTokenizer.from_pretrained(a.model_dir)
    except Exception as e:      # an old tokenizer_config.json the installed transformers cannot build
        from transformers import PreTrainedTokenizerFast
        cfg = json.load(open(os.path.join(a.model_dir, "tokenizer_config.json"), encoding="utf-8"))
        tok = PreTrainedTokenizerFast(tokenizer_file=os.path.join(a.model_dir, "tokenizer.json"),
                                      bos_token=cfg.get("bos_token"), eos_token=cfg.get("eos_token"),
                                      unk_token=cfg.get("unk_token"), pad_token=cfg.get("pad_token"))
        print(f"tokenizer read straight from tokenizer.json ({type(e).__name__} from AutoTokenizer)", flush=True)
    net = AutoModelForCausalLM.from_pretrained(a.model_dir).to(dev).eval()
    T = net.config.max_position_embeddings
    n_par = sum(q.numel() for q in net.parameters())

    # the start token(s) the tokenizer itself puts in front of a text
    probe = "a b"
    plain, full = tok(probe, add_special_tokens=False)["input_ids"], tok(probe)["input_ids"]
    k = next((i for i in range(len(full) - len(plain) + 1) if full[i:i + len(plain)] == plain), None)
    prefix = full[:k] if k else []
    if not prefix:
        assert tok.bos_token_id is not None, "the tokenizer has no start token"
        prefix = [tok.bos_token_id]
    print(f"model {a.model_dir}: {n_par:,} parameters, context {T}, device {dev}, "
          f"start token {prefix} = {tok.convert_ids_to_tokens(prefix)}", flush=True)

    out = {"model_dir": a.model_dir, "parameters": n_par, "context": T,
           "start_token_ids": prefix, "start_tokens": tok.convert_ids_to_tokens(prefix),
           "method": "each sentence by itself after the start token; every sentence token predicted once; "
                     "no end token scored", "texts": {}}
    for spec in a.text:
        name, path = spec.split("=", 1)
        sents = read_sentences(path)
        enc = [prefix + tok(s, add_special_tokens=False)["input_ids"] for s in sents]
        too_long = sum(len(e) > T for e in enc)
        assert too_long == 0, f"{too_long} sentences are longer than the context"
        order = sorted(range(len(enc)), key=lambda i: len(enc[i]))
        tot, cnt, t0 = 0.0, 0, time.time()
        with torch.no_grad():
            for i in range(0, len(order), a.batch):
                rows = [enc[j] for j in order[i:i + a.batch]]
                L = max(len(r) for r in rows)
                ids = torch.zeros(len(rows), L, dtype=torch.long)
                mask = torch.zeros(len(rows), L, dtype=torch.long)
                for r, row in enumerate(rows):
                    ids[r, :len(row)] = torch.tensor(row); mask[r, :len(row)] = 1
                ids, mask = ids.to(dev), mask.to(dev)
                logits = net(input_ids=ids, attention_mask=mask, use_cache=False).logits.float()
                # position t predicts token t+1; score the sentence tokens only
                first = len(prefix)
                lp = F.cross_entropy(logits[:, first - 1:-1].reshape(-1, logits.size(-1)),
                                     ids[:, first:].reshape(-1), reduction="none").view(len(rows), -1)
                m = mask[:, first:].float()
                tot += (lp * m).sum().item(); cnt += int(m.sum().item())
        chars = sum(len(s) for s in sents)
        nbytes = sum(len(s.encode("utf-8")) for s in sents)
        words = sum(len(s.split()) for s in sents)
        r = {"file": path, "sha256": hashlib.sha256(open(path, "rb").read()).hexdigest(),
             "sentences": len(sents), "chars": chars, "utf8_bytes": nbytes, "words": words, "tokens": cnt,
             "tokens_per_char": cnt / chars,
             "loss": tot / cnt, "perplexity": math.exp(tot / cnt),
             "bits_per_char": tot / (chars * math.log(2)),
             "bits_per_byte": tot / (nbytes * math.log(2)),
             "bits_per_word": tot / (words * math.log(2)),
             "bits_per_sentence": tot / (len(sents) * math.log(2)),
             "seconds": round(time.time() - t0, 1)}
        out["texts"][name] = r
        print(f"{name}: " + json.dumps(r), flush=True)

    os.makedirs(os.path.dirname(os.path.abspath(a.out_json)), exist_ok=True)
    json.dump(out, open(a.out_json, "w", encoding="utf-8"), indent=1)
    print("written:", a.out_json)


if __name__ == "__main__":
    main()
