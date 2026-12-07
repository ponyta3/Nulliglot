"""Clean Belarusian Wikisource: one plain text file per work page that is kept.

    python clean_wikisource.py <bewikisource-...-pages-articles.xml.bz2> <out_dir> <flags.tsv>
                               [--min-script 0.9] [--pd-year 1973] [--min-words 20]

A work is a page of the main namespace with the header template {{загаловак}} (title, author,
year, translator). Its text is either typed on the page or pulled from the scan pages of a
book with <pages index=... from=... to=... />.
  - Scan pages (namespace 104, Старонка) are used only at quality level 3 (proofread) or 4
    (validated): a volunteer has compared them with the scan. A work with a page of its range
    still at level 1 or 2 (raw or unchecked OCR) is dropped whole (condition 5). Pages marked
    "without text" (level 0) are skipped.
  - fromsection, tosection and onlysection are followed, so a poem that shares a scan page
    with other poems gets only its own lines.
  - Wiki markup is removed (wikitext.py). A word split over two pages is joined, a marked
    misprint is replaced by its correction, running titles and page numbers are dropped,
    footnote numbers typed as [1] and lines made only of dots or dashes are removed.
  - The tail sections with notes and links are cut (STOP below).
  - A paragraph is kept when it passes textutil.is_belarusian: at least 90% of its words in
    Cyrillic (condition 11) and written with Belarusian letters (condition 1).
Dropped works (the first reason that applies)
  - listed in <flags.tsv> (columns: page title or root title, reason);
  - no header; list of the editions of a work; disambiguation page;
  - translation: the header names a translator or an original, the page or its book carries
    the translation licence template or a "Пераклады" category, or the author is in
    NOT_BELARUSIAN: people and states whose texts were written in another language and
    stand here in a translation the page does not mark (condition 4);
  - scan pages not proofread;
  - licence (conditions 8 to 10). Kept are: authors who died in --pd-year or earlier (public
    domain in Belarus: life plus 50 years for deaths up to 1973; the term became life plus 70
    on 19 November 2024 without reviving expired rights), with the death year read from the
    author page of Wikisource; official documents (templates BelGov, БелУрад: article 7 of
    the copyright law); folk works (author given as "народ": article 7 leaves folk art with no known
    author unprotected); acts of state bodies named as the author; works without an author
    dated --pd-year or earlier.
    Everything else is dropped as "author died after ..." or "death year unknown". The
    templates PD-Беларусь and CC BY-SA are the uploader's statement and decide nothing
    (condition 10).
  - not Belarusian: over 15% of the Cyrillic words have a letter Belarusian does not have
    (Russian, Ukrainian, Old Belarusian in church letters). Belarusian in Latin letters
    falls out by the script rule (condition 6);
  - contents list: half of the words or more stand in bullet lines;
  - under --min-words Belarusian words left.
Writes <out_dir>/ws_<page id>.txt (title, blank line, paragraphs separated by an empty line;
verse lines by a single line break), <out_dir>/clean_stats.tsv, <out_dir>/dropped_templates.tsv.
"""
import argparse, collections, os, re
import wikitext
from textutil import foreign_share, function_share, is_belarusian, is_script, nwords, tidy

