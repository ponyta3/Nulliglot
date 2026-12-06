"""Per-article licence table of the open-access journals.

    python journal_records.py <raw_dir> <table.tsv>

<raw_dir> is data/raw/journals as filled by download_journals.py (stages oai, pages and
constcourt). Writes one row per record:

  journal, id, year, section, title, language, licence_record, licence_page, read_from, url, verdict

Open Journal Systems journals
  licence_record  every dc:rights value of the OAI-PMH record, as given, joined with " | "
  licence_page    the text of the licence block of the article page (with the address of each
                  link in brackets); empty when the page has no such block
  read_from       where a Creative Commons address was found for this record: "OAI dc:rights",
                  "article page (DC.Rights)", "article page (licence block)"
  A record is IN when its own dc:rights names CC BY or CC BY-SA (any version) and it is not in
  a translation section. A licence statement in the site footer, or the journal's general
  licence terms printed on every article page, does not count: the Yearbook of Kartvelian
  Linguistics prints "Under the License CC BY 4.0 ..., the authors retain all rights" on every
  article page, also on records that carry no licence of their own; those are OUT, and are
  recognised by a licence block without the "This work is licensed under" line and no
  dc:rights licence.

Journal of Constitutional Law (Constitutional Court)
  One row per article file linked from the page of an issue. licence_record is the licence
  statement in the colophon (page 2 of the whole-issue PDF), all sentences, as printed.
  OUT: an article named in the colophon as under another licence; an article with the
  translation disclaimer on its first two pages ("თარგმანი: ... not responsible for the accuracy
  of the translation") or whose author note is in Latin script (a foreign author, translated
  for the journal).
"""
import glob, html, os, re, sys, urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from textutil import KA, tidy
from download_journals import JOURNALS

CC = re.compile(r"creativecommons\.org/licenses/([a-z-]+)/([0-9.]+)")
TRANSLATION_SECTION = re.compile(r"თარგმანი|^translations?$", re.I)
# an author note in English (a note in a Georgian font with a broken character table also comes out in Latin letters, but not as words)
FOREIGN_NOTE = re.compile(r"\b(?:Professor|Prof\.|University|Universität|Dr\.|Chair|Institute|Judge)\b")
COLS = ["journal", "id", "year", "section", "title", "language", "licence_record", "licence_page", "read_from", "url", "verdict"]

def read(p):
    return open(p, encoding="utf-8", errors="replace").read()

def clean(s):
    return tidy(re.sub(r"\s+", " ", html.unescape(s)))

def licences(s):
    """Set of (kind, version) for every Creative Commons address in s."""
    return set(CC.findall(s))

def name(l):
    return "CC " + l[0].upper() + " " + l[1]

def page_block(page):
    m = re.search(r'(?s)<div class="item copyright">(.*?)</div>', page)
    if not m: return ""
    b = re.sub(r'(?s)<a\b[^>]*href="([^"]*)"[^>]*>(.*?)</a>', lambda x: f"{x.group(2)} [{x.group(1)}]", m.group(1))
    b = re.sub(r"(?s)<h2.*?</h2>", " ", b)
    return clean(re.sub(r"<[^>]+>", " ", b))

def ojs(raw, j):
    sets = {}
    if os.path.exists(f"{raw}/{j}/oai/sets.xml"):
        for a, b in re.findall(r"(?s)<setSpec>([^<]*)</setSpec>\s*<setName>([^<]*)", read(f"{raw}/{j}/oai/sets.xml")):
            sets.setdefault(a, []).append(clean(b))
    rows = []
    for f in sorted(glob.glob(f"{raw}/{j}/oai/records_*.xml")):
        for r in re.findall(r"(?s)<record>.*?</record>", read(f)):
            if 'status="deleted"' in r: continue
            i = re.search(r"<identifier>[^<]*?article/(\d+)</identifier>", r).group(1)
            dc = lambda tag: [clean(x) for x in re.findall(rf"(?s)<dc:{tag}\b[^>]*>(.*?)</dc:{tag}>", r)]
            titles = dc("title")
            title = next((t for t in titles if KA.search(t)), titles[0] if titles else "")
            year = (re.findall(r"<dc:date[^>]*>(\d{4})", r) or [""])[0]
            spec = [s for s in re.findall(r"<setSpec>([^<]*)</setSpec>", r) if s != "driver"]
            names = sets.get(spec[0], [""]) if spec else [""]
            page = read(f"{raw}/{j}/pages/{i}.html") if os.path.exists(f"{raw}/{j}/pages/{i}.html") else ""
            # several sections can share one setSpec (Herald of Oriental Studies): the article page names the right one
            m = re.search(r'(?s)<meta name="DC\.Type\.articleType" content="([^"]*)"', page) or \
                re.search(r'(?s)<meta name="citation_section" content="([^"]*)"', page)
            section = (clean(m.group(1)) if m else "") or " / ".join(dict.fromkeys(names))
            rights = dc("rights")
            meta = " ".join(re.findall(r'<meta name="DC\.Rights" content="([^"]*)"', page))
            block = page_block(page)
            lr, lm, lb = licences(" ".join(rights)), licences(meta), licences(block)
            badge = "This work is licensed under" in block or "ეს ნამუშევარი ლიცენზირებულია" in block
            where = [w for w, ok in (("OAI dc:rights", lr), ("article page (DC.Rights)", lm), ("article page (licence block)", lb)) if ok]
            good = sorted(l for l in lr if l[0] in ("by", "by-sa"))
            bad = sorted(l for l in lr | lm | (lb if badge else set()) if l[0] not in ("by", "by-sa"))
            if bad: v = "out: licence " + ", ".join(name(l) for l in bad)
            elif not lr and lb and not badge:
                v = "out: no licence on the record; the article page prints only the journal's general licence terms"
            elif not good: v = "out: no licence on the record or its page"
            elif lm and not (lm & set(good)): v = "out: record and page disagree"
            elif TRANSLATION_SECTION.search(section): v = "out: translation section"
            else: v = "in: " + ", ".join(name(l) for l in good)
            rows.append([j, i, year, section, title, "+".join(dc("language")), " | ".join(rights), block,
                         "; ".join(where), f"{JOURNALS[j]}/article/view/{i}", v])
    return rows

