"""Clean Belarusian Wikipedia (and Wikibooks, Wikiquote): one plain text file per page that is kept.

    python clean_wikipedia.py <...-pages-articles.xml.bz2> <out_dir> <wikipedia_origin.tsv | none>
                              <excluded.tsv> [--project wikipedia|wikibooks|wikiquote]
                              [--min-script 0.9] [--min-words N] [--jobs 8]

Main-namespace pages that are not redirects. Adapted from the Georgian cleaner
(georgian_base_model/scripts/clean_wikipedia.py, through the Hindi one): the same steps, with the Belarusian headings,
labels, titles and notices, and one added check for the language (condition 1).

TEXT (all projects)
  - The tail sections that only list footnotes, literature, links and pictures are cut
    (STOP below: Спасылкі, Крыніцы, Літаратура, Гл. таксама, Зноскі, Галерэя, ...).
  - Wiki markup, templates (infoboxes, navigation boxes, citations, coordinates, flags),
    references, tables, galleries, code, images with their captions and category links are
    removed (wikitext.py).
  - Names in other languages are removed where they are marked as such: {{lang-en|...}},
    "(англ.: Carol Ann Duffy; ...)", "(руск.: Минск)", and a bracket that holds only foreign-script words,
    unless it is an abbreviation in capitals such as (NBA). What is left of the bracket is tidied.
  - A paragraph is kept when at least 90% of its words are in Cyrillic (condition 11;
    Roman numerals such as XIX are counted as numbers, not as words) and it is written with
    Belarusian letters: at most 15% of its words have и, щ, ъ, ї or є and, for 8 words or
    more, at least 10% have і or ў (condition 1; textutil.is_belarusian). This drops
    quotations in Russian or Ukrainian.
  - A paragraph that held a formula (<math>, <chem>) is dropped: it cannot be written as
    text and the sentence around it would have a hole.
  - List items (lines starting with * or #): Wikipedia keeps only items that read as a
    sentence (LIST_MIN Belarusian words or more, ending in . ! ? … or ;) and are not a book or
    article reference; names, credits, track lists and bare links go. Wikibooks and
    Wikiquote keep items of 4 words or more.
  - A heading is kept only when text follows it.
EXCLUSIONS (Wikipedia; the first that applies, counted separately in SUMMARY.tsv)
  disambiguation page       page_props of the dump
  translation tool          any revision carries a Content Translation tag (condition 4)
  language-model paste      a revision carries an editcheck-llm-paste tag (condition 4)
  created by a bot          the first revision was made by an account with the bot flag or a
                            bot name: text generated from a data table (condition 4)
  translation or copy notice  the page carries {{Машынны пераклад}}, {{Перакласці}},
                            a copyright notice or one of their other names (NOTICE below)
  batch-filled              the page carries a {{Заліўка ...}} marker: one of thousands of pages on
                            villages, communes or galaxies filled in from a data table (condition 4)
  year or date page         the title is a year, decade, century, day or month, a line of
                            latitude or longitude, or "<year> год у ..."
  list page                 the title starts with Спіс (list), Храналогія, Пералік
  template stub             an article under 150 words written from a sentence pattern that
                            many articles share (villages, stations, years; see STUB below)
  not Belarusian prose           50 words or more, of which under 12% are Belarusian function words
  under MIN words           fewer Belarusian words of running text than --min-words
Wikibooks and Wikiquote have no origin table ("none"); they drop pages under --min-words
and pages that are not Belarusian prose.
Writes <out_dir>/<page id>.txt (title, blank line, paragraphs separated by blank lines),
<out_dir>/clean_stats.tsv (one row per page), <out_dir>/dropped_templates.tsv,
<out_dir>/SUMMARY.tsv, and <excluded.tsv> (page id, title, reason, words) for every page
left out.
"""
import argparse, collections, multiprocessing, os, re, sys
import wikitext
from textutil import CYRW, function_share, is_belarusian, nwords, tidy

D = "Ѐ-ӿ"                                      # Cyrillic, for the patterns below

