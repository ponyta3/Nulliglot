"""Tamil rows of the Aya human-annotated dataset, cleaned by rule, ready to be read row by row.

    python aya_prepare.py <out_dir> <tokenizer_dir> [--flags FILE]

Source: `CohereLabs/aya_dataset` on Hugging Face (Apache 2.0), train split, rows whose language
is Tamil: 14,133 question and answer pairs written or edited by volunteer speakers. This is the
data for the second goal of the instruction model: a relevant answer to a question that comes
with no passage.

Rules, in this order (every dropped row is counted in STATS.tsv):

1. Labels at the start of the question or the answer are removed (வினா, கேள்வி, விடை, பதில்,
   with or without a colon). About half of the rows carry them; the model must not learn to
   write them. Runs of white space become one space; line breaks inside an answer are kept.
2. Rows with an empty question or answer, or an answer equal to the question, are dropped.
3. The question must be Tamil text by the corpus rule (`textutil.is_tamil`: at least 90% of the
   words in Tamil script). The answer may hold at most 10% words of another script and must
   hold a Tamil letter or a digit. This drops "translate this English word" rows.
4. Rows that summarise or continue a document taken from another dataset are dropped (fixed
   prompt openings, listed in TEMPLATED). Their text is news or Wikipedia text from collections
   that were rejected for the corpus (licence, machine translation).
5. Exact repeats of a question and answer pair are dropped. When the same question has several
   different answers ("give a quotation of ..."), at most MAX_PER_Q are kept, chosen by a hash,
   so one question cannot fill the data.
6. Question plus answer must fit the model: at most MAX_TOKENS tokens of the 32,000 tokenizer
   (the context is 1,024; the rest is left for the prompt markers).

Writes candidates.jsonl (id, q, a, kind, annotator, tokens) and STATS.tsv. The id is the row
number in the source file, so it stays the same when the rules change.

With --flags (a file of ids, one per line, with a reason after a tab: the rows judged
machine-translated or wrong when all candidates were read) it also writes final.jsonl without
those rows.
"""
import argparse, hashlib, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from textutil import TA, is_tamil, other_share

REPO, FILE = "CohereLabs/aya_dataset", "data/train-00000-of-00001.parquet"
MAX_PER_Q, MAX_TOKENS = 3, 900
LABEL = re.compile(r"^\s*(?:வினா|கேள்வி|விடை|பதில்)\s*[:：\-–]?\s*")
TEMPLATED = ("சுருக்கமாகக் கூற வேண்டிய ஆவணம்", "கட்டுரையை சுருக்கமாகக் கூறுக", "இந்தப் பத்தியின் தொடர்ச்சியை",
             "பின்வரும் சொற்றொடரை முடிக்கவும்", "இந்த உரை என்ன")
ZW = re.compile("[​‌‍­﻿]")


def clean(s, keep_lines):
    s = ZW.sub("", s)
    for _ in range(3):                      # "வினா: விடை: ..." occurs
        s = LABEL.sub("", s)
    if keep_lines:
        lines = [re.sub(r"[ \t ]+", " ", x).strip() for x in s.split("\n")]
        return "\n".join(x for x in lines if x)
    return TAIL.sub("", re.sub(r"\s+", " ", s).strip())


TAIL = re.compile(r"\s*(?:விடை|பதில்)\s*[:：]?\s*$")      # "... ? விடை:" left at the end of a question


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out_dir"); ap.add_argument("tokenizer_dir"); ap.add_argument("--flags")
    a = ap.parse_args()
    import pandas as pd
    from huggingface_hub import hf_hub_download
    from tokenizers import Tokenizer
    os.makedirs(a.out_dir, exist_ok=True)
    tok = Tokenizer.from_file(os.path.join(a.tokenizer_dir, "tokenizer.json"))
    df = pd.read_parquet(hf_hub_download(REPO, FILE, repo_type="dataset",
                                         local_dir=os.path.join(a.out_dir, "raw")))
    df = df[df["language_code"] == "tam"]
    stats = {"tamil_rows": len(df)}
    def drop(why): stats[why] = stats.get(why, 0) + 1
    seen, per_q, rows = set(), {}, []
    for i, r in df.iterrows():
        q, ans = clean(r["inputs"], False), clean(r["targets"], True)
        flat = re.sub(r"\s+", " ", ans)
        if not q or not flat or flat == q: drop("empty_or_same"); continue
        if not is_tamil(q): drop("question_not_tamil"); continue
        if other_share(flat) > 0.1 or not (TA.search(flat) or re.search(r"\d", flat)):
            drop("answer_not_tamil"); continue
        if q.startswith(TEMPLATED): drop("templated_from_other_dataset"); continue
        if (q, flat) in seen: drop("repeated_pair"); continue
        seen.add((q, flat))
        n = len(tok.encode(q, add_special_tokens=False).ids) + len(tok.encode(ans, add_special_tokens=False).ids)
        if n > MAX_TOKENS: drop("too_long"); continue
        h = hashlib.sha1((q + "\x00" + flat).encode("utf-8")).hexdigest()
        rows.append({"id": int(i), "q": q, "a": ans, "kind": r["annotation_type"].split("-")[0],
                     "annotator": r["user_id"][:12], "tokens": n, "_h": h})
        per_q.setdefault(q, []).append(h)
    keep = {q: set(sorted(hs)[:MAX_PER_Q]) for q, hs in per_q.items()}
    out = []
    for r in rows:
        if r["_h"] not in keep[r["q"]]: drop("more_than_%d_answers_per_question" % MAX_PER_Q); continue
        del r["_h"]; out.append(r)
    stats["candidates"] = len(out)
    with open(os.path.join(a.out_dir, "candidates.jsonl"), "w", encoding="utf-8") as o:
        for r in out: o.write(json.dumps(r, ensure_ascii=False) + "\n")
    if a.flags:
        bad = {}
        for line in open(a.flags, encoding="utf-8"):
            p = line.rstrip("\n").split("\t")
            if p[0].isdigit(): bad[int(p[0])] = p[1] if len(p) > 1 else ""
        final = [r for r in out if r["id"] not in bad]
        for r in out:
            if r["id"] in bad: drop("flagged_when_read:" + bad[r["id"]])
        stats["final"] = len(final)
        stats["final_answer_words"] = sum(len(r["a"].split()) for r in final)
        with open(os.path.join(a.out_dir, "final.jsonl"), "w", encoding="utf-8") as o:
            for r in final: o.write(json.dumps(r, ensure_ascii=False) + "\n")
    with open(os.path.join(a.out_dir, "STATS.tsv"), "w", encoding="utf-8") as o:
        for k, v in stats.items(): o.write("%s\t%d\n" % (k, v))
    print("\n".join("%-45s %d" % kv for kv in stats.items()))


if __name__ == "__main__":
    main()
