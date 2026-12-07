"""Shared helpers for cleaning the Belarusian sources.

Belarusian is written in Cyrillic. A word here is a run of Cyrillic letters; an apostrophe
between two letters is part of the word (аб'ява, сям'я). A hyphen separates words.

Cyrillic is also the script of Russian, Ukrainian, Bulgarian and of Old Belarusian texts in
church letters, so the script test alone does not show that a text is Belarusian (condition
1: one language only). The spelling itself separates them, with no model of any kind:
  Belarusian has   і and ў, and never и, щ or ъ
  Russian has      и, щ, ъ and no і or ў (pre-1918 Russian has і but also и and ъ)
  Ukrainian has    и, ї, є, щ
  Bulgarian has    и, щ, ъ
  old texts have   ѣ ѡ ѧ ѫ ѳ ѵ and и
foreign_share   share of the words with one of the letters Belarusian does not have
own_share       share of the words with і or ў (running Belarusian: about 40%)
function_share  share of the words that are common Belarusian function words (about 25 to
                30% in prose; low in lists of names and tables)
Both spellings of Belarusian pass: the official one and the classical one (tarashkevitsa).
"""
import re, unicodedata
from html.parser import HTMLParser

_CYR = "Ѐ-ҁҊ-ԯ"
CYR = re.compile(f"[{_CYR}]")
_APO = "'’ʼ`‘"
CYRW = re.compile(f"[{_CYR}]+(?:[{_APO}][{_CYR}]+)*")
OTHERW = re.compile(f"[^\\W\\d_{_CYR}]+")                  # words of any other script
# Roman numerals (XIX стагоддзе) and raised or lowered digits (км²) are numbers, not foreign words
NUMERAL = re.compile("\\b[IVXLCDM]+\\b|[²³¹⁰-⁹₀-₉]")

BLOCK = {"p", "div", "br", "li", "ul", "ol", "h1", "h2", "h3", "h4", "h5", "h6", "blockquote", "tr",
         "table", "section", "article", "hr", "dd", "dt", "figure", "figcaption", "title", "body"}
SKIP = {"script", "style", "pre", "head", "nav", "svg", "math", "figcaption", "iframe", "form"}

def nwords(s):
    """Number of Belarusian words (runs of Cyrillic letters)."""
    return len(CYRW.findall(s))

# Latin letters that look like Cyrillic ones. Inside a word that is otherwise Cyrillic they
# are typing or conversion errors (most often a Latin i for і) and are replaced.
_LOOK = str.maketrans("aceiopxyABCEHIKMOPTXY", "асеіорхуАВСЕНІКМОРТХУ")
_MIXED = re.compile(f"(?<![A-Za-z])(?:[aceiopxyABCEHIKMOPTXY]*[{_CYR}]+[aceiopxyABCEHIKMOPTXY]*)+(?![A-Za-z])")
# A Roman numeral typed partly or wholly with the Cyrillic letters Х and І (ХVІІІ, ХІХ) is written in Latin letters.
_ROMAN_CYR = re.compile(r"(?<![\w'])(?=[IVXLCDMХІ]*[ХІ])(?=[IVXLCDMХІ]{2,})[IVXLCDMХІ]+(?![\w'])")
_TO_LATIN = str.maketrans("ХІ", "XI")
_LONE_I = re.compile(f"(?<=[{_CYR}][ ,])i(?= [{_CYR}])")        # the word і typed as a Latin i
_STRESS = re.compile(f"(?<=[{_CYR}])[\u0300\u0301]")           # stress marks of dictionaries and encyclopedias
_APOS = re.compile(f"(?<=[{_CYR}])[{_APO}](?=[{_CYR}])")

def tidy(s):
    """Unicode NFC; stress marks removed (Мі́нск -> Мінск); the apostrophe inside a word written
    as '; Roman numerals typed with Cyrillic Х and І written in Latin letters; Latin look-alike letters inside a Cyrillic word replaced by the Cyrillic letter;
    stray zero-width characters removed; runs of spaces collapsed."""
    s = unicodedata.normalize("NFC", s)
    s = re.sub("[\u200b-\u200d\u2060\u00ad\ufeff]", "", s)
    s = unicodedata.normalize("NFC", _STRESS.sub("", unicodedata.normalize("NFD", s))) if ("\u0301" in s or "\u0300" in s) else s
    s = _APOS.sub("'", s)
    s = _ROMAN_CYR.sub(lambda m: m.group(0).translate(_TO_LATIN), s)
    s = _MIXED.sub(lambda m: m.group(0).translate(_LOOK), s)
    s = _LONE_I.sub("і", s)
    return re.sub("[ \t\u00a0\u2000-\u200a\u202f\u3000]+", " ", s).strip()

def _counts(par):
    par = NUMERAL.sub("", par)
    return len(CYRW.findall(par)), len(OTHERW.findall(par))

def is_script(par, share=0.9):
    """Condition 11. True when at least `share` of the paragraph's words are in Cyrillic (so a
    few Latin names or terms are allowed), it has at least 3 Cyrillic letters, and Cyrillic
    is at least half of all non-space characters (this drops number tables). Roman numerals
    and raised digits count as numbers."""
    cy, other = _counts(par); letters = len(CYR.findall(par))
    return letters >= 3 and cy >= share * (cy + other) and letters >= 0.5 * len(par.replace(" ", ""))

