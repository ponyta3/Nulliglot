"""Which knihi.com authors are in the public domain.

    python knihi_authors.py <autary.html> <wikimedia_dir> <out.tsv>

knihi.com (Belaruskaja Palichka) gives no licence of the authors and no death years, so only
authors whose death year we can establish ourselves are taken (conditions 8 to 10). The
death year is looked up by the author's name in three places, in this order:
  1. the author pages of Belarusian Wikisource (field ДС);
  2. Belarusian Wikipedia, official spelling: an article with that title in a category
     "Памерлі ў <year> годзе" (and, as a check, "Нарадзіліся ў <year> годзе");
  3. Belarusian Wikipedia, classical spelling: the same categories.
The site lists "Surname Given-names"; the wikis title "Given-names Surname". Both orders
and ё/е are tried. A name that matches nothing, or matches a person with no death year, is
not taken. The table is meant to be read by eye before the download: a namesake (same name,
other person) shows as an odd birth year or description.
The name match misses authors whose name is spelled differently on the site (Зьмітрок for
Змітрок, a pen name, a patronymic in the article title). Those found by a second search of
the same dumps and checked by eye one by one are listed, with the evidence, in
knihi_authors_checked.tsv next to <out.tsv>; that file overrides the name match.
Writes one row per author of the site: slug, name, death_year, birth_year, source, take
(yes when the death year is --pd-year or earlier).
"""
import re, sys
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import wikitext

INDEX, W, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
PD_YEAR = 1973
D = "20261201"
DEATH_F = re.compile(r"\|\s*(?:ДС|Дата смерці|Дата сьмерці)\s*=([^\n]*)")
BIRTH_F = re.compile(r"\|\s*(?:ДН|Дата нараджэння|Дата нараджэньня)\s*=([^\n]*)")
YEAR = re.compile(r"(?<!\d)(\d{4})(?!\d)")
DCAT = re.compile(r"\[\[\s*Катэгорыя\s*:\s*Памерлі ў (\d{3,4}) годзе", re.I)
BCAT = re.compile(r"\[\[\s*Катэгорыя\s*:\s*Нарадзіліся ў (\d{3,4}) годзе", re.I)

def key(name):
    name = re.sub(r"\s*\([^)]*\)", "", name).lower().replace("ё", "е").replace("’", "'").replace("ʼ", "'")
    return " ".join(sorted(re.sub(r"[^\w' -]", " ", name).split()))

def first(rx, text):
    m = rx.search(text); y = YEAR.findall(m.group(1)) if m else []
    return int(y[0]) if y else None

people = {}                                      # key -> (death, birth, source); the first source wins
for pid, title, ns, text, red in wikitext.dump_pages(f"{W}/bewikisource-{D}-pages-articles.xml.bz2"):
    if ns == 102 and not red:
        people.setdefault(key(title.split(":", 1)[1]), (first(DEATH_F, text), first(BIRTH_F, text), "wikisource author page"))
for wiki, label in (("bewiki", "wikipedia"), ("be_x_oldwiki", "wikipedia (classical)")):
    for pid, title, ns, text, red in wikitext.dump_pages(f"{W}/{wiki}-{D}-pages-articles.xml.bz2"):
        if ns or red: continue
        d, b = DCAT.search(text), BCAT.search(text)
        if not (d or b): continue
        k = key(title); old = people.get(k)
        new = (int(d.group(1)) if d else None, int(b.group(1)) if b else None, label)
        if old is None or (old[0] is None and new[0] is not None): people[k] = new

checked = {}
CHECKED = OUT.rsplit("/", 1)[0] + "/knihi_authors_checked.tsv"
try:
    for l in list(open(CHECKED, encoding="utf-8"))[1:]:
        c = l.rstrip("\n").split("\t")
        if len(c) >= 3: checked[c[0]] = (int(c[1]), int(c[2]) if c[2] else None, "checked by hand (knihi_authors_checked.tsv)")
except FileNotFoundError: pass
html = open(INDEX, encoding="utf-8").read()
rows = re.findall(r'<a href="/([A-Za-z0-9_\-]+)/">([^<]+)</a>', html)
n = 0
with open(OUT, "w", encoding="utf-8") as o:
    o.write("slug\tname\tdeath_year\tbirth_year\tsource\ttake\n")
    for slug, name in rows:
        p = checked.get(slug) or people.get(key(name))
        d, b, src = p if p else (None, None, "no match")
        take = "yes" if d is not None and d <= PD_YEAR else "no"
        n += take == "yes"
        o.write(f"{slug}\t{name.strip()}\t{d or ''}\t{b or ''}\t{src}\t{take}\n")
print("authors on the site:", len(rows), "matched:", sum(1 for s, nm in rows if key(nm) in people), "to take:", n)
