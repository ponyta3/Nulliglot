"""Clean Georgian Wikipedia (and Wikibooks, Wikiquote): one plain text file per page that is kept.

    python clean_wikipedia.py <...-pages-articles.xml.bz2> <out_dir> <wikipedia_origin.tsv | none>
                              <excluded.tsv> [--project wikipedia|wikibooks|wikiquote]
                              [--min-georgian 0.9] [--min-words N] [--jobs 8]

Main-namespace pages that are not redirects.

TEXT (all three projects)
  - The tail sections that only list footnotes, literature, links and pictures are cut
    (STOP below: სქოლიო, ლიტერატურა, რესურსები ინტერნეტში, იხილეთ აგრეთვე, გალერეა, ...).
  - Wiki markup, templates (infoboxes, navigation boxes, citations, coordinates, flags),
    references, tables, galleries, code, images with their captions and category links are
    removed (wikitext.py).
  - Names in other languages are removed where they are marked as such: {{lang-en|...}},
    "(ინგლ. Carol Ann Duffy; ...)", and a bracket that holds only foreign-script words, unless
    it is an abbreviation in capitals such as (NBA). What is left of the bracket is tidied.
  - A paragraph is kept when at least 90% of its words are in Georgian script
    (textutil.is_georgian; Roman numerals such as XIX are counted as numbers, not as words).
  - A paragraph that held a formula (<math>, <chem>) or a figure printed by a data template is
    dropped: it cannot be written as text and the sentence around it would have a hole.
  - List items (lines starting with * or #): Wikipedia keeps only items that read as a
    sentence (LIST_MIN Georgian words or more, ending in . ! ? or ;) and are not a book or
    article reference; names, credits, track lists and bare links go. Wikiquote keeps its
    list items, because every quotation is one; Wikibooks keeps items of 4 words or more.
  - A heading is kept only when text follows it.
EXCLUSIONS (Wikipedia; the first that applies, counted separately in SUMMARY.tsv)
  disambiguation page       page_props of the dump
  translation tool          any revision carries a Content Translation tag
  language-model paste      a revision carries an editcheck-llm-paste tag
  machine-translation notice, translation-in-progress notice
                            the page carries {{მანქანური თარგმანი}} or {{ითარგმნება}}
                            (after the title rules below)
  year or date page         the title is a year, decade, century, millennium, day or month,
                            or "<year> წელი ..." (the year in a country or a field)
  list page                 the title has სია (list) as a word
  template stub             an article under 150 words written from a sentence pattern that
                            many articles share (see STUB below)
  under MIN words           fewer Georgian words of running text than --min-words
Wikibooks and Wikiquote have no origin table ("none"); they drop pages under --min-words, and
Wikiquote also drops Bible pages and (per quotation) quotations given with their original.
Writes <out_dir>/<page id>.txt (title, blank line, paragraphs separated by blank lines),
<out_dir>/clean_stats.tsv (one row per page), <out_dir>/dropped_templates.tsv,
<out_dir>/SUMMARY.tsv, <out_dir>/sister_letters.tsv, and <excluded.tsv> (page id, title,
reason, words) for every page left out.
"""
import argparse, bz2, collections, multiprocessing, os, re, sys
import wikitext
from textutil import KAW, extra_letter_share, is_georgian, nwords, tidy

