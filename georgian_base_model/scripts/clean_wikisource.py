"""Clean Georgian Wikisource: one plain-text file per work, sorted into buckets by rule.

    python clean_wikisource.py <raw_dir> <out_dir> <exclusions_dir> [--fetch-authors]

<raw_dir> holds kawikisource-20261201-pages-articles.xml.bz2 and the page, categorylinks and
linktarget tables. Georgian Wikisource does not use the proofreading tool: every text is typed
into a page of the main namespace. Only those pages are read (redirects are skipped).

Author of a page, first source that gives one:
  1. the `ავტორი` / `author` field of the page header (templates ანონსი and header);
  2. a link to a known author in the notes of the header ("[[ილია ჭავჭავაძე|...]] ლექსი");
  3. an author category ("ვაჟა-ფშაველას ლექსები"): the author is the header author of most
     pages of that category, or the known author whose name matches the category name;
  4. the page is listed on exactly one Wikisource author page;
  5. a known author's name in brackets at the end of the title;
  6. history library only: titles "1902 - Surname Name - Title" and 'Author - "Title"'.
Year of death: <exclusions_dir>/wikisource_author_lookup.tsv, written by --fetch-authors from
the years on the Wikisource author page, Wikidata (P570, through the ka.wikipedia article of
the same name) and the ka.wikipedia category "გარდაცვლილი <year>". Lines of
wikisource_authors_manual.tsv override it. The normal run uses no network.

Works: the subpages of a page ("ვეფხისტყაოსანი/...") and pages chained by the previous / next
fields of the header that share a title stem ("კალმასობა (დღე მეორე)") are joined into one
work in reading order. Every other page is one work.

Buckets (first rule that applies; folder name in brackets)
  g  dropped          the main page, disambiguation pages, pages that are lists of links, and
                      works with fewer than MIN_WORDS Georgian words after cleaning
  f  [f_official]     laws, constitutions, treaties (title, licence template or category)
  c  [c_translation]  a translator in the header; the category tree "foreign sources about
                      Georgia"; a foreign author; scripture and prayers
  d  [d_archaic]      the category tree "Georgian sources" (charters, chronicles, inscriptions,
                      manuscripts) and "historical materials"; any author who died by 1800
  e  [e_scholarship]  the rest of the history library (studies, bibliographies, descriptions,
                      genealogies) unless its author died 1801 to 1955
  a  [a_literature]   original Georgian text by an author who died 1801 to 1955
  b  [b_copyright]    author died after 1955, or is alive
  u  [unknown]        no author, or no year of death: not assumed to be public domain
Year boundary for d: Georgian is divided into Old (5th to 11th century), Middle (12th to 18th)
and New Georgian (from the 19th century). An author who died by 1800 wrote Middle or Old
Georgian; an author who died in 1801 or later is counted as New Georgian. The spelling reform
of the 1860s and 1870s removed the letters ჱ ჲ ჳ ჴ ჵ; `old_letters` in the metadata gives the
share of words with one of them, and `pre1879` marks works where it is 0.5% or more.

Text
  - header, navigation boxes, licence boxes, categories, images, footnotes, tables removed;
  - sections that are not the work are removed everywhere (web resources, notes, literature,
    publications); in the history library a page that has a "text" section keeps only that
    section and what follows it (the description, dating, summary, preface and a second copy
    of the text from another edition belong to the modern editor);
  - verse: a line ends with one newline, a stanza with a blank line. Verse is text inside
    <poem> or typed with <br>, and pages typed with one line per paragraph and a wider gap
    between stanzas. Prose typed inside <poem> (a fifth or more of the lines longer than 90
    characters) becomes one paragraph per line, as the page shows it;
  - footnotes pasted into the running text in an old 8-bit font (they show as Latin-1 or
    Cyrillic capitals) are removed and the paragraph they cut is joined again; the marks of
    printed line division (¬) and of footnotes (∗) are removed;
  - a paragraph is kept when at least 90% of its words are in Georgian script.
Writes <out_dir>/<bucket>/ws_NNNNN.txt, <out_dir>/metadata.tsv, SUMMARY.tsv,
dropped_templates.tsv, and in <exclusions_dir>: wikisource_authors.tsv, wikisource_pages.tsv,
wikisource_unknown.tsv, wikisource_dropped_sections.tsv.
"""
import argparse, bz2, collections, gzip, json, os, re, shutil, sys, time, urllib.parse, urllib.request
import xml.etree.ElementTree as ET
from wikitext import strip
from textutil import KAW, extra_letter_share, is_georgian, nwords, tidy

DUMP = "kawikisource-20261201"
MIN_WORDS = 10                 # a work with fewer Georgian words is dropped (bucket g)
ARCHAIC_UNTIL = 1800           # author died in this year or earlier: bucket d
PD_UNTIL = 1955                # author died in this year or earlier: public domain in Georgia in 2026
OLD_SPELLING = 0.005           # share of words with ჱ ჲ ჳ ჴ ჵ from which a work counts as pre-1879 spelling
FOLDER = {"a": "a_literature", "b": "b_copyright", "c": "c_translation", "d": "d_archaic",
          "e": "e_scholarship", "f": "f_official", "u": "unknown"}
UA = "corpus-research-fetch/1.0 (academic language-model corpus; python-urllib)"

# ---- category trees ---------------------------------------------------------------------------
HISTORY = "მასალები_საქართველოს_ისტორიისათვის"          # the history library
GEORGIAN_SOURCES = {"ქართული_წყაროები", "ისტორიული_მასალები"}   # charters, chronicles, inscriptions
FOREIGN_SOURCES = "უცხოური_წყაროები_საქართველოს_შესახებ"
# studies and catalogues that sit inside the source trees: they are scholarship, not sources
STUDIES = {"გამოკვლევები_ქართული_საბუთების_შესახებ", "ნაშრომები_საქართველოს_ისტორიაში",
           "ქართულ_ხელნაწერთა_აღწერილობები", "ქართული_პერიოდული_გამოცემები",
           "ნაშრომები_ქართულ_ხელნაწერებზე", "გამოკვლევები_ქართული_საისტორიო_მწერლობის_ძეგლების_შესახებ",
           "ნაშრომები_ბერძნულ-რომაული_წყაროების_შესახებ", "ნაშრომები_თურქული_წყაროების_შესახებ",
           "ნაშრომები_სომხური_წყაროების_შესახებ", "ნაშრომები_სპარსული_წყაროების_შესახებ",
           "ქართული_საბუთების_არქივები_აღწერილობა", "დისერტაციები", "კონფერენციები"}
