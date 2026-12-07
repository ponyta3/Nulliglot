"""Clean the Georgian text of Geostat (www.geostat.ge/ka), as saved by download_geostat.py.

    python clean_geostat.py <raw_dir> <out_dir> [--interim data/interim/geostat] [--min-words 40] [--force]

<raw_dir> is data/raw. One plain text file per kept document in <out_dir>: the title, then the
paragraphs, separated by one blank line. Rules only: no OCR, no language model of any kind.
PDF files are read with extract_journals.read_pdf (text layer only; its `convert` and `is_soup`
handle the old AcadNusx-family fonts and fonts with a broken character table); the lines it
returns are kept in <interim>/<id>.json.gz so that a rerun does not read the PDF again.

Documents (kind):
  news page          the text of a news page (/ka/single-news/<id>) when it has 40 Georgian
                     words or more under the headline;
  news release pdf   each PDF attached to a news page whose own text is only a teaser;
  methodology page   text written on a methodology category page itself;
  methodology file   a PDF or HTML file linked from a methodology category page;
  publication        a PDF of the publications section (/ka/archive).

Documents left out, in this order (each counted once, under the first that applies):
  - questionnaires and classification lists: every file of the methodology categories
    "კითხვარები" (555) and "კლასიფიკაციები" (125), by section;
  - translated or third-party documents (methodology and publications only; the news and the
    statistical releases are Geostat's own text), by rule:
      T1  the title on the site or the file name names an international or foreign body or a
          donor programme (Eurostat, UN, IMF, ILO, OECD, World Bank, FAO, UNICEF, EU, Tacis ...);
      T2  the title on the site calls the document a manual/handbook, recommendations, a
          glossary, a resolution, a classification, a convention, a code or a standard (these
          are the forms in which international documents are translated);
      T3  the first three pages speak of a translation ("თარგმან", "თარგმნ", "ნათარგმნ") or carry
          a copyright line ("©", "ყველა უფლება დაცულია", "all rights reserved") that does not
          name Geostat;
    a file that T1 or T2 marks is not read (and since the first run not fetched);
  - a PDF that cannot be opened, or has no text layer (fewer than 100 characters per page);
  - a PDF with a broken character table (more than 2% of its characters unreadable), or old-font
    text that `convert` does not turn into Georgian cleanly (more than 0.5% unknown letters);
  - a document that is not Georgian (fewer than half of its words in Georgian script);
  - questionnaires outside that category: the title or file name says "კითხვარი", or the first
    pages carry a form number ("კითხვარი N ...");
  - a document left with fewer than --min-words Georgian words;
  - a methodology file of which less than 30% of the words are left (forms, tables, lists);
  - an exact duplicate of a document already kept (the same text, spaces aside; a text that
    differs in a single digit is not a duplicate).

Removed inside a document (prose only):
  - PDF: text inside ruled tables (found from the ruled lines only: the layout model that
    PyMuPDF's find_tables would otherwise use is switched off, see `extract`); lines in the top
    20% or bottom 12% of a page that occur on two or more pages (headers, footers), page numbers;
    contents lines and form fields (dot leaders); rows whose parts stand apart on one baseline
    (table rows, figure labels); footnotes; lines set more than 1.5 points smaller than the
    body text (notes under tables and figures); a paragraph with a hyphen at a line end when
    neither the hyphenated nor the joined word occurs inside a line of the Geostat texts;
  - HTML: tables, scripts, navigation;
  - captions of figures and tables, "source:" and "note:" lines, contact lines (e-mail, web
    address, telephone);
  - PDF: a paragraph in which the unit "მ" stands alone before a word (the PDF reader takes
    raised digits out as footnote marks, so "მ³" comes out as "მ");
  - paragraphs with U+FFFD or unreadable font text; paragraphs that are not Georgian
    (textutil.is_georgian, 90% of the words);
  - every paragraph that is not a sentence (does not end in . ! ? …), except a short heading
    (10 words at most, no digits, brackets or % sign) that stands directly above a kept
    sentence paragraph (in a PDF: bold or larger than that paragraph);
  - a sentence paragraph that follows a list item ending in ";" or ",", or (PDF) a paragraph of
    the same type that was left open (no sentence end, last line full) with no finished
    paragraph in between: it is the end of a list or of a paragraph cut by a figure or a page;
  - a paragraph that occurs twice in one document.
Paragraphs that repeat between documents are NOT removed; SUMMARY.tsv gives the measure (share
of words in paragraphs that occur in 3 or more kept documents after digits are replaced by 0).

Writes <out_dir>/<id>.txt, clean_stats.tsv (one line per document) and SUMMARY.tsv. The output
depends only on the saved files: two runs give identical files.
"""
import argparse, collections, glob, gzip, hashlib, html, json, os, re, subprocess, sys, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from textutil import KA, KAW, OTHERW, is_georgian, nwords, tidy, html_paragraphs
from download_geostat import region, media_links, news_teaser_words, methodology_files, page_title, title_rule, SECTION_OUT

