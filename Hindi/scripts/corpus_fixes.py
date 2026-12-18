"""Small repairs of the final Hindi text, found by the validation report of 10 Dec 2026 (survey/validation.md).

Used by corpus_dedup.py as post-filters (step 4): each function takes a paragraph and a Counter for its own
detail lines in postfilter_stats.tsv, and returns the paragraph, a changed paragraph, or "" to drop it.
Rules only, no model. A repair is made only where the right text is not in doubt; what is in doubt is left
as it is and listed under "left alone" below.

  unicode_form        the paragraph is put into Unicode NFC (7 documents had marks in another order).
  joiners             a zero-width joiner after a virama asks only for another letter shape (क्‍या is drawn
                      differently from क्या but is the same word). It is removed, so that a word has one
                      spelling. Kept: the joiner after र् (the "eyelash" र is its own letter form) and the
                      zero-width non-joiner (it stops a conjunct).
  danda               the sentence mark typed with another key: a double pipe after a Hindi word -> ॥;
                      a pipe, a Latin l or I, or the Bengali ৷ straight after a sentence-final verb form
                      (है, था, गया ...), and a pipe that ends a paragraph of 4 words or more and is its only pipe -> ।.
                      Other pipes (tables, lists, references such as १२|३) are not touched.
  doubled_sign        the same vowel sign or nasal sign typed twice in a row (केे, मेें) -> once.
  hyphenation         Wikisource only. A word cut at a line end of the printed book and typed as
                      "राज- नीतिज्ञ": joined when the joined form is a word of the corpus (seen 5 times or
                      more) and the first half is not (seen fewer than 5 times) or the joined form is at
                      least as frequent as the rarer half. The Hindi dash written as "कहा- मैं" stays.
  markup              leftovers of templates and links: Gap, Gap}], {Gap before a word (Wikisource);
                      [[ and ]], reference numbers such as [12] (Wikipedia, Hindi Samay); two apostrophes
                      used as a double quote -> " (Hindi Samay). A paragraph with the replacement
                      character U+FFFD (a character lost in the source) is dropped.
  pmindia_debris      the site's heading "लोकप्रिय समाचार" and the press officers' initials
                      (डीएस/एसएच/एनएस, three parts or more) as a paragraph of their own are dropped; the typing error औऱ -> और.
  latin_english       every source; user's decision of 11 Dec 2026 for pmindia, extended to all sources on
                      17 Dec 2026. A paragraph with an English word in Latin letters is dropped; the rest of the
                      document stays. Brand names, country names and the like (India, Google, GST) and numbers
                      may stay (condition 3). Which Latin word is a name is read from
                      survey/exclusions/latin_words.tsv (made by latin_words.py by rule over all sources, and
                      correctable by hand); a Latin word that is not in that list counts as English.
  verse_not_hindi     Wikipedia only. A paragraph that carries a verse mark (॥, ।। or ||), has 5 words
                      or more and almost no Hindi function words (under 8%) is a quoted verse in Sanskrit
                      or an older language, and is dropped (condition 1: one language).

Left alone (not certain enough for a rule): ॅ after a vowel sign (काॅलेज is कॉलेज, but यहाॅ is यहाँ); two
different vowel signs in a row (हैा); verse quoted in the same paragraph as its Hindi meaning; lists of
names.
"""
import csv, os, re, unicodedata
from textutil import DEVW, HINDI_WORDS, NUMERAL, OTHERW

VOCAB = {}                  # word -> count over the whole selection; filled by corpus_dedup.py before the filters run
_D = "ऀ-ॣॱ-ॿ"
_CONS = "\u0915-\u0939\u0958-\u095f\u0978-\u097f"

def unicode_form(p, count):
    q = unicodedata.normalize("NFC", p)
    if q != p: count["paragraphs put into NFC"] += 1
    return q

_ZWJ = re.compile("(?<=\u094d)\u200d")
def joiners(p, count):
    if "‍" not in p: return p
    def f(m):
        k = m.start() - 2
        if p[k] == "र" or (p[k] == "़" and p[k - 1] == "र"): return m.group(0)
        count["joiners removed"] += 1; return ""
    return _ZWJ.sub(f, p)

_FINAL = frozenset("""है हैं था थी थे थीं हो हों होगा होगी होंगे होंगी हुआ हुई हुए हुईं गया गयी गई गये गए गईं
किया किये किए दिया दिये दिए लिया लिये लिए दी दीं ली लीं रहा रही रहे रहीं हूँ हूं चाहिए चाहिये सकता सकती सकते
सकी सका सके जाता जाती जाते करता करती करते होता होती होते लगा लगी लगे पड़ा पड़ी पड़े कहा आया आई आए आये आयी
मिला मिली मिले रखा बना बनी बने देता देती देते लेता लेती लेते आता आती आते कहते कहता कहती जाएगा जाएगी जाएंगे
जायेगा होगें करेंगे करेगा करेगी देंगे चुका चुकी चुके मानी माना पाया पाई पाए""".split())
_PIPE2 = re.compile(f"(?<=[{_D}]) ?\\|\\|(?=$|[ \"'”’)\\]०-९0-9])", re.M)
_PIPE1 = re.compile(f"([{_D}]+)( ?)(\\||[lI]|৷)(?=$|[ \"'”’)])", re.M)
_PIPEEND = re.compile(f"(?<=[{_D}]) ?\\|$")
def danda(p, count):
    if not ("|" in p or "l" in p or "I" in p or "৷" in p): return p
    def f2(m): count["double pipe -> ॥"] += 1; return "॥"
    q = _PIPE2.sub(f2, p)
    def f1(m):
        w, sp, ch = m.groups()
        if w not in _FINAL or (ch in "lI" and sp): return m.group(0)
        count["pipe after a verb -> ।" if ch == "|" else "Latin l or I after a verb -> ।" if ch in "lI" else "Bengali ৷ -> ।"] += 1
        return w + "।"
    q = _PIPE1.sub(f1, q)
    if q.endswith("|") and q.count("|") == 1 and len(DEVW.findall(q)) >= 4 and _PIPEEND.search(q):
        count["pipe at the end of a paragraph -> ।"] += 1; q = _PIPEEND.sub("।", q)
    return q

