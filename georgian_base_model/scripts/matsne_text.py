"""Turn the text of one matsne.gov.ge document, as stored in the crawl, back into paragraphs.

The crawl (mewmeters/georgian-web-raw) stored the document part of each page as one string in
which EVERY piece of text of the page is on its own line: a new line was written not only
between paragraphs but also between two pieces of the same sentence that sit in different
formatting spans of the official page ("1. „" / "სახელმწიფო ქონების შესახებ“ ... და" / "29-ე
მუხლის" / "."), and the spaces at the edges of each piece were stripped. The style sheet of
the page is in the text as well. So three things have to be decided for every line break,
from the text alone: a paragraph break, a space, or nothing (the break is inside a word or
before a full stop). The rules are below (`relation`); how often they are right was measured
against 40 pages of the official site (scripts/matsne_fidelity.py, survey/matsne.md).

Used by clean_matsne.py and matsne_fidelity.py.
"""
import re
from textutil import KAW, tidy

KA1 = "ა-ჺჼ-ჿᲐ-ᲺᲽ-Ჿ"
CSS = re.compile(r"\{[^{}]*[a-zA-Z-]+\s*:[^{}]*\}|^[^" + KA1 + r"]*(?:[{}]|/\*|\*/|<!--|-->|@page|@font-face|@list|@media)[^" + KA1 + r"]*$|"
                 r"^\s*(?:mso-[a-z-]+|margin(?:-[a-z]+)?|font-(?:size|family|weight|style)|text-(?:align|indent)|line-height)\s*:[^" + KA1 + r"]*$")
LETTER = re.compile(r"[^\W\d_]")
TERM = re.compile(r"[.;:!?][”“\"»)\]]*$")
ENUM = re.compile(r"^(?:\d{1,3}(?:\.\d{1,3}){0,4}|[ა-ჰ](?:\.[ა-ჰ]){0,3}|[IVXLC]{1,6}|[ivxlc]{1,6}|[a-z])[.)](?=\s|$|[„(])"
                  r"|^(?:მუხლი|თავი|კარი|ნაწილი|წიგნი|განყოფილება|ქვეთავი|პარაგრაფი|დანართი|შენიშვნა|პრეამბულა)(?=[\s:.№]|$)|^§")
ARTICLE = re.compile(r"^მუხლი\s*(\d+)\b")
ARTICLE_ONLY = re.compile(r"^მუხლი\s*(\d+)$")
BARE_ENUM = re.compile(r"^(?:(?:მუხლი|თავი|კარი|ნაწილი|დანართი|შენიშვნა)\s*(?:№\s*)?[\dIVXLC]*[⁰¹²³⁴-⁹]*[.:]?|\d{1,3}(?:\.\d{1,3}){0,4}[.)]|[ა-ჰ](?:\.[ა-ჰ]){0,3}[.)]|[IVXLC]{1,6}[.)])$")
HEADING = re.compile(r"^(?:მუხლი|თავი|კარი)\s*[\dIVXLC]+[⁰¹²³⁴-⁹]*\.?\s*[" + KA1 + r"(„]")
CLOSE = ".,;:!?)]”“»%"
OPEN = "„(«[№"
SUP = str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹")
DIGITS = re.compile(r"\d{1,2}$")
# An editor's note on an amendment, placed under the amended article in a consolidated text:
# "საქართველოს 2005 წლის 3 ივნისის კანონი №1585 - სსმ I, №31, 27.06.2005 წ., მუხ. 198". It is
# matched on the text with all spaces removed, because a note is often cut into many lines.
ISSUER = r"(?:საქართველოს|აფხაზეთის|აჭარის|შემოსავლებისსამსახურის|ქალაქ|ქ\.|[ა-ჰ]+ისმუნიციპალიტეტის)"
NOTEC = re.compile(r"^(?:\d{1,3}\.)?(?:ძალადაკარგულია[-–—−]?)?" + ISSUER + r"[^№;:!?]{0,110}?(?:19|20)\d\dწლის\d{1,2}[ა-ჰ]{3,14}[^№;:!?]{0,60}?"
                   r"№[^,;:]{1,25}?[-–—−]{0,2}(?:სსმ|ვებგვერდი|ვებ-გვერდი)[IVX\d,.№/\-–()წმუხ;]{0,50}"
                   r"(?:მუხ\.?\d+|\d{1,2}\.\d{1,2}\.(?:\d{4}|\d{2})წ?\.?,?)\.?$")
