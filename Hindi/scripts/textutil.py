"""Shared helpers for cleaning the Hindi sources.

Hindi is written in Devanagari (U+0900 to U+097F). A word here is a run of Devanagari letters
and signs. Not part of a word: the danda । and double danda ॥ (sentence marks), the
Devanagari digits ० to ९, and the abbreviation sign ॰.

Devanagari is also the script of Sanskrit, Marathi, Nepali, Bhojpuri, Maithili, Braj, Awadhi
and others, so the script test alone does not show that a text is Hindi (condition 1: one
language only). Two rule-based checks are added, with no model of any kind:
  hindi_share   share of the words that are common Hindi function words (है, के, में, ...).
                Running Hindi prose has 25 to 40%; Sanskrit, Marathi and Nepali have close to 0;
                Braj and Awadhi verse has a few per cent.
  is_sanskrit   words ending in a visarga or in म् त् द्, as Sanskrit verse does.
"""
import re, unicodedata
from html.parser import HTMLParser

_DEV = "ऀ-ॣॱ-ॿ꣠-ꣿ᳐-ᳺ"
DEV = re.compile(f"[{_DEV}]")
# a joiner inside a word (after a virama) does not end the word
DEVW = re.compile(f"[{_DEV}]+(?:[‌‍][{_DEV}]+)*")
OTHERW = re.compile(f"[^\\W\\d_{_DEV}।-॰‌‍]+")       # words of any other script
# Roman numerals (XIX शताब्दी) and raised or lowered digits (किमी²) are numbers, not foreign words
NUMERAL = re.compile("\\b[IVXLCDM]+\\b|[²³¹⁰-⁹₀-₉]")

BLOCK = {"p", "div", "br", "li", "ul", "ol", "h1", "h2", "h3", "h4", "h5", "h6", "blockquote", "tr",
         "table", "section", "article", "hr", "dd", "dt", "figure", "figcaption", "title", "body"}
SKIP = {"script", "style", "pre", "head", "nav", "svg", "math", "figcaption", "iframe", "form"}

def nwords(s):
    """Number of Hindi words (runs of Devanagari letters)."""
    return len(DEVW.findall(s))

# A zero-width joiner or non-joiner straight after a virama is part of Devanagari spelling: it
# chooses the half form or stops a conjunct (र्‍य, क्‌ष). It is kept there and removed everywhere
# else, together with the soft hyphen, the word joiner and the byte-order mark.
_ZW_KEEP = re.compile("(?<=्)([‌‍])(?=[क-हक़-य़])")

def tidy(s):
    """Unicode NFC (so that क़ ख़ ग़ ज़ ड़ ढ़ फ़ य़ have one spelling: letter + nukta), stray zero-width
    characters removed, runs of spaces collapsed."""
    s = unicodedata.normalize("NFC", s)
    s = _ZW_KEEP.sub(lambda m: "\x00" if m.group(1) == "‌" else "\x07", s)
    s = re.sub("[​-‍⁠­﻿]", "", s)
    s = s.replace("\x00", "‌").replace("\x07", "‍")
    return re.sub("[ \t  - 　]+", " ", s).strip()

def _counts(par):
    par = NUMERAL.sub("", par)
    return len(DEVW.findall(par)), len(OTHERW.findall(par))

def is_hindi_script(par, share=0.9):
    """Condition 11. True when at least `share` of the paragraph's words are in Devanagari (so a
    few Latin names or terms are allowed), it has at least 3 Devanagari letters, and Devanagari
    is at least half of all non-space characters (this drops number tables). Roman numerals
    and raised digits count as numbers."""
    dv, other = _counts(par); letters = len(DEV.findall(par))
    return letters >= 3 and dv >= share * (dv + other) and letters >= 0.5 * len(par.replace(" ", ""))

def other_share(text):
    """Share of words that are not in Devanagari."""
    dv, other = _counts(text)
    return other / (dv + other) if dv + other else 0.0

# ---------------------------------------------------------------- which language
# Function words of modern standard Hindi. Chosen so that the neighbours do not share them:
# Marathi (आहे, आणि, चा), Nepali (छ, र, मा, लाई; को is shared and so left out), Sanskrit.
HINDI_WORDS = frozenset("""है हैं था थी थे थीं हूँ हूं हो होता होती होते हुआ हुई हुए होगा होगी होंगे
का की के में से पर ने और कि यह वह ये वे इस उस इन उन इसके उसके इसकी उसकी इसका उसका इसे उसे इन्हें उन्हें
भी नहीं तो ही या एक कर करने करता करती करते किया किये किए गया गयी गई गये गए जो जब तक लिए लिये साथ
अपने अपनी अपना कुछ कोई किसी तथा एवं लेकिन परन्तु परंतु क्योंकि जाता जाती जाते रहा रही रहे सकता सकती सकते
द्वारा बाद पहले अब यहाँ यहां वहाँ वहां कहा मैं हम तुम आप मुझे हमें उन्होंने इन्होंने जैसे बहुत""".split())

def hindi_share(text):
    """Share of the Devanagari words that are Hindi function words."""
    w = DEVW.findall(text)
    return sum(1 for x in w if x in HINDI_WORDS) / len(w) if w else 0.0

_SKT_END = re.compile("(?:[मतद]्|ः)$")           # म् त् द् or a visarga at the end

def is_sanskrit(par, share=0.15):
    """A Sanskrit verse or sentence quoted in a Hindi text: at least 6 words, `share` of them
    with a Sanskrit ending, and almost no Hindi function words."""
    w = DEVW.findall(par)
    if len(w) < 6: return False
    return (sum(1 for x in w if _SKT_END.search(x)) >= share * len(w)
            and sum(1 for x in w if x in HINDI_WORDS) < 0.08 * len(w))

def is_hindi(par, share=0.9, min_words=12):
    """Script test (condition 11) plus the language test (condition 1): a paragraph of
    `min_words` words or more must have at least 10% Hindi function words, and
    must not read as Sanskrit. Shorter paragraphs (headings, names, verse lines) pass on
    script alone; the document-level check in the cleaners covers them."""
    if not is_hindi_script(par, share): return False
    w = DEVW.findall(par)
    if len(w) >= min_words and sum(1 for x in w if x in HINDI_WORDS) < 0.1 * len(w): return False
    return not is_sanskrit(par)

# letter sequences that cannot occur in Devanagari: a word starting with a vowel sign, virama
# or nukta; a vowel sign straight after another vowel sign; two virama in a row. Broken font
# conversions and bad OCR produce them.
_MATRA = "ऺऻा-ौॎॏॕ-ॗॢॣ"
BADSHAPE = re.compile(f"^[{_MATRA}़्]|[{_MATRA}][{_MATRA}्]|््")

def badshape_share(text):
    w = DEVW.findall(text)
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