RUSSIAN = re.compile("რუსულ_ენაზე|რუსული_თარგმანები")
WORKS_BY_AUTHOR = "ნაწარმოებები_ავტორების_მიხედვით"
AUTHOR_CAT = re.compile(r"^(.+?)_(ლექსები|პოემები|მოთხრობები|რომანები|პიესები|ესეები|წერილები|ნაშრომები|"
                        r"ნაწარმოებები|წიგნები|მემუარები|შემოქმედება|სიმღერები|ეპისტოლარული_მემკვიდრეობა)$")
SCRIPTURE = re.compile("ლოცვები|ბიბლია(_|$)|სახარებ|ფსალმუნ")
DISAMBIG = "მრავალმნიშვნელობა"
OFFICIAL_TITLE = re.compile(r"კანონი|კონსტიტუცი|ხელშეკრულება|დეკრეტი|ბრძანებულება|დადგენილება|დამოუკიდებლობის აქტი|"
                            r"დეკლარაცია|პაქტი|კონვენცია|ტრაქტატი")
OFFICIAL_CAT = re.compile("ხელშეკრულებები|კანონები|კონსტიტუცი")
INTERNATIONAL = re.compile("საყოველთაო დეკლარაცია|საერთაშორისო პაქტი|კონვენცია|გაერო")

# ---- header -----------------------------------------------------------------------------------
HDR = re.compile(r"\{\{\s*(ანონსი|header)\s*\|", re.I)
NOT_AN_AUTHOR = {"", "უცნობი", "ანონიმი", "უცნობია, ნაწარმოები ხალხურად ითვლება", "რამდენიმე ავტორი"}
FOLK = {"ხალხური", "ქართული ხალხური"}
ALIAS = {"ლეონიძე გიორგი": "გიორგი ლეონიძე", "იროდიონ ევდოოშვილი": "იროდიონ ევდოშვილი",
         "ბასილი ეზოსმოძღვარი": "ბასილი ეზოსმოძღუარი", "სოსელო": "იოსებ სტალინი",
         "იოსებ ჯუღაშვილი": "იოსებ სტალინი", "საიათნოვა": "საიათნოვა", "Საიათნოვა": "საიათნოვა",
         "ქართველი ოსებში, იგივე ნესტორ ბაკურაძე": "ნესტორ ბაკურაძე"}

def balanced(text, i):
    """End of the {{...}} that starts at i."""
    d, j = 0, i
    while j < len(text):
        if text.startswith("{{", j): d += 1; j += 2
        elif text.startswith("}}", j):
            d -= 1; j += 2
            if d == 0: return j
        else: j += 1
    return len(text)

def split_top(body):
    """Split template content at the "|" that are not inside a link or an inner template."""
    parts, cur, d, k = [], [], 0, 0
    while k < len(body):
        two = body[k:k + 2]
        if two in ("{{", "[["): d += 1; cur.append(two); k += 2
        elif two in ("}}", "]]"): d -= 1; cur.append(two); k += 2
        elif body[k] == "|" and d <= 0: parts.append("".join(cur)); cur = []; k += 1
        else: cur.append(body[k]); k += 1
    parts.append("".join(cur))
    return parts

def header(text):
    """(fields, text without the header). Fields of the first ანონსი / header template."""
    m = HDR.search(text)
    if not m: return {}, text
    j = balanced(text, m.start())
    f = {}
    for x in split_top(text[m.start() + 2:j - 2])[1:]:
        if "=" in x:
            k, v = x.split("=", 1); f[k.strip()] = v.strip()
    return f, text[:m.start()] + "\n" + text[j:]

LINK = re.compile(r"\[\[((?:(?!\[\[|\]\]).)*)\]\]", re.S)
def unlink(v):
    """Plain text of a header field."""
    v = LINK.sub(lambda m: m.group(1).split("|")[-1], v)
    return tidy(re.sub(r"<[^>]+>|\{\{[^{}]*\}\}|'{2,}", " ", v))

def name(v):
    v = re.sub(r"\s+", " ", v.replace("_", " ")).strip()
    return ALIAS.get(v, v)

VOWELS = re.compile("[აეიოუ _\\-.]")
def skeleton(n):
    return VOWELS.sub("", n)

# ---- reading the dump ---------------------------------------------------------------------------
TUP = re.compile(rb"\(((?:[^()']|'(?:[^'\\]|\\.)*')*)\)[,;]")
FLD = re.compile(rb"'((?:[^'\\]|\\.)*)'|([^,']+)")

def rows(raw, table):
    for line in gzip.open(f"{raw}/{DUMP}-{table}.sql.gz", "rb"):
        if line.startswith((b"INSERT INTO", b"(")):
            for m in TUP.finditer(line):
                yield [a or b for a, b in FLD.findall(m.group(1))]

def unesc(b):
    return re.sub(r"\\(.)", r"\1", b.decode("utf-8", "replace"))

def dump_pages(path):
    for _, el in ET.iterparse(bz2.open(path, "rb")):
        if el.tag.endswith("}page"):
            tx = el.find("./{*}revision/{*}text")
            yield (int(el.find("./{*}id").text), el.find("./{*}title").text, int(el.find("./{*}ns").text),
                   (tx.text or "") if tx is not None else "", el.find("./{*}redirect") is not None)
            el.clear()

# ---- text ---------------------------------------------------------------------------------------
COMMENT = re.compile(r"<!--.*?-->", re.S)
REF = re.compile(r"<ref\b[^>]*?(?:/>|>.*?</ref\s*>)", re.S | re.I)
NOINC = re.compile(r"<noinclude\b[^>]*>.*?</noinclude\s*>", re.S | re.I)
HEAD = re.compile(r"^(={1,6})[ \t]*(.*?)[ \t]*\1[ \t]*$", re.M)
FILE_NS = re.compile(r"^\s*:?\s*(ფაილი|სურათი|მედია|file|image|media|კატეგორია|category)\s*:", re.I)
TEXT_NS = re.compile(r"^\s*:?\s*(w|wikt|s|q|b|n|commons|wikipedia|ვიკიპედია|ავტორი|author|გვერდი|ინდექსი|"
                     r"მომხმარებელი|ვიკიწყარო|[a-z]{2,3})\s*:", re.I)