NOTE_BEGIN = re.compile(r"^(?:\d{1,3}\.\s*)?(?:ძალადაკარგულია\s*[-–—−]?\s*)?(?:საქართველოს|აფხაზეთის|აჭარის|შემოსავლების სამსახურის|ქალაქ|ქ\.|[ა-ჰ]+ის მუნიციპალიტეტის)"
                        r"(?:[^.;:!?№]{0,110}?(?:19|20)\d{0,2}(?=\s|$)|[ა-ჰ\s]{0,60}$)")
TAILFRAG = re.compile(r"^[IVX\d,.№/\-–()წმუხ;\s]{1,14}$")
REPEALED = re.compile(r"^(?:(?:მუხლი\s*)?[\dა-ჰ⁰¹²³⁴-⁹.]{0,12}[.)]?\s*)?\(?\s*(?:ამოღებულია|ძალადაკარგულია|ამოღებულ იქნეს)\b.{0,200}$")

def _compact(s):
    return re.sub(r"\s+", "", s)

def drop_notes(lines):
    """Remove the editor's notes on amendments. Returns (lines, n_notes, georgian_words_removed);
    every line of a removed note becomes None, which later counts as a paragraph break."""
    out = []; i = 0; notes = 0; words = 0; n = len(lines)
    while i < n:
        if NOTE_BEGIN.match(lines[i]):
            j = i; acc = _compact(lines[i])
            while not NOTEC.match(acc) and j + 1 < n and j - i < 24 and len(acc) < 300 and (TAILFRAG.match(lines[j + 1]) or not ENUM.match(lines[j + 1])) \
                    and not (NOTE_BEGIN.match(lines[j + 1]) and re.search(r"(?:19|20)\d\d", lines[j + 1])):
                j += 1; acc += _compact(lines[j])
            if NOTEC.match(acc):
                while True:                              # the rest of a note cut into pieces ("წ., მუხ." / "104")
                    k = j; more = acc; hit = None
                    while k + 1 < n and k - j < 4 and lines[k + 1] is not None and TAILFRAG.match(lines[k + 1]):
                        k += 1; more += _compact(lines[k])
                        if NOTEC.match(more): hit = (k, more); break
                    if not hit: break
                    j, acc = hit
                notes += 1; words += sum(len(KAW.findall(l)) for l in lines[i:j + 1])
                out.extend([None] * (j + 1 - i)); i = j + 1; continue
        out.append(lines[i]); i += 1
    return out, notes, words

def split_lines(text):
    """(title, lines, css_lines): the first line of the crawl text is the title of the page;
    style-sheet lines and the annotation marks "#" are dropped; every line is tidied."""
    raw = text.split("\n")
    title = tidy(raw[0]) if raw else ""
    lines, css = [], 0
    for l in raw[1:]:
        if CSS.search(l):
            css += 1; continue
        l = tidy(l)
        if l and l != "#": lines.append(l)
    return title, lines, css

def isnum(l):
    """A line with no letter of any alphabet: a number, a sign, punctuation."""
    return LETTER.search(l) is None

def _glued(a, B, ahead, V):
    """True when the last word of the text so far (a) and the start of the next line are two
    pieces of one word. The pieces are joined and looked up in the word list of the
    collection: the joined form must be a word there (5 times or more) and be far more
    frequent than its rarest piece is as a word of its own. A line that is one short piece
    ("უ" in ინფრასტრ / უ / ქტურის) is joined together with the line after it."""
    pieces = [a]
    for l in [B] + ahead:
        if l is None: break
        m = KAW.match(l)
        if not m: break
        pieces.append(m.group(0))
        if not (m.end() == len(l) and len(l) <= 3) or len(pieces) > 6: break
    for k in range(len(pieces), 1, -1):
        word = "".join(pieces[:k]); n = V.get(word, 0)
        if n >= 5 and (n >= 20 * min(V.get(x, 0) for x in pieces[:k]) or (k > 2 and any(len(x) == 1 for x in pieces[1:k - 1]))):
            return True
    return False

