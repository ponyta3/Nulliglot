"""Clean two scholarly collections of public-domain Georgian literature published on GitHub.

    python clean_github_lit.py <raw_dir> <out_dir>

<raw_dir> is data/raw/github_lit, holding shallow clones of
  ELTeC-geo    https://github.com/COST-ELTeC/ELTeC-geo   (Georgian Novel Corpus, COST Action
               CA16204, editor Irakli Khvedelidze): 29 novels and long stories, TEI in level1/
  georgdracor  https://github.com/dracor-org/georgdracor (Georgian Drama Corpus): 7 plays, tei/
Basis of right: every author kept here died in 1955 or earlier (public domain, Article 31 of
the copyright law); both projects release their transcription and encoding without any claim
(ELTeC README: "All texts ... are in the public domain. No claim to copyright ..."; DraCor: CC0).
The year of death is NOT taken from the projects' metadata (the ELTeC table repeats wrong years)
but from the table DEATH below. A file whose author is not in DEATH, or died after 1955 or
before 1801, is left out (Kakabadze, died 1972).

Output: <out_dir>/<id>.txt (title, then paragraphs, one blank line between them),
<out_dir>/clean_stats.tsv and <out_dir>/SUMMARY.tsv. Rules only; no model of any kind.

Novels: the paragraphs (<p>) of the body in order; the verse lines (<l>) of one group are put
on one paragraph, separated by " / "; headings (<head>) are kept when they hold a Georgian word
(chapter numbers go). Front and back matter and notes are not read.
Plays: one paragraph per speech: the speaker's name, a full stop, the speech; stage directions
inside a speech stay in brackets, those between speeches are a paragraph in brackets. The list
of characters is not read.
Left out, paragraph by paragraph: under 90% of the words in Georgian script (Russian lines in
the comedies), an "@" (a mark-up slip in the plays), U+FFFD, no Georgian word.
"""
import collections, glob, os, re, sys
import xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from textutil import KAW, is_georgian, tidy as _tidy

def tidy(s): return _tidy(re.sub(r"\s+", " ", s))      # line breaks of the XML file are not paragraph breaks

# author key (from the file name) -> (name, year of death)
DEATH = {
    "Kazbegi": ("ალექსანდრე ყაზბეგი", 1893), "Ninoshvili": ("ეგნატე ნინოშვილი", 1894),
    "Chavchavadze": ("ილია ჭავჭავაძე", 1907), "Gabashvili": ("ეკატერინე გაბაშვილი", 1938),
    "Mgaloblishvili": ("სოფრომ მგალობლიშვილი", 1925), "Lomtatidze": ("ჭოლა ლომთათიძე", 1915),
    "Kldiashvili": ("დავით კლდიაშვილი", 1931), "Purceladze": ("ანტონ ფურცელაძე", 1913),
    "Chonkadze": ("დანიელ ჭონქაძე", 1860), "Tatarishvili": ("კონდრატე თათარიშვილი (უიარაღო)", 1929),
    "Aragvispireli": ("შიო არაგვისპირელი", 1926), "Barnovi": ("ვასილ ბარნოვი", 1934),
    "Lortqipanidze": ("ნიკო ლორთქიფანიძე", 1944), "Ardaziani": ("ლავრენტი არდაზიანი", 1870),
    "GEO00022_Tsereteli": ("გიორგი წერეთელი", 1900), "GEO00023_Tsereteli": ("გიორგი წერეთელი", 1900),
    "GEO00024_Tsereteli": ("აკაკი წერეთელი", 1915),
    "antonov": ("ზურაბ ანტონოვი", 1854), "antonovi": ("ზურაბ ანტონოვი", 1854),
    "eristavi": ("გიორგი ერისთავი", 1864), "tsereteli": ("აკაკი წერეთელი", 1915),
    "kakabadze": ("პოლიკარპე კაკაბაძე", 1972),
}

def local(tag): return tag.rsplit("}", 1)[-1]

def text_of(e, stage_brackets=False):
    """All text under e; <note> is skipped; <stage> goes in brackets when asked."""
    out = [e.text or ""]
    for c in e:
        t = local(c.tag)
        if t == "note": pass
        elif t == "stage" and stage_brackets: out.append(" (" + text_of(c).strip() + ") ")
        else: out.append(text_of(c, stage_brackets))
        out.append(c.tail or "")
    return "".join(out)