TPL = re.compile(r"\{\{((?:(?!\{\{|\}\}).)*)\}\}", re.S)
POEM = re.compile(r"<poem\b[^>]*>(.*?)</poem\s*>", re.S | re.I)
NAMED = re.compile(r"^\s*[\w .\-]{1,30}=")
NUMBER_LINE = re.compile(r"^[\s\d.,:;()\[\]*IVXLCivxlc—–\-]*$")
# sections that are never part of the work
DROP_ALWAYS = {"რესურსები ინტერნეტში", "რესურსები ინეტრნეტში", "ლიტერატურა", "შენიშვნები", "შენიშვნა", "სქოლიო",
               "კომენტარები", "комментарии", "პუბლიკაცია", "პუბლიკაციები", "პუბლიკაცია და ლიტერატურა",
               "ბიბლიოგრაფია", "წყაროები", "გამოცემები", "კრიტიკა და ბიბლიოგრაფია", "იხილეთ აგრეთვე",
               "იხილეთ ასევე", "სქოლიოები", "სარჩევი", "გამოყენებული ლიტერატურა", "საბუთის პუბლიკაცია", "საბუთის პუბლიკაციები"}
# sections of the modern editor in editions of old texts and translated sources
DROP_EDITOR = {"წინასიტყვაობა", "შესავალი", "შინაარსი", "რედაქტორისაგან", "რედაქციისაგან",
               "გამომცემლისაგან", "მთარგმნელისაგან", "ანოტაცია", "ნაშრომის შინაარსი", "პირთა ანოტირებული ლექსიკონი"}

COPY = re.compile(r"^(საბუთის ტექსტი|ტექსტი \()")       # the same document from another edition
DOC_PART = re.compile(r"^(საბუთის|წარწერის|ხატის|ხელნაწერის|დათარიღება|ქართული საბუთები|გენეალოგიური ხე)")

def sec_name(h):
    return tidy(re.sub(r"<[^>]+>|'{2,}|\[\[|\]\]", "", h)).lower().strip(" .:")

def sections(text):
    """[(level, name, body)]; the text before the first heading has level 0 and name ''."""
    out, pos, lvl, nm = [], 0, 0, ""
    for m in HEAD.finditer(text):
        out.append((lvl, nm, text[pos:m.start()]))
        lvl, nm, pos = len(m.group(1)), m.group(2), m.end()
    out.append((lvl, nm, text[pos:]))
    return out

def pick_sections(text, mode, log):
    """Remove the sections that are not the work. mode:
    'plain'     drop the usual apparatus (web resources, notes, literature, publications);
    'edition'   also the editor's preface, introduction and contents;
    'document'  a page of the history library. When it has a section called "text" (or
                "content", which is where the library puts a full text), everything before that
                section is the editor's description and is dropped; sections inside the text
                keep their prefaces (they belong to the old author); later copies of the text
                from another edition and sections that describe the document are dropped."""
    secs = sections(text)
    names = [sec_name(n) for _, n, _ in secs]
    is_text = [("ტექსტი" in n and "თარგმან" not in n and "აღწერ" not in n) or n == "შინაარსი" for n in names]
    if not any(is_text): is_text = [n == "საბუთის შინაარსი" for n in names]     # charters typed without a "text" heading
    keep = [True] * len(secs)
    first = is_text.index(True) if mode == "document" and any(is_text) else None
    inside = lambda i: first is not None and i > first and secs[i][0] > secs[first][0] and \
        all(secs[k][0] > secs[first][0] for k in range(first + 1, i + 1))
    i = 0
    while i < len(secs):
        n = names[i]
        drop = DROP_ALWAYS | (DROP_EDITOR if mode != "plain" and not inside(i) else set())
        bad = secs[i][0] and i != first and (n in drop or n.startswith("როგორ დაიწერა") or (mode == "document" and not inside(i) and
              (DOC_PART.match(n) or (first is not None and i > first and COPY.match(n)))))
        if first is not None and i < first: keep[i] = False; i += 1
        elif bad:
            lv = secs[i][0]; j = i + 1
            while j < len(secs) and secs[j][0] > lv: j += 1
            for k in range(i, j): keep[k] = False
            i = j
        else: i += 1
    out = []
    for idx, ((lv, nm, body), k, n) in enumerate(zip(secs, keep, names)):
        if k:
            # the heading of the "text" section is a label of the edition, not part of the text
            head = "" if (not lv or idx == first) else "\n\n" + "=" * lv + nm + "=" * lv + "\n\n"
            out.append(head + body)
        else:
            w = nwords(body)
            if w: log[n or "(text before the first heading)"] += w
    if first is not None: log["\x00text section"] += 1
    return "".join(out)

def link(m):
    parts = m.group(1).split("|")
    if FILE_NS.match(parts[0]): return ""
    if TEXT_NS.match(parts[0]):
        return parts[-1] if len(parts) > 1 else parts[0].split(":", 1)[1]
    return parts[-1] if len(parts) > 1 else parts[0].split("#")[0]

KEEP = {"center", "ცენტრი", "c", "big", "small", "larger", "smaller", "nowrap", "u", "b", "i"}
def template(m, lost):
    parts = m.group(1).split("|")
    nm = re.sub(r"[\s_]+", " ", parts[0]).strip().lower()
    pos = [p for p in parts[1:] if not NAMED.match(p)]
    named = {p.split("=", 1)[0].strip(): p.split("=", 1)[1] for p in parts[1:] if NAMED.match(p)}
    if nm == "ბლოკი": return "\n\n" + named.get("ტექსტი", "").strip() + "\n\n"       # numbered block of a text
    if nm == "poemx": return "\n\n<poem>\n" + max(pos, key=len, default="").strip("\n") + "\n</poem>\n\n"
    if nm == "ციტირება": return "\n\n" + (pos[0].strip() if pos else "") + "\n\n"       # epigraph
    if nm in KEEP: return "\n\n" + "|".join(pos).strip() + "\n\n" if nm in ("center", "ცენტრი", "c") else "|".join(pos)
    if nm in ("·", "•"): return " "
    if nm in ("-", "clear"): return "\n\n"
    if nm == "!": return "|"
    w = nwords(" ".join(parts[1:]))
    if w >= 3 and lost is not None: lost[nm.split(":")[0]] += w
    return ""