# ---------------------------------------------------------------- tail sections
STOP = {"სქოლიო", "სქოლიოს სია", "ლიტერატურა", "დამატებითი ლიტერატურა", "გამოყენებული ლიტერატურა",
        "რეკომენდებული ლიტერატურა", "იხილეთ აგრეთვე", "იხილეთ ასევე", "აგრეთვე იხილეთ", "ასევე იხილეთ",
        "იხილეთ აგრეთე", "იხ. აგრეთვე", "იხ. ასევე", "გალერეა", "ფოტოგალერეა", "ფოტო გალერეა", "სურათები",
        "ბიბლიოგრაფია", "რჩეული ბიბლიოგრაფია", "შენიშვნები", "შენიშვნა", "კომენტარები", "კომენტარი",
        "წყაროები", "წყარო", "პირველადი წყაროები", "მეორეული წყაროები", "სხვა წყაროები", "პირველწყაროები",
        "წყაროები ინტერნეტში", "დამატებითი საკითხავი", "შემდგომი საკითხავი", "გარე ბმულები", "ბმულები",
        "სასარგებლო ბმულები", "დამატებითი ბმულები", "რუკები", "რუკა", "რესურსები", "ინტერნეტი",
        "ინტერნეტ-რესურსები", "ინტერნეტ რესურსები", "ცნობები", "სქოლიოები", "ლიტერატურა და წყაროები",
        "წყაროები და ლიტერატურა", "ლიტერატურა და სქოლიო", "სქოლიო და ლიტერატურა",
        "references", "external links", "see also", "notes", "further reading", "sources", "bibliography"}
STOP_RE = re.compile(r"^რესურ\S*\s+ი\S+$|^რესურსები\s|ინტერნეტში$")     # რესურსები ინტერნეტში and its misspellings
HEAD = re.compile(r"^(={2,6})\s*(.*?)\s*\1\s*$", re.M)

def stop_heading(name):
    name = tidy(re.sub(r"[\[\]'{}]|<[^>]*>", "", name)).strip(" :.").lower()
    return name in STOP or bool(STOP_RE.search(name)) and len(name.split()) <= 3

def cut_sections(text):
    """Remove the sections whose heading is a STOP heading (up to the next heading of the same or a higher level)."""
    out, pos, skip = [], 0, 0
    for m in HEAD.finditer(text):
        if not skip: out.append(text[pos:m.start()])
        lvl = len(m.group(1))
        if skip and lvl <= skip: skip = 0
        if not skip and stop_heading(m.group(2)): skip = lvl
        if not skip: out.append(m.group(0))
        pos = m.end()
    if not skip: out.append(text[pos:])
    return "".join(out)

# ---------------------------------------------------------------- paragraph rules
FORMULA = "\x06"
# formulas, and templates that print a figure from a data table (population of a Japanese town)
MATH = re.compile(r"<(math|chem|ce)\b[^>]*>.*?</\1\s*>|\{\{\s*(?:math|mvar|tmath|იაპონიის (?:ადმინისტრაციული ერთეულის|მოსახლეობის)[^{}|]*)\s*\|[^{}]*\}\}", re.S | re.I)
ROMAN = re.compile(r"\b[IVXLCDM]+\b|[²³¹⁰-⁹₀-₉]")      # Roman numerals; raised and lowered digits (კმ²)
# language labels written by hand before a foreign name, as {{lang-en}} prints them
LABELS = ("ინგლ|ინგ|ინგლის|არაბ|გერმ|გერ|ლათ|ლათინ|ლატ|რუს|ბერძნ|ბერძ|ძვ\\. ბერძნ|იტალ|იტ|ფრანგ|ფრან|ფრ|იაპ|იაპონ|ჩინ|"
          "თურქ|ჩეხ|ესპ|ებრ|ივრ|პორტ|აზერბ|აზერ|შვედ|უკრ|უკრაინ|სპარს|უნგრ|ფინ|სერბ|მაორ|ნორვ|პოლ|ნიდ|ნიდერ|ბულგ|"
          "ლიეტუვ|ლიეტ|სლოვაკ|სლოვენ|რუმ|რუმინ|ხორვ|ხორვატ|ალბ|ალბან|სომხ|დან|ლატვ|ირლ|თათრ|ყირგ|აფხ|მონღ|ისლ|ყაზ|"
          "მალტ|ბელარ|სანსკრ|კორ|ეგვიპტ|აქად|იაკუტ|ოს|ყალმ|უზბ|ჩეჩნ|ესტ|კატ|ბასკ|ჰინდ|ურდუ|ტაჯ|თურქმ|ქურთ|ასურ|კირ")