def other_share(text):
    """Share of words that are not in Cyrillic."""
    cy, other = _counts(text)
    return other / (cy + other) if cy + other else 0.0

# ---------------------------------------------------------------- which language
_FOREIGN = re.compile("[иИщЩъЪїЇєЄѣѢѡѠѧѦѫѪѳѲѵѴ]")
_OWN = re.compile("[іІўЎ]")
FUNCTION_WORDS = frozenset("""і у ў на з са не што як па да для гэта гэты гэтая гэтыя гэтага гэтай гэтым гэтых ён яна яно яны
быў была было былі ёсць але ці каб пры ад аб пра за пад над праз без які якая якое якія якога якой якім якіх яго яе іх ім
таксама або альбо калі дзе так ужо яшчэ толькі вельмі ва ў тым таму тады там тут мы вы я ты мне нас сябе свой сваю сваёй
свае сваім быць можа трэба больш пасля перад паміж каля аднак бо нават ж жа б бы то тое той тая тыя усе ўсе усё ўсё
адзін адна адно""".split())

def _lower(text):
    return [w.lower() for w in CYRW.findall(text)]

def function_share(text):
    """Share of the Cyrillic words that are Belarusian function words."""
    w = _lower(text)
    return sum(1 for x in w if x in FUNCTION_WORDS) / len(w) if w else 0.0

def foreign_share(text):
    """Share of the Cyrillic words with a letter that Belarusian does not have."""
    w = CYRW.findall(text)
    return sum(1 for x in w if _FOREIGN.search(x)) / len(w) if w else 0.0

def own_share(text):
    """Share of the Cyrillic words with і or ў."""
    w = CYRW.findall(text)
    return sum(1 for x in w if _OWN.search(x)) / len(w) if w else 0.0

def is_belarusian(par, share=0.9, min_words=8):
    """Script test (condition 11) plus the language test (condition 1). A paragraph of
    `min_words` words or more must have at most 15% of its words with a letter that
    Belarusian does not have (a quoted Russian name or title passes, a Russian or Ukrainian
    sentence does not) and at least 10% with і or ў. A shorter paragraph (heading, verse
    line) must have no more than one such word and fewer of them than half of its words."""
    if not is_script(par, share): return False
    w = CYRW.findall(par); f = sum(1 for x in w if _FOREIGN.search(x))
    if len(w) >= min_words:
        return f <= 0.15 * len(w) and sum(1 for x in w if _OWN.search(x)) >= 0.1 * len(w)
    return f <= 1 and 2 * f < max(len(w), 1)

# Letter sequences that Belarusian spelling does not allow: a word that starts with ь, ы or
# an apostrophe-less ў after nothing is fine (ў follows a vowel of the word before), so only
# ь and ы at the start, a doubled ь or ў, and ь or ў after a vowel/consonant where it cannot
# stand (ў after a consonant, ь after a vowel). Bad OCR and broken conversions produce them.
_V = "аеёіоуыэюяАЕЁІОУЫЭЮЯ"
BADSHAPE = re.compile(f"^[ьы]|ьь|ўў|[{_V}]ь|[бвгджзйклмнпрстфхцчшБВГДЖЗЙКЛМНПРСТФХЦЧШ]ў")

def badshape_share(text):
    w = CYRW.findall(text)
    return sum(1 for x in w if BADSHAPE.search(x)) / len(w) if w else 0.0

# ---------------------------------------------------------------- HTML to paragraphs
_WS = re.compile(r"\s+")

class _Text(HTMLParser):
    def __init__(self, skip_classes=(), skip_tables=False):
        super().__init__(convert_charrefs=True)
        self.out = []; self.skip = 0; self.stack = []; self.skip_classes = skip_classes
        self.skip_tags = SKIP | ({"table"} if skip_tables else set())
    def handle_starttag(self, tag, attrs):
        cls = dict(attrs).get("class") or ""
        bad = tag in self.skip_tags or any(c in cls for c in self.skip_classes)
        if tag not in ("br", "hr", "img", "meta", "link", "input"):
            self.stack.append((tag, bad)); self.skip += bad
        if tag in BLOCK: self.out.append("\n")
    def handle_endtag(self, tag):
        if not any(t == tag for t, _ in self.stack):       # stray end tag
            if tag in BLOCK: self.out.append("\n")
            return
        while self.stack:
            t, bad = self.stack.pop(); self.skip -= bad
            if t == tag: break
        if tag in BLOCK: self.out.append("\n")
    def handle_data(self, d):
        if self.skip: return
        if not any(t == "pre" for t, _ in self.stack): d = _WS.sub(" ", d)    # a line break in the source is only a space
        self.out.append(d)

def html_paragraphs(markup, skip_classes=(), skip_tables=False):
    """Text of an HTML fragment as a list of paragraphs (block elements and <br> end one)."""
    p = _Text(skip_classes, skip_tables)
    try:
        p.feed(markup); p.close()
    except Exception:
        pass
    return [t for t in (tidy(x) for x in "".join(p.out).split("\n")) if t]