def files_out(t):
    """Remove [[File:...]] links, which may hold links in the caption."""
    out, i = [], 0
    for m in re.finditer(r"\[\[\s*(?:ფაილი|სურათი|file|image)\s*:", t, re.I):
        if m.start() < i: continue
        d, j = 0, m.start()
        while j < len(t):
            if t.startswith("[[", j): d += 1; j += 2
            elif t.startswith("]]", j):
                d -= 1; j += 2
                if d == 0: break
            else: j += 1
        out.append(t[i:m.start()]); i = j
    out.append(t[i:])
    return "".join(out)

def poem_block(m):
    lines = [re.sub(r"^[:\s]+", "", l).rstrip() for l in m.group(1).split("\n")]
    full = [l for l in lines if l]
    if not full: return "\n\n"
    if sum(1 for l in full if len(l) > 90) >= 0.2 * len(full):          # prose typed inside <poem>
        return "\n\n" + "\n\n".join(full) + "\n\n"
    lines = ["" if (l and NUMBER_LINE.match(l)) else l for l in lines]   # stanza and line numbers
    return "\n\n<poem>\n" + "\n".join(lines) + "\n</poem>\n\n"

def spaced_verse(t):
    """A page typed with one verse line per paragraph and a wider gap between stanzas."""
    if "<poem" in t.lower() or HEAD.search(t): return t
    lines = [l.strip() for l in t.split("\n")]
    full = [l for l in lines if l]
    if len(full) < 8 or sum(1 for l in full if len(l) <= 60) < 0.9 * len(full): return t
    if any(re.match(r"^[*#{|!]", l) for l in full): return t
    gaps = re.findall(r"\S[ \t]*\n((?:[ \t]*\n)+)(?=[ \t]*\S)", t)
    wide = sum(1 for g in gaps if g.count("\n") >= 2); one = sum(1 for g in gaps if g.count("\n") == 1)
    if wide < 2 or one < 0.5 * wide or len(gaps) < 0.7 * (len(full) - 1): return t
    stanzas = re.split(r"\n[ \t]*\n[ \t]*\n(?:[ \t]*\n)*", t.strip("\n"))
    return "\n\n".join("<poem>\n" + "\n".join(l.strip() for l in s.split("\n") if l.strip()) + "\n</poem>" for s in stanzas)

LEGACY = "À-ÿА-ЯЁ"                 # Georgian typed in an old 8-bit font shows up as these letters
LEGACY_NOTE = re.compile(rf"^(?:\d{{1,2}}\s*)?(?=(?:[^ა-ჿ]*[{LEGACY}]){{6}})[^ა-ჿ]*?[{LEGACY}][^ა-ჿ]*(?=[ა-ჿ„“\"]|$)")
LEGACY_WORD = re.compile(rf"\S*[À-ÿ]{{2,}}\S*")
OPEN_END = re.compile(r"[ა-ჿ,\-–—]$")

def legacy_notes(paras):
    """Footnotes of the printed page that were pasted into the running text in an old font
    encoding: remove them and join the paragraph they cut in two."""
    out = []
    for p in paras:
        if "\n" not in p and re.search(f"[{LEGACY}]", p):
            q = LEGACY_NOTE.sub("", p, count=1)
            cut = q != p
            q = tidy(LEGACY_WORD.sub(" ", q))
            if cut and q and out and "\n" not in out[-1] and OPEN_END.search(out[-1]):
                out[-1] += " " + q; continue
            p = q
        if p: out.append(p)
    return out

def clean(text, mode, lost, seclog):
    """Wiki text of one page (header already removed) -> list of paragraphs."""
    t = COMMENT.sub("", text)
    t = NOINC.sub("", t)
    t = REF.sub("", t)
    t = pick_sections(t, mode, seclog)
    t = re.sub(r"(?m)^[ \t]*გადამწერი[ \t:].*$", "", t)            # "typed in by ..."
    t = files_out(t)
    for _ in range(8):
        t, n = LINK.subn(link, t)
        if not n: break
    for _ in range(12):
        t, n = TPL.subn(lambda m: template(m, lost), t)
        if not n: break
    t = re.sub(r"__[A-Z]+__", "", t)
    t = POEM.sub(poem_block, t)
    t = spaced_verse(t)
    paras = []
    for p in legacy_notes(strip(t)):
        # "¬" marks a word divided at the end of a printed line; "∗" marks a footnote
        lines = [x for x in (tidy(l.replace("¬", "").replace("∗", "")).rstrip(" '") for l in p.split("\n")) if x and KAW.search(x)]
        p = "\n".join(lines)
        if p and is_georgian(p, 0.9): paras.append(p)
        elif p: seclog["\x00row filter"] += nwords(p)
    return paras

# ---- authors' years of death --------------------------------------------------------------------
def api(url, params):
    req = urllib.request.Request(url + "?" + urllib.parse.urlencode(params), headers={"User-Agent": UA})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=60) as r: return json.loads(r.read().decode("utf-8"))
        except Exception as e:
            if attempt == 3: raise
            time.sleep(5 * (attempt + 1))