FOREIGN = r"A-Za-zÀ-ɏͰ-ϿЀ-ӿ԰-֏א-ۿऀ-෿぀-ヿ㐀-鿿가-힯"
# "ინგლ. Carol Ann Duffy" inside a bracket, up to the next ; , or the end of the bracket
GLOSS = re.compile(r"(?<=[(;,])\s*(?:" + LABELS + r")\.?:?\s*(?=[^ა-ჰ();,]*[" + FOREIGN + r"])[^ა-ჰ();]{2,120}?(?=[;)]|,\s*[ა-ჰ])")
# a bracket with foreign-script words only (not an abbreviation in capitals or a formula)
FBRACKET = re.compile(r"\s*\(([^()ა-ჰ]{2,200})\)")
LOWER = re.compile(r"[a-zà-ɏα-ωа-ӿ԰-֏א-ۿऀ-෿぀-ヿ㐀-鿿가-힯]{2}")
CITATION = re.compile(r"გვ\.|ISBN|ISSN|თბ\.|გამომც|გამ-ბა|ტ\. ?[\dIVX]|№|//|[,.] ?\d{4} ?წ?\.?;?$|\bტ\.|ჟურნ\.|გაზ\.|რედ\.|Vol\.|pp?\.")
SENT_END = re.compile(r"[.!?;][\"“”»)]*$")
LIST_MIN = 10
# pronunciation in phonetic letters: [miˈʃɛl fuˈko], /ˈɪŋɡlənd/, with a label before it
IPA = re.compile(r"(?:IPA|გამოთქმა|წარმ\.|გამოითქმის)?:?\s*(?:\[[^\[\]]*[ˈˌɪəʃʒŋɔɛæɐθʎɣɾːɑʊʁχɨɫɲɕʑɒʌðβɡ][^\[\]]*\]|/[^/\s][^/]*[ˈˌɪəʃʒŋɔɛæɐθʎɣɾːɑʊʁχɨɫɲɕʑɒʌð][^/]*/)")
REFNUM = re.compile(r"\s*\[(?:\d{1,3}|[a-z])\](?:\[(?:\d{1,3}|[a-z])\])*")      # reference numbers typed by hand: [1], [14][4]
LINE_MARK = re.compile(r"^[*#:;]+\s*")
CONNECT = re.compile(r"(?:(?<=\()|[;,])\s*(?:და|ან|ასევე|აგრეთვე)\s*(\))")     # "(...; and)": the names joined by "and" were dropped
STRAY_NS = re.compile(r"^(?:კატეგორია|category|ფაილი|სურათი|file|image)\s*:", re.I)

def _fbracket(m):
    t = m.group(1)
    return "" if LOWER.search(ROMAN.sub("", t)) else m.group(0)

def georgian(p, share):
    """textutil.is_georgian, with Roman numerals (XIX საუკუნე) and raised digits (კმ²) counted as
    numbers: textutil counts both as words of another script."""
    return is_georgian(ROMAN.sub("", p), share)

