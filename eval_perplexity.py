"""Perplexity of the base model and the tuned adapters.

    python eval_perplexity.py --system phase2b=adapters/phase2b_lora/best \
        --system phase3=adapters/phase3_lora/best --out adapters/perplexity_eval.json

Perplexity is exp(mean loss per token). Three measurements:

1. Plain text (no template), every system. Each text is scored on its own
   after <|begin_of_text|>, cut at --max-len tokens.
     alpaca_answers  answers of the held-out Alpaca test rows (machine-translated Bulgarian)
     passages        the held-out passages of the reading tests
     written         the 30 passages of data/passage_qa (written for the test)

2. Repeated passage, every system: the passage is printed twice, and only the
   second copy is scored. A model that reads back scores the second copy far
   below the first.

3. Answer after the template prompt, adapters only, per reading task of
   data/phase2/test.json: with the row's own prompt and with the prompt of
   another passage for the same task.
"""

import argparse
import json
import math
from collections import defaultdict
from pathlib import Path

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

from eval_benchmark import score_sequences
from instruct_prompt import encode_prompt, special_ids
from stop_token import load_instruct_model
from train_lora import pick_device


def ppl(model, seqs, pad_id, device):
    scores = score_sequences(model, seqs, pad_id, device, 4096)
    n = sum(s[1] for s in seqs)
    return math.exp(-sum(scores) / n), n


def plain_seqs(tok, texts, bos_id, max_len):
    out = []
    for t in texts:
        ids = tok(t, add_special_tokens=False).input_ids[:max_len - 1]
        out.append(([bos_id] + ids, len(ids)))
    return out


def repeat_seqs(tok, texts, bos_id):
    out = []
    for t in texts:
        first = tok(t, add_special_tokens=False).input_ids
        second = tok("\n" + t, add_special_tokens=False).input_ids
        out.append(([bos_id] + first + second, len(second) - 1))  # the newline is not scored
    return out


def task_seqs(tok, rows, eos_id, wrong):
    by_task = defaultdict(list)
    for r in rows:
        by_task[r["task"]].append(r)
    out = {}
    for task, rs in by_task.items():
        seqs = []
        for i, r in enumerate(rs):
            src = rs[(i + 1) % len(rs)] if wrong else r
            p = encode_prompt(tok, src["instruction"], src.get("input", ""))
            a = tok(r["output"].strip(), add_special_tokens=False).input_ids + [eos_id]
            seqs.append((p + a, len(a)))
        out[task] = seqs
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="iamshnoo/bul_100m")
    ap.add_argument("--system", action="append", default=[], metavar="NAME=DIR")
    ap.add_argument("--out", required=True)
    ap.add_argument("--max-len", type=int, default=512)
    ap.add_argument("--device", default="auto")
    args = ap.parse_args()

    device = pick_device(args.device)
    tok = AutoTokenizer.from_pretrained(args.model)
    bos_id, eos_id = special_ids(tok)

    def load(path):
        return json.loads(Path(path).read_text(encoding="utf-8"))

    tasks = load("data/phase2/test.json")
    reading = sorted({r["input"] for r in tasks if r["input"]}
                     | {r["input"] for r in load("data/stage_b_big/test_copy.json")})
    texts = {
        "alpaca_answers": [r["output"] for r in load("data/splits_raw/test.json")
                           if len(r["output"].split()) >= 20],
        "passages": reading,
        "written": sorted({r["input"] for r in load("data/passage_qa/test.json")}),
    }

    results = {}
    for spec in ["base="] + args.system:
        name, path = spec.split("=", 1)
        if path:
            model = load_instruct_model(args.model, path)
        else:
            model = AutoModelForCausalLM.from_pretrained(args.model, dtype=torch.float32)
        model.to(device).eval()
        res = {"plain": {}, "repeat": {}}
        for k, ts in texts.items():
            p, n = ppl(model, plain_seqs(tok, ts, bos_id, args.max_len), eos_id, device)
            res["plain"][k] = {"texts": len(ts), "tokens": n, "ppl": p, "loss": math.log(p)}
        for k in ("passages", "written"):
            seqs = repeat_seqs(tok, texts[k], bos_id)
            p, n = ppl(model, seqs, eos_id, device)
            res["repeat"][k] = {"tokens": n, "ppl_second_copy": p, "loss": math.log(p)}
        if path:
            res["tasks"] = {}
            own, wrong = task_seqs(tok, tasks, eos_id, False), task_seqs(tok, tasks, eos_id, True)
            for t in own:
                res["tasks"][t] = {"ppl_own": ppl(model, own[t], eos_id, device)[0],
                                   "ppl_wrong": ppl(model, wrong[t], eos_id, device)[0]}
            every = [s for t in own for s in own[t]], [s for t in wrong for s in wrong[t]]
            res["tasks"]["ALL"] = {"ppl_own": ppl(model, every[0], eos_id, device)[0],
                                   "ppl_wrong": ppl(model, every[1], eos_id, device)[0]}
        results[name] = res
        del model

    Path(args.out).write_text(json.dumps({"args": vars(args), "results": results},
                                         ensure_ascii=False, indent=1), encoding="utf-8")

    names = list(results)
    print("plain text perplexity (loss)")
    for k in texts:
        r0 = results[names[0]]["plain"][k]
        print("  %-15s %4d texts %6d tokens " % (k, r0["texts"], r0["tokens"]) + "  ".join(
            "%s %.1f (%.3f)" % (n, results[n]["plain"][k]["ppl"], results[n]["plain"][k]["loss"])
            for n in names))
    print("\nperplexity of the second copy of a repeated passage")
    for k in ("passages", "written"):
        print("  %-15s " % k + "  ".join(
            "%s %.1f" % (n, results[n]["repeat"][k]["ppl_second_copy"]) for n in names))
    print("\nanswer perplexity per task: own prompt / prompt of another passage")
    tuned = [n for n in names if "tasks" in results[n]]
    for t in results[tuned[0]]["tasks"] if tuned else []:
        print("  %-22s " % t + "   ".join(
            "%s %7.2f / %8.1f" % (n, results[n]["tasks"][t]["ppl_own"],
                                  results[n]["tasks"][t]["ppl_wrong"]) for n in tuned))
    print(f"\nsaved to {args.out}")


if __name__ == "__main__":
    main()