GEORGIAN_LANG = "Q8108"
def fetch_authors(names, ws_years, path):
    """Look every name up on ka.wikipedia (article of the same name) and Wikidata."""
    names = sorted(names); info = {n: {} for n in names}
    for i in range(0, len(names), 40):
        chunk = names[i:i + 40]; cont = {}
        back = {}
        while True:
            d = api("https://ka.wikipedia.org/w/api.php", dict(action="query", format="json", redirects=1,
                    prop="pageprops|categories", ppprop="wikibase_item|disambiguation", cllimit="max",
                    titles="|".join(chunk), **cont))
            q = d.get("query", {})
            for x in q.get("normalized", []) + q.get("redirects", []): back[x["to"]] = back.get(x["from"], x["from"])
            for p in q.get("pages", {}).values():
                src = back.get(p["title"], p["title"])
                while src in back and back[src] != src: src = back[src]
                if src not in info or "missing" in p: continue
                e = info[src]; e["kawiki"] = p["title"]
                pp = p.get("pageprops", {})
                if "wikibase_item" in pp: e["qid"] = pp["wikibase_item"]
                if "disambiguation" in pp: e["disambig"] = "1"
                for c in p.get("categories", []):
                    m = re.match(r"კატეგორია:გარდაცვლილი (\d{3,4})$", c["title"])
                    if m: e["death_kawiki"] = m.group(1)
                    m = re.match(r"კატეგორია:დაბადებული (\d{3,4})$", c["title"])
                    if m: e["birth_kawiki"] = m.group(1)
            if "continue" not in d: break
            cont = d["continue"]; time.sleep(1)
        time.sleep(1)
    qids = sorted({e["qid"] for e in info.values() if "qid" in e and "disambig" not in e})
    wd = {}
    for i in range(0, len(qids), 40):
        d = api("https://www.wikidata.org/w/api.php", dict(action="wbgetentities", format="json",
                ids="|".join(qids[i:i + 40]), props="claims|labels|descriptions", languages="en"))
        for q, ent in d.get("entities", {}).items():
            cl = ent.get("claims", {})
            def ids(p):
                return [s["mainsnak"]["datavalue"]["value"]["id"] for s in cl.get(p, [])
                        if s["mainsnak"].get("datavalue") and s.get("rank") != "deprecated"]
            def years(p):
                ys = []
                for s in cl.get(p, []):
                    v = s["mainsnak"].get("datavalue")
                    if v and s.get("rank") != "deprecated":
                        m = re.match(r"([+-])(\d+)-", v["value"]["time"])
                        if m: ys.append((0 if s.get("rank") == "preferred" else 1, int(m.group(2)) * (1 if m.group(1) == "+" else -1)))
                return str(sorted(ys)[0][1]) if ys else ""
            langs = set(ids("P1412") + ids("P6886") + ids("P103"))
            wd[q] = dict(human="1" if "Q5" in ids("P31") else "0", birth_wd=years("P569"), death_wd=years("P570"),
                         georgian=("1" if GEORGIAN_LANG in langs else "0") if langs else "",
                         label=ent.get("labels", {}).get("en", {}).get("value", ""),
                         desc=ent.get("descriptions", {}).get("en", {}).get("value", ""))
        time.sleep(1)
    cols = ["kawiki", "qid", "disambig", "human", "birth_wd", "death_wd", "birth_kawiki", "death_kawiki", "georgian", "label", "desc"]
    with open(path, "w", encoding="utf-8") as o:
        o.write("author\tyears_on_wikisource_author_page\t" + "\t".join(cols) + "\n")
        for n in names:
            e = info[n]; e.update(wd.get(e.get("qid"), {}) if "disambig" not in e else {})
            o.write(n + "\t" + ws_years.get(n, "") + "\t" + "\t".join(e.get(c, "") for c in cols) + "\n")
    print("looked up", len(names), "names;", sum(1 for e in info.values() if e.get("death_wd") or e.get("death_kawiki")), "with a year of death")

def read_tsv(path):
    if not os.path.exists(path): return []
    out = []
    with open(path, encoding="utf-8") as f:
        head = f.readline().rstrip("\n").split("\t")
        for l in f:
            if l.strip() and not l.startswith("#"):
                out.append(dict(zip(head, l.rstrip("\n").split("\t"))))
    return out