def clean_page(title, text, lost, project="wikipedia", share=0.9):
    """Markup to text. Returns (paragraphs, body words, dropped), where paragraphs is the list
    of kept paragraphs (headings included), body words counts the Georgian words outside
    headings, and dropped counts the words lost to each paragraph rule."""
    drop = collections.Counter()
    text = MATH.sub(FORMULA, cut_sections(text))
    items = []                                           # (kind, level, text)
    for p in wikitext.strip(text, lost, title=title, marks=True):
        kind, level = "P", 0
        if p[0] == wikitext.HEAD_MARK: kind, level, p = "H", int(p[1]), p[2:]
        elif p[0] == wikitext.LIST_MARK: kind, p = "L", p[1:]
        p = "\n".join(x for x in (LINE_MARK.sub("", tidy(l)) for l in p.split("\n")) if x)
        if STRAY_NS.match(p): continue                   # a category or file link with damaged brackets
        p = REFNUM.sub("", IPA.sub("", p))
        if kind != "H":
            q = FBRACKET.sub(_fbracket, GLOSS.sub("", p))
            if q != p: drop["foreign names in brackets (words are Georgian labels only)"] += nwords(p) - nwords(q); p = q
        p = wikitext.tidy_brackets(CONNECT.sub(r"\1", p))
        p = re.sub(r"^[\s—–\-:;,.•·*]+", "", p) if kind != "H" else p.strip(" :")
        if not p: continue
        w = nwords(p)
        if FORMULA in p:
            drop["paragraph with a formula or a figure filled in by a template"] += w; continue
        if not georgian(p, share):
            if w: drop["paragraph under 90% Georgian words"] += w
            continue
        if kind == "L" and project == "wikipedia" and (w < LIST_MIN or not SENT_END.search(p) or CITATION.search(p)):
            drop["list item that is not a sentence"] += w; items.append(("X", 0, "")); continue
        if kind == "L" and project == "wikibooks" and w < 4:
            drop["list item that is not a sentence"] += w; items.append(("X", 0, "")); continue
        items.append((kind, level, p))
    # a sentence ending in a colon that introduced a list or table which is gone
    for i, (kind, level, p) in enumerate(items):
        if kind == "P" and p.endswith(":") and (i + 1 == len(items) or items[i + 1][0] in "XH"):
            drop["sentence introducing a removed list"] += nwords(p); items[i] = ("X", 0, "")
    items = [x for x in items if x[0] != "X"]
    kept, body = [], 0                                   # a heading stays only when text follows it
    for i, (kind, level, p) in enumerate(items):
        if kind == "H":
            ok = False
            for k2, l2, _ in items[i + 1:]:
                if k2 != "H": ok = True; break
                if l2 <= level: break
            if not ok:
                drop["heading with nothing under it"] += nwords(p); continue
        else:
            body += nwords(p)
        kept.append(p)
    return kept, body, drop

# ---------------------------------------------------------------- page rules
MONTHS = "იანვარი|თებერვალი|მარტი|აპრილი|მაისი|ივნისი|ივლისი|აგვისტო|სექტემბერი|ოქტომბერი|ნოემბერი|დეკემბერი"
BC = r"(?:ძვ\. ?წ\. ?)?"
DATE_TITLE = re.compile(rf"^{BC}\d{{1,4}}$|^{BC}\d+-იანები$|^{BC}[IVXL]+ საუკუნე$|^{BC}[IVXL]+ ათასწლეული$|"
                        rf"^\d{{1,2}} (?:{MONTHS})$|^(?:{MONTHS}) \d{{4}}$|^{BC}\d{{1,4}} წელი \S")
LIST_TITLE = re.compile(r"(?:^| )(?:სია|სიები|ნუსხა)(?:$| )")

NOTICE = re.compile(r"\{\{\s*(მანქანური თარგმანი|ითარგმნება)\s*[|}]")
NOTICE_REASON = {"მანქანური თარგმანი": "machine-translation notice", "ითარგმნება": "translation-in-progress notice"}

def page_rule(title, o):
    """First exclusion that applies from the origin table and the title, or ''."""
    if o is not None:
        if o["disambiguation"]: return "disambiguation page"
        if o["translation_tags"]: return "translation tool"
        if o["other_tags"]: return "language-model paste"
    if o is None: return ""                          # Wikibooks, Wikiquote: no title rules
    if DATE_TITLE.search(title): return "year or date page"
    if LIST_TITLE.search(title): return "list page"
    return ""