def constcourt(raw):
    import pymupdf
    rows = []
    for d in sorted(glob.glob(f"{raw}/constcourt/*/")):
        issue = os.path.basename(d.rstrip("/"))
        files = [l.rstrip("\n").split("\t") for l in open(d + "files.tsv", encoding="utf-8")][1:]
        whole = [f for f in files if "მთლიანი გამოცემა" in f[1]]
        year = re.search(r"(20\d\d)", issue).group(1)
        colophon, where = "", "no whole-issue PDF"
        if whole and os.path.exists(d + whole[0][0]):
            doc = pymupdf.open(d + whole[0][0])
            for k in range(min(6, len(doc))):
                t = clean(doc[k].get_text())
                if "Creative Commons" in t:
                    a = t.find("ჟურნალში ნაშრომები")
                    b = max(m.end() for m in re.finditer(r"(?:https?://)?creativecommons\.\s?org/\s?licenses/[\w./-]+", t))
                    colophon = t[a:b].strip(); where = f"PDF colophon (page {k + 1} of the whole issue)"
                    break
        # works that the colophon puts under another licence: sentences after the first one, each with quoted titles
        sent = re.split(r"(?<=legalcode)\s+|(?<=\d\.\d)\.?\s+(?=[ა-ჰ])", colophon)
        general = sent[0] if sent else ""
        special = {}
        for s in sent[1:]:
            for t in re.findall(r"„([^“]+)“", s): special[re.sub(r"\W+", "", t)] = s
        for f, text, url, *_ in files:
            if "მთლიანი გამოცემა" in text: continue
            lic, v = general, None
            key = re.sub(r"\W+", "", text)
            for t, s in special.items():
                if t and (t in key or key in t): lic = s
            ls = licences(lic.replace(" ", "")) or ({("by", "2.0")} if "Attribution (CC BY) 2.0" in lic else set())
            if not ls and "Non-Commercial" in lic: ls = {("by-nc", "")}
            head = ""
            if os.path.exists(d + f):
                doc = pymupdf.open(d + f)
                head = "\n".join(doc[k].get_text() for k in range(min(2, len(doc))))
            note = [l.strip() for l in head.split("\n") if re.match(r"\s*\*", l)]
            if not colophon: v = "out: no licence statement found in the issue"
            elif any(l[0] not in ("by", "by-sa") for l in ls) or "Non-Commercial" in lic:
                v = "out: the colophon puts this article under a non-commercial licence (translated foreign author)"
            elif re.search(r"თარგმანი:|თარგმანის\s+სიზუსტეზე|თარგმნა", head):
                v = "out: translation (translation note on the first pages)"
            elif note and FOREIGN_NOTE.search(note[0]) and not KA.search(note[0]):
                v = "out: foreign author, translated (author note in Latin script)"
            else: v = "in: " + ", ".join(name(l) for l in sorted(ls))
            rows.append(["constcourt", f"{issue}/{f[:-4]}", year, "", text, "geo", lic, "", where, url, v])
    return rows

def main():
    raw, table = sys.argv[1], sys.argv[2]
    rows = []
    for j in JOURNALS: rows += ojs(raw, j)
    rows += constcourt(raw)
    os.makedirs(os.path.dirname(os.path.abspath(table)), exist_ok=True)
    with open(table, "w", encoding="utf-8") as o:
        o.write("\t".join(COLS) + "\n")
        for r in rows: o.write("\t".join(x.replace("\t", " ").replace("\n", " ") for x in r) + "\n")
    import collections
    c = collections.Counter((r[0], r[-1]) for r in rows)
    for (j, v), n in sorted(c.items()): print(f"{j}\t{n}\t{v}")

if __name__ == "__main__":
    main()