# ---------------------------------------------------------------- tail sections
STOP = {"спасылкі", "крыніцы", "літаратура", "гл. таксама", "глядзіце таксама", "глядзі таксама", "зноскі", "заўвагі",
        "нататкі", "галерэя", "бібліяграфія", "вонкавыя спасылкі", "крыніцы і заўвагі", "заўвагі і крыніцы", "публікацыі",
        "дыскаграфія", "фільмаграфія", "знешнія спасылкі", "зьнешнія спасылкі", "вонкавыя крыніцы", "спасылкі і крыніцы",
        "літаратура і крыніцы", "крыніцы і літаратура", "літаратура і спасылкі", "дадатковая літаратура", "выявы", "фотагалерэя",
        "галерэя выяваў", "галерэя выяў", "карты", "мапы", "чытаць далей", "дадатковыя крыніцы", "сноскі", "примечания", "ссылки",
        "турнірная табліца", "статыстыка выступленняў", "склад каманды", "вынікі гульняў", "табліца", "сьпіс кампазыцыяў",
        "спіс кампазіцый", "у ролях", "склад",
        "references", "reference", "external links", "see also", "notes", "further reading", "sources", "bibliography", "gallery",
        "footnotes", "citations"}
HEAD = re.compile(r"^(={2,6})\s*(.*?)\s*\1\s*$", re.M)

def stop_heading(name):
    name = tidy(re.sub(r"[\[\]'{}]|<[^>]*>", "", name)).strip(" :.-").lower()
    return name in STOP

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
MATH = re.compile(r"<(math|chem|ce)\b[^>]*>.*?</\1\s*>|\{\{\s*(?:math|mvar|tmath)\s*\|[^{}]*\}\}", re.S | re.I)
ROMAN = re.compile(r"\b[IVXLCDM]+\b|[²³¹⁰-⁹₀-₉]")      # Roman numerals; raised and lowered digits (км²)
# language labels written by hand before a foreign name, as {{lang-en}} prints them
LABELS = ("англ|ням|фр|франц|лац|грэч|стар\\.-грэч|руск|рас|укр|польск|літ|лат|іт|італ|ісп|гішп|парт|швед|нарв|дац|фін|эст|чэшск|"
          "славацк|серб|харв|балг|рум|венг|тур|тат|араб|іўр|перс|кіт|яп|кар|санскр|ідыш|нідэрл|галанд|каз|узб|груз|арм|азерб|"
          "па-англійску|па-руску|па-расейску|па-польску|па-нямецку|па-французску|па-лацінску|па-ўкраінску|па-літоўску|"
          "навуковая назва|лацінская назва|міжнародная назва|арыгінальная назва")
