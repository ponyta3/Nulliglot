"""Build the extra court-acts TEST set and make sure it shares no text with the corpus.

    python court_test_build.py <court pages.jsonl> <final_dir> <out_dir>

Decisions of the Constitutional Court are also printed in the State Gazette, so some of them may
already stand in the training corpus. Text is compared the same way as in corpus_build.py (the
sequence of Bulgarian words in lower case):
  1. An act is dropped when at least half of its words stand in paragraphs (of 4 words or more)
     that also occur in <final_dir> (any source, any split).
  2. In the acts that stay, a paragraph of 20 words or more that occurs in <final_dir> is removed.
  3. An act left with fewer than 30 Bulgarian words is dropped.
Writes <out_dir>/court_acts.jsonl, court_acts_removed.tsv and court_acts_stats.tsv.
"""
import collections, glob, hashlib, json, os, sys

from bgtext import WORD, is_bg_word

PAGES, FINAL, OUT = sys.argv[1:4]
os.makedirs(OUT, exist_ok=True)


def key(text):
    w = [x.lower() for x in WORD.findall(text) if is_bg_word(x)]
    return len(w), int.from_bytes(hashlib.sha1(" ".join(w).encode()).digest()[:8], "big")


acts = []
for line in open(PAGES, encoding="utf-8"):
    d = json.loads(line)
    paras = [p for p in d["text"].split("\n\n") if p.strip()]
    acts.append((d, paras, [key(p) for p in paras]))
wanted = {k[1] for _, _, ks in acts for k in ks if k[0] >= 4}
print(len(acts), "acts,", len(wanted), "different paragraphs to look for", flush=True)

found = collections.Counter()                     # paragraph key -> source it was first seen in
for path in sorted(glob.glob(os.path.join(FINAL, "*.jsonl"))):
    src = os.path.basename(path)[:-len(".jsonl")]
    hits = 0
    with open(path, encoding="utf-8") as f:
        for line in f:
            for p in json.loads(line)["text"].split("\n\n"):
                if len(p) < 12: continue
                k = key(p)[1]
                if k in wanted and k not in found:
                    found[k] = src; hits += 1
    print(f"{src}: {hits} court paragraphs found here", flush=True)

c = collections.Counter(); by_src = collections.Counter()
with open(os.path.join(OUT, "court_acts.jsonl"), "w", encoding="utf-8") as out, \
     open(os.path.join(OUT, "court_acts_removed.tsv"), "w", encoding="utf-8") as rem:
    rem.write("id\twhat\twords\n")
    for d, paras, keys in acts:
        n = sum(k[0] for k in keys)
        c["acts_in"] += 1; c["words_in"] += n
        dup = sum(k[0] for k in keys if k[0] >= 4 and k[1] in found)
        if n and dup >= 0.5 * n:
            c["acts_in_corpus"] += 1; c["words_of_acts_in_corpus"] += n
            for k in keys:
                if k[1] in found: by_src[found[k[1]]] += k[0]
            rem.write(f"{d['id']}\tmostly in the corpus\t{n}\n"); continue
        keep = [(p, k) for p, k in zip(paras, keys) if not (k[0] >= 20 and k[1] in found)]
        left = sum(k[0] for _, k in keep)
        if left < 30:
            c["too_short_after"] += 1; rem.write(f"{d['id']}\ttoo short after shared paragraphs were removed\t{n}\n"); continue
        if left < n:
            c["paragraph_words_removed"] += n - left; rem.write(f"{d['id']}\tshared paragraphs removed\t{n - left}\n")
        d["text"] = "\n\n".join(p for p, _ in keep)
        out.write(json.dumps(d, ensure_ascii=False) + "\n")
        c["acts_out"] += 1; c["words_out"] += left
names = ["acts_in", "words_in", "acts_in_corpus", "words_of_acts_in_corpus", "too_short_after",
         "paragraph_words_removed", "acts_out", "words_out"]
with open(os.path.join(OUT, "court_acts_stats.tsv"), "w", encoding="utf-8") as f:
    f.write("what\tcount\n" + "".join(f"{k}\t{c[k]}\n" for k in names))
    f.write("".join(f"words of dropped acts found in {s}\t{w}\n" for s, w in sorted(by_src.items())))
print(open(os.path.join(OUT, "court_acts_stats.tsv"), encoding="utf-8").read())