PAGE_NS, AUTHOR_NS = 104, 102
NOINC = re.compile(r"<noinclude\b[^>]*>.*?</noinclude\s*>", re.S | re.I)
QUAL = re.compile(r'<pagequality level="(\d)"')
HDR = re.compile(r"\{\{\s*загаловак\s*\|((?:[^{}]|\{\{[^{}]*\}\})*)\}\}", re.S | re.I)
FIELD = re.compile(r"^\s*\|?\s*([^=|\n]{1,30}?)\s*=[ \t]*(.*)$", re.M)
PAGES = re.compile(r"<pages\b([^>]*)/?>", re.I)
ATTR = re.compile(r"(\w+)\s*=\s*(?:\"([^\"]*)\"|'([^']*)'|([^\s/>]+))")
DEATH = re.compile(r"\|\s*(?:ДС|Дата смерці|Дата сьмерці)\s*=([^\n]*)")
YEAR = re.compile(r"(?<!\d)(\d{4})(?!\d)")
REDIRECT = re.compile(r"#\s*(?:redirect|перанакіраванне|перанакіраваньне)\s*\[\[\s*([^\]|#]+)", re.I)
CAT = re.compile(r"\[\[\s*(?:катэгорыя|category)\s*:\s*([^\]|]+)", re.I)
TRANS_TPL = re.compile(r"\{\{\s*пераклад-ліцэнзія", re.I)
OFFICIAL = re.compile(r"\{\{\s*(?:belgov|белурад|pd-белурад)\s*[|}]", re.I)
DISAMBIG = re.compile(r"\{\{\s*(?:неадназначнасьць|неадназначнасць|disambig)", re.I)
# state bodies named as the author: their acts are official documents (article 7)
BODIES = {"урад бнр", "рада бнр", "вс бсср", "рада народных міністраў бнр", "беларуская вайсковая камісія"}
# wrote in Russian, Ukrainian, Polish or German, or issued acts in Polish, Latin or Russian:
# their texts here are translations, also where the page names no translator
NOT_BELARUSIAN = {"аляксандр сяргеевіч пушкін", "тарас шаўчэнка", "майк йогансен", "вільгельм кубэ", "язэп пілсудскі",
                  "фелікс кон", "яўхім карскі", "рэч паспалітая", "вялікае княства літоўскае",
                  "саюз савецкіх сацыялістычных рэспублік", "вярхоўны савет бсср"}
STOP = {"зноскі", "увагі", "заўвагі", "гл. таксама", "глядзіце таксама", "глядзі таксама", "крыніцы", "спасылкі",
        "вонкавыя спасылкі", "заўвагі перакладчыка", "літаратура", "примечания", "нататкі"}
HEAD = re.compile(r"^(={2,6})\s*(.*?)\s*\1\s*$", re.M)
BOLDHEAD = re.compile(r"^-{4,}\s*\n'''(?:Глядзіце таксама|Гл\. таксама)'''.*", re.S | re.M)

REFNUM = re.compile(r"\s*\[\d{1,3}\]")                 # footnote numbers typed by hand: [1]
ONLY_MARKS = re.compile(r"^[\W_]+$")                     # a line of dots or dashes (lines left out in the print)

def norm(t):
    return re.sub(r"\s+", " ", t.replace("_", " ")).strip()

def plain(v):
    v = re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]", r"\1", v)
    return tidy(re.sub(r"<[^>]+>|\{\{[^{}]*\}\}|'{2,}", " ", v))

def author_names(v):
    """Author page names in a header field: links to the author namespace, else the plain text."""
    links = [norm(x) for x in re.findall(r"\[\[\s*(?:аўтар|author)\s*:\s*([^\]|]+)", v, re.I)]
    if links: return links
    return [x for x in (norm(p) for p in re.split(r"[;,]| і ", plain(v))) if x]

def cut_sections(text):
    out, pos, skip = [], 0, 0
    for m in HEAD.finditer(text):
        if not skip: out.append(text[pos:m.start()])
        lvl = len(m.group(1))
        if skip and lvl <= skip: skip = 0
        name = re.sub(r"[\[\]'{}]|<[^>]*>", "", m.group(2)).strip(" :.").lower()
        if not skip and name in STOP: skip = lvl
        if not skip: out.append(m.group(0))
        pos = m.end()
    if not skip: out.append(text[pos:])
    return BOLDHEAD.sub("", "".join(out))

