"""Assemble the cleaned Bulgarian sources into data/final and remove text that appears twice.

    python corpus_build.py <final_dir> <source>=<pages.jsonl> [<source>=<pages.jsonl> ...]

Sources are given in order of priority: when two sources hold the same text, the copy in the
source named first is kept. A source whose file is missing is reported and skipped.

Steps (text is compared as its sequence of Bulgarian words in lower case, so spacing and
punctuation do not matter):
  1. A document that is word for word the same as an earlier one is dropped.
  2. A document is dropped when at least half of its words stand in paragraphs (of 4 words or
     more) that an earlier source already holds, e.g. a poem that is in two libraries.
  3. A paragraph of 20 words or more that was already kept anywhere is dropped, e.g. a bill
     read out in a sitting that is also in the State Gazette. Shorter paragraphs are left
     alone: set phrases of a sitting ("Моля, гласувайте.") repeat by nature.
  4. A document left with fewer than 30 Bulgarian words is dropped.

Writes <final_dir>/<source>.jsonl (same fields as the input), dedup_stats.tsv (per source) and
dedup_removed.tsv (every dropped document, with the reason, and words lost per trimmed one).
Deterministic: input order is kept and hashes are SHA-1, not Python's hash().
"""
import collections, hashlib, json, os, sys
from bgtext import WORD, is_bg_word

FINAL, SRCS = sys.argv[1], [a.split("=", 1) for a in sys.argv[2:]]
os.makedirs(FINAL, exist_ok=True)

def key(text):
    w = [x.lower() for x in WORD.findall(text) if is_bg_word(x)]
    return len(w), int.from_bytes(hashlib.sha1(" ".join(w).encode()).digest()[:8], "big")

docs_seen, earlier, kept_long = set(), set(), set()
with open(f"{FINAL}/dedup_stats.tsv", "w") as stats, open(f"{FINAL}/dedup_removed.tsv", "w", encoding="utf-8") as rem:
    stats.write("source\tdocuments_in\twords_in\tdocuments_out\twords_out\tsame_document\tmostly_in_earlier_source\t"
                "too_short_after\trepeated_paragraphs\twords_in_repeated_paragraphs\n")
    rem.write("source\tid\twhat\twords\n")
    for name, path in SRCS:
        if not os.path.exists(path):
            print(f"{name}: MISSING {path} (skipped)", flush=True); continue
        c, mine = collections.Counter(), set()
        with open(path, encoding="utf-8") as src, open(f"{FINAL}/{name}.jsonl", "w", encoding="utf-8") as out:
            for line in src:
                d = json.loads(line)
                paras = [p for p in d["text"].split("\n\n") if p.strip()]
                keys = [key(p) for p in paras]
                n = sum(k[0] for k in keys)
                c["docs_in"] += 1; c["words_in"] += n
                dk = key(d["text"])[1]
                if dk in docs_seen:
                    c["same"] += 1; rem.write(f"{name}\t{d['id']}\tsame document\t{n}\n"); continue
                dup = sum(k[0] for k in keys if k[0] >= 4 and k[1] in earlier)
                if n and dup >= 0.5 * n:
                    c["earlier"] += 1; rem.write(f"{name}\t{d['id']}\tmostly in an earlier source\t{n}\n"); continue
                keep, lost = [], 0
                for p, k in zip(paras, keys):
                    if k[0] >= 20 and k[1] in kept_long:
                        lost += k[0]; c["rep_par"] += 1; continue
                    keep.append((p, k))
                left = n - lost
                if left < 30:
                    c["short"] += 1; c["rep_words"] += lost
                    rem.write(f"{name}\t{d['id']}\ttoo short after repeated paragraphs were removed\t{n}\n"); continue
                docs_seen.add(dk)
                for p, k in keep:
                    if k[0] >= 20: kept_long.add(k[1])
                    if k[0] >= 4: mine.add(k[1])
                if lost:
                    c["rep_words"] += lost; rem.write(f"{name}\t{d['id']}\trepeated paragraphs removed\t{lost}\n")
                d["text"] = "\n\n".join(p for p, _ in keep)
                out.write(json.dumps(d, ensure_ascii=False) + "\n")
                c["docs_out"] += 1; c["words_out"] += left
        earlier |= mine
        row = (f"{name}\t{c['docs_in']}\t{c['words_in']}\t{c['docs_out']}\t{c['words_out']}\t{c['same']}\t{c['earlier']}\t"
               f"{c['short']}\t{c['rep_par']}\t{c['rep_words']}")
        stats.write(row + "\n"); stats.flush(); print(row, flush=True)