def relation(A, B, C, V, last_article, head, tail, prev_rel, ahead):
    """What stood between line A and the next line B on the official page: 'block' (a new
    paragraph), 'space', 'glue' (nothing) or 'sup' (B is a raised index: მუხლი 23¹). C is the
    line after B, `head` the first line of the paragraph A belongs to."""
    a, b = A[-1], B[0]
    if DIGITS.fullmatch(B):
        m = ARTICLE_ONLY.match(A)
        if m:                                           # "მუხლი 23" / "1": 23¹ only after article 23
            if last_article == int(m.group(1)): return "sup"
        elif re.fullmatch(r"\d{1,3}", A):               # "3" / "1" / ". text": paragraph 3¹
            if C[:1] == "." and (len(C) == 1 or C[1] == " "): return "sup"
        elif isnum(A): pass
        elif B in ("2", "3") and re.search(r"(?:^|[\s\d(/])(?:მ|კმ|სმ|მმ|დმ)$", A): return "sup"       # მ², კმ²
        elif re.search(r"[ა-ჰ“”\"]\s\d{1,4}$|[-–]ე\s*,?\s*\d{1,4}$|მე-\d{1,4}$|[,(]\s?\d{1,4}$", A) and \
                (C[:1] in ".),;-–“”" or re.match(r"(?:მუხლ|პუნქტ|ნაწილ|თავ|ქვეპუნქტ|და\s|ან\s)", C)):
            return "sup"
        elif re.search(r"(?:^|[\s„(])[ა-ჰ](?:\.[ა-ჰ])?$", A) and C[:1] in (")", "“", "”", "\""):
            return "sup"                                # ქვეპუნქტი ა¹)
        elif re.match(r"(?:თავი|კარი)\s+[IVXLC]+$", A):
            return "sup"
    if b in CLOSE: return "glue"
    if a in OPEN: return "glue"
    if b == "-" and len(B) > 1 and re.match("[" + KA1 + "]", B[1]) and (a.isalnum() or a == ")"): return "glue"      # 29 / -ე მუხლის
    if B == "-":                                        # a hyphen on its own line
        if re.match("[" + KA1 + "]", a) and (C[:1] == "," or (re.match("[" + KA1 + "]", C[:1] or " ") and not ENUM.match(C))): return "glue"   # მუზეუმ / - / ნაკრძალი
        return "block"                                  # otherwise an empty table cell
    if A == "-": return "glue" if prev_rel == "glue" else "block"
    if a == "-" and len(A) > 1 and A[-2] != " " and re.match("[" + KA1 + "]", b): return "glue"
    if re.match("[" + KA1 + "]", a) and re.match("[" + KA1 + "]", b):
        t = tail or KAW.findall(A)[-1]
        if not re.search(r"[-–\d][" + KA1 + r"]+$", A):       # not after "121-ე"
            if _glued(t, B, ahead, V): return "glue"
            # a line that is a single letter is not a word: it belongs to the word next to it
            if ((len(B) == 1 and prev_rel != "block") or len(A) == 1) and V.get(t + KAW.match(B).group(0), 0) >= 20: return "glue"
    if b == "-" and len(B) > 1 and B[1].isdigit() and re.search(r"(?:^|\s)მე$", A): return "glue"                    # მე / -3 / მუხლის
    if re.search(r"(?:19|20)\d$", A) and re.fullmatch(r"\d", B) and C.startswith("წ"): return "glue"                # 202 / 4 / წლის
    if BARE_ENUM.match(A): return "space"               # "2." / "ა)" / "მუხლი 5." in a span of its own
    if TERM.search(A): return "block"
    if ENUM.match(B): return "block"
    if b == "№" and not isnum(A): return "space"        # დანართი / №1
    if isnum(A) and re.search(r"\d", A):                # after a number: a new cell, unless the number sits inside a sentence
        return "block" if prev_rel == "block" else "space"
    if isnum(B) and re.search(r"\d", B):                # a number on its own line: a table cell, unless the sentence clearly goes on
        return "space" if re.search(r"(?:,|(?:^|\s)(?:და|ან|თუ))$", A) else "block"
    if HEADING.match(head) and len(KAW.findall(B)) >= 5 and a not in ",(„-–" and not re.search(r"(?:^|\s)(?:და|ან|თუ|რომ)$", A):
        return "block"                                  # the heading of an article, then its first paragraph
    return "space"

