"""Clean Hindi Wikisource: proofread and validated scan pages to plain text, one file per book.

    python clean_wikisource.py <hiwikisource-...-pages-articles.xml.bz2> <out_dir> <flags.tsv>
                               [--min-hindi 0.9] [--min-function 0.15]

Only pages of the page namespace (250, पृष्ठ) with quality level 3 (proofread) or 4 (validated)
are used: a volunteer has compared them with the scan. Pages that are still raw OCR (levels 0
to 2) are left out (condition 5), and so are texts typed directly into the main namespace,
which have no scan behind them. Pages are grouped by their index file (the scanned book,
namespace 252, विषयसूची) and put in page order.
  - The page header and footer (running title, page number) are removed.
  - Wiki markup is removed (wikitext.py); footnotes, tables, contents lists and images go.
  - As on Wikisource itself, text runs on from one page to the next unless the page ends
    with a paragraph break or the next page is not proofread.
  - A paragraph is kept when it passes textutil.is_hindi: at least 90% of its words in
    Devanagari (condition 11), and, for 12 words or more, at least 10% Hindi function words
    and no Sanskrit endings (condition 1: Sanskrit verses, Braj and Awadhi verse and other
    languages written in Devanagari are not Hindi prose).
Dropped books (the first reason that applies)
  - listed in <flags.tsv> (columns: index name, reason);
  - translation: the index page names a translator, the title says so, or the pages carry
    source notes such as [ अंग्रेजीसे ] (condition 4);
  - language: the index page names a language other than Hindi;
  - dictionary: word lists, not running text;
  - not modern Hindi: under --min-function of the book's words are Hindi function words
    (books of Braj or Awadhi verse, Sanskrit texts with a short Hindi gloss);
  - under 100 Hindi words left.
Writes <out_dir>/ws_NNNNN.txt (paragraphs separated by an empty line; verse lines by a single
line break), <out_dir>/clean_stats.tsv and <out_dir>/dropped_templates.tsv.
"""
import argparse, collections, os, re
import wikitext
from textutil import DEV, hindi_share, is_hindi, is_hindi_script, nwords, tidy

A, Z = "\x02", "\x03"
PAGE_NS, INDEX_NS = 250, 252
HYPH = re.compile(r"[ऀ-ॿ]-$")
NOINC = re.compile(r"<noinclude\b[^>]*>.*?</noinclude\s*>", re.S | re.I)
QUAL = re.compile(r'<pagequality level="(\d)"')
# an image at the very top or bottom of a page does not end the paragraph that runs across the page break
_IMG = r"(?:\{\{\s*(?:css[ _]image[ _]crop|raw[ _]image)[^{}]*\}\}|\[\[\s*(?:चित्र|फ़ाइल|फ़ाइल|फाइल|file|image)\s*:[^\[\]]*\]\])"
EDGE_S = re.compile(r"^(?:\s*" + _IMG + r")+\s*", re.I)
EDGE_E = re.compile(r"(?:\s*" + _IMG + r")+\s*$", re.I)
FIELD = re.compile(r"^\|\s*([^=|\n]{1,30}?)\s*=[ \t]*(.*)$", re.M)
TRANSLATION_TITLE = re.compile("अनुवाद|भाषांतर|भाषान्तर|रूपांतर|रूपान्तर|भाषानुवाद|अनूदित")
# source notes printed under a translated item: [ अंग्रेजीसे ], [गुजराती से]
FROM_NOTE = re.compile(r"\[\s*(?:मूल\s*)?(?:अंग्रेज़ी|अंग्रेज़ी|अंग्रेजी|अँग्रेज़ी|अँग्रेजी|गुजराती|बंगला|बँगला|बांग्ला|मराठी|उर्दू|संस्कृत|तमिल|फ़ारसी|फारसी)\s*से\s*\]")
DICTIONARY = re.compile("शब्दसागर|शब्दकोश|शब्दकोष|शब्द-कोश|शब्द-कोष|शब्दावली|पर्यायवाची|निघंटु|निघण्टु")
HINDI_LANG = {"", "hi", "hin", "हिन्दी", "हिंदी", "हिंंदी", "hindi"}

def norm(t):
    return re.sub(r"\s+", " ", t.replace("_", " ")).strip()