def section(body, name, part):
    """part: only = between the begin and end marks of `name`; from = from its begin mark to
    the end of the page; to = from the start of the page to its end mark."""
    n = re.escape(name)
    b = re.search(r"<section\s+begin\s*=\s*[\"']?" + n + r"[\"']?\s*/?>", body, re.I)
    e = re.search(r"<section\s+end\s*=\s*[\"']?" + n + r"[\"']?\s*/?>", body, re.I)
    if part == "only": return body[b.end():e.start()] if b and e and e.start() > b.end() else ""
    if part == "from": return body[b.end():] if b else body
    return body[:e.start()] if e else body

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dump"); ap.add_argument("out"); ap.add_argument("flags")
    ap.add_argument("--min-script", type=float, default=0.9)
    ap.add_argument("--pd-year", type=int, default=1973)
    ap.add_argument("--min-words", type=int, default=20)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    for f in os.listdir(a.out):
        if re.fullmatch(r"ws_\d+\.txt", f): os.remove(f"{a.out}/{f}")
    flags = {}
    if os.path.exists(a.flags):
        for l in open(a.flags, encoding="utf-8"):
            p = l.rstrip("\n").split("\t")
            if len(p) >= 2 and not l.startswith("#"): flags[norm(p[0])] = p[1]
    scans, death, redirect, works = {}, {}, {}, []
    levels = collections.Counter()
    for pid, title, ns, text, red in wikitext.dump_pages(a.dump):
        if ns == PAGE_NS:
            m = QUAL.search(text); lv = m.group(1) if m else "none"; levels[lv] += 1
            name = norm(title.split(":", 1)[1]); idx, _, num = name.rpartition("/")
            if num.isdigit(): scans[(idx, int(num))] = (lv, NOINC.sub("", text))
        elif ns == AUTHOR_NS:
            name = norm(title.split(":", 1)[1])
            m = REDIRECT.search(text)
            if red or m:
                if m: redirect[name] = norm(m.group(1).split(":", 1)[-1])
                continue
            m = DEATH.search(text); y = YEAR.findall(m.group(1)) if m else []
            death[name] = int(y[0]) if y else None
        elif ns == 0 and not red:
            works.append((pid, title, text))
    def death_year(name):
        name = redirect.get(name, name)
        return death.get(name, "no author page")
    # what the root page of a book says holds for its sub-pages
    root_info = {}
    for pid, title, text in works:
        if "/" not in title:
            root_info[norm(title)] = (bool(TRANS_TPL.search(text) or any("перакла" in c.lower() for c in CAT.findall(text))),
                                      bool(OFFICIAL.search(text)))
    tot = collections.Counter(); lost = collections.Counter()
    with open(f"{a.out}/clean_stats.tsv", "w", encoding="utf-8") as rep:
        rep.write("file\tstatus\tkind\tparas\twords\tverse_share\tfunction_word_share\tforeign_letter_share\t"
                  "words_dropped_script\twords_dropped_language\tscan_pages\tunproofread_pages\tlicence_basis\t"
                  "death_year\tyear\tauthor\ttranslator\tsection\troot\ttitle\n")
        for pid, title, text in works:
            fid = f"ws_{pid}"; root = norm(title.split("/")[0]); rt = root_info.get(root, (False, False))
            m = HDR.search(text)
            f = {k.strip().lower(): v.strip() for k, v in FIELD.findall(m.group(1))} if m else {}
            cats = [c.strip().lower() for c in CAT.findall(text)]
            authors = author_names(f.get("аўтар", "") or f.get("authors", ""))
            tr = plain(f.get("пераклад", "")); orig = plain(f.get("арыгінал", ""))
            yr = YEAR.findall(f.get("год", "") or f.get("дата", "")); year = int(yr[0]) if yr else None
            kind = "scan" if PAGES.search(text) else "typed"
            # ---- the text
            bad = npages = 0
            def expand(mm):
                nonlocal bad, npages
                at = {k.lower(): (x or y or z) for k, x, y, z in ATTR.findall(mm.group(1))}
                idx = norm(at.get("index", "")); out = []
                try: lo, hi = int(at.get("from", "0")), int(at.get("to", at.get("from", "0")))
                except ValueError: return ""
                for n in range(lo, hi + 1):
                    if (idx, n) not in scans: continue
                    lv, body = scans[(idx, n)]
                    if lv == "0": continue
                    npages += 1
                    if lv not in ("3", "4"): bad += 1; continue
                    if at.get("onlysection"): body = section(body, at["onlysection"], "only")
                    else:
                        if n == lo and at.get("fromsection"): body = section(body, at["fromsection"], "from")
                        if n == hi and at.get("tosection"): body = section(body, at["tosection"], "to")
                    out.append(body)
                return "\n\n" + " ".join(out) + "\n\n"
            body = PAGES.sub(expand, HDR.sub("", text, 1) if m else text)
            lines = [l for l in body.split("\n") if l.strip()]
            bullets = sum(nwords(l) for l in lines if l.lstrip().startswith(("*", "#")))
            paras = []
            for p in wikitext.strip(cut_sections(body), lost, title=title):
                p = "\n".join(x for x in (tidy(REFNUM.sub("", l)) for l in p.split("\n")) if x and not ONLY_MARKS.match(x))
                p = wikitext.tidy_brackets(p)
                if p: paras.append(p)
            script = [p for p in paras if is_script(p, a.min_script)]
            kept = [p for p in script if is_belarusian(p, a.min_script)]
            stext = "\n".join(script); ktext = "\n".join(kept)
            w_all, w_script, words = nwords("\n".join(paras)), nwords(stext), nwords(ktext)
            fshare, foreign = function_share(ktext), foreign_share(stext)
            verse = nwords("\n".join(p for p in kept if "\n" in p)) / words if words else 0.0
            # ---- licence
            dy = [death_year(x) for x in authors]
            if authors and all(x.lower() in BODIES for x in authors): basis = "official document"
            elif authors == ["народ"]: basis = "folk work, no author"
            elif OFFICIAL.search(text) or rt[1]: basis = "official document"
            elif not authors: basis = "no author, dated" if year and year <= a.pd_year else ""
            elif all(isinstance(y, int) and y <= a.pd_year for y in dy): basis = "author died by %d" % a.pd_year
            else: basis = ""
            # ---- decision
            if norm(title) in flags or root in flags: status = "dropped: " + flags.get(norm(title), flags.get(root))
            elif not m: status = "dropped: no header"
            elif "спісы рэдакцый" in cats or DISAMBIG.search(text): status = "dropped: list of editions or disambiguation"
            elif tr or orig or TRANS_TPL.search(text) or rt[0] or any("перакла" in c for c in cats): status = "dropped: translation"
            elif any(x.lower() in NOT_BELARUSIAN for x in authors): status = "dropped: translation (author did not write in Belarusian)"
            elif bad: status = "dropped: scan pages not proofread"
            elif not basis:
                if not authors: status = "dropped: no author and no date up to %d" % a.pd_year
                elif any(isinstance(y, int) and y > a.pd_year for y in dy): status = "dropped: author died after %d" % a.pd_year
                else: status = "dropped: author's death year unknown"
            elif w_script >= a.min_words and foreign > 0.15: status = "dropped: not Belarusian (letters)"
            elif w_all and bullets >= 0.5 * w_all and kind == "typed": status = "dropped: contents list"
            elif words < a.min_words: status = f"dropped: under {a.min_words} Belarusian words"
            else:
                status = "kept"
                head = [tidy(title.split("/")[-1])] if is_belarusian(tidy(title.split("/")[-1]), a.min_script) else []
                if head and kept and kept[0].strip(" .").lower() == head[0].strip(" .").lower(): head = []
                open(f"{a.out}/{fid}.txt", "w", encoding="utf-8").write("\n\n".join(head + kept) + "\n")
            tot[status] += 1; tot["words " + status] += words
            if status == "kept":
                tot["kept, " + kind] += 1; tot["words kept, " + kind] += words
                tot["words kept, basis: " + basis] += words
                tot["kept works: words dropped by the script rule"] += w_all - w_script
                tot["kept works: words dropped by the language rule"] += w_script - words
            rep.write(f"{fid}\t{status}\t{kind}\t{len(kept)}\t{words}\t{verse:.2f}\t{fshare:.3f}\t{foreign:.3f}\t"
                      f"{w_all - w_script}\t{w_script - words}\t{npages}\t{bad}\t{basis}\t"
                      f"{';'.join(str(y) for y in dy)}\t{year or ''}\t{'; '.join(authors)}\t{tr or orig}\t"
                      f"{plain(f.get('секцыя', '') or f.get('сэкцыя', ''))}\t{root}\t{title}\n")
    with open(f"{a.out}/dropped_templates.tsv", "w", encoding="utf-8") as o:
        for k, v in lost.most_common(): o.write(f"{v}\t{k}\n")
    print("scan page quality levels:", dict(levels)); print("author pages:", len(death), "with a death year:", sum(1 for v in death.values() if v))
    for k, v in sorted(tot.items()): print(k, v)
    print("Belarusian words inside dropped templates:", sum(lost.values()), lost.most_common(30))

if __name__ == "__main__":
    main()