MASK = re.compile(r"\d+")
SENT_END = re.compile(r"[.!?…][)\]\"“”»'’]*$")
CAPTION = re.compile(r"^(?:დიაგრამა|გრაფიკი|ცხრილი|სქემა|ნახაზი|სურათი|რუკა|ჩანართი|ილუსტრაცია)\s*(?:№|N|#)?\s*[\dIVX]+")
SOURCE = re.compile(r"^\W*(?:წყარო|წყაროები|შენიშვნა|შენიშვნები)\s*[:\-–]|^\s*[*†‡]")
CONTACT = re.compile(r"@|www\.|https?:|\.ge\b|ტელ\s*[.:]|ტელეფონი|ფაქსი|ელ\.?\s*-?\s*ფოსტა|საკონტაქტო პირი", re.I)
LEADER = re.compile(r"(?:\.\s?){4,}|…{2,}|_{4,}")
MODERN_LETTER = re.compile("[ა-ჰ]")
BULLET = re.compile(r"^[►•▪■●○◦‣➢➤✓✔⦁∙·\ue000-\uf8ff]\s*")
BULLET_IN = re.compile(r"[►•▪■●○◦‣➢➤✓✔⦁∙\ue000-\uf8ff]")
UNFINISHED = re.compile(r"[;,]$|[^\W_]$|[)\]“”\"]$")
LOST_EXPONENT = re.compile(r"(?<![ა-ჰ.\-])მ(?=\s+[ა-ჰ(])")       # read_pdf takes raised digits out as footnote marks
QUESTIONNAIRE = re.compile(r"კითხვარი(?![ა-ჰ])")
FORM_NO = re.compile(r"კითხვარი\s*(?:N|№|#)\s*\d")
RIGHTS = re.compile(r"©|ყველა უფლება დაცულია|all rights reserved", re.I)
OWN = re.compile(r"სტატისტიკის ეროვნული სამსახური|საქსტატ|geostat", re.I)
MONTHS = "იანვარი თებერვალი მარტი აპრილი მაისი ივნისი ივლისი აგვისტო სექტემბერი ოქტომბერი ნოემბერი დეკემბერი".split()
T3 = re.compile(r"თარგმან|თარგმნ|ნათარგმნ")
KINDS = ["news page", "news release pdf", "methodology page", "methodology file", "publication"]

def text_of(markup):
    return tidy(html.unescape(re.sub(r"<[^>]+>", " ", markup)))

def words_other(s):
    return len(OTHERW.findall(s))

# ---------------------------------------------------------------- PDF: lines to paragraphs

def extract(path, cache):
    """Read one PDF and write its lines to `cache` (run in a process of its own, see load_pdf).
    PyMuPDF's find_tables, which extract_journals.read_pdf calls, by default asks the layout
    model of the pymupdf_layout package (a neural network) where the tables are, when that
    package is installed. That is switched off here: tables are found from the ruled lines of
    the page only. The run fails if the model's modules were loaded all the same."""
    import pymupdf
    pymupdf._layout_enabled = False
    import extract_journals
    try:
        d = extract_journals.read_pdf(path)
    except Exception as e:
        d = {"pages": [], "legacy": {}, "legacy_unknown": 0, "soup_chars": 0, "chars": 0, "error": type(e).__name__}
    if any(m == "onnxruntime" or m.startswith("pymupdf.layout") for m in sys.modules): sys.exit(7)
    d.pop("fonts", None)
    with open(cache + ".part", "wb") as raw, gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0) as o:
        o.write(json.dumps(d, ensure_ascii=False, sort_keys=True).encode("utf-8"))
    os.replace(cache + ".part", cache)

def load_pdf(path, cache, force):
    """The lines of a PDF (extract_journals.read_pdf), from the cache when it is there. The PDF
    is read in a process of its own, with a time limit of 15 minutes: a file that makes the PDF
    library crash or hang is recorded as an error and does not stop the run."""
    if not os.path.exists(cache) or force:
        try:
            r = subprocess.run([sys.executable, os.path.abspath(__file__), "--extract", path, cache], timeout=900,
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode
            err = "" if r == 0 else "a layout model was loaded; file not read" if r == 7 else "the PDF library crashed"
        except subprocess.TimeoutExpired:
            err = "the PDF library did not finish in 15 minutes"
        if err:
            with open(cache, "wb") as raw, gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0) as o:
                o.write(json.dumps({"pages": [], "legacy": {}, "legacy_unknown": 0, "soup_chars": 0, "chars": 0, "error": err}).encode("utf-8"))
    return json.load(gzip.open(cache, "rt", encoding="utf-8"))

