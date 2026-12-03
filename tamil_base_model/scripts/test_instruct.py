"""Final test of the Tamil instruction model, on rows it has never seen.

    python test_instruct.py <set_dir> <model_dir> <out_dir> [--device auto]

<set_dir> is the output of make_instruct_set.py; <model_dir> is models_instruct/<run>/best.
This is run once, on the model chosen on the validation rows. The script refuses an output
folder that is not empty.

Three tests, all answers generated greedily (no sampling):

1. Passage tasks (test.jsonl, kind passage; documents of the test split of the base model).
   Every row is generated. Per task: exact match after white space is made uniform; for the
   headline task word overlap (F1), because a headline has no single right answer.
   Also the loss per answer token.
2. Questions without a passage (test.jsonl, kind aya). Loss per answer token. The answers are
   generated with repetition penalty 1.1 and written to answers_aya.txt to be read by a person.
   One number is counted: for the questions whose expected answer has at most 5 words, the
   share of generated answers that contain the expected answer (`aya_short_contains`). It is a
   rough measure of facts known, lower than the truth when the answer is worded differently.
3. IndicQA (test_indicqa.jsonl): a free question about a Wikipedia passage, a kind of task the
   model was not trained on (training had fixed tasks about a passage and free questions
   without one). At most 48 new tokens. Punctuation is removed before comparing. Counted
   against the best of the annotators' answers: exact match, word F1, share of generated
   answers that contain an expected answer, and share of generated answers that are a piece of
   the passage (`from_passage`).

Writes results.json, results.tsv, answers_passage.jsonl, answers_aya.txt, answers_indicqa.jsonl.
"""
import argparse, json, os, re, sys

import torch
from tokenizers import Tokenizer

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from finetune_instruct import (ASSISTANT, BOS, EM_TASKS, EOS, USER, answer_loss, encode, generate,
                               load, norm, word_f1)

PUNCT = re.compile(r"[.,;:!?\"'“”‘’()\[\]\-–—]")


