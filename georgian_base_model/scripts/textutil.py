"""Shared helpers for cleaning the Georgian sources.

Georgian is written in the Mkhedruli alphabet (U+10D0 to U+10FF). The 33 letters of the modern
language are ა to ჰ (U+10D0 to U+10F0). Three other blocks are also Georgian script and are
counted as Georgian words here:
  Mtavruli   U+1C90 to U+1CBF  capital forms of the same letters, used for headings
  Asomtavruli U+10A0 to U+10CD and Nuskhuri U+2D00 to U+2D2D  the old church alphabets
Letters outside the modern 33 are reported by `extra_letter_share`:
  ჱ ჲ ჳ ჴ ჵ   letters of the spelling before about 1879 (old texts)
  ჶ ჷ ჸ ჹ ჺ   letters used for other languages written in this alphabet (Mingrelian, Svan,
              Laz, Abkhaz, Ossetian)
so that old-spelling texts and passages in a sister language can be found and judged.
"""
import re
from html.parser import HTMLParser

_KA = "ა-ჺჼ-ჿᲐ-ᲺᲽ-ᲿႠ-ჅჇჍⴀ-ⴥⴧⴭ"
KA = re.compile(f"[{_KA}]")
KAW = re.compile(f"[{_KA}]+")
MODERN = re.compile(r"^[ა-ჰ]+$")                 # a word in the 33 modern letters only
OLD_LETTERS = re.compile(r"[ჱ-ჵ]")               # ჱ ჲ ჳ ჴ ჵ
SISTER_LETTERS = re.compile(r"[ჶ-ჺჽ-ჿ]")   # ჶ ჷ ჸ ჹ ჺ ჽ ჾ ჿ
OLD_ALPHABET = re.compile(r"[Ⴀ-Ⴭⴀ-ⴭ]")     # Asomtavruli, Nuskhuri

BLOCK = {"p", "div", "br", "li", "ul", "ol", "h1", "h2", "h3", "h4", "h5", "h6", "blockquote", "tr",
         "table", "section", "article", "hr", "dd", "dt", "figure", "figcaption", "title", "body"}
SKIP = {"script", "style", "pre", "head", "nav", "svg", "math", "figcaption", "iframe", "form"}

def nwords(s):
    """Number of Georgian words (runs of Georgian letters)."""
    return len(KAW.findall(s))

def tidy(s):
    """Remove zero-width characters, the soft hyphen and the byte-order mark (Georgian spelling
    uses none of them) and collapse runs of spaces."""
    s = re.sub("[\u200b-\u200d\u2060\u00ad\ufeff]", "", s)
    return re.sub("[ \t\u00a0\u2000-\u200a\u3000]+", " ", s).strip()

OTHERW = re.compile(f"[^\\W\\d_{_KA}]+")       # words of any other script
# Roman numerals (XIX საუკუნე) and raised or lowered digits (კმ²) are numbers, not foreign words
NUMERAL = re.compile("\\b[IVXLCDM]+\\b|[\u00b2\u00b3\u00b9\u2070-\u2079\u2080-\u2089]")

def _counts(par):
    par = NUMERAL.sub("", par)
    return len(KAW.findall(par)), len(OTHERW.findall(par))

def is_georgian(par, share=0.9):
    """True when the paragraph is Georgian text: at least `share` of its words are in Georgian
    script (so a few Latin names or terms are allowed), it has at least 3 Georgian letters, and
    Georgian letters are at least half of all non-space characters (this drops number tables).
    Roman numerals and raised digits count as numbers."""
    ka, other = _counts(par); letters = len(KA.findall(par))
    return letters >= 3 and ka >= share * (ka + other) and letters >= 0.5 * len(par.replace(" ", ""))

def other_share(text):
    """Share of words that are not in Georgian script."""
    ka, other = _counts(text)
    return other / (ka + other) if ka + other else 0.0

def extra_letter_share(text):
    """(old, sister, old_alphabet): share of Georgian words that contain a letter of the old
    spelling, a letter used only for a sister language, or a letter of the old alphabets."""
    w = KAW.findall(text)
    if not w: return 0.0, 0.0, 0.0
    n = len(w)
    return (sum(1 for x in w if OLD_LETTERS.search(x)) / n,
            sum(1 for x in w if SISTER_LETTERS.search(x)) / n,
            sum(1 for x in w if OLD_ALPHABET.search(x)) / n)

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