# STUB: articles written from a fixed sentence pattern (lunar craters, municipalities of one
# country, villages of one region, members of one parliament). Most were made by human
# accounts, so the creator does not identify them. Every article under STUB_MAX words is
# turned into a skeleton: numbers become 0, Latin words L, words of the title T. An article
# is a template stub when STUB_SHARE of its four-word sequences occur in STUB_DF or more
# articles.
STUB_MAX, STUB_DF, STUB_SHARE = 150, 50, 0.6
_TOK = re.compile(r"[ა-ჺ]+|\d+|[A-Za-z]+")

def skeleton(title, kept):
    tw = {w[:4] for w in KAW.findall(title) if len(w) >= 3}
    body = kept[1:] if kept and kept[0] == title else kept
    m = ["0" if w[0].isdigit() else "L" if w[0] < "ა" else "T" if w[:4] in tw else w for w in _TOK.findall(" ".join(body))]
    return {" ".join(m[i:i + 4]) for i in range(len(m) - 3)}

_ARGS = None
def _work(job):
    pid, title, text = job
    lost = collections.Counter()
    kept, body, drop = clean_page(title, text, lost, _ARGS.project, _ARGS.min_georgian)
    m = NOTICE.search(text)
    return pid, title, kept, body, drop, lost, NOTICE_REASON[m.group(1)] if m else ""

def _init(a):
    global _ARGS
    _ARGS = a

def pages(dump):
    for pid, title, ns, text, red in wikitext.dump_pages(dump):
        if ns == 0 and not red: yield pid, title, text

# ---------------------------------------------------------------- Wikiquote
# A quotation is written {{Q | ციტატა = text | ავტორი = who | კომენტარი = | ორიგინალი = text in
# the original language | დამოწმება = source}}. Quotations of foreign authors are translations
# and are left out; the rule uses the page's own categories:
#   Georgian page   a category starting with ქართველი / ქართული / საქართველოს (Georgian writers,
#                   films, novels, presidents), or the page ქართული ანდაზები (Georgian proverbs):
#                   kept, except quotations that carry an original (ორიგინალი);
#   theme page      (category თემატური სტატიები ...): only the quotations whose author (ავტორი)
#                   is the title of a Georgian page are kept;
#   scripture       category რელიგია, or a Bible title: left out (Bible and Quran text);
#   list page       category სიები: left out;
#   any other page  left out as translated quotations (foreign author or work, or no category);
#                   also the pages in OTHER_LANGUAGE.
QCAT = re.compile(r"\[\[\s*(?:კატეგორია|category)\s*:\s*([^\]|]+)", re.I)
GEORGIAN_CAT = ("ქართველი ", "ქართული ", "საქართველოს ")
BIBLE_TITLE = re.compile(r"ბიბლია|სახარება|მოციქულთა საქმეები|ფსალმუნ|აღთქმა|ეკლესიასტე|ყურანი")
# pages in a Georgian category whose subject spoke or wrote in another language (Russian, English)
OTHER_LANGUAGE = {"იოსებ სტალინი", "ქეთი მელუა"}
QSTART = re.compile(r"\{\{\s*[Qq]\s*(?=\|)")

def _split_top(body):
    """Split a template body at the | that are not inside a link or another template."""
    parts, depth, cur, i = [], 0, [], 0
    while i < len(body):
        two = body[i:i + 2]
        if two in ("{{", "[["): depth += 1; cur.append(two); i += 2; continue
        if two in ("}}", "]]"): depth -= 1; cur.append(two); i += 2; continue
        if body[i] == "|" and depth <= 0: parts.append("".join(cur)); cur = []
        else: cur.append(body[i])
        i += 1
    parts.append("".join(cur))
    return parts