def plain(v):
    """Text of an index-page field: link targets and markup removed."""
    v = re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]", r"\1", v)
    return tidy(re.sub(r"<[^>]+>|\{\{[^{}]*\}\}|'{2,}", " ", v))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dump"); ap.add_argument("out"); ap.add_argument("flags")
    ap.add_argument("--min-hindi", type=float, default=0.9)
    ap.add_argument("--min-function", type=float, default=0.15)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    for f in os.listdir(a.out):                          # files of an earlier run
        if re.fullmatch(r"ws_\d+\.txt", f): os.remove(f"{a.out}/{f}")
    flags = {}
    if os.path.exists(a.flags):
        for l in open(a.flags, encoding="utf-8"):
            p = l.rstrip("\n").split("\t")
            if len(p) >= 2 and not l.startswith("#"): flags[norm(p[0])] = p[1]
    books = collections.defaultdict(dict); info = {}; notes = collections.Counter()
    levels = collections.Counter(); lost = collections.Counter()
    for pid, title, ns, text, red in wikitext.dump_pages(a.dump):
        if ns == INDEX_NS:
            f = {k.strip().lower(): plain(v) for k, v in FIELD.findall(text)}
            info[norm(title.split(":", 1)[1])] = f
            continue
        if ns != PAGE_NS: continue
        m = QUAL.search(text); lv = m.group(1) if m else "none"; levels[lv] += 1
        if lv not in ("3", "4"): continue
        name = title.split(":", 1)[1]
        idx, _, num = name.rpartition("/")
        if not num.isdigit(): idx, num = name, "0"
        body = EDGE_E.sub("", EDGE_S.sub("", NOINC.sub("", text).replace("﻿", "").strip()))
        if not body: continue
        notes[norm(idx)] += len(FROM_NOTE.findall(body))
        books[norm(idx)][int(num)] = (lv, wikitext.strip(A + body + Z, lost))
    tot = collections.Counter(); n = 0
    with open(f"{a.out}/clean_stats.tsv", "w", encoding="utf-8") as rep:
        rep.write("file\tstatus\tpages\tvalidated_pages\tparas\twords\tverse_share\tfunction_word_share\t"
                  "words_dropped_script\twords_dropped_language\tfrom_notes\ttranslator\tlanguage\tyear\tauthor\ttitle\tindex\n")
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
                    if HYPH.search(paras[-1]) and DEV.match(ps[0]):      # word split by the page break
                        paras[-1] = paras[-1][:-1] + ps[0]
                    else:
                        paras[-1] += " " + ps[0]
                    ps = ps[1:]
                paras += ps; prev = num
            script = [p for p in paras if is_hindi_script(p, a.min_hindi)]
            kept = [p for p in script if is_hindi(p, a.min_hindi)]
            body = "\n".join(kept); words = nwords(body)
            w_all = nwords("\n".join(paras)); w_script = nwords("\n".join(script))
            fshare = hindi_share("\n".join(script))
            verse = nwords("\n".join(p for p in kept if "\n" in p)) / words if words else 0.0
            f = info.get(idx, {})
            tr = " ".join(x for x in (f.get("translator", ""), f.get("co-translator1", "")) if x)
            title = f.get("title", ""); lang = f.get("language", "")
            if idx in flags: status = "dropped: " + flags[idx]
            elif tr or TRANSLATION_TITLE.search(idx) or TRANSLATION_TITLE.search(title) or notes[idx] >= 3:
                status = "dropped: translation"
            elif lang.lower() not in HINDI_LANG: status = "dropped: language " + lang
            elif DICTIONARY.search(title) or DICTIONARY.search(re.sub(r"\.(?:pdf|djvu)$", "", idx)): status = "dropped: dictionary"
            elif words >= 100 and fshare < a.min_function: status = "dropped: not modern Hindi (function words)"
            elif words < 100: status = "dropped: under 100 Hindi words"
            else:
                status = "kept"
                open(f"{a.out}/{fid}.txt", "w", encoding="utf-8").write("\n\n".join(kept) + "\n")
            tot[status] += 1; tot["words " + status] += words; tot["pages " + status] += len(pages)
            if status == "kept":
                tot["kept books: words dropped by the script rule"] += w_all - w_script
                tot["kept books: words dropped by the language rule"] += w_script - words
            rep.write(f"{fid}\t{status}\t{len(pages)}\t{sum(1 for v in pages.values() if v[0] == '4')}\t"
                      f"{len(kept)}\t{words}\t{verse:.2f}\t{fshare:.3f}\t{w_all - w_script}\t{w_script - words}\t{notes[idx]}\t"
                      f"{tr}\t{lang}\t{f.get('year', '')}\t{f.get('author', '')}\t{title}\t{idx}\n")
    with open(f"{a.out}/dropped_templates.tsv", "w", encoding="utf-8") as o:
        for k, v in lost.most_common(): o.write(f"{v}\t{k}\n")
    print("page quality levels:", dict(levels))
    for k, v in sorted(tot.items()): print(k, v)
    print("Hindi words inside dropped templates:", sum(lost.values()), lost.most_common(25))

if __name__ == "__main__":
    main()