def pdf_paragraphs(d):
    """Paragraphs of a PDF as dicts (text, size, bold, why, bad, full) in the order of the file,
    and the body type size. `why` is set when the layout already says that the paragraph is not
    prose. A line continues the paragraph above it when it has the same type size and weight,
    follows at the line distance usual for that size in the document, is aligned with it (same
    left edge, a first-line indent allowed; or the same centre), and its first word would not
    have fitted at the end of the line above (a line that ends early ends a paragraph). A hyphen
    at the end of a line is marked with U+0001 for `resolve_hyphens`."""
    pages = d["pages"]
    sizes, edge, pitch = collections.Counter(), collections.Counter(), collections.defaultdict(collections.Counter)
    for p in pages:
        seen, prev = set(), None
        for l in p["lines"]:
            x0, y0, x1, y1, size, flag, text = l
            if nwords(text) >= 8 and len(KA.findall(text)) >= 0.8 * len(text.replace(" ", "")) and not any(a <= (x0 + x1) / 2 <= c and b <= (y0 + y1) / 2 <= e for a, b, c, e in p["tables"]):
                sizes[round(size)] += len(text)                         # the type size of the running text
            if y1 < 0.2 * p["h"] or y0 > 0.88 * p["h"]: seen.add(MASK.sub("0", tidy(text)))
            if prev and abs(size - prev[4]) <= 0.6 and 0.8 * size <= y0 - prev[1] <= 3 * size and abs(x0 - prev[0]) <= 4 * size:
                pitch[round(size)][round((y0 - prev[1]) * 2) / 2] += 1
            prev = l
        edge.update(seen)
    # the largest size that sets 30% or more of the long lines of words (notes are often long too)
    body = float(max([k for k, v in sizes.items() if v >= 0.3 * sum(sizes.values())] or [10]))
    def usual(size):
        c = pitch.get(round(size))
        return min(c.most_common(1)[0][0], 2.2 * size) if c and sum(c.values()) >= 3 else 1.3 * size
    out = []                                             # paragraphs of the document
    pending = None                                       # a paragraph that runs on to the next page
    EDGE = ("header or footer", "page number or number line", "footnote")
    for p in pages:
        paras, cur, prev = [], None, None
        right = max([l[2] for l in p["lines"] if abs(l[4] - body) <= 0.6] or [p["w"]])
        rows = []                                        # the parts of one baseline are one line
        for x0, y0, x1, y1, size, flag, text in p["lines"]:
            if not tidy(text): continue
            r = rows[-1] if rows else None
            if r and (abs(y0 - r[1]) < 0.3 * size or abs(y1 - r[3]) < 0.3 * size) and x0 >= r[2] - 0.5 * size:
                r[7] = r[7] or x0 - r[2] > 2 * size                     # parts standing apart: a table row, labels
                r[2] = x1; r[5] |= flag & 8; r[6] += " " + text
            else: rows.append([x0, y0, x1, y1, size, flag, text, False])
        for x0, y0, x1, y1, size, flag, text, apart in rows:
            t = tidy(text)
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            why = None
            if any(a <= cx <= c and b <= cy <= e for a, b, c, e in p["tables"]): why = "text inside a ruled table"
            elif LEADER.search(t): why = "contents line or form field"
            elif re.fullmatch(r"[\d\s\-–—|/.]+", t): why = "page number or number line"
            elif (y1 < 0.2 * p["h"] or y0 > 0.88 * p["h"]) and edge[MASK.sub("0", t)] >= 2: why = "header or footer"
            elif flag & 1: why = "footnote"
            elif cur is not None and cur["why"] == "footnote" and abs(size - prev["size"]) <= 0.6 and 0 < y0 - prev["y0"] <= 1.6 * usual(size):
                why = "footnote"                                         # the next lines of a footnote
            elif size < body - 1.5: why = "small print (note under a table or figure)"
            line = {"x0": x0, "y0": y0, "x1": x1, "size": size, "bold": bool(flag & 2), "bad": bool(flag & 8), "t": text, "why": why}
            if why is None and apart: why = "table row or figure label"
            new = cur is None or why != cur["why"] or abs(size - prev["size"]) > 0.6 or line["bold"] != prev["bold"]
            if not new:
                dy = y0 - prev["y0"]
                left = abs(x0 - prev["x0"]) <= (4 * size if len(cur["lines"]) == 1 else size)
                centred = abs((x0 + x1) - (prev["x0"] + prev["x1"])) / 2 <= size
                word = t.split(" ")[0]
                fits = prev["x1"] + 0.25 * size + (x1 - x0) * len(word) / max(len(t), 1) < max(cur["x1"], x1) - 0.5 * size
                new = not (0 < dy <= 1.3 * usual(size)) or not (left or centred) or (left and fits)
            if new:
                cur = {"lines": [line], "why": why, "x1": x1, "size": size, "bold": line["bold"]}
                paras.append(cur)
            else:
                cur["lines"].append(line); cur["x1"] = max(cur["x1"], x1)
            prev = line
        recs = []
        for q in paras:
            parts = []
            for l in q["lines"]:
                t = l["t"].replace("\u00a0", " ").strip()
                if parts and parts[-1].endswith("\u00ad"): parts[-1] = parts[-1][:-1] + t          # a word broken at the line end
                elif parts and len(parts[-1]) > 1 and parts[-1][-1] in "-‐" and MODERN_LETTER.match(parts[-1][-2]) and MODERN_LETTER.match(t[:1] or " "):
                    parts[-1] = parts[-1][:-1] + "-\x01" + t                                      # decided by resolve_hyphens
                else: parts.append(t)
            rec = {"text": tidy(" ".join(parts)), "size": q["size"], "bold": q["bold"], "why": q["why"],
                   "bad": any(l["bad"] for l in q["lines"]), "full": q["lines"][-1]["x1"] >= right - 3 * q["size"],
                   "x0": min(l["x0"] for l in q["lines"]), "x1": q["x1"], "lines": len(q["lines"])}
            rec["body"] = rec["why"] is None and not rec["bold"]
            # a paragraph is open when it has no sentence end and its last line is full: it was cut
            rec["open"] = rec["body"] and rec["full"] and nwords(rec["text"]) >= 6 and not re.search(r"[.!?…:;][)\]\"“”»'’]*$", rec["text"])
            recs.append(rec)
        # a paragraph cut by the end of a page is joined with the first paragraph of the next page, when
        # it has two lines or more, nothing but headers, footers, page numbers and footnotes stands
        # between them and both have the same type size and the same left and right edge; in every
        # other case it stays open and `prose` drops what follows
        inner = [r for r in recs if r["why"] not in EDGE]
        nxt = inner[0] if inner else None
        if pending is not None and nxt and nxt["body"] and pending["lines"] >= 2 and abs(nxt["size"] - pending["size"]) <= 0.6 \
                and abs(nxt["x0"] - pending["x0"]) <= body and nxt["x1"] <= pending["x1"] + body \
                and (nxt["lines"] == 1 or nxt["x1"] >= pending["x1"] - 1.5 * body):
            pending["text"] = tidy(pending["text"] + " " + nxt["text"]); pending["bad"] = pending["bad"] or nxt["bad"]
            pending["full"] = nxt["full"]; pending["open"] = nxt["open"]; pending["lines"] += nxt["lines"]
            recs.remove(nxt); inner = [pending] + inner[1:]
        out.extend(recs)
        pending = inner[-1] if inner and inner[-1]["open"] else None
    return out, body