def plain(s):
    return norm(PUNCT.sub(" ", s))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("set_dir"); ap.add_argument("model_dir"); ap.add_argument("out_dir")
    ap.add_argument("--context", type=int, default=1024)
    ap.add_argument("--batch-tokens", type=int, default=16384)
    ap.add_argument("--limit", type=int, default=0, help="use only this many rows of each test (to try the script)")
    ap.add_argument("--device", default="auto")
    a = ap.parse_args()
    from transformers import AutoModelForCausalLM
    dev = torch.device(("cuda" if torch.cuda.is_available() else "cpu") if a.device == "auto" else a.device)
    cuda = dev.type == "cuda"
    amp = (lambda: torch.autocast("cuda", dtype=torch.bfloat16)) if cuda else (lambda: torch.autocast("cpu", enabled=False))
    os.makedirs(a.out_dir, exist_ok=True)
    if os.listdir(a.out_dir): sys.exit(f"{a.out_dir} is not empty; not overwriting")
    P = lambda f: os.path.join(a.out_dir, f)
    tok = Tokenizer.from_file(os.path.join(a.model_dir, "tokenizer.json"))
    assert tok.token_to_id("<|user|>") == USER and tok.token_to_id("<|assistant|>") == ASSISTANT
    assert tok.token_to_id("<|begin_of_text|>") == BOS and tok.token_to_id("<|end_of_text|>") == EOS
    dec = lambda ids: tok.decode(ids, skip_special_tokens=True)
    net = AutoModelForCausalLM.from_pretrained(a.model_dir).to(dev).eval()

    def fitting(rows):
        """(rows that fit the context, their encodings, number that do not fit)"""
        if a.limit: rows = rows[:a.limit]
        enc = [encode(tok, r, a.context) for r in rows]
        keep = [(r, e) for r, e in zip(rows, enc) if e]
        return [r for r, e in keep], [e for r, e in keep], len(rows) - len(keep)

    def answers(enc, new, penalty=1.0):
        new = [min(n, a.context - len(p)) for n, (p, x) in zip(new, enc)]
        return [norm(dec(ids)) for ids in generate(net, [p for p, x in enc], new, dev, amp, penalty=penalty)]

    test = load(os.path.join(a.set_dir, "test.jsonl"))
    res = {"model": os.path.abspath(a.model_dir), "limit": a.limit}

    # ---- 1. passage tasks
    rows, enc, dropped = fitting([r for r in test if r["kind"] == "passage"])
    got = answers(enc, [min(len(x) + 16, 400) for p, x in enc])
    hit = {t: [] for t in EM_TASKS}; f1 = []
    with open(P("answers_passage.jsonl"), "w", encoding="utf-8") as o:
        for r, g in zip(rows, got):
            ok = g == norm(r["output"])
            if r["task"] == "headline": f1.append(word_f1(g, norm(r["output"])))
            else: hit[r["task"]].append(ok)
            o.write(json.dumps({"id": r["id"], "task": r["task"], "correct": ok, "model": g, "expected": r["output"]},
                               ensure_ascii=False) + "\n")
    p = {"rows": len(rows), "rows_too_long": dropped, "loss": answer_loss(net, enc, a.batch_tokens, dev, amp)}
    for t in EM_TASKS: p["em_" + t] = sum(hit[t]) / max(1, len(hit[t])); p["n_" + t] = len(hit[t])
    p["em_all"] = sum(p["em_" + t] for t in EM_TASKS) / len(EM_TASKS)
    p["em_rows"] = sum(sum(h) for h in hit.values()) / max(1, sum(len(h) for h in hit.values()))
    p["f1_headline"] = sum(f1) / max(1, len(f1)); p["n_headline"] = len(f1)
    res["passage"] = p
    print("passage:", json.dumps(p), flush=True)

    # ---- 2. questions without a passage
    rows, enc, dropped = fitting([r for r in test if r["kind"] == "aya"])
    got = answers(enc, [160] * len(enc), penalty=1.1)
    short = []
    with open(P("answers_aya.txt"), "w", encoding="utf-8") as o:
        o.write("Answers generated (greedy, repetition penalty 1.1, at most 160 tokens) for the test questions without a passage.\n\n")
        for r, g in zip(rows, got):
            want = plain(r["output"])
            mark = ""
            if want and len(want.split()) <= 5:
                short.append(want in plain(g)); mark = " [expected answer %s]" % ("found" if short[-1] else "not found")
            o.write("%s\nQ: %s\nMODEL: %s\nDATA:  %s%s\n\n" % (r["id"], r["instruction"], g, norm(r["output"])[:600], mark))
    res["aya"] = {"rows": len(rows), "rows_too_long": dropped, "loss": answer_loss(net, enc, a.batch_tokens, dev, amp),
                  "short_answer_rows": len(short), "aya_short_contains": sum(short) / max(1, len(short))}
    print("aya:", json.dumps(res["aya"]), flush=True)

    # ---- 3. IndicQA
    rows, enc, dropped = fitting(load(os.path.join(a.set_dir, "test_indicqa.jsonl")))
    got = answers(enc, [48] * len(enc))
    em, f1, has, frm = [], [], [], []
    with open(P("answers_indicqa.jsonl"), "w", encoding="utf-8") as o:
        for r, g in zip(rows, got):
            gp, want = plain(g), [plain(x) for x in r["answers"]]
            em.append(any(gp == w for w in want)); f1.append(max(word_f1(gp, w) for w in want))
            has.append(any(w and w in gp for w in want)); frm.append(bool(gp) and gp in plain(r["input"]))
            o.write(json.dumps({"id": r["id"], "exact": em[-1], "f1": round(f1[-1], 3), "contains": has[-1],
                                "from_passage": frm[-1], "question": r["instruction"], "model": g,
                                "expected": r["answers"]}, ensure_ascii=False) + "\n")
    n = max(1, len(rows))
    res["indicqa"] = {"rows": len(rows), "rows_too_long": dropped, "exact": sum(em) / n, "f1": sum(f1) / n,
                      "contains": sum(has) / n, "from_passage": sum(frm) / n}
    print("indicqa:", json.dumps(res["indicqa"]), flush=True)

    json.dump(res, open(P("results.json"), "w"), indent=1)
    with open(P("results.tsv"), "w") as o:
        o.write("test\tmeasure\tvalue\n")
        for k in ("passage", "aya", "indicqa"):
            for m, v in res[k].items(): o.write("%s\t%s\t%s\n" % (k, m, ("%.4f" % v) if isinstance(v, float) else v))


if __name__ == "__main__":
    main()