def expand_quotes(text, keep):
    """Replace every {{Q ...}} by its quotation as a paragraph, or by nothing when keep(fields)
    is false. Returns (text, quotations kept, quotations dropped)."""
    out, pos, nk, nd = [], 0, 0, 0
    while True:
        m = QSTART.search(text, pos)
        if not m: break
        depth, i = 1, m.end()
        while i < len(text) and depth:
            two = text[i:i + 2]
            if two == "{{": depth += 1; i += 2
            elif two == "}}": depth -= 1; i += 2
            else: i += 1
        out.append(text[pos:m.start()])
        f = {}
        for k, part in enumerate(_split_top(text[m.end():i - 2])[1:]):
            name, eq, val = part.partition("=")
            if eq and len(name.strip()) <= 12 and "[" not in name: f[name.strip()] = val.strip()
            elif k == 0: f["ციტატა"] = part.strip()
        q = f.get("ციტატა", "")
        if q and keep(f):
            lines = [re.sub(r"^[:*#]+\s*", "", l) for l in q.split("\n")]
            out.append("\n\n<poem>\n" + "\n".join(lines) + "\n</poem>\n\n" if len(lines) > 1 else "\n\n" + lines[0] + "\n\n")
            nk += 1
        else:
            nd += 1
        pos = i
    out.append(text[pos:])
    return "".join(out), nk, nd