def resolve_hyphens(p, vocab, compounds):
    """A hyphen that stood at the end of a line (marked U+0001): it stays when the hyphenated
    word occurs inside a line somewhere in the Geostat texts, it goes when the word without it
    does, and otherwise the paragraph is not used (returns None)."""
    bad = False
    def fix(m):
        nonlocal bad
        a, b = m.group(1), m.group(2)
        if f"{a}-{b}" in compounds: return f"{a}-{b}"
        if vocab[a + b]: return a + b
        bad = True; return m.group(0)
    p = re.sub(r"([ა-ჰ]+)-\x01([ა-ჰ]+)", fix, p)
    return None if bad or "\x01" in p else p

# ---------------------------------------------------------------- paragraph filter

def prose(paras, pdf, body=None):
    """Kept paragraphs and the Georgian words removed by reason. `paras` are dicts with text
    (and for a PDF size, bold, why, bad). A bullet sign at the start of a paragraph is taken off."""
    cut = collections.Counter(); verdict = []
    NOT = "not a sentence (label, list item, table row)"
    for q in paras:
        q["text"] = p = BULLET.sub("", q["text"]); w = nwords(p)
        if q.get("why"): v = q["why"]
        elif "\ufffd" in p or q.get("bad"): v = "unreadable font text (U+FFFD)"
        elif CAPTION.match(p): v = "caption of a figure or table"
        elif SOURCE.match(p): v = "source or note line"
        elif len(p) < 400 and CONTACT.search(p): v = "contact line or web address"
        elif not is_georgian(p.replace("\x01", "")): v = "not georgian"
        elif BULLET_IN.search(p): v = NOT                                   # list items run together
        elif pdf and LOST_EXPONENT.search(p): v = "unit that lost its raised digit (მ for მ³)"
        elif SENT_END.search(p): v = "keep" if w >= 5 else "fragment (under 5 words)"
        elif 1 <= w <= 10 and not re.search(r"[,;:]$|[\d()%]", p): v = "heading?"
        else: v = NOT
        verdict.append(v)
    kept, had = [], set()
    for k, (q, v) in enumerate(zip(paras, verdict)):
        if v == "heading?":
            nxt = paras[k + 1] if k + 1 < len(paras) else None
            v = "keep" if nxt and verdict[k + 1] == "keep" and SENT_END.search(nxt["text"]) and (not pdf or (q["bold"] and not nxt["bold"]) or q["size"] > nxt["size"] + 0.5) else NOT
            verdict[k] = "heading" if v == "keep" else v
        elif v == "keep" and not pdf and k and verdict[k - 1] == NOT:
            b = paras[k - 1]
            if (nwords(b["text"]) >= 6 or b["text"][-1:] in ";,") and UNFINISHED.search(b["text"]): v = "follows an unfinished paragraph or list"
        elif v == "keep" and pdf:                        # look back to the last finished paragraph of the same type
            nearest = True
            for i in range(k - 1, max(-1, k - 400), -1):
                b = paras[i]
                if not b["body"] or abs(b["size"] - q["size"]) > 0.6: continue
                if SENT_END.search(b["text"]): break
                if b.get("open") or (nearest and b["text"][-1:] in ";,"):
                    v = "follows an unfinished paragraph or list"; break
                nearest = False
        if v == "keep":
            key = "".join(KAW.findall(q["text"]))
            if key in had: v = "paragraph repeated in the document"
            else: had.add(key); kept.append(q["text"]); continue
        cut[v] += nwords(q["text"])
    return kept, cut

