"""Questions about what a passage says (data/passage_qa/test.json).

    python eval_passage_qa.py --system phase2b=adapters/phase2b_lora/best \
        --system phase3=adapters/phase3_lora/best --out adapters/passage_qa_eval.json

Every question is asked three ways:

  own      with its own passage
  swapped  with another passage (the answer is not in the prompt)
  none     with no passage

Generation (greedy), per condition:

  exact      the answer is the reference or an accepted form, nothing else
  short_hit  the reference is in the answer and the answer has at most 6 words
  hit        the reference is somewhere in the answer (true for any copy of the passage)
  copied     the answer repeats the passage (word overlap of 0.8 or more)

Likelihood, per condition:

  choice_acc  the reference scores higher than three other words of its passage
              (summed log-likelihood; chance is 0.25)
  ppl_answer  perplexity of the reference answer after the prompt

The base model is scored too, with a plain prompt ("Текст: … Въпрос: … Отговор:")
because it never saw the template; it is not asked to generate.
"""

import argparse
import json
import math
import re
from pathlib import Path

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

from eval_benchmark import score_sequences
from eval_test import overlap_f1
from generate import answer
from instruct_prompt import encode_prompt, special_ids
from stop_token import load_instruct_model
from train_lora import pick_device

CONDITIONS = ("own", "swapped", "none")
STRIP = re.compile(r"^[\s\"'„“”«».,!?:;()-]+|[\s\"'„“”«».,!?:;()-]+$")


def norm(text):
    return STRIP.sub("", " ".join(text.lower().split()))


def has(answer_text, form):
    return re.search(rf"(?<!\w){re.escape(form.lower())}(?!\w)", answer_text.lower()) is not None


def passage_for(rows, i, cond):
    if cond == "own":
        return rows[i]["input"]
    if cond == "none":
        return ""
    n = max(r["passage_id"] for r in rows) + 1
    other = (rows[i]["passage_id"] + 7) % n
    return next(r["input"] for r in rows if r["passage_id"] == other)


def prompt_ids(tok, row, passage, plain, bos_id):
    if not plain:
        return encode_prompt(tok, row["instruction"], passage)
    text = (f"Текст: {passage}\n" if passage else "") + f"Въпрос: {row['instruction']}\nОтговор:"
    return [bos_id] + tok(text, add_special_tokens=False).input_ids


def likelihood(model, tok, rows, cond, plain, device):
    bos_id, eos_id = special_ids(tok)
    seqs = []
    for i, r in enumerate(rows):
        p = prompt_ids(tok, r, passage_for(rows, i, cond), plain, bos_id)
        for c in r["choices"]:
            c_ids = tok((" " if plain else "") + c, add_special_tokens=False).input_ids
            if not plain:
                c_ids = c_ids + [eos_id]
            seqs.append((p + c_ids, len(c_ids)))
    scores = score_sequences(model, seqs, eos_id, device, 4096)
    k = len(rows[0]["choices"])
    hits, nll, n_tok = 0, 0.0, 0
    for i in range(len(rows)):
        s = scores[i * k:(i + 1) * k]
        hits += s.index(max(s)) == 0
        nll -= s[0]
        n_tok += seqs[i * k][1]
    return {"choice_acc": hits / len(rows), "ppl_answer": math.exp(nll / n_tok)}


def generation(model, tok, rows, cond, rep_penalty, device):
    out, per_row = {"exact": 0, "short_hit": 0, "hit": 0, "copied": 0, "stopped": 0, "empty": 0}, []
    for i, r in enumerate(rows):
        passage = passage_for(rows, i, cond)
        g = answer(model, tok, r["instruction"], passage, max_new=60,
                   rep_penalty=rep_penalty, device=device)
        forms = [r["output"]] + r["accept"]
        hit = any(has(g["text"], f) for f in forms)
        out["exact"] += norm(g["text"]) in {norm(f) for f in forms}
        out["hit"] += hit
        out["short_hit"] += hit and len(g["text"].split()) <= 6
        out["copied"] += bool(passage) and overlap_f1(g["text"], passage) >= 0.8
        out["stopped"] += g["stopped"]
        out["empty"] += not g["text"]
        per_row.append(g["text"])
    return {k: v / len(rows) for k, v in out.items()}, per_row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="iamshnoo/bul_100m")
    ap.add_argument("--system", action="append", default=[], metavar="NAME=DIR")
    ap.add_argument("--test", default="data/passage_qa/test.json")
    ap.add_argument("--out", required=True)
    ap.add_argument("--rep-penalty", type=float, nargs="+", default=[1.1, 1.0])
    ap.add_argument("--device", default="auto")
    args = ap.parse_args()

    device = pick_device(args.device)
    tok = AutoTokenizer.from_pretrained(args.model)
    rows = json.loads(Path(args.test).read_text(encoding="utf-8"))
    results, answers = {}, {}

    base = AutoModelForCausalLM.from_pretrained(args.model, dtype=torch.float32).to(device).eval()
    results["base"] = {c: likelihood(base, tok, rows, c, True, device) for c in CONDITIONS}
    del base

    for spec in args.system:
        name, path = spec.split("=", 1)
        model = load_instruct_model(args.model, path).to(device).eval()
        results[name], answers[name] = {}, {}
        for c in CONDITIONS:
            results[name][c] = likelihood(model, tok, rows, c, False, device)
            for rp in args.rep_penalty:
                results[name][c][f"gen_rp{rp}"], answers[name][f"{c}_rp{rp}"] = generation(
                    model, tok, rows, c, rp, device)
        del model

    per_row = [{"passage_id": r["passage_id"], "passage": r["input"], "question": r["instruction"],
                "reference": r["output"],
                "answers": {n: {k: v[i] for k, v in a.items()} for n, a in answers.items()}}
               for i, r in enumerate(rows)]
    Path(args.out).write_text(json.dumps(
        {"args": vars(args), "n": len(rows), "summary": results, "rows": per_row},
        ensure_ascii=False, indent=1), encoding="utf-8")

    print(f"{len(rows)} questions\n")
    print("%-9s %-8s %10s %10s" % ("system", "passage", "choice_acc", "ppl_answer"))
    for name, res in results.items():
        for c in CONDITIONS:
            print("%-9s %-8s %10.3f %10.1f" % (name, c, res[c]["choice_acc"], res[c]["ppl_answer"]))
    print("\n%-9s %-8s %-5s %6s %9s %6s %7s %8s" % (
        "system", "passage", "rep", "exact", "short_hit", "hit", "copied", "stopped"))
    for name, res in results.items():
        for c in CONDITIONS:
            for k, g in res[c].items():
                if k.startswith("gen_rp"):
                    print("%-9s %-8s %-5s %6.3f %9.3f %6.3f %7.3f %8.3f" % (
                        name, c, k[6:], g["exact"], g["short_hit"], g["hit"], g["copied"],
                        g["stopped"]))
    print(f"\nsaved to {args.out}")


if __name__ == "__main__":
    main()
