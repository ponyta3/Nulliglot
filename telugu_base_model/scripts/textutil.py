"""Shared helpers for cleaning the Telugu sources."""
import html, re
from html.parser import HTMLParser

TE = re.compile(r"[ఀ-౿]")
TEW = re.compile(r"[ఀ-౿]+")
# letter sequences that cannot occur in Telugu: a word starting with a vowel sign or virama, a
# vowel sign or virama straight after a vowel sign or an independent vowel, two virama in a row
BADSHAPE = re.compile(r"^[ా-్ౕౖ]|[ా-ౌౕౖ][ా-్]"
                      r"|[అ-ఔ][ా-్]|్్")
BLOCK = {"p", "div", "br", "li", "ul", "ol", "h1", "h2", "h3", "h4", "h5", "h6", "blockquote", "tr",
         "table", "section", "article", "hr", "dd", "dt", "figure", "figcaption", "title", "body"}
SKIP = {"script", "style", "pre", "head", "nav", "svg", "math", "figcaption", "iframe", "form"}

def nwords(s):
    return len(TEW.findall(s))

# A zero-width non-joiner between a virama and a consonant is part of Telugu spelling: it
# stops the two consonants from forming a conjunct (సాఫ్ట్‌వేర్). It is kept there and removed
# everywhere else, together with the joiner, soft hyphen and byte-order mark.
_ZWNJ_KEEP = re.compile(r"(?<=్)‌(?=[క-హౘ-ౚ])")

def tidy(s):
    s = _ZWNJ_KEEP.sub("\x00", s)
    s = s.replace("‌", "").replace("‍", "").replace("­", "").replace("﻿", "")
    s = s.replace("\x00", "‌")
    return re.sub(r"[ \t  -​　]+", " ", s).strip()

OTHERW = re.compile(r"[^\W\d_ఀ-౿‌]+")       # words of any other script

def is_telugu(par, share=0.9):
    """True when the paragraph is Telugu text: at least `share` of its words are in Telugu script
    (so a few English names or terms are allowed), it has at least 3 Telugu letters, and Telugu
    letters are at least half of all non-space characters (this drops number tables)."""
    te = len(TEW.findall(par)); other = len(OTHERW.findall(par)); letters = len(TE.findall(par))
    return letters >= 3 and te >= share * (te + other) and letters >= 0.5 * len(par.replace(" ", ""))

# Sanskrit written in Telugu script (verses quoted in Telugu books). Telugu words end in a
# vowel; Sanskrit words often end in m, t, d or a visarga. A verse labelled "శ్లో" is a sloka.
_SKT_END = re.compile(r"(?:[మతద]్|ః)$")

def is_sanskrit(par, share=0.15):
    if par.lstrip("\"“'( ").startswith("శ్లో"): return True
    w = TEW.findall(par)
    return len(w) >= 6 and sum(1 for x in w if _SKT_END.search(x)) >= share * len(w)

def other_share(text):
    """Share of words that are not in Telugu script."""
    te = len(TEW.findall(text)); other = len(OTHERW.findall(text))
    return other / (te + other) if te + other else 0.0

def badshape_share(text):
    w = TEW.findall(text)
    return sum(1 for x in w if BADSHAPE.search(x)) / len(w) if w else 0.0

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