# ---------------------------------------------------------------- the documents of the site

def open_page(root, fid):
    p = f"{root}/pages/{fid}.html.gz"
    return gzip.open(p, "rt", encoding="utf-8", errors="replace").read() if os.path.exists(p) else None

def page_date(seg):
    m = re.search(r"(\d{1,2})\s+(%s)\s+((?:19|20)\d\d)" % "|".join(MONTHS), seg)
    return m.group(3) if m else ""

def file_path(root, mid, url):
    ext = os.path.splitext(urllib.parse.urlparse(url).path)[1].lower()
    p = f"{root}/files/file_{mid}{ext}"
    return p if os.path.exists(p) else None

def candidates(root, man):
    """Every document that has a saved page or file, and every file that the downloader left
    out by rule (`skipped`): dicts with id, url, kind, title, year, and either `paras_html`
    (list of paragraph texts), `path` (a saved PDF or HTML file) or `skipped` (the rule)."""
    docs, used = [], set()
    def linked(mid, u, kind, title, year, parent, **more):
        path = file_path(root, mid, u); st = man.get(f"file_{mid}", ("", ""))[1]
        if mid in used or not (path or st.startswith("skipped: ")): return
        used.add(mid)
        d = {"id": f"file_{mid}", "url": u, "kind": kind, "title": title, "year": year, "parent": parent, **more}
        if path: d["path"] = path
        else: d["skipped"] = st[len("skipped: "):]
        docs.append(d)
    def num(f): return int(re.search(r"_(\d+)\.html\.gz$", f).group(1))
    for f in sorted(glob.glob(f"{root}/pages/news_[0-9]*.html.gz"), key=num):
        nid = str(num(f)); markup = open_page(root, f"news_{nid}"); seg = region(markup)
        m = re.search(r"class='news-items-text'>(.*?)(?:<div class='news-items-price|<div class='social-static-icons|$)", seg, re.S)
        inner = m.group(1) if m else ""
        t = re.search(r"<h3>(.*?)</h3>", inner, re.S); title = text_of(t.group(1)) if t else ""
        dm = re.search(r"<p id='date'>(.*?)</p>", inner, re.S); year = page_date(dm.group(1)) if dm else ""
        inner = re.sub(r"<h3>.*?</h3>|<p id='date'>.*?</p>", "", inner, flags=re.S)
        paras = html_paragraphs(inner, skip_tables=True)
        url = f"https://www.geostat.ge/ka/single-news/{nid}"
        if news_teaser_words(markup) >= 40:                  # the downloader's test: the attachments were not fetched
            docs.append({"id": f"news_{nid}", "url": url, "kind": "news page", "title": title, "year": year, "paras_html": paras})
            continue
        pdfs = [(mid, u) for mid, u in media_links(seg) if urllib.parse.urlparse(u).path.lower().endswith(".pdf")][:4]
        got = 0
        for mid, u in pdfs:
            path = file_path(root, mid, u)
            if path and mid not in used:
                used.add(mid); got += 1
                docs.append({"id": f"file_{mid}", "url": u, "kind": "news release pdf", "title": title, "year": year, "path": path, "parent": f"news_{nid}"})
        if not got:
            docs.append({"id": f"news_{nid}", "url": url, "kind": "news page", "title": title, "year": year, "paras_html": paras,
                         "teaser": "teaser with %d PDF attachment(s), none saved" % len(pdfs) if pdfs else "teaser without a PDF"})
    for f in sorted(glob.glob(f"{root}/pages/meth_cat_*.html.gz"), key=num):
        cid = str(num(f)); seg = region(open_page(root, f"meth_cat_{cid}"))
        ctitle = page_title(seg)
        url = f"https://www.geostat.ge/ka/modules/categories/{cid}"
        m = re.search(r"class='value-databases-table'>(.*?)<div class=\"archive-items", seg, re.S)
        paras = html_paragraphs(m.group(1), skip_tables=True) if m else []
        docs.append({"id": f"meth_cat_{cid}", "url": url, "kind": "methodology page", "title": ctitle, "year": "", "paras_html": paras, "section": cid})
        for mid, u, title in methodology_files(seg):
            y = re.findall(r"(?:19|20)\d\d", title)
            linked(mid, u, "methodology file", title, y[-1] if y else "", f"meth_cat_{cid}", section=cid)
    for f in sorted(glob.glob(f"{root}/pages/pub_item_*.html.gz"), key=num):
        pid = str(num(f)); seg = region(open_page(root, f"pub_item_{pid}"))
        title = page_title(seg); year = page_date(seg)
        for mid, u in media_links(seg): linked(mid, u, "publication", title, year, f"pub_item_{pid}")
    return docs

