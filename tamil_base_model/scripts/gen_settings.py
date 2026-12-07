"""Compare generation settings against repetition, on validation questions without a passage.

    python gen_settings.py <set_dir> <model_dir> <out_dir>

The instruction model sometimes repeats a phrase in a long answer. This is a matter of how the
answer is generated, not of training. For every Aya validation question the answer is
generated greedily (at most 160 tokens) under each setting in SETTINGS, and counted:

  repeat_share   share of answers in which a run of 4 words occurs twice
  words          mean length of the answers in words
  ended          share of answers that ended by themselves within 160 tokens
  short_found    for questions whose expected answer has at most 5 words: share of answers
                 that contain it (so a setting that hurts right answers is seen)

Only validation rows are used. Writes settings.tsv and answers_<setting>.txt (to be read).
"""
import json, os, sys

import torch
from tokenizers import Tokenizer

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from finetune_instruct import EOS, PAD, encode, load, norm, plain

SETTINGS = {"penalty_1.0": {}, "penalty_1.1": {"repetition_penalty": 1.1}, "penalty_1.2": {"repetition_penalty": 1.2},
            "penalty_1.3": {"repetition_penalty": 1.3}, "no_repeat_4": {"no_repeat_ngram_size": 4},
            "penalty_1.1_no_repeat_4": {"repetition_penalty": 1.1, "no_repeat_ngram_size": 4}}


def repeats(text, n=4):
    w = text.split(); seen = set()
    for i in range(len(w) - n + 1):
        g = tuple(w[i:i + n])
        if g in seen: return True
        seen.add(g)
    return False


def main():
    set_dir, model_dir, out = sys.argv[1:4]
    from transformers import AutoModelForCausalLM
    os.makedirs(out, exist_ok=True)
    if os.listdir(out): sys.exit(f"{out} is not empty; not overwriting")
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    tok = Tokenizer.from_file(os.path.join(model_dir, "tokenizer.json"))
    net = AutoModelForCausalLM.from_pretrained(model_dir).to(dev).eval()
    rows = [r for r in load(os.path.join(set_dir, "val.jsonl")) if r["kind"] == "aya" and encode(tok, r, 1024)]
    prompts = [encode(tok, r, 1024)[0] for r in rows]
    order = sorted(range(len(rows)), key=lambda i: len(prompts[i]))
    table = open(os.path.join(out, "settings.tsv"), "w")
    table.write("setting\trows\trepeat_share\twords\tended\tshort_rows\tshort_found\n")
    for name, kw in SETTINGS.items():
        got, ended = [None] * len(rows), [False] * len(rows)
        for s in range(0, len(order), 32):
            idx = order[s:s + 32]; n = max(len(prompts[i]) for i in idx)
            x = torch.full((len(idx), n), PAD, dtype=torch.long); m = torch.zeros((len(idx), n), dtype=torch.long)
            for k, i in enumerate(idx):
                x[k, n - len(prompts[i]):] = torch.tensor(prompts[i]); m[k, n - len(prompts[i]):] = 1
            with torch.no_grad(), torch.autocast(dev.type, dtype=torch.bfloat16, enabled=dev.type == "cuda"):
                g = net.generate(input_ids=x.to(dev), attention_mask=m.to(dev), do_sample=False, max_new_tokens=160,
                                 eos_token_id=EOS, pad_token_id=PAD, **kw)
            for k, i in enumerate(idx):
                ids = g[k, n:].tolist(); ended[i] = EOS in ids
                got[i] = norm(tok.decode(ids[:ids.index(EOS)] if EOS in ids else ids, skip_special_tokens=True))
        short = [plain(r["output"]) in plain(a) for r, a in zip(rows, got)
                 if plain(r["output"]) and len(plain(r["output"]).split()) <= 5]
        table.write("%s\t%d\t%.4f\t%.1f\t%.4f\t%d\t%.4f\n" % (name, len(rows), sum(repeats(a) for a in got) / len(rows),
                    sum(len(a.split()) for a in got) / len(rows), sum(ended) / len(rows), len(short), sum(short) / max(1, len(short))))
        table.flush()
        with open(os.path.join(out, "answers_%s.txt" % name), "w", encoding="utf-8") as o:
            for r, a in zip(rows, got):
                o.write("%s\nQ: %s\nMODEL: %s\nDATA:  %s\n\n" % (r["id"], r["instruction"], a, norm(r["output"])[:400]))
        print(name, "done", flush=True)


if __name__ == "__main__":
    main()
