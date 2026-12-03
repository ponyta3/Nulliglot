"""Put the instruction data together: one training, one validation and one test file.

    python make_instruct_set.py <instruct_dir> <tokenizer_dir>

Reads  <instruct_dir>/aya/final.jsonl          (aya_prepare.py: questions without a passage)
       <instruct_dir>/passage/{train,val,test}.jsonl   (make_passage_tasks.py)
Writes <instruct_dir>/set/train.jsonl, val.jsonl, test.jsonl, test_indicqa.jsonl, STATS.tsv

Every row has: id, kind (aya or passage), task, instruction, input (empty for aya), output.

- Aya rows are split by a hash of the question: 94% training, 3% validation, 3% test. A
  question that has several answers goes to one split with all of them, so no test question
  was seen in training.
- Passage rows keep their split (by document, the split of the base model).
- The rows are not repeated or weighted here. Aya has few rows with long answers and the
  passage tasks have many rows with short answers; counted in answer words the two are close
  (see STATS.tsv), so neither is repeated.
- test_indicqa.jsonl is a test only, never training: the Tamil part of IndicQA
  (`ai4bharat/IndicQA`, CC BY 4.0), questions written by people about Wikipedia passages. Of the
  1,277 questions with an answer, 1,164 are kept: 29 have no answer that is found in the
  passage as written, and 84 do not fit the model with their passage. It is kept out of training because its
  passages are Tamil Wikipedia text, where machine-translated articles cannot be ruled out.
  It measures what the template tasks cannot: a free question about a passage. Each row has
  the instruction "read the passage and answer this question: ...", the passage as input, and
  `answers` (the answer spans given by the annotators; the first one is also in `output`).
"""
import collections, hashlib, json, os, sys

QA_INSTRUCTION = "பின்வரும் பத்தியைப் படித்து, இந்த வினாவுக்கு விடை எழுதுக: {q}"
MAX_TOKENS = 900


def load(path):
    return [json.loads(l) for l in open(path, encoding="utf-8")]


def main():
    root, tok_dir = sys.argv[1], sys.argv[2]
    from tokenizers import Tokenizer
    tok = Tokenizer.from_file(os.path.join(tok_dir, "tokenizer.json"))
    ntok = lambda s: len(tok.encode(s, add_special_tokens=False).ids)
    out = os.path.join(root, "set"); os.makedirs(out, exist_ok=True)
    sets = {"train": [], "val": [], "test": []}
    for r in load(os.path.join(root, "aya", "final.jsonl")):
        b = int(hashlib.sha1(r["q"].encode("utf-8")).hexdigest(), 16) % 100
        sp = "val" if b < 3 else "test" if b < 6 else "train"
        sets[sp].append({"id": "aya-%d" % r["id"], "kind": "aya", "task": "question",
                         "instruction": r["q"], "input": "", "output": r["a"]})
    for sp in sets:
        for r in load(os.path.join(root, "passage", sp + ".jsonl")):
            sets[sp].append({"id": r["id"], "kind": "passage", "task": r["task"],
                             "instruction": r["instruction"], "input": r["input"], "output": r["output"]})
    stats = collections.Counter()
    for sp, rows in sets.items():
        rows.sort(key=lambda r: hashlib.sha1(r["id"].encode("utf-8")).hexdigest())      # fixed mixed order
        with open(os.path.join(out, sp + ".jsonl"), "w", encoding="utf-8") as o:
            for r in rows: o.write(json.dumps(r, ensure_ascii=False) + "\n")
        for r in rows:
            stats[(sp, r["kind"], "rows")] += 1
            stats[(sp, r["kind"], "answer_words")] += len(r["output"].split())
    qa_train = {r["instruction"] for r in sets["train"] if r["kind"] == "aya"}
    assert not any(r["instruction"] in qa_train for sp in ("val", "test") for r in sets[sp] if r["kind"] == "aya")

    from huggingface_hub import hf_hub_download
    p = hf_hub_download("ai4bharat/IndicQA", "data/indicqa.ta.json", repo_type="dataset",
                        local_dir=os.path.join(root, "indicqa_raw"))
    n = 0
    with open(os.path.join(out, "test_indicqa.jsonl"), "w", encoding="utf-8") as o:
        for art in json.load(open(p, encoding="utf-8"))["data"]:
            for par in art["paragraphs"]:
                ctx = " ".join(par["context"].split())
                for qa in par["qas"]:
                    ans = [" ".join(x["text"].split()) for x in qa["answers"] if x["text"].strip()]
                    ans = [x for x in dict.fromkeys(ans) if x in ctx]
                    q = " ".join(qa["question"].split())
                    if not ans or not q: continue
                    ins = QA_INSTRUCTION.replace("{q}", q)
                    if ntok(ins) + ntok(ctx) + ntok(ans[0]) > MAX_TOKENS: stats[("test_indicqa", "indicqa", "too_long")] += 1; continue
                    o.write(json.dumps({"id": "indicqa-%s" % qa["id"], "kind": "indicqa", "task": "passage_question",
                                        "instruction": ins, "input": ctx, "output": ans[0], "answers": ans},
                                       ensure_ascii=False) + "\n"); n += 1
    stats[("test_indicqa", "indicqa", "rows")] = n
    with open(os.path.join(out, "STATS.tsv"), "w", encoding="utf-8") as o:
        o.write("split\tkind\tmeasure\tvalue\n")
        for k in sorted(stats): o.write("%s\t%s\t%s\t%d\n" % (k + (stats[k],)))
    for k in sorted(stats): print("%-13s %-8s %-13s %d" % (k + (stats[k],)))


if __name__ == "__main__":
    main()
