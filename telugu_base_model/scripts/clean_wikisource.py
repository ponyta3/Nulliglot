"""Clean Telugu Wikisource: proofread and validated scan pages to plain text, one file per book.

    python clean_wikisource.py <tewikisource-...-pages-articles.xml.bz2> <out_dir> <flags.tsv>
                               [--min-telugu 0.8]

Only pages of the page namespace (104) with quality level 3 (proofread) or 4 (validated) are
used. Pages that are still raw OCR (levels 0 to 2) and texts typed directly into the main
namespace, which have no scan behind them, are left out. Pages are grouped by their index
file (the scanned book) and put in page order.
  - The page header and footer (running title, page number) are removed.
  - Wiki markup is removed (wikitext.py); footnotes, tables, contents lists and images go.
  - As on Wikisource itself, text runs on from one page to the next unless the page ends
    with a paragraph break or the next page is not proofread.
  - Paragraphs that are not mostly Telugu are dropped.
  - Sanskrit verses quoted in Telugu script are dropped where they can be recognised: a verse
    labelled as a sloka, or a paragraph in which 15% or more of the words end in m, t, d or a
    visarga (textutil.is_sanskrit). Slokas without such endings stay in.
Dropped books
  - translation: the index page names a translator, or the title says so, or the book is
    listed in <flags.tsv> (columns: index name, reason);
  - under 100 Telugu words left.
Writes <out_dir>/ws_NNNNN.txt, <out_dir>/clean_stats.tsv and <out_dir>/dropped_templates.tsv.
"""
import argparse, collections, os, re
import wikitext
from textutil import is_sanskrit, is_telugu, nwords, tidy

A, Z = "\x02", "\x03"
HYPH = re.compile(r"[ఀ-౿]-$")
TELUGU1 = re.compile(r"[ఀ-౿]")
NOINC = re.compile(r"<noinclude\b[^>]*>.*?</noinclude\s*>", re.S | re.I)
QUAL = re.compile(r'<pagequality level="(\d)"')
# an image at the very top or bottom of a page does not end the paragraph that runs across the page break
_IMG = r"(?:\{\{\s*(?:css[ _]image[ _]crop|raw[ _]image)[^{}]*\}\}|\[\[\s*(?:దస్త్రం|బొమ్మ|ఫైలు|file|image)\s*:[^\[\]]*\]\])"
EDGE_S = re.compile(r"^(?:\s*" + _IMG + r")+\s*", re.I)
EDGE_E = re.compile(r"(?:\s*" + _IMG + r")+\s*$", re.I)
FIELD = re.compile(r"^\|\s*([^=|\n]{1,30}?)\s*=[ \t]*(.*)$", re.M)
TRANSLATION_WORDS = ("అనువాద", "ఆంధ్రీకరణ", "తెనిగింపు")

def norm(t):
    return re.sub(r"\s+", " ", t.replace("_", " ")).strip()

def plain(v):
    """Text of an index-page field: link targets and markup removed."""
    v = re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]", r"\1", v)
    return tidy(re.sub(r"<[^>]+>|\{\{[^{}]*\}\}|'{2,}", " ", v))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dump"); ap.add_argument("out"); ap.add_argument("flags")
    ap.add_argument("--min-telugu", type=float, default=0.8)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    flags = {}
    for l in open(a.flags, encoding="utf-8"):
        p = l.rstrip("\n").split("\t")
        if len(p) >= 2 and not l.startswith("#"): flags[norm(p[0])] = p[1]
    books = collections.defaultdict(dict); info = {}
    levels = collections.Counter(); lost = collections.Counter()
    for pid, title, ns, text, red in wikitext.dump_pages(a.dump):
        if ns == 106:
            f = {k.strip(): plain(v) for k, v in FIELD.findall(text)}
            info[norm(title.split(":", 1)[1])] = (f.get("అనువాదకులు", ""), f.get("భాష", ""), f.get("సంవత్సరం", ""),
                                                 f.get("రచయిత", ""), f.get("శీర్షిక", ""))
            continue
        if ns != 104: continue
        m = QUAL.search(text); lv = m.group(1) if m else "none"; levels[lv] += 1
        if lv not in ("3", "4"): continue
        name = title.split(":", 1)[1]
        idx, _, num = name.rpartition("/")
        if not num.isdigit(): idx, num = name, "0"
        body = EDGE_E.sub("", EDGE_S.sub("", NOINC.sub("", text).replace("﻿", "").strip()))
        if not body: continue
        books[norm(idx)][int(num)] = (lv, wikitext.strip(A + body + Z, lost))
    tot = collections.Counter(); n = 0
    with open(f"{a.out}/clean_stats.tsv", "w", encoding="utf-8") as rep:
        rep.write("file\tstatus\tpages\tvalidated_pages\tparas\twords\tverse_share\tsanskrit_words_dropped\t"
                  "translator\tlanguage\tyear\tauthor\ttitle\tindex\n")
        for idx in sorted(books):
            pages = books[idx]; n += 1; fid = f"ws_{n:05d}"
            paras, prev, open_end = [], None, False
            for num in sorted(pages):
                ps = [p for p in pages[num][1]]
                cont = open_end and prev == num - 1 and ps and ps[0].startswith(A) and ps[0] != A
                open_end = bool(ps) and ps[-1].endswith(Z) and ps[-1] != Z
                ps = [tidy(p.replace(A, "").replace(Z, "")) if "\n" not in p else
                      "\n".join(x for x in (tidy(l.replace(A, "").replace(Z, "")) for l in p.split("\n")) if x) for p in ps]
                ps = [p for p in ps if p]
                if cont and paras and ps and "\n" not in paras[-1] and "\n" not in ps[0]:
                    if HYPH.search(paras[-1]) and TELUGU1.match(ps[0]):      # word split by the page break
                        paras[-1] = paras[-1][:-1] + ps[0]
                    else:
                        paras[-1] += " " + ps[0]
                    ps = ps[1:]
                paras += ps; prev = num
            telugu = [p for p in paras if is_telugu(p, a.min_telugu)]
            kept = [p for p in telugu if not is_sanskrit(p)]
            body = "\n".join(kept); words = nwords(body)
            sk = nwords("\n".join(telugu)) - words
            verse = nwords("\n".join(p for p in kept if "\n" in p)) / words if words else 0.0
            tr, lang, year, author, title = info.get(idx, ("", "", "", "", ""))
            if idx in flags: status = "dropped: " + flags[idx]
            elif tr or any(w in idx or w in title for w in TRANSLATION_WORDS): status = "dropped: translation"
            elif words < 100: status = "dropped: under 100 Telugu words"
            else:
                status = "kept"
                open(f"{a.out}/{fid}.txt", "w", encoding="utf-8").write("\n\n".join(kept) + "\n")
            tot[status] += 1; tot["words " + status] += words; tot["pages " + status] += len(pages)
            tot["Sanskrit words dropped from kept books"] += sk if status == "kept" else 0
            rep.write(f"{fid}\t{status}\t{len(pages)}\t{sum(1 for v in pages.values() if v[0] == '4')}\t"
                      f"{len(kept)}\t{words}\t{verse:.2f}\t{sk}\t{tr}\t{lang}\t{year}\t{author}\t{title}\t{idx}\n")
    with open(f"{a.out}/dropped_templates.tsv", "w", encoding="utf-8") as o:
        for k, v in lost.most_common(): o.write(f"{v}\t{k}\n")
    print("page quality levels:", dict(levels))
    for k, v in sorted(tot.items()): print(k, v)
    print("Telugu words inside dropped templates:", sum(lost.values()), lost.most_common(25))

if __name__ == "__main__":
    main()
