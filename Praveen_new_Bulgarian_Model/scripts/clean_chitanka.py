"""Clean the public-domain works downloaded by download_chitanka_pd.py.

    python clean_chitanka.py <raw_dir> <out_dir>

Only works marked "kept" in <raw_dir>/works.tsv are read. In the site's plain text the first
two lines are the author and the title, and the credits (source, typist, edition) follow a
line that starts with "$"; both are removed. A blank line separates blocks. A block of two or
more short lines is verse: the stanza stays one paragraph with its line breaks. In any other
block every line is one paragraph. Footnote numbers and picture marks are removed. A paragraph
is kept when at least 90% of its words are in the Bulgarian alphabet (rule 11). Works with
fewer than 30 Bulgarian words are dropped (many poems are short, so the limit is lower than
for the other sources).

Writes <out_dir>/pages.jsonl ({"id", "author", "title", "text"}) and clean_stats.tsv.
"""
import collections, json, os, re, sys
from bgtext import is_bulgarian, nwords, tidy

RAW, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
MARK = re.compile(r"\{img:[^}]*\}|\[\d+\]|\[\*+\]|^[>|#@]+\s*")
LINK = re.compile(r"\[\[[^\]|]*\|([^\]]*)\]\]")
tot, byauthor = collections.Counter(), collections.Counter()
with open(f"{RAW}/works.tsv", encoding="utf-8") as w, open(f"{OUT}/pages.jsonl", "w", encoding="utf-8") as o, \
     open(f"{OUT}/clean_stats.tsv", "w", encoding="utf-8") as rep:
    rep.write("id\tauthor\tstatus\tparagraphs\twords\n")
    for row in w:
        i, author, title, st = row.rstrip("\n").split("\t")
        if st != "kept": tot["not taken at download: " + st.split(":")[0]] += 1; continue
        path = f"{RAW}/texts/{i}.txt"
        if not os.path.exists(path): tot["missing file"] += 1; continue
        lines = open(path, encoding="utf-8").read().lstrip("﻿").split("\n")
        for k, l in enumerate(lines):
            if l.strip().startswith("$"): lines = lines[:k]; break       # credits
        k = [j for j, l in enumerate(lines) if l.strip()][:2]            # author, title
        lines = lines[k[-1] + 1:] if k else []
        paras, block = [], []
        def flush():
            if not block: return
            verse = len(block) >= 2 and max(len(b) for b in block) <= 70
            for p in (["\n".join(block)] if verse else block):
                if is_bulgarian(p): paras.append(p)
                else: tot["paragraphs dropped by the 90% rule"] += 1
            block.clear()
        for l in lines:
            l = tidy(MARK.sub("", LINK.sub(r"\1", l.strip())))
            if l: block.append(l)
            else: flush()
        flush()
        body = "\n\n".join(paras); words = nwords(body)
        status = "kept" if words >= 30 else "dropped: under 30 Bulgarian words"
        tot[status] += 1
        if status == "kept":
            tot["words kept"] += words; byauthor[author] += words
            o.write(json.dumps({"id": f"chitanka-{i}", "author": author, "title": title, "text": body},
                               ensure_ascii=False) + "\n")
        rep.write(f"{i}\t{author}\t{status}\t{len(paras)}\t{words}\n")
for k, v in sorted(tot.items()): print(f"{v:>10}  {k}")
print("authors (words kept):", byauthor.most_common())