def translated(d, head):
    """The rule that marks a methodology file or a publication as translated or third-party."""
    why = title_rule(d["title"], d["url"])
    if not why and T3.search(head): why = "T3 translation named on the first pages"
    if not why and any(not OWN.search(head[max(0, m.start() - 100):m.end() + 100]) for m in RIGHTS.finditer(head)):
        why = "T3 copyright line of another body on the first pages"
    return "translated or third-party: " + why if why else None

def questionnaire(d, head):
    name = urllib.parse.unquote(os.path.basename(urllib.parse.urlparse(d["url"]).path))
    if QUESTIONNAIRE.search(d["title"]) or QUESTIONNAIRE.search(name): return "questionnaire (title or file name)"
    if FORM_NO.search(head): return "questionnaire (form number on the first pages)"
    return None

def process(d, interim, force):
    """Sets status ("read" or "excluded: ..."), paras, raw (Georgian words of the source text),
    cut. `finish` decides the documents that were read."""
    d["cut"] = collections.Counter(); d["paras"] = []; d["raw"] = 0
    section = d.get("section")
    if d["kind"] == "methodology file" and section in SECTION_OUT:
        d["status"] = "excluded: " + SECTION_OUT[section]; return
    if "skipped" in d:
        d["status"] = "excluded: " + ("translated or third-party: " if d["skipped"].startswith("T") else "") + d["skipped"] + " (not fetched)"; return
    if d["kind"] in ("methodology file", "publication") and title_rule(d["title"], d["url"]):      # decided by the title: the file is not read
        d["status"] = "excluded: " + translated(d, ""); return
    pdf = False
    if "paras_html" in d:
        paras = [{"text": p} for p in d["paras_html"]]; head = ""
    elif d["path"].endswith(".pdf"):
        pdf = True
        x = load_pdf(d["path"], f"{interim}/{d['id']}.json.gz", force)
        n = len(x["pages"])
        d["raw"] = sum(nwords(l[6]) for p in x["pages"] for l in p["lines"])
        other = sum(words_other(l[6]) for p in x["pages"] for l in p["lines"])
        head = " ".join(l[6] for p in x["pages"][:3] for l in p["lines"])
        if x.get("error"): d["status"] = "excluded: PDF cannot be opened (%s)" % x["error"]; return
        if x["chars"] < 100 * max(n, 1): d["status"] = "excluded: PDF without a text layer (no OCR used)"; return
    else:
        markup = open(d["path"], encoding="utf-8", errors="replace").read()
        b = re.search(r"<body\b.*", markup, re.S)
        paras = [{"text": p} for p in html_paragraphs(b.group(0) if b else markup, skip_classes=("sourceCode", "MathJax", "math", "toc", "TOC"), skip_tables=True)]
        head = " ".join(q["text"] for q in paras[:40])
    if not pdf:
        d["raw"] = nwords(" ".join(q["text"] for q in paras)); other = words_other(" ".join(q["text"] for q in paras))
    if d["kind"] in ("methodology file", "publication"):
        why = translated(d, head) or questionnaire(d, head)
        if why: d["status"] = "excluded: " + why; return
    if pdf:
        legacy = sum(x["legacy"].values())
        if x["soup_chars"] > 0.02 * x["chars"]: d["status"] = "excluded: PDF with a broken character table"; return
        if legacy and x["legacy_unknown"] > 0.005 * legacy: d["status"] = "excluded: old-font text not converted cleanly"; return
        if d["raw"] < 0.5 * (d["raw"] + other): d["status"] = "excluded: not Georgian (under half of the words in Georgian script)"; return
        paras, body = pdf_paragraphs(x)
        kept, cut = prose(paras, True, body)
    else:
        if d["raw"] and d["raw"] < 0.5 * (d["raw"] + other): d["status"] = "excluded: not Georgian (under half of the words in Georgian script)"; return
        kept, cut = prose(paras, False)
    d["paras"], d["cut"] = kept, cut
    d["status"] = "read"

