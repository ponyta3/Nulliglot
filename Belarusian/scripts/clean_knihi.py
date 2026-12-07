"""Clean the knihi.com (Belaruskaja Palichka) text pages: one plain text file per work kept.

    python clean_knihi.py <raw_knihi_dir> <out_dir> <knihi_authors.tsv> [--min-script 0.9] [--min-words 20]

<raw_knihi_dir>/<author slug>/<work>.html, fetched by download_sources.py knihi for the
authors with take=yes in <knihi_authors.tsv> (died in 1973 or earlier) and for the
folk-works section. The site is not the rights holder, so nothing is taken on its word:
a work is kept only when every author named on its page is in that list (conditions 8 to 10).
Each page carries the library's record of the work as HEADER_FIELD comments (Authors, Title,
Edition, Translation, LangOrig, Lang, Pravapis, StyleGenre, years); they are copied to
clean_stats.tsv, which documents the origin of every text (condition 7).
TEXT
  - The text between BOOK_BEGIN and BOOK_END. Footnote marks, footnote blocks (notes of the
    modern editors), the contents list and the library's description are removed.
  - A <p> is a paragraph. Inside a POETRY block a <p> is a verse line and an empty <p> ends
    the stanza; a stanza is written as one paragraph with single line breaks. A work whose
    genre is verse (верш, паэма, басня, ...) and that has no POETRY block is read the same way.
  - Lines of dots only and picture captions (marked "<picture>") are removed.
  - A paragraph is kept when it passes textutil.is_belarusian (conditions 11 and 1).
  - Text of the modern editors is not the author's and is removed (conditions 8 and 9): a
    section whose heading is a commentary, afterword or editors' note (to the next heading of
    the same level), and a passage that ends in a signature dated after --pd-year (from the
    heading before it to the signature). The words removed are in the column words_editorial.
DROPPED WORKS (the first reason that applies)
  - translation: the record names a translator, an original language or translated authors
    (condition 4; Orzeszkowa, Mickiewicz and Syrokomla wrote in Polish);
  - language: the record gives a language other than Belarusian;
  - an author of the work is not in the public-domain list;
  - not Belarusian: over 15% of the Cyrillic words have a letter Belarusian does not have;
  - under --min-words Belarusian words.
Writes <out_dir>/<slug>__<work>.txt (title, blank line, paragraphs separated by an empty
line) and <out_dir>/clean_stats.tsv.
"""
import argparse, collections, csv, html, os, re
from textutil import foreign_share, function_share, is_belarusian, is_script, nwords, tidy

FIELD = re.compile(r"<!-- HEADER_FIELD (\w+): (.*?) -->")
FOLK = "Bielaruskaja_Narodnaja_Tvorcasc"
DROP = re.compile(r"<sup\b.*?</sup\s*>|<div class=\"(?:footnote|footnote-block|book-description)\".*?</div\s*>|"
                  r"<!-- TOC_BEGIN -->.*?<!-- TOC_END -->|<script\b.*?</script\s*>|<style\b.*?</style\s*>", re.S | re.I)
POETRY = re.compile(r"<!-- POETRY_BEGIN -->(.*?)<!-- POETRY_END -->", re.S)
PARA = re.compile(r"<(p|h[1-6]|center|blockquote|li)\b[^>]*>(.*?)</\1\s*>", re.S | re.I)
TAG = re.compile(r"<[^>]+>")
A, Z = "\x02", "\x03"
ONLY_MARKS = re.compile(r"^[\W_]+$")        # a line of dots (lines left out in the print); "<picture>" marks a caption
HEADING = re.compile(r"<h([1-6])\b[^>]*>(.*?)</h\1\s*>", re.S | re.I)
EDITORIAL = re.compile(r"^\W*(?:каментар|камэнтар|пасляслоў|пасьляслоў|ад рэдак|ад выдав|ад ўклад|ад уклад|пра аўтара|аб аўтару)", re.I)
SIGN = re.compile(r"<p class=\"sign\">(.*?)</p\s*>", re.S | re.I)
YEAR = re.compile(r"(?<!\d)(1[89]\d\d|20\d\d)(?!\d)")