FOREIGN = r"A-Za-zÀ-ɏͰ-Ͽ԰-֏א-ۿݐ-ݿऀ-෿฀-࿿぀-ヿ㐀-鿿가-힯"
# "англ.: Carol Ann Duffy" or "руск.: Минск" inside a bracket, up to the next ; or the end of the bracket.
# The name may itself be Cyrillic (Russian, Ukrainian), so the label and its colon decide, not the script.
GLOSS = re.compile(r"(?<=[(;,])\s*(?:" + LABELS + r")\.?\s*[:：]\s*[^();]{2,120}?(?=[;)])")
# a bracket with foreign-script words only (not an abbreviation in capitals or a formula)
FBRACKET = re.compile(r"\s*\(([^()" + D + r"]{2,200})\)")
LOWER = re.compile(r"[a-zà-ɏα-ω԰-֏א-ۿݐ-ݿऀ-෿฀-࿿぀-ヿ㐀-鿿가-힯]{2}")
CITATION = re.compile(r"\b[СсCc]\. ?\d|ISBN|ISSN|\bТ\. ?\d|№ ?\d|Выд-ва|выд\.|//|[,.] ?\d{4} ?\.?;?$|— ?\d+ с\.|Vol\.|pp?\.|[МM]н\.:|Мінск:|Менск:|М\.:")
SENT_END = re.compile(r"[.!?;…][\"“”»)'’]*$")
LIST_MIN = 10
# pronunciation in phonetic letters: [miˈʃɛl fuˈko], /ˈɪŋɡlənd/, with a label before it
IPA = re.compile(r"(?:IPA|МФА|вымаўленне|вымаўленьне)?:?\s*(?:\[[^\[\]]*[ˈˌɪəʃʒŋɔɛæɐθʎɣɾːɑʊʁχɨɫɲɕʑɒʌðβɡ][^\[\]]*\]|/[^/\s][^/]*[ˈˌɪəʃʒŋɔɛæɐθʎɣɾːɑʊʁχɨɫɲɕʑɒʌð][^/]*/)")
REFNUM = re.compile(r"\s*\[(?:\d{1,3}|[a-z])\](?:\[(?:\d{1,3}|[a-z])\])*")      # reference numbers typed by hand: [1], [14][4]
LINE_MARK = re.compile(r"^[*#:;]+\s*")
CONNECT = re.compile(r"(?:(?<=\()|[;,])\s*(?:і|ці|або|альбо|ды)\s*(\))")     # "(...; і)": the names joined by "and" were dropped
STRAY_NS = re.compile(r"^(?:катэгорыя|category|файл|выява|малюнак|file|image)\s*:", re.I)

def _fbracket(m):
    t = m.group(1)
    return "" if LOWER.search(ROMAN.sub("", t)) else m.group(0)

def belarusian(p, share):
    return is_belarusian(ROMAN.sub("", p), share)