def finish(d, vocab, compounds, min_words):
    kept = []
    for p in d["paras"]:
        q = resolve_hyphens(p, vocab, compounds) if "\x01" in p else p
        if q is None: d["cut"]["hyphen at a line end that cannot be resolved"] += nwords(p)
        else: kept.append(q)
    d["paras"] = kept
    d["words"] = nwords("\n".join(kept))
    if d["words"] < min_words:
        d["status"] = "excluded: under %d Georgian words%s" % (min_words, " (%s)" % d["teaser"] if d.get("teaser") else "")
    elif d["kind"] == "methodology file" and d["words"] < 0.3 * d["raw"]:
        d["status"] = "excluded: mostly forms, tables or lists (under 30% of the words are prose)"
    else: d["status"] = "kept"

def order(d):
    return (KINDS.index(d["kind"]), int(d["id"].rsplit("_", 1)[1]))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("raw"); ap.add_argument("out"); ap.add_argument("--interim")
    ap.add_argument("--min-words", type=int, default=40); ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    root = f"{a.raw}/geostat"
    interim = a.interim or os.path.join(os.path.dirname(os.path.abspath(a.raw)), "interim", "geostat")
    os.makedirs(a.out, exist_ok=True); os.makedirs(interim, exist_ok=True)
    for f in glob.glob(f"{a.out}/*.txt"): os.remove(f)          # a rerun leaves no file of an earlier run
    man = {}
    if os.path.exists(f"{root}/manifest.tsv"):
        for l in open(f"{root}/manifest.tsv", encoding="utf-8"):
            p = l.rstrip("\n").split("\t")
            if len(p) >= 4 and p[0] != "id": man[p[0]] = (p[2], p[3])
    docs = sorted(candidates(root, man), key=order)
    for k, d in enumerate(docs):
        process(d, interim, a.force)
        if (k + 1) % 500 == 0: print(f"{k + 1} of {len(docs)} documents read", flush=True)
    vocab, compounds = collections.Counter(), set()             # of the text inside lines, for the hyphens at line ends
    for d in docs:
        for p in d["paras"]:
            q = re.sub(r"\S*\x01\S*", " ", p)
            vocab.update(KAW.findall(q)); compounds.update(re.findall(r"[ა-ჰ]+-[ა-ჰ]+", q))
    for d in docs:
        if d["status"] == "read": finish(d, vocab, compounds, a.min_words)
    seen = {}
    for d in docs:
        if d["status"] != "kept": continue
        head = [d["title"]] if d["title"] and is_georgian(d["title"]) and not (d["paras"] and "".join(KAW.findall(d["paras"][0])) == "".join(KAW.findall(d["title"]))) else []
        d["out"] = head + d["paras"]
        h = hashlib.sha1(re.sub(r"\s+", "", " ".join(d["paras"])).encode()).hexdigest()       # letters, digits and signs
        if h in seen: d["status"] = "excluded: exact duplicate of " + seen[h]
        else: seen[h] = d["id"]
    kept = [d for d in docs if d["status"] == "kept"]
    # repetition between documents: paragraphs (digits as 0) by the number of documents that hold them
    df = collections.Counter(); whole = collections.Counter()
    for d in kept:
        df.update({MASK.sub("0", p) for p in d["paras"]}); whole[MASK.sub("0", "\n".join(d["paras"]))] += 1
    tot = collections.Counter(); cuts = collections.Counter(); years = collections.Counter(); rep = collections.Counter()
    with open(f"{a.out}/clean_stats.tsv", "w", encoding="utf-8") as o:
        o.write("id\turl\tkind\tyear\tstatus\tparagraphs\twords\treason\tsource_words\trepeated_words\tparent\ttitle\n")
        for d in docs:
            st = d["status"]; r = 0
            if st == "kept":
                open(f"{a.out}/{d['id']}.txt", "w", encoding="utf-8").write("\n\n".join(d["out"]) + "\n")
                r = sum(nwords(p) for p in d["paras"] if df[MASK.sub("0", p)] >= 3)
                tot[("kept", d["kind"])] += 1; tot[("kept", d["kind"], "w")] += d["words"]
                years[(d["year"] or "unknown", "n")] += 1; years[(d["year"] or "unknown", "w")] += d["words"]
                rep[d["kind"]] += r
                if whole[MASK.sub("0", "\n".join(d["paras"]))] > 1: rep[("same", d["kind"])] += 1; rep[("same", d["kind"], "w")] += d["words"]
                for k, v in d["cut"].items(): cuts[(d["kind"], k)] += v
            else:
                reason = re.sub(r" of \S+$", "", st.replace("excluded: ", ""))
                tot[("out", d["kind"], reason)] += 1; tot[("out", d["kind"], reason, "w")] += d["raw"]
            o.write("\t".join([d["id"], d["url"], d["kind"], d["year"], "kept" if st == "kept" else "excluded", str(len(d["paras"]) if st == "kept" else 0),
                               str(d["words"] if st == "kept" else 0), "" if st == "kept" else st.replace("excluded: ", ""), str(d["raw"]), str(r),
                               d.get("parent", ""), d["title"].replace("\t", " ")]) + "\n")
    fetched = collections.Counter(man.values())
    with open(f"{a.out}/SUMMARY.tsv", "w", encoding="utf-8") as o:
        o.write("part\titem\tdocuments\tgeorgian_words\n")
        for (kind, status), n in sorted(fetched.items()): o.write(f"download manifest\t{kind}: {'saved' if status == '200' else status}\t{n}\t\n")
        for k in KINDS: o.write(f"kept\t{k}\t{tot[('kept', k)]}\t{tot[('kept', k, 'w')]}\n")
        allw = sum(tot[("kept", k, "w")] for k in KINDS)
        o.write(f"kept\tall kinds\t{len(kept)}\t{allw}\n")
        for key in sorted(k for k in tot if k[0] == "out" and len(k) == 3):
            o.write(f"excluded document (Georgian words of the source text)\t{key[1]}: {key[2]}\t{tot[key]}\t{tot[key + ('w',)]}\n")
        reasons = collections.Counter()
        for (kind, why), v in cuts.items(): reasons[why] += v
        for why, v in sorted(reasons.items()): o.write(f"removed inside kept documents\t{why}\t\t{v}\n")
        for (kind, why), v in sorted(cuts.items(), key=lambda x: (KINDS.index(x[0][0]), x[0][1])): o.write(f"removed inside kept documents, by kind\t{kind}: {why}\t\t{v}\n")
        for k in KINDS:
            w = tot[("kept", k, "w")]
            o.write(f"repetition: words in paragraphs found in 3 or more documents (digits as 0)\t{k}\t\t{rep[k]}\n")
            o.write(f"repetition: share of the kept words\t{k}\t\t{rep[k] / w if w else 0:.4f}\n")
        r = sum(rep[k] for k in KINDS)
        o.write(f"repetition: words in paragraphs found in 3 or more documents (digits as 0)\tall kinds\t\t{r}\n")
        o.write(f"repetition: share of the kept words\tall kinds\t\t{r / allw if allw else 0:.4f}\n")
        for k in KINDS: o.write(f"repetition: documents equal to another kept document but for digits\t{k}\t{rep[('same', k)]}\t{rep[('same', k, 'w')]}\n")
        for y in sorted({k[0] for k in years}): o.write(f"kept, year {y}\tall kinds\t{years[(y, 'n')]}\t{years[(y, 'w')]}\n")
    print(open(f"{a.out}/SUMMARY.tsv", encoding="utf-8").read())

if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "--extract": extract(sys.argv[2], sys.argv[3])
    else: main()