def without_editors(body, pd_year):
    """Remove the modern editors' sections; returns the body and the text removed."""
    cut = []
    heads = [(m.start(), int(m.group(1)), html.unescape(TAG.sub("", m.group(2))).strip()) for m in HEADING.finditer(body)]
    for i, (pos, level, title) in enumerate(heads):
        if EDITORIAL.match(title):
            end = next((p for p, l, _ in heads[i + 1:] if l <= level), len(body))
            cut.append((pos, end))
    for m in SIGN.finditer(body):
        years = [int(y) for y in YEAR.findall(TAG.sub("", m.group(1)))]
        if years and max(years) > pd_year:
            end = m.end()
            while True:                              # the lines of one signature follow each other
                n = SIGN.match(body, end + len(body[end:]) - len(body[end:].lstrip()))
                if not n: break
                end = n.end()
            cut.append((max([p for p, _, _ in heads if p < m.start()], default=0), end))
    removed = []
    for b, e in sorted(cut, reverse=True):
        removed.append(body[b:e]); body = body[:b] + body[e:]
    return body, " ".join(removed)

def key(name):
    name = re.sub(r"\s*\([^)]*\)", "", name).lower().replace("ё", "е").replace("’", "'").replace("ʼ", "'")
    return " ".join(sorted(re.sub(r"[^\w' -]", " ", name).split()))

def text_of(fragment):
    t = re.sub(r"<br\s*/?>", "\n", fragment, flags=re.I)
    t = html.unescape(TAG.sub("", t))
    return "\n".join(x for x in (tidy(l) for l in t.split("\n")) if x and not ONLY_MARKS.match(x) and not x.startswith("<picture>"))

def poem(m):
    """Verse lines to stanzas; marked so that the paragraph pass leaves them alone."""
    stanzas, cur = [], []
    for _, inner in PARA.findall(m.group(1)):
        line = text_of(inner)
        if line: cur.append(line)
        elif cur: stanzas.append("\n".join(cur)); cur = []
    if cur: stanzas.append("\n".join(cur))
    return "".join(f"<p>{A}{html.escape(s)}{Z}</p>" for s in stanzas)

VERSE_GENRE = re.compile(r"/(?:верш|паэма|басня|санет|байка|песня|вершаваная|балада|раманс|эпіграма|вянок)", re.I)

