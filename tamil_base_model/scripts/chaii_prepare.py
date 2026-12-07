"""Tamil rows of chaii, cut to passages, as training rows for a free question about a passage.

    python chaii_prepare.py <out_dir> <tokenizer_dir> <set_dir>

Source: the training file of the Kaggle competition "chaii - Hindi and Tamil Question
Answering" (Google Research India, 2021): questions written by native speakers about Wikipedia
articles in their language, not translated; 1,114 rows, 368 of them Tamil. The competition
rules give the data under Apache 2.0 for any purpose (read from a web search result on 7 Dec
2026, not from the page itself, which needs a login). The copy used is
`nirantk/chaii-hindi-and-tamil-question-answering` on Hugging Face (train.json).
Decided by the user on 7 Dec 2026: use it. The passages are Tamil Wikipedia text, the same
exception to the strict rule as for IndicQA.

A chaii row holds a whole article (median 1,070 words), too long for the model. The passage
is the paragraph that holds the answer, with neighbouring paragraphs added while it stays at
or under MAX_WORDS words; a longer paragraph is cut to the sentences around the answer.
Footnote marks ([7]) are removed.

Rules (every dropped row is counted in STATS.tsv):
1. The question is Tamil by the corpus rule; the passage holds at most 10% words of another
   script; the answer holds a Tamil letter or a digit.
2. The answer occurs in the passage.
3. No passage shares a run of SHINGLE words with an IndicQA validation or test passage of
   <set_dir>, and no question is an IndicQA validation or test question, so those tests stay
   clean.
4. Instruction, passage and answer fit MAX_TOKENS tokens.

Writes train.jsonl in the row format of the instruction set (kind `indicqa`, the kind of all
human-written questions about a passage; id `chaii-...`) and STATS.tsv. All rows are training
rows: validation and test stay IndicQA only.
"""
import json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from textutil import TA, is_tamil, other_share
from make_instruct_set import QA_INSTRUCTION, MAX_TOKENS

REPO, FILE = "nirantk/chaii-hindi-and-tamil-question-answering", "train.json"
MAX_WORDS, SHINGLE = 250, 8
NOTE = re.compile(r"\[\s*\d+\s*\]")


def tidy(s):
    return " ".join(NOTE.sub("", s).split())


def passage(context, start, answer):
    pars, pos, at = [], 0, None
    for p in context.split("\n"):
        if at is None and pos <= start < pos + len(p) + 1: at = len(pars)
        pars.append(p); pos += len(p) + 1
    if at is None: return None
    words = lambda s: len(s.split())
    if words(pars[at]) > MAX_WORDS:                         # a long paragraph: sentences around the answer
        sents = re.split(r"(?<=[.?!])\s+", pars[at])
        k = next((i for i, s in enumerate(sents) if answer in s), None)
        if k is None: return None
        a = b = k
        while True:
            grew = False
            for side in (1, -1):
                i = b + 1 if side == 1 else a - 1
                if 0 <= i < len(sents) and words(" ".join(sents[a:b + 1])) + words(sents[i]) <= MAX_WORDS:
                    if side == 1: b = i
                    else: a = i
                    grew = True
            if not grew: break
        return tidy(" ".join(sents[a:b + 1]))
    a = b = at
    while True:
        grew = False
        for side in (1, -1):
            i = b + 1 if side == 1 else a - 1
            if 0 <= i < len(pars) and words(" ".join(pars[a:b + 1])) + words(pars[i]) <= MAX_WORDS:
                if side == 1: b = i
                else: a = i
                grew = True
        if not grew: break
    return tidy(" ".join(p for p in pars[a:b + 1] if p.strip()))


def shingles(s):
    w = s.split()
    return {" ".join(w[i:i + SHINGLE]) for i in range(len(w) - SHINGLE + 1)}


def main():
    out, tok_dir, set_dir = sys.argv[1:4]
    from huggingface_hub import hf_hub_download
    from tokenizers import Tokenizer
    tok = Tokenizer.from_file(os.path.join(tok_dir, "tokenizer.json"))
    ntok = lambda s: len(tok.encode(s, add_special_tokens=False).ids)
    os.makedirs(out, exist_ok=True)
    rows = [json.loads(l) for l in open(hf_hub_download(REPO, FILE, repo_type="dataset", local_dir=os.path.join(out, "raw")),
                                         encoding="utf-8") if l.strip()]          # one JSON object per line
    held = [json.loads(l) for f in ("val.jsonl", "test_indicqa.jsonl") for l in open(os.path.join(set_dir, f), encoding="utf-8")]
    held = [r for r in held if r["kind"] == "indicqa"]
    held_sh = set().union(*(shingles(r["input"]) for r in held))
    held_q = {r["instruction"] for r in held}
    stats = {"rows": len(rows)}
    def drop(why): stats[why] = stats.get(why, 0) + 1
    seen, keep = set(), []
    for r in rows:
        if r["language"] != "tamil": drop("not_tamil_row"); continue
        q, ans = " ".join(r["question"].split()), tidy(r["answer_text"])
        psg = passage(r["context"], int(r["answer_start"]), r["answer_text"])
        if not psg or not ans or ans not in psg: drop("answer_not_in_passage"); continue
        if not is_tamil(q): drop("question_not_tamil"); continue
        if other_share(psg) > 0.1: drop("passage_not_tamil"); continue
        if not (TA.search(ans) or re.search(r"\d", ans)): drop("answer_not_tamil"); continue
        ins = QA_INSTRUCTION.replace("{q}", q)
        if ins in held_q or shingles(psg) & held_sh: drop("overlaps_indicqa_validation_or_test"); continue
        if (q, psg) in seen: drop("repeated"); continue
        seen.add((q, psg))
        if ntok(ins) + ntok(psg) + ntok(ans) > MAX_TOKENS: drop("too_long"); continue
        keep.append({"id": "chaii-%s" % r["id"], "kind": "indicqa", "task": "passage_question",
                     "instruction": ins, "input": psg, "output": ans, "answers": [ans]})
    stats["kept"] = len(keep)
    stats["passage_words_median"] = sorted(len(r["input"].split()) for r in keep)[len(keep) // 2]
    with open(os.path.join(out, "train.jsonl"), "w", encoding="utf-8") as o:
        for r in keep: o.write(json.dumps(r, ensure_ascii=False) + "\n")
    with open(os.path.join(out, "STATS.tsv"), "w") as o:
        for k, v in stats.items(): o.write("%s\t%d\n" % (k, v))
    print("\n".join("%-40s %d" % kv for kv in stats.items()))


if __name__ == "__main__":
    main()