_DOUBLE = re.compile("([ऺऻा-ौॎॏॕ-ॗॢॣँ-ः])\\1+")
def doubled_sign(p, count):
    def f(m): count["doubled signs made single"] += 1; return m.group(1)
    return _DOUBLE.sub(f, p)

_HYPH = re.compile(f"(?<![{_D}‌‍-])([{_D}]{{2,}})- ([{_D}]{{2,}})(?![{_D}‌‍])")
def hyphenation(p, count):
    if "- " not in p: return p
    def f(m):
        a, b = m.groups(); j = a + b; cj, ca, cb = VOCAB.get(j, 0), VOCAB.get(a, 0), VOCAB.get(b, 0)
        if cj >= 5 and (ca < 5 or cj >= min(ca, cb)) and j not in HINDI_WORDS:
            count["words joined at a line-end hyphen"] += 1; return j
        return m.group(0)
    return _HYPH.sub(f, p)

_GAP = re.compile("\\{?Gap(?:\\}\\]|\\]\\})?(?=[" + _D + "'\"‘“(])")
_REFNUM = re.compile(" ?\\[\\d{1,3}\\]")
def markup_wikisource(p, count):
    if "Gap" not in p: return p
    def f(m): count["Gap leftovers removed"] += 1; return ""
    return _GAP.sub(f, p)
def markup_wikipedia(p, count):
    if "�" in p: count["paragraphs with U+FFFD dropped"] += 1; return ""
    if "[" not in p and "]" not in p: return p
    def f(m): count["reference numbers removed"] += 1; return ""
    q = _REFNUM.sub(f, p)
    n = q.count("[[") + q.count("]]")
    if n: count["[[ and ]] removed"] += n; q = q.replace("[[", "").replace("]]", "")
    return re.sub(" {2,}", " ", q).strip()
def markup_hindisamay(p, count):
    q = p
    if "''" in q:
        count["two apostrophes -> double quote"] += q.count("''"); q = q.replace("''", '"')
    if "[" in q:
        def f(m): count["reference numbers removed"] += 1; return ""
        q = _REFNUM.sub(f, q)
    return q

_INITIALS = re.compile(f"^[{_D}.]{{1,14}}(?: ?/+ ?[{_D}.]{{1,14}}){{2,6}}[/-]?$")       # three parts or more
def pmindia_debris(p, count):
    s = p.strip()
    if s == "लोकप्रिय समाचार": count["site heading dropped"] += 1; return ""
    if _INITIALS.match(s) and len(s) <= 45: count["press officers' initials dropped"] += 1; return ""
    if "औऱ" in p:
        q, n = re.subn(f"(?<![{_D}])औऱ(?![{_D}])", "और", p); count["औऱ -> और"] += n; return q
    return p

_LATIN = re.compile("[A-Za-z]")
_NAMES = None
def latin_english(p, count):
    global _NAMES
    if not _LATIN.search(p): return p
    if _NAMES is None:
        f = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "survey", "exclusions", "latin_words.tsv")
        _NAMES = {r["word"] for r in csv.DictReader(open(f, encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE) if r["class"] == "name"}
    lat = [t for t in OTHERW.findall(NUMERAL.sub("", p)) if _LATIN.search(t)]
    if any(t not in _NAMES for t in lat):
        count["paragraphs with an English word dropped"] += 1; return ""
    if lat: count["paragraphs kept that have only names in Latin letters"] += 1
    return p

_VERSE = re.compile("॥|।।|\\|\\|")
def verse_not_hindi(p, count):
    if not _VERSE.search(p): return p
    w = DEVW.findall(p)
    if len(w) >= 5 and sum(1 for x in w if x in HINDI_WORDS) < 0.08 * len(w):
        count["verse paragraphs dropped"] += 1; return ""
    return p

# (name, sources or None for all, function, reason) in the order they are applied
FILTERS = [
    ("unicode form", None, unicode_form, "one spelling for one word (7 documents were not in NFC)"),
    ("verse that is not Hindi", ("wikipedia",), verse_not_hindi, "condition 1: Sanskrit and older verse quoted in articles"),
    ("joiners that change only the letter shape", None, joiners, "one spelling for one word"),
    ("sentence mark typed with another key", None, danda, "pipe, Latin l or I, Bengali mark in place of the danda"),
    ("doubled vowel signs", None, doubled_sign, "typing error; not a possible Devanagari sequence"),
    ("line-end hyphens", ("wikisource",), hyphenation, "a word cut at a line end of the printed book"),
    ("template leftovers", ("wikisource",), markup_wikisource, "debris of broken templates"),
    ("link and reference leftovers", ("wikipedia",), markup_wikipedia, "debris of links and footnotes; lost characters"),
    ("quote marks and reference numbers", ("hindisamay",), markup_hindisamay, "two apostrophes typed as a double quote; footnote numbers"),
    ("English words in Latin letters", None, latin_english, "user's decisions of 11 and 17 Dec 2026: no English words; names and numbers may stay"),
    ("page debris and a typing error", ("pmindia",), pmindia_debris, "site heading, press officers' initials, औऱ"),
]
