"""Clean the National Assembly transcripts downloaded by download_parliament.py.

    python clean_parliament.py <plenary.jsonl|committee.jsonl> <out_dir> plenary|committee

Each record is one sitting. The body is HTML with a <br /> at the end of every line; every
line is one paragraph (a speaker's turn or a paragraph inside a speech). Tags and entities are
removed. Headings typed with a space between the letters ("П Р О Т О К О Л") are closed up.
The stenographer's notes in brackets (applause, bell) are part of the official record and are
kept. A paragraph is kept when at least 90% of its words are in the Bulgarian alphabet
(rule 11). Records with an empty body (the scanned records before 1944), sittings with fewer
than 50 Bulgarian words and records whose text repeats an earlier record are dropped.

Writes <out_dir>/pages.jsonl ({"id", "title", "text"}) and clean_stats.tsv.
"""
import collections, hashlib, html, json, os, re, sys
from bgtext import is_bulgarian, nwords, tidy

SRC, OUT, KIND = sys.argv[1], sys.argv[2], sys.argv[3]
BODY, DATE, SUB = {"plenary": ("Pl_Sten_body", "Pl_Sten_date", "Pl_Sten_sub"),
                   "committee": ("A_Cm_St_text", "A_Cm_St_date", "A_Cm_St_sub")}[KIND]
BR = re.compile(r"<br\s*/?>|</p>|</div>|</tr>|</li>|</h\d>", re.I)
TAG = re.compile(r"<[^>]+>")
SPACED = re.compile(r"(?<![^\W\d_])(?:[А-ЯA-Z№] ){3,}[А-ЯA-Z](?![^\W\d_])")

def close_up(line):
    """'Д Н Е В Е Н   Р Е Д:' -> 'ДНЕВЕН РЕД:' (words of a spaced heading are 2+ spaces apart)."""
    if not SPACED.search(line): return line
    return " ".join(SPACED.sub(lambda m: m.group(0).replace(" ", ""), part)
                    for part in re.split(r" {2,}", line))

os.makedirs(OUT, exist_ok=True)
tot, seen = collections.Counter(), set()
with open(SRC, encoding="utf-8") as src, open(f"{OUT}/pages.jsonl", "w", encoding="utf-8") as o, \
     open(f"{OUT}/clean_stats.tsv", "w", encoding="utf-8") as rep:
    rep.write("id\tdate\tstatus\tlines\tkept\twords\n")
    for line in src:
        d = json.loads(line)
        rid, date = f"{KIND}-{d['_id']}", d.get(DATE) or ""
        raw = d.get(BODY) or ""
        paras, n = [], 0
        for l in BR.sub("\n", raw).replace("\r", "\n").split("\n"):
            l = html.unescape(TAG.sub(" ", l)).replace("\xa0", " ")
            p = tidy(close_up(l.strip()))
            if not p: continue
            n += 1
            if is_bulgarian(p): paras.append(p)
            else: tot["paragraphs dropped by the 90% rule"] += 1
        body = "\n\n".join(paras); words = nwords(body)
        h = hashlib.sha1(body.encode()).hexdigest()
        if not raw.strip(): status = "dropped: no text (scan only)"
        elif words < 50: status = "dropped: under 50 Bulgarian words"
        elif h in seen: status = "dropped: same text as an earlier record"
        else:
            status = "kept"; seen.add(h)
            tot["words kept"] += words; tot["paragraphs kept"] += len(paras)
            title = tidy((d.get(SUB) or "").replace("\r", " ").replace("\n", " ")) or rid
            o.write(json.dumps({"id": rid, "date": date, "title": title, "text": body}, ensure_ascii=False) + "\n")
        tot[status] += 1
        rep.write(f"{rid}\t{date}\t{status}\t{n}\t{len(paras)}\t{words}\n")
for k, v in sorted(tot.items()): print(f"{v:>10}  {k}")