def clean_page(title, text, lost, project="wikipedia", share=0.9):
    """Markup to text. Returns (paragraphs, body words, dropped), where paragraphs is the list
    of kept paragraphs (headings included), body words counts the Belarusian words outside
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
            if q != p: drop["foreign names in brackets (words are Belarusian labels only)"] += nwords(p) - nwords(q); p = q
        p = wikitext.tidy_brackets(CONNECT.sub(r"\1", p))
        p = re.sub(r"^[\s—–\-:;,.•·*]+", "", p) if kind != "H" else p.strip(" :")
        if not p: continue
        w = nwords(p)
        if FORMULA in p:
            drop["paragraph with a formula"] += w; continue
        if not belarusian(p, share):
            if w: drop["paragraph under 90% Cyrillic words, or not Belarusian (letters of Russian or Ukrainian)"] += w
            continue
        if kind == "L" and project == "wikipedia" and (w < LIST_MIN or not SENT_END.search(p) or CITATION.search(p)):
            drop["list item that is not a sentence"] += w; items.append(("X", 0, "")); continue
        if kind == "L" and project != "wikipedia" and w < 4:
            drop["list item that is not a sentence"] += w; items.append(("X", 0, "")); continue
        items.append((kind, level, p))
    # a sentence ending in a colon that introduced a list or table which is gone
    for i, (kind, level, p) in enumerate(items):
        if kind == "P" and p.endswith((":", ":-", ":–")) and (i + 1 == len(items) or items[i + 1][0] in "XH"):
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
MONTHS = ("студзеня|лютага|сакавіка|красавіка|мая|траўня|чэрвеня|ліпеня|жніўня|верасня|кастрычніка|лістапада|снежня|"
          "студзень|люты|сакавік|красавік|май|травень|чэрвень|ліпень|жнівень|верасень|кастрычнік|лістапад|снежань")
BC = r"(?: (?:да н\. ?э\.|н\. ?э\.|да нашай эры|да н\. ?х\.))?"
RN = r"[IVXLC]+"
DATE_TITLE = re.compile(rf"^\d{{1,4}}(?: год)?{BC}$|^\d+-(?:я|ыя|я гады|ыя гады)(?: гады)?{BC}$|^{RN} (?:стагоддзе|стагодзьдзе|тысячагоддзе|тысячагодзьдзе){BC}$|"
                        rf"^\d+ (?:стагоддзе|стагодзьдзе|тысячагоддзе|тысячагодзьдзе){BC}$|^\d{{1,2}} (?:{MONTHS})$|^(?:{MONTHS}) \d{{4}}(?: года)?$|"
                        rf"^\d{{3,4}} (?:год )?(?:у|ў|ва) \S", re.I)
LIST_TITLE = re.compile(r"^(?:Спіс|Сьпіс|Спісы|Сьпісы|Храналогія|Пералік|Паказальнік|Табліца) ")
# pages filled in from a data table by one editor in one go (the wiki's own marker templates)
BATCH = re.compile(r"\{\{\s*(?:шаблон:)?\s*(заліўка[^|{}\n]{0,40}|навігатар ngc|зорнае скопішча)\s*[|}]", re.I)

NOTICE = re.compile(r"\{\{\s*(?:шаблон:|template:)?\s*(машынны пераклад|перакласці|перакласьці|дрэнны пераклад|пераклад|недаперакладзена|"
                    r"не па-беларуску|парушэнне аўтарскіх правоў|парушэньне аўтарскіх правоў|copyvio|копівіа|аўтарскія правы|"
                    r"translation|translate|rough translation)\s*[|}]", re.I)
def notice_reason(name):
    n = name.lower()
    if "copy" in n or "копі" in n or "аўтарск" in n: return "copyright notice"
    return "translation notice"

def page_rule(title, o):
    """First exclusion that applies from the origin table and the title, or ''."""
    if o is not None:
        if o["disambiguation"]: return "disambiguation page"
        if o["translation_tags"]: return "translation tool"
        if o["other_tags"]: return "language-model paste"
        if o["bot"]: return "created by a bot"
    if o is None: return ""                          # Wikibooks, Wikiquote: no title rules
    if DATE_TITLE.search(title): return "year or date page"
    if LIST_TITLE.search(title): return "list page"
    return ""

# STUB: articles written from a fixed sentence pattern (villages of one block, railway
# stations, years, asteroids). Many were made by human accounts, so the creator does not
# identify them. Every article under STUB_MAX words is turned into a skeleton: numbers become
# 0, Latin words L, words of the title T. An article is a template stub when STUB_SHARE of
# its four-word sequences occur in STUB_DF or more articles.
STUB_MAX, STUB_DF, STUB_SHARE = 150, 50, 0.6
_TOK = re.compile(r"[Ѐ-ӿ]+|\d+|[A-Za-z]+")

def skeleton(title, kept):
    tw = {w[:4] for w in CYRW.findall(title) if len(w) >= 3}
    body = kept[1:] if kept and kept[0] == title else kept
    m = ["0" if w[0].isdigit() else "L" if w[0] < "Ѐ" else "T" if w[:4] in tw else w for w in _TOK.findall(" ".join(body))]
    return {" ".join(m[i:i + 4]) for i in range(len(m) - 3)}

FUNCTION_MIN_WORDS, FUNCTION_MIN = 50, 0.12

_ARGS = None
def _work(job):
    pid, title, text = job
    lost = collections.Counter()
    kept, body, drop = clean_page(title, text, lost, _ARGS.project, _ARGS.min_script)
    m = NOTICE.search(text)
    b = BATCH.search(text)
    return pid, title, kept, body, drop, lost, ("batch-filled from a data table" if b else notice_reason(m.group(1)) if m else "")

def _init(a):
    global _ARGS
    _ARGS = a

def pages(dump):
    for pid, title, ns, text, red in wikitext.dump_pages(dump):
        if ns == 0 and not red: yield pid, title, text

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dump"); ap.add_argument("out"); ap.add_argument("origin"); ap.add_argument("excluded")
    ap.add_argument("--project", default="wikipedia", choices=["wikipedia", "wikibooks", "wikiquote"])
    ap.add_argument("--min-script", type=float, default=0.9)
    ap.add_argument("--min-words", type=int, default=0)
    ap.add_argument("--jobs", type=int, default=8)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True); os.makedirs(os.path.dirname(a.excluded) or ".", exist_ok=True)
    for f in os.listdir(a.out):                          # files of an earlier run
        if re.fullmatch(r"\d+\.txt", f): os.remove(f"{a.out}/{f}")
    origin = None
    if a.origin != "none":
        origin = {}
        with open(a.origin, encoding="utf-8") as f:
            head = f.readline().rstrip("\n").split("\t")
            for l in f:
                r = dict(zip(head, l.rstrip("\n").split("\t"))); origin[r["page_id"]] = r
    docs = collections.Counter(); words = collections.Counter(); lost = collections.Counter(); para = collections.Counter()
    with multiprocessing.Pool(a.jobs, _init, (a,)) as pool:
        results = list(pool.imap(_work, pages(a.dump), chunksize=100))
    # page rules, then the template-stub rule, which needs every short article at once
    reason, grams, df = {}, {}, collections.Counter()
    for pid, title, kept, body, drop, lo, notice in results:
        o = origin.get(pid) if origin is not None else None
        reason[pid] = "not in the origin table" if origin is not None and o is None else page_rule(title, o)
        if not reason[pid] and notice: reason[pid] = notice
        if a.project == "wikipedia" and not reason[pid] and body < STUB_MAX:
            grams[pid] = skeleton(title, kept); df.update(grams[pid])
    for pid, g in grams.items():
        if g and sum(1 for x in g if df[x] >= STUB_DF) >= STUB_SHARE * len(g): reason[pid] = "template stub"
    del grams, df
    with open(f"{a.out}/clean_stats.tsv", "w", encoding="utf-8") as rep, \
         open(a.excluded, "w", encoding="utf-8") as exc:
        rep.write("id\tstatus\tparas\twords\ttitle\tbody_words\tfunction_word_share\n")
        exc.write("page_id\ttitle\treason\twords\n")
        for pid, title, kept, body, drop, lo, notice in results:
            lost.update(lo)
            text = "\n".join(kept); w = nwords(text); fs = function_share(text)
            why = reason[pid]
            if not why and body >= FUNCTION_MIN_WORDS and fs < FUNCTION_MIN: why = "not prose (function words)"
            if not why and body < a.min_words: why = f"under {a.min_words} Belarusian words"
            status = "dropped: " + why if why else "kept"
            if status == "kept":
                para.update(drop)
                headline = [title] if a.project == "wikipedia" and belarusian(title, a.min_script) else []
                with open(f"{a.out}/{pid}.txt", "w", encoding="utf-8") as f:
                    f.write("\n\n".join(headline + kept) + "\n")
            else:
                exc.write(f"{pid}\t{title}\t{why}\t{w}\n")
            docs[status] += 1; words[status] += w
            rep.write(f"{pid}\t{status}\t{len(kept)}\t{w}\t{title}\t{body}\t{fs:.3f}\n")
    with open(f"{a.out}/dropped_templates.tsv", "w", encoding="utf-8") as o:
        for k, v in sorted(lost.items(), key=lambda x: (-x[1], x[0])): o.write(f"{v}\t{k}\n")
    with open(f"{a.out}/SUMMARY.tsv", "w", encoding="utf-8") as o:
        o.write("item\tdocuments\tbelarusian_words\n")
        o.write(f"pages read (main namespace, not redirects)\t{sum(docs.values())}\t{sum(words.values())}\n")
        for k in sorted(docs, key=lambda k: (k != "kept", -docs[k], k)): o.write(f"{k}\t{docs[k]}\t{words[k]}\n")
        for k, v in sorted(para.items(), key=lambda x: (-x[1], x[0])): o.write(f"inside kept pages, removed: {k}\t\t{v}\n")
        o.write(f"inside all pages, Belarusian words in dropped templates (unnamed parameters)\t\t{sum(lost.values())}\n")
    sys.stdout.write(open(f"{a.out}/SUMMARY.tsv", encoding="utf-8").read())

if __name__ == "__main__":
    main()
