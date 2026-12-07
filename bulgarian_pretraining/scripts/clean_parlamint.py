"""Clean the plenary transcripts of the National Assembly (ParlaMint-BG 5.0) into one JSON line per sitting.

    python clean_parlamint.py <ParlaMint-BG.tgz> <out_dir>

Only the plain-text files (ParlaMint-BG.txt/<year>/*.txt) are read: one speech per line, as
"<speech id><TAB><text>". The linguistic annotation and the topic labels of the corpus are not
used. Every speech becomes one paragraph. The transcriber's notes in double square brackets
(applause, bell, interjections from the floor) are removed. A paragraph is kept when at least
90% of its words are in the Bulgarian alphabet (rule 11). Sittings with fewer than 50 Bulgarian
words are dropped.

Writes <out_dir>/pages.jsonl ({"id", "title", "text"}) and clean_stats.tsv.
"""
import collections, json, os, re, sys, tarfile
from bgtext import is_bulgarian, nwords, tidy

SRC, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
NOTE = re.compile(r"\[\[.*?\]\]")
tot = collections.Counter()
with tarfile.open(SRC) as tar, open(f"{OUT}/pages.jsonl", "w", encoding="utf-8") as o, \
     open(f"{OUT}/clean_stats.tsv", "w", encoding="utf-8") as rep:
    rep.write("id\tstatus\tspeeches\tkept\twords\n")
    for m in tar:
        name = os.path.basename(m.name)
        if not (m.isfile() and "/ParlaMint-BG.txt/" in "/" + m.name and name.endswith(".txt")
                and name.startswith("ParlaMint-BG_")):
            continue
        paras, n = [], 0
        for line in tar.extractfile(m).read().decode("utf-8").split("\n"):
            if "\t" not in line: continue
            n += 1
            p = tidy(NOTE.sub(" ", line.split("\t", 1)[1]))
            if p and is_bulgarian(p): paras.append(p)
            elif p: tot["paragraphs dropped by the 90% rule"] += 1
        body = "\n\n".join(paras); words = nwords(body); sid = name[:-4]
        status = "kept" if words >= 50 else "dropped: under 50 Bulgarian words"
        tot[status] += 1
        if status == "kept":
            tot["words kept"] += words; tot["paragraphs kept"] += len(paras)
            o.write(json.dumps({"id": sid, "title": sid, "text": body}, ensure_ascii=False) + "\n")
        rep.write(f"{sid}\t{status}\t{n}\t{len(paras)}\t{words}\n")
for k, v in sorted(tot.items()): print(f"{v:>10}  {k}")