def relations(lines, V):
    """For every line, what separates it from the line before: 'block', 'space', 'glue' or
    'sup'. `lines` may hold None where a note was removed (a paragraph break)."""
    rel = []; prev_article = last_article = None; r = "block"; head = ""; tail = ""
    n = len(lines)
    for i, B in enumerate(lines):
        A = lines[i - 1] if i else None
        prev_rel = r
        if B is None or A is None:
            r = "block"
        else:
            C = (lines[i + 1] if i + 1 < n else "") or ""
            if prev_rel == "sup" and B[0] not in CLOSE:
                r = "block" if ENUM.match(B) else "glue" if re.match("-[" + KA1 + "]", B) else "space"          # მ² / -ზე
            else: r = relation(A, B, C, V, prev_article, head, tail, prev_rel, lines[i + 1:i + 7])
        rel.append(r)
        if B is None: continue
        if r == "block": head = B
        elif len(head) < 60: head += ("" if r in ("glue", "sup") else " ") + B
        # the last Georgian word of the paragraph so far, when the paragraph ends with it
        m = re.search("[" + KA1 + "]+$", B)
        if not m: tail = ""
        elif m.start() == 0 and r == "glue": tail += B
        else: tail = m.group(0)
        m = ARTICLE.match(B)
        if m: prev_article, last_article = last_article, int(m.group(1))
    return rel

def paragraphs(lines, V):
    """Join the lines of one document into paragraphs. Returns a list of (text, n_lines)."""
    out = []; cur = None; n = 0
    for B, r in zip(lines, relations(lines, V)):
        if B is None:
            if cur is not None: out.append((cur, n))
            cur = None
        elif cur is None: cur, n = B, 1
        elif r == "block":
            out.append((cur, n)); cur, n = B, 1
        else:
            cur += (" " if r == "space" else "") + (B.translate(SUP) if r == "sup" else B); n += 1
    if cur is not None: out.append((cur, n))
    return out

def _letters(s):
    return "".join(KAW.findall(s))

PLACE = re.compile(r"^(?:ქ\.|ქალაქი|დაბა|სოფ\.|სოფელი)\s*[ა-ჰ]+(?:\s[ა-ჰ]+)?[,.]?$|^(?:თბილისი|ქუთაისი|ბათუმი)[,.]?$")
DATE = re.compile(r"((?:19|20)\d\d)\s*წლის\s*(\d{1,2})\s*([ა-ჰ]{3,12})")

def header_split(title, lines):
    """(header lines, body lines, how): the page repeats the title of the act below the
    issuer, the kind and number of the act, the date and the place; the body starts after it.
    how = 'title' when the title was found there (compared on Georgian letters only, because
    quotation marks and dashes differ), 'place' when only the place or date line was found
    (the title lines then stay in the body), '' when neither was."""
    ct = _letters(title)
    if len(ct) >= 8:
        for k in range(min(25, len(lines))):
            acc = ""
            for t in range(k, min(k + 25, len(lines))):
                acc += _letters(lines[t])
                if acc == ct: return lines[:k], lines[t + 1:], "title"
                if not ct.startswith(acc): break
    for k in range(min(12, len(lines)) - 1, -1, -1):
        if PLACE.match(lines[k]) or (DATE.search(" ".join(lines[max(0, k - 2):k + 1])) and len(lines[k]) < 25):
            return lines[:k + 1], lines[k + 1:], "place"
    return [], lines, ""