def paragraphs(body, verse=False):
    body = DROP.sub(" ", body)
    if verse and "POETRY_BEGIN" not in body:        # a poem typed as plain <p> lines: the whole text is verse
        body = "<!-- POETRY_BEGIN -->" + body + "<!-- POETRY_END -->"
    body = POETRY.sub(poem, body)
    body = re.sub(r"<!--.*?-->", "", body, flags=re.S)
    out = []
    for _, inner in PARA.findall(body):
        if A in inner: out.append(html.unescape(inner.replace(A, "").replace(Z, "")))
        else:
            t = text_of(inner)
            if t: out.append(t)
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("raw"); ap.add_argument("out"); ap.add_argument("authors")
    ap.add_argument("--min-script", type=float, default=0.9)
    ap.add_argument("--min-words", type=int, default=20)
    ap.add_argument("--pd-year", type=int, default=1973)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    for f in os.listdir(a.out):
        if f.endswith(".txt"): os.remove(f"{a.out}/{f}")
    pd = {key(r["name"]): r["death_year"] for r in csv.DictReader(open(a.authors, encoding="utf-8"), delimiter="\t")
          if r["take"] == "yes"}
    tot = collections.Counter()
    with open(f"{a.out}/clean_stats.tsv", "w", encoding="utf-8") as rep:
        rep.write("file\tstatus\tparas\twords\tverse_share\tfunction_word_share\tforeign_letter_share\twords_dropped_script\t"
                  "words_dropped_language\twords_editorial\tdeath_years\tauthors\ttitle\tgenre\tspelling\tcreated\tfirst_published\tedition\t"
                  "translator\toriginal_language\tlanguage\n")
        for slug in sorted(d for d in os.listdir(a.raw) if os.path.isdir(f"{a.raw}/{d}")):
            for name in sorted(os.listdir(f"{a.raw}/{slug}")):
                if not name.endswith(".html") or name == "index.html": continue
                page = open(f"{a.raw}/{slug}/{name}", encoding="utf-8", errors="replace").read()
                f = dict(FIELD.findall(page))
                b, e = page.find("<!-- BOOK_BEGIN -->"), page.find("<!-- BOOK_END -->")
                body, editors = without_editors(page[b:e], a.pd_year) if 0 <= b < e else ("", "")
                w_editors = nwords(html.unescape(TAG.sub(" ", editors)))
                paras = paragraphs(body, bool(VERSE_GENRE.search(f.get("StyleGenre", "")))) if body else []
                script = [p for p in paras if is_script(p, a.min_script)]
                kept = [p for p in script if is_belarusian(p, a.min_script)]
                stext, ktext = "\n".join(script), "\n".join(kept)
                w_all, w_script, words = nwords("\n".join(paras)), nwords(stext), nwords(ktext)
                foreign = foreign_share(stext)
                verse = nwords("\n".join(p for p in kept if "\n" in p)) / words if words else 0.0
                authors = [x.strip() for x in f.get("Authors", "").split(",") if x.strip()]
                dy = [pd.get(key(x), "not in the list") for x in authors]
                tr = f.get("Translation", "") or f.get("AuthorsTranslated", ""); lo = f.get("LangOrig", ""); lang = f.get("Lang", "")
                if not (0 <= b < e): status = "dropped: no text block"
                elif tr or lo: status = "dropped: translation"
                elif lang and lang not in ("bel", "be"): status = "dropped: language " + lang
                elif slug != FOLK and (not authors or "not in the list" in dy): status = "dropped: an author is not in the public-domain list"
                elif w_script >= a.min_words and foreign > 0.15: status = "dropped: not Belarusian (letters)"
                elif words < a.min_words: status = f"dropped: under {a.min_words} Belarusian words"
                else:
                    status = "kept"
                    title = tidy(html.unescape(f.get("Title", "")))
                    head = [title] if title and is_belarusian(title, a.min_script) else []
                    if head and kept and kept[0].strip(" .").lower() == head[0].strip(" .").lower(): head = []
                    open(f"{a.out}/{slug}__{name[:-5]}.txt", "w", encoding="utf-8").write("\n\n".join(head + kept) + "\n")
                tot[status] += 1; tot["words " + status] += words
                if status == "kept":
                    tot["kept works: words dropped by the script rule"] += w_all - w_script
                    tot["kept works: words dropped by the language rule"] += w_script - words
                    tot["kept works: words of the modern editors removed"] += w_editors
                cell = lambda k: html.unescape(f.get(k, "")).replace("\t", " ")
                rep.write(f"{slug}__{name[:-5]}\t{status}\t{len(kept)}\t{words}\t{verse:.2f}\t{function_share(ktext):.3f}\t{foreign:.3f}\t"
                          f"{w_all - w_script}\t{w_script - words}\t{w_editors}\t{';'.join(dy)}\t{'; '.join(authors)}\t{cell('Title')}\t"
                          f"{cell('StyleGenre')}\t{cell('Pravapis')}\t{cell('CreationYear')}\t{cell('FirstPublicationYear')}\t"
                          f"{cell('Edition')}\t{tr}\t{lo}\t{lang}\n")
    for k, v in sorted(tot.items()): print(k, v)

if __name__ == "__main__":
    main()