def wikiquote_pages(dump, note):
    """Pages of Wikiquote with the quotation templates expanded; note[page id] gets the
    exclusion reason of a page that is left out, qstat counts quotations."""
    raw = list(pages(dump))
    cats = {pid: [c.strip() for c in QCAT.findall(text)] for pid, title, text in raw}
    geo = {title for pid, title, text in raw
           if (any(c.startswith(GEORGIAN_CAT) for c in cats[pid]) or title == "ქართული ანდაზები")
           and title not in OTHER_LANGUAGE}
    def author(f):
        a = f.get("ავტორი", "")
        m = re.search(r"\[\[\s*(?:w:)?\s*([^\]|#]+)", a)
        return tidy(m.group(1) if m else re.sub(r"'{2,}", "", a))
    out = []
    for pid, title, text in raw:
        c = cats[pid]
        if "რელიგია" in c or BIBLE_TITLE.search(title): note[pid] = "Bible and other scripture"
        elif "სიები" in c: note[pid] = "list page"
        elif title in geo:
            text, nk, nd = expand_quotes(text, lambda f: not f.get("ორიგინალი"))
            note["quotations kept"] += nk; note["quotations dropped: given with an original"] += nd
        elif any(x.startswith("თემატური სტატიები") for x in c):
            text, nk, nd = expand_quotes(text, lambda f: author(f) in geo and not f.get("ორიგინალი"))
            note["quotations kept"] += nk; note["quotations dropped: author is not a Georgian page"] += nd
            note[pid] = "" if nk else "translated quotations (no quotation by a Georgian author)"
        else:
            note[pid] = "translated quotations (author or work is not Georgian)"
        if note.get(pid) and QSTART.search(text): text = expand_quotes(text, lambda f: True)[0]   # so that the page's words are counted
        out.append((pid, title, text))
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dump"); ap.add_argument("out"); ap.add_argument("origin"); ap.add_argument("excluded")
    ap.add_argument("--project", default="wikipedia", choices=["wikipedia", "wikibooks", "wikiquote"])
    ap.add_argument("--min-georgian", type=float, default=0.9)
    ap.add_argument("--min-words", type=int, default=0)
    ap.add_argument("--jobs", type=int, default=8)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True); os.makedirs(os.path.dirname(a.excluded) or ".", exist_ok=True)
    origin = None
    if a.origin != "none":
        origin = {}
        with open(a.origin, encoding="utf-8") as f:
            head = f.readline().rstrip("\n").split("\t")
            for l in f:
                r = dict(zip(head, l.rstrip("\n").split("\t"))); origin[r["page_id"]] = r
    docs = collections.Counter(); words = collections.Counter(); lost = collections.Counter(); para = collections.Counter()
    if a.project == "wikiquote":
        note = collections.defaultdict(int); src = wikiquote_pages(a.dump, note)
    else:
        src = pages(a.dump)
    with multiprocessing.Pool(a.jobs, _init, (a,)) as pool:
        results = list(pool.imap(_work, src, chunksize=100))
    # page rules, then the template-stub rule, which needs every short article at once
    reason, grams, df = {}, {}, collections.Counter()
    for pid, title, kept, body, drop, lo, notice in results:
        o = origin.get(pid) if origin is not None else None
        reason[pid] = "not in the origin table" if origin is not None and o is None else page_rule(title, o)
        if a.project == "wikiquote": reason[pid] = note.get(pid) or ""
        if not reason[pid] and notice: reason[pid] = notice
        if a.project == "wikipedia" and not reason[pid] and body < STUB_MAX:
            grams[pid] = skeleton(title, kept); df.update(grams[pid])
    for pid, g in grams.items():
        if g and sum(1 for x in g if df[x] >= STUB_DF) >= STUB_SHARE * len(g): reason[pid] = "template stub"
    del grams, df
    with open(f"{a.out}/clean_stats.tsv", "w", encoding="utf-8") as rep, \
         open(a.excluded, "w", encoding="utf-8") as exc, \
         open(f"{a.out}/sister_letters.tsv", "w", encoding="utf-8") as sis:
        rep.write("id\tstatus\tparas\twords\ttitle\tbody_words\told_spelling\tsister_letters\told_alphabet\n")
        exc.write("page_id\ttitle\treason\twords\n")
        sis.write("id\ttitle\tstatus\twords\tsister_letter_words\tshare\n")
        for pid, title, kept, body, drop, lo, notice in results:
            lost.update(lo)
            text = "\n".join(kept); w = nwords(text)
            why = reason[pid]
            if not why and body < a.min_words: why = f"under {a.min_words} Georgian words"
            status = "dropped: " + why if why else "kept"
            old, sister, alpha = extra_letter_share(text)
            if status == "kept":
                para.update(drop)
                headline = [title] if a.project != "wikibooks" and georgian(title, a.min_georgian) else []
                with open(f"{a.out}/{pid}.txt", "w", encoding="utf-8") as f:
                    f.write("\n\n".join(headline + kept) + "\n")
            else:
                exc.write(f"{pid}\t{title}\t{why}\t{w}\n")
            if sister >= 0.02 and sister * w >= 5:
                sis.write(f"{pid}\t{title}\t{status}\t{w}\t{round(sister * w)}\t{sister:.3f}\n")
            docs[status] += 1; words[status] += w
            rep.write(f"{pid}\t{status}\t{len(kept)}\t{w}\t{title}\t{body}\t{old:.4f}\t{sister:.4f}\t{alpha:.4f}\n")
    with open(f"{a.out}/dropped_templates.tsv", "w", encoding="utf-8") as o:
        for k, v in sorted(lost.items(), key=lambda x: (-x[1], x[0])): o.write(f"{v}\t{k}\n")
    with open(f"{a.out}/SUMMARY.tsv", "w", encoding="utf-8") as o:
        o.write("item\tdocuments\tgeorgian_words\n")
        o.write(f"pages read (main namespace, not redirects)\t{sum(docs.values())}\t{sum(words.values())}\n")
        for k in sorted(docs, key=lambda k: (k != "kept", -docs[k], k)): o.write(f"{k}\t{docs[k]}\t{words[k]}\n")
        for k, v in sorted(para.items(), key=lambda x: (-x[1], x[0])): o.write(f"inside kept pages, removed: {k}\t\t{v}\n")
        o.write(f"inside all pages, Georgian words in dropped templates (unnamed parameters)\t\t{sum(lost.values())}\n")
        if a.project == "wikiquote":
            for k in sorted(k for k in note if not k.isdigit()): o.write(f"{k}\t{note[k]}\t\n")
    sys.stdout.write(open(f"{a.out}/SUMMARY.tsv", encoding="utf-8").read())

if __name__ == "__main__":
    main()