# ---- main ---------------------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("raw"); ap.add_argument("out"); ap.add_argument("excl")
    ap.add_argument("--fetch-authors", action="store_true")
    a = ap.parse_args()

    # categories of every page, and the parents of every category
    target = {int(r[0]): unesc(r[2]) for r in rows(a.raw, "linktarget") if r[1] == b"14"}
    catpage = {int(r[0]): unesc(r[2]) for r in rows(a.raw, "page") if r[1] == b"14"}
    cats = collections.defaultdict(set)
    for r in rows(a.raw, "categorylinks"):
        if int(r[-1]) in target: cats[int(r[0])].add(target[int(r[-1])])
    parents = {t: cats.get(pid, set()) for pid, t in catpage.items()}
    def ancestors(cs):
        seen, todo = set(cs), list(cs)
        while todo:
            for p in parents.get(todo.pop(), ()):
                if p not in seen: seen.add(p); todo.append(p)
        return seen

    pages, author_pages, ws_years, foreign_ws = {}, set(), {}, set()
    listed = collections.defaultdict(set)             # page title -> author pages that list it
    for pid, title, ns, text, red in dump_pages(f"{a.raw}/{DUMP}-pages-articles.xml.bz2"):
        if red: continue
        if ns == 102:
            n = name(title.split(":", 1)[1]); author_pages.add(n)
            m = re.search(r"\|\s*წლები\s*=\s*([^|}\n]*)", text)
            if m and re.search(r"\d", m.group(1)): ws_years[n] = tidy(m.group(1))
            for l in LINK.findall(text):
                listed[l.split("|")[0].split("#")[0].replace("_", " ").strip()].add(n)
            ac = {c for c in cats.get(pid, ()) if c.endswith("_ავტორები")}
            if ac and "ქართველი_ავტორები" not in ac: foreign_ws.add(n)
        elif ns == 0:
            f, body = header(text)
            pages[title] = dict(id=pid, title=title, raw=text, f=f, body=body, cats=cats.get(pid, set()),
                                anc=ancestors(cats.get(pid, set())))

    # ---- author of every page
    def field(p, *keys):
        for k in keys:
            if p["f"].get(k): return p["f"][k]
        return ""
    for p in pages.values():
        v = name(unlink(field(p, "ავტორი", "author")))
        p["hauthor"] = "" if v in NOT_AN_AUTHOR else v
        p["folk"] = v in FOLK
    known = author_pages | {p["hauthor"] for p in pages.values() if p["hauthor"]}
    known -= FOLK
    skel = collections.defaultdict(set)
    for n in known: skel[skeleton(n)].add(n)
    members = collections.defaultdict(list)
    for p in pages.values():
        for c in p["cats"]: members[c].append(p)
    cat_author = {}
    for c in sorted(members):
        m = AUTHOR_CAT.match(c)
        if not m: continue
        if HISTORY in ancestors({c}) and WORKS_BY_AUTHOR not in ancestors({c}): continue
        votes = collections.Counter(p["hauthor"] for p in members[c] if p["hauthor"])
        g = m.group(1)
        g = g[:-1] if g.endswith("ს") else g
        if g.replace("_", " ") in FOLK or "ხალხური" in g: cat_author[c] = ("ხალხური", "category"); continue
        if votes and votes.most_common(1)[0][1] >= 0.5 * sum(votes.values()):
            cat_author[c] = (votes.most_common(1)[0][0], "category (header author of its pages)")
        else:
            cand = set()
            for s in (skeleton(g), skeleton(g[:-1]) if g.endswith("ი") else None):
                if s: cand |= skel.get(s, set())
            if len(cand) == 1: cat_author[c] = (cand.pop(), "category (name match)")
            else: cat_author[c] = (g.replace("_", " ") + "ს", "category name, genitive (unresolved)")
    T_YEAR = re.compile(r"^(\d{4})\s*-\s*([^\-\"„“]{3,60}?)\s+-\s+(.+)$")
    T_AUTH = re.compile(r"^([^\-\"„“\d]{3,60}?)\s+-\s+[\"„“]")
    for p in pages.values():
        t = p["title"]; p["author"], p["asrc"] = "", ""
        if p["hauthor"]: p["author"], p["asrc"] = p["hauthor"], "header"; continue
        if p["folk"]: p["author"], p["asrc"] = "ხალხური", "header"; continue
        for l in LINK.findall(field(p, "notes", "შენიშვნები", "დამატებითი შენიშვნები")):
            n = name(l.split("|")[0].split(":")[-1])
            if n in known: p["author"], p["asrc"] = n, "header notes link"; break
        if p["author"]: continue
        ca = sorted({cat_author[c] for c in p["cats"] if c in cat_author})
        if ca: p["author"], p["asrc"] = ca[0]; continue
        if len(listed.get(t, ())) == 1:
            p["author"], p["asrc"] = next(iter(listed[t])), "listed on the Wikisource author page"; continue
        m = re.search(r"\(([^()]+)\)\s*$", t)
        if m and name(m.group(1)) in known: p["author"], p["asrc"] = name(m.group(1)), "title (name in brackets)"; continue
        if HISTORY in p["anc"]:
            m = T_YEAR.match(t)
            if m:
                w = m.group(2).split()
                if 2 <= len(w) <= 3 and not re.search(r"\d", m.group(2)):
                    p["author"], p["asrc"] = name(" ".join(w[1:] + w[:1])), "title (year - surname name - title)"
                continue
            m = T_AUTH.match(t)
            if m: p["author"], p["asrc"] = name(m.group(1)), "title (author - \"title\")"

    # ---- works: subpages and chains
    def target_of(v):
        m = LINK.search(v or "")
        return m.group(1).split("|")[0].split("#")[0].replace("_", " ").strip() if m else ""
    def stem(t):
        if "/" in t: return t.split("/")[0]
        m = re.match(r"^(.*\S)\s*\(([^()]*)\)\s*$", t)
        return m.group(1) if m and not re.fullmatch(r"\d{4}", m.group(2).strip()) and name(m.group(2)) not in known else t
    nxt = {}
    for t, p in pages.items():
        n = target_of(field(p, "შემდეგი", "next")); pv = target_of(field(p, "წინა", "previous"))
        if n in pages and n != t: nxt.setdefault(t, n)
        if pv in pages and pv != t: nxt.setdefault(pv, t)
    group = {}
    for t in pages:                                   # subpages of an existing literary page
        r = t.split("/")[0]
        if "/" in t and r in pages and HISTORY not in pages[r]["anc"] and HISTORY not in pages[t]["anc"]:
            group[t] = r; group[r] = r
    def parent_title(p):
        return target_of(field(p, "სათაური", "title"))
    for t, n in nxt.items():                          # chained pages with the same stem or the same parent title
        if stem(t) == stem(n) or (parent_title(pages[t]) and parent_title(pages[t]) == parent_title(pages[n])):
            g = group.get(t) or group.get(n) or (stem(t) if stem(t) == stem(n) else parent_title(pages[t]))
            for x in (t, n):
                old = group.get(x)
                if old and old != g:
                    for k, v in list(group.items()):
                        if v == old: group[k] = g
                group[x] = g
    works = collections.defaultdict(list)
    for t in pages: works[group.get(t, t)].append(t)
    def ordered(key, ts):
        if len(ts) == 1: return ts
        inset = set(ts); incoming = {nxt[t] for t in ts if nxt.get(t) in inset}
        root = [t for t in ts if t == key]
        if root:                                      # subpages: the order of the contents list on the root page
            pos = {}
            for i, l in enumerate(LINK.findall(pages[key]["raw"])):
                pos.setdefault(l.split("|")[0].split("#")[0].replace("_", " ").strip(), i)
            listed_here = sorted((t for t in ts if t in pos and t != key), key=lambda t: pos[t])
            if len(listed_here) >= len(ts) - 2:
                return root + listed_here + sorted((t for t in ts if t not in pos and t != key), key=lambda t: pages[t]["id"])
        heads = root + sorted((t for t in ts if t not in incoming and t != key), key=lambda t: pages[t]["id"])
        out, seen = [], set()
        for h in heads + sorted(ts, key=lambda t: pages[t]["id"]):
            while h in inset and h not in seen:
                seen.add(h); out.append(h); h = nxt.get(h)
        return out

    # ---- years of death
    lookup_path = f"{a.excl}/wikisource_author_lookup.tsv"
    all_authors = {p["author"] for p in pages.values() if p["author"] and p["author"] != "ხალხური"
                   and "unresolved" not in p["asrc"]}
    if a.fetch_authors:
        fetch_authors(all_authors, ws_years, lookup_path); return
    look = {r["author"]: r for r in read_tsv(lookup_path)}
    manual = {r["author"]: r for r in read_tsv(f"{a.excl}/wikisource_authors_manual.tsv")}
    manual_pages = {r["title"]: r for r in read_tsv(f"{a.excl}/wikisource_pages_manual.tsv")}
    def death(n):
        """(year or None, source, alive, origin)"""
        if n in manual:
            r = manual[n]; y = r.get("death_year", "")
            return (int(y) if re.fullmatch(r"-?\d+", y) else None, "manual: " + r.get("note", ""), y == "alive", r.get("origin", ""))
        r = look.get(n, {}); origin = "foreign" if n in foreign_ws else ""
        if r.get("georgian") == "0" and not origin: origin = "foreign"
        if r.get("georgian") == "1": origin = "georgian" if n not in foreign_ws else origin
        ys = re.findall(r"\d{3,4}", r.get("years_on_wikisource_author_page", ""))
        wsy = int(ys[-1]) if len(ys) >= 2 else None
        wd = int(r["death_wd"]) if r.get("human") == "1" and re.fullmatch(r"-?\d+", r.get("death_wd", "")) else None
        kw = int(r["death_kawiki"]) if r.get("death_kawiki") else None
        got = [(y, s) for y, s in ((wsy, "Wikisource author page"), (wd, "Wikidata " + r.get("qid", "")), (kw, "ka.wikipedia category")) if y is not None]
        if got:
            ys = {y for y, _ in got}
            if max(ys) - min(ys) > 1 and (min(ys) <= PD_UNTIL < max(ys) or min(ys) <= ARCHAIC_UNTIL < max(ys)):
                return None, "sources disagree: " + "; ".join(f"{s} {y}" for y, s in got), False, origin
            return got[0][0], " = ".join(s for _, s in got), False, origin
        b = r.get("birth_wd") if r.get("human") == "1" else r.get("birth_kawiki", "")
        b = b or r.get("birth_kawiki", "")
        if b and re.fullmatch(r"\d+", b) and int(b) >= 1936:
            return None, f"no year of death; born {b} (Wikidata / ka.wikipedia): alive or died after {PD_UNTIL}", True, origin
        return None, "", False, origin

    # ---- clean and sort into buckets
    for sub in list(FOLDER.values()):
        shutil.rmtree(f"{a.out}/{sub}", ignore_errors=True); os.makedirs(f"{a.out}/{sub}")
    os.makedirs(a.excl, exist_ok=True)
    lost = collections.Counter(); seclog_all = []
    meta, page_rows = [], []
    for n, key in enumerate(sorted(works), 1):
        ts = ordered(key, works[key]); ps = [pages[t] for t in ts]; fid = f"ws_{n:05d}"
        first = ps[0]
        anc = set().union(*(p["anc"] for p in ps)); cs = set().union(*(p["cats"] for p in ps))
        authors = collections.Counter(p["author"] for p in ps if p["author"])
        author = authors.most_common(1)[0][0] if authors else ""
        asrc = next((p["asrc"] for p in ps if p["author"] == author), "")
        year, ysrc, alive, origin = death(author) if author and author != "ხალხური" and "unresolved" not in asrc else (None, "", False, "")
        in_history = HISTORY in anc
        studies = bool(STUDIES & anc) or bool(re.match(r"^\d{4}\s*-\s*\D", key))
        translator = any(unlink(field(p, "translator", "მთარგმნელი")) for p in ps)
        raw_all = "\n".join(p["raw"] for p in ps)
        # bucket
        if key == "მთავარი გვერდი" or DISAMBIG in cs or re.search(r"\{\{\s*მრავალმნიშვნელოვანი", raw_all):
            b, rule = "g", "main page or disambiguation page"
        elif re.search(r"\{\{\s*PD-EdictGov", raw_all) or OFFICIAL_CAT.search(" ".join(cs)) or \
                (OFFICIAL_TITLE.search(key) and not in_history and not author):
            if INTERNATIONAL.search(key): b, rule = "c", "international document (translated text)"
            else: b, rule = "f", "law, constitution or treaty (licence template, category or title)"
        elif translator: b, rule = "c", "translator named in the header"
        elif FOREIGN_SOURCES in anc and not (studies and FOREIGN_SOURCES not in cs):
            b, rule = "c", "category tree: foreign sources about Georgia"
        elif SCRIPTURE.search(" ".join(anc)): b, rule = "c", "scripture or prayer (category)"
        elif RUSSIAN.search(" ".join(anc)) or re.search(r"\(რუსულად\)|რუსული თარგმანი", key):
            b, rule = "e", "history library: Russian-language item"
        elif origin == "foreign": b, rule = "c", "foreign author"
        elif asrc == "header" and year is not None and ARCHAIC_UNTIL < year <= PD_UNTIL and not studies:
            b, rule = "a", f"author died {ARCHAIC_UNTIL + 1} to {PD_UNTIL}"
        elif GEORGIAN_SOURCES & anc and not studies: b, rule = "d", "category tree: Georgian sources (charters, chronicles, inscriptions, manuscripts)"
        elif author == "ხალხური": b, rule = "u", "folk text: no author"
        elif author and year is not None:
            if year <= ARCHAIC_UNTIL: b, rule = "d", f"author died by {ARCHAIC_UNTIL}"
            elif year <= PD_UNTIL: b, rule = "a", f"author died {ARCHAIC_UNTIL + 1} to {PD_UNTIL}"
            else: b, rule = "b", f"author died after {PD_UNTIL}"
        elif author and alive: b, rule = "b", "author alive"
        elif in_history: b, rule = "e", "history library: study, bibliography, description or genealogy"
        elif author: b, rule = "u", "year of death not found"
        else: b, rule = "u", "no author"
        if key in manual_pages: b, rule = manual_pages[key]["bucket"], "manual: " + manual_pages[key].get("note", "")
        mode = "plain"
        if in_history or b in ("c", "d"): mode = "document" if in_history or GEORGIAN_SOURCES & anc else "edition"
        paras = []; seclog = collections.Counter(); raww = 0
        if b != "g":
            member = set(ts)
            for p in ps:
                body = p["body"]
                if len(ps) > 1 and p["title"] == key:          # contents list of the root page
                    body = "\n".join(l for l in body.split("\n") if not (re.match(r"^\s*[*#:]", l) and
                                     any(target_of("[[" + x + "]]") in member for x in LINK.findall(l))))
                paras += clean(body, mode, lost, seclog)
        has_text = seclog.pop("\x00text section", 0)
        if in_history and not has_text and b in ("a", "b", "u") and re.match(r"^\d{4}\s*-\s*\D", key):
            b, rule = "e", "history library: record of a publication, no text section"
        filtered = seclog.pop("\x00row filter", 0)
        text = "\n\n".join(paras); words = nwords(text)
        listw = sum(nwords(l) for p in ps for l in p["body"].split("\n") if re.match(r"^\s*[*#]+\s*('*)\[\[[^\]]*\]\]\1[\s.,;]*$", l))
        raww = sum(nwords(p["body"]) for p in ps)
        if b != "g" and raww and listw >= 0.6 * raww: b, rule = "g", "list of links (index, author or contents page)"
        elif b != "g" and words < MIN_WORDS: b, rule = "g", f"fewer than {MIN_WORDS} Georgian words after cleaning"
        old, sister, oldalpha = extra_letter_share(text)
        verse = nwords("\n".join(p for p in paras if "\n" in p)) / words if words else 0.0
        family = "history library" if in_history else "literature" if WORKS_BY_AUTHOR in anc or any(c in cat_author for c in cs) else "other"
        if b != "g":
            with open(f"{a.out}/{FOLDER[b]}/{fid}.txt", "w", encoding="utf-8") as o: o.write(text + "\n")
        meta.append(dict(file=fid, bucket=b, rule=rule, title=key, author=author, author_source=asrc,
                         death_year="" if year is None else year, death_source=ysrc, family=family, pages=len(ps),
                         paras=len(paras), words=words, verse_share=f"{verse:.2f}", old_letters=f"{old:.4f}",
                         sister_letters=f"{sister:.4f}", old_alphabet=f"{oldalpha:.4f}",
                         pre1879="1" if old >= OLD_SPELLING else "0", raw_words=raww,
                         words_dropped_by_row_filter=filtered,
                         categories="; ".join(sorted(cs)), page_titles=" | ".join(ts) if len(ts) > 1 else ""))
        for p in ps: page_rows.append((p["title"], p["id"], fid, b, rule, nwords(p["body"])))
        for k, v in seclog.items(): seclog_all.append((fid, b, key, k, v))

    # ---- write
    cols = list(meta[0].keys())
    with open(f"{a.out}/metadata.tsv", "w", encoding="utf-8") as o:
        o.write("\t".join(cols) + "\n")
        for r in meta: o.write("\t".join(str(r[c]).replace("\t", " ").replace("\n", " ") for c in cols) + "\n")
    names = {"a": "modern original literature, author died 1801 to 1955 (main output)", "b": "author died after 1955 or alive (excluded)",
             "c": "translations into Georgian (excluded)", "d": "Old and Middle Georgian, before about 1800 (kept apart)",
             "e": "modern scholarship of the history library (excluded)", "f": "laws and official documents (kept apart)",
             "u": "author or year of death unknown (not assumed public domain)", "g": "index, navigation and near-empty pages (dropped, no file)"}
    with open(f"{a.out}/SUMMARY.tsv", "w", encoding="utf-8") as o:
        o.write("bucket\tfolder\tworks\tpages\tgeorgian_words\tworks_pre1879_spelling\twhat\n")
        for b in "abcdefug":
            rs = [r for r in meta if r["bucket"] == b]
            o.write(f"{b}\t{FOLDER.get(b, '')}\t{len(rs)}\t{sum(r['pages'] for r in rs)}\t{sum(r['words'] for r in rs)}\t"
                    f"{sum(1 for r in rs if r['pre1879'] == '1')}\t{names[b]}\n")
            print(b, len(rs), "works", sum(r["pages"] for r in rs), "pages", sum(r["words"] for r in rs), "words;",
                  sum(1 for r in rs if r["pre1879"] == "1"), "pre-1879 spelling")
    with open(f"{a.out}/dropped_templates.tsv", "w", encoding="utf-8") as o:
        for k, v in sorted(lost.items(), key=lambda x: (-x[1], x[0])): o.write(f"{v}\t{k}\n")
    with open(f"{a.excl}/wikisource_pages.tsv", "w", encoding="utf-8") as o:
        o.write("page_title\tpage_id\twork_file\tbucket\trule\traw_georgian_words\n")
        for r in sorted(page_rows): o.write("\t".join(str(x) for x in r) + "\n")
    with open(f"{a.excl}/wikisource_dropped_sections.tsv", "w", encoding="utf-8") as o:
        o.write("work_file\tbucket\ttitle\tsection\tgeorgian_words\n")
        for r in seclog_all: o.write("\t".join(str(x) for x in r) + "\n")
    # author table
    by = collections.defaultdict(list)
    for r in meta:
        if r["bucket"] != "g": by[r["author"] or "(no author)"].append(r)
    with open(f"{a.excl}/wikisource_authors.tsv", "w", encoding="utf-8") as o:
        o.write("author\tdeath_year\tsource\tworks\twords\tverdict\tbuckets\tauthor_found_by\n")
        for n in sorted(by, key=lambda n: (-sum(r["words"] for r in by[n]), n)):
            rs = by[n]; y = next((r["death_year"] for r in rs if r["death_year"] != ""), "")
            src = next((r["death_source"] for r in rs if r["death_source"]), "")
            bs = collections.Counter()
            for r in rs: bs[r["bucket"]] += r["words"]
            if n == "(no author)" or n == "ხალხური": v = "unknown: no author"
            elif y != "": v = "archaic (died by 1800)" if y <= ARCHAIC_UNTIL else "public domain (died by 1955)" if y <= PD_UNTIL else "protected (died after 1955)"
            elif "alive" in src: v = "protected (alive)"
            else: v = "unknown: year of death not found"
            o.write(f"{n}\t{y}\t{src}\t{len(rs)}\t{sum(r['words'] for r in rs)}\t{v}\t"
                    + ", ".join(f"{k}:{w}" for k, w in sorted(bs.items())) + "\t"
                    + "; ".join(sorted({r["author_source"] for r in rs if r["author_source"]})) + "\n")
    with open(f"{a.excl}/wikisource_unknown.tsv", "w", encoding="utf-8") as o:
        o.write("words\tfile\ttitle\tauthor\trule\tcategories\n")
        for r in sorted((r for r in meta if r["bucket"] == "u"), key=lambda r: (-r["words"], r["file"])):
            o.write(f"{r['words']}\t{r['file']}\t{r['title']}\t{r['author']}\t{r['rule']}\t{r['categories']}\n")
    print("Georgian words inside dropped templates:", sum(lost.values()), lost.most_common(15))

if __name__ == "__main__":
    main()