def novel(body):
    paras, verse = [], []
    def flush():
        if verse: paras.append(" / ".join(verse)); verse.clear()
    def walk(e):
        for c in e:
            t = local(c.tag)
            if t == "l":
                s = tidy(text_of(c))
                if s: verse.append(s)
                continue
            if t in ("p", "head"):
                flush(); s = tidy(text_of(c))
                if s and (t == "p" or KAW.search(s)): paras.append(s)
                if t == "p": continue                      # verse inside a paragraph is already in its text
            elif t == "note": continue
            else:
                if t != "lg": flush()
                walk(c)
                if t in ("lg", "quote", "div"): flush()
    walk(body); flush()
    return paras

def play(body):
    paras = []
    def walk(e):
        for c in e:
            t = local(c.tag)
            if t == "sp":
                who, parts = "", []
                for x in c:
                    xt = local(x.tag)
                    if xt == "speaker": who = tidy(text_of(x)).rstrip(".:")
                    elif xt == "stage": parts.append("(" + tidy(text_of(x)) + ")")
                    elif xt in ("p", "l", "lg", "ab"): parts.append(tidy(text_of(x, True)))
                s = tidy(" ".join(p for p in parts if p))
                if s: paras.append(f"{who}. {s}" if who else s)
            elif t == "stage":
                s = tidy(text_of(c))
                if s: paras.append("(" + s + ")")
            elif t == "head":
                s = tidy(text_of(c))
                if s and KAW.search(s): paras.append(s)
            elif t in ("castList", "note", "set"): continue
            else: walk(c)
    walk(body)
    return paras

def main():
    raw, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    for f in glob.glob(f"{out}/*.txt"): os.remove(f)
    rows, removed = [], collections.Counter()
    files = [("novel", f) for f in sorted(glob.glob(f"{raw}/ELTeC-geo/level1/*.xml"))] + \
            [("play", f) for f in sorted(glob.glob(f"{raw}/georgdracor/tei/*.xml"))]
    for kind, f in files:
        stem = os.path.basename(f)[:-4]
        key = stem if stem in DEATH else stem.split("_")[1] if kind == "novel" else re.split(r"[-_]", stem)[0]
        doc = ("eltec_" if kind == "novel" else "dracor_") + stem
        root = ET.parse(f).getroot()
        title = ""
        for e in root.iter():
            if local(e.tag) == "title":
                title = tidy(text_of(e)); break
        title = re.sub(r"\s*[:.]?\s*(ELTeC|DraCor).*$", "", title).strip()
        if key not in DEATH:
            rows.append([doc, kind, "", "", "excluded: author not in the table of death years", 0, 0, title]); continue
        name, died = DEATH[key]
        if not 1801 <= died <= 1955:
            rows.append([doc, kind, name, died, "excluded: author died after 1955 (in copyright)" if died > 1955 else "excluded: before 1801", 0, 0, title]); continue
        body = next(e for e in root.iter() if local(e.tag) == "body")
        paras = novel(body) if kind == "novel" else play(body)
        kept = []
        for p in paras:
            w = len(KAW.findall(p))
            why = "no Georgian word" if not w else "mark-up slip (@)" if "@" in p else "unreadable character (U+FFFD)" if "�" in p \
                  else "not Georgian (under 90% of the words)" if not is_georgian(p) else ""
            if why: removed[(kind, why)] += w
            else: kept.append(p)
        words = sum(len(KAW.findall(p)) for p in kept)
        with open(f"{out}/{doc}.txt", "w", encoding="utf-8") as o: o.write("\n\n".join([title] + kept) + "\n")
        rows.append([doc, kind, name, died, "kept", len(kept), words, title])
    with open(f"{out}/clean_stats.tsv", "w", encoding="utf-8") as o:
        o.write("id\tkind\tauthor\tdied\tstatus\tparagraphs\twords\ttitle\n")
        for r in rows: o.write("\t".join(map(str, r)) + "\n")
    with open(f"{out}/SUMMARY.tsv", "w", encoding="utf-8") as o:
        o.write("part\titem\tdocuments\tgeorgian_words\n")
        for kind in ("novel", "play"):
            k = [r for r in rows if r[1] == kind and r[4] == "kept"]
            o.write(f"kept\t{kind}\t{len(k)}\t{sum(r[6] for r in k)}\n")
            for r in rows:
                if r[1] == kind and r[4] != "kept": o.write(f"{r[4]}\t{r[0]}\t1\t\n")
        for (kind, why), w in sorted(removed.items()): o.write(f"removed inside kept documents\t{kind}: {why}\t\t{w}\n")
    print(open(f"{out}/SUMMARY.tsv", encoding="utf-8").read())

if __name__ == "__main__":
    main()
