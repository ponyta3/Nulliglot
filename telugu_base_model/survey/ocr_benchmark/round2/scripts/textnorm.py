"""Ground-truth cleaning (Wikisource wikitext -> plain text) and token normalisation shared by all scoring."""
import html, re, unicodedata
TE = re.compile(r"[ఀ-౿]")
_ZW = re.compile(r"[​-‏⁠﻿­]")
_TPL = re.compile(r"\{\{((?:(?!\{\{|\}\}).)*)\}\}", re.S)
_LINK = re.compile(r"\[\[((?:(?!\[\[|\]\]).)*)\]\]", re.S)
_NAMED = re.compile(r"^\s*[\w .-]{1,25}=", re.A)
DROP_TPL = {"css image crop", "dotted toc page listing", "djvu page link", "anchor", "toc row 1-1-1-1", "toc row 2dot-1", "textquality", "runningheader", "rh"}
BAD_PAGE = re.compile(r"\{\||css image crop|dotted toc|toc row|<math|<gallery|\[\[(?:దస్త్రం|File|Image|బొమ్మ)\s*:|<score|djvu page link", re.I)

def _tpl(m):
    parts = m.group(1).split("|")
    name = re.sub(r"[\s_]+", " ", parts[0].lower()).strip()
    if name in DROP_TPL: return " "
    pos = [p for p in parts[1:] if not _NAMED.match(p)]
    named = [p.split("=", 1)[1] for p in parts[1:] if _NAMED.match(p) and re.match(r"\s*(lines|text|1|2|3)\s*=", p)]
    if name == "sic": return pos[0] if pos else ""
    keep = [p for p in pos + named if TE.search(p)]          # style/size arguments carry no Telugu letters
    return " " + " ".join(keep) + " "

def _link(m):
    parts = m.group(1).split("|")
    if re.match(r"\s*:?\s*(దస్త్రం|file|image|బొమ్మ|వర్గం|category)\s*:", parts[0], re.I): return " "
    return parts[-1] if len(parts) > 1 else parts[0].split(":")[-1].split("#")[0].split("/")[-1]

def clean_wiki(t):
    """Plain text of a Page: body. Header/footer (<noinclude>), references, tables and markup removed; a word
    hyphenated at a line end is joined; line breaks become spaces."""
    t = re.sub(r"<!--.*?-->", " ", t, flags=re.S)
    t = re.sub(r"<noinclude>.*?</noinclude>", " ", t, flags=re.S)
    t = re.sub(r"<ref\b[^>]*?/>", " ", t)
    t = re.sub(r"<(ref|math|gallery|score)\b[^>]*>.*?</\1\s*>", " ", t, flags=re.S | re.I)
    t = re.sub(r"\{\|.*?\|\}", " ", t, flags=re.S)
    for _ in range(6):
        t, n = _LINK.subn(_link, t)
        if not n: break
    for _ in range(10):
        t, n = _TPL.subn(_tpl, t)
        if not n: break
    t = re.sub(r"<br\s*/?>", "\n", t, flags=re.I)
    t = re.sub(r"</?[A-Za-z][^<>]*>", " ", t)
    t = html.unescape(t).replace(" ", " ")
    t = re.sub(r"'{2,5}", "", t)
    t = re.sub(r"\{\{|\}\}|\[\[|\]\]|__[A-Z]+__", " ", t)
    t = re.sub(r"^[:;*#]+", " ", t, flags=re.M)
    t = re.sub(r"^\s*(=+)(.*?)\1\s*$", r"\2", t, flags=re.M)
    return dehyphen(t)

def dehyphen(t):
    """Join a word broken by a hyphen at a line end (same rule for ground truth and OCR output)."""
    return re.sub(r"(?<=[ఀ-౿])[-‐‑­=]+[ \t]*\n[ \t]*(?=[ఀ-౿])", "", t)

def norm(t):
    t = unicodedata.normalize("NFC", t)
    t = _ZW.sub("", t)
    return t

def toks(t):
    """NFC, zero-width removed, punctuation -> space (comparison is punctuation-insensitive). Letters, marks, digits kept."""
    t = norm(t)
    t = "".join(c if unicodedata.category(c)[0] in "LMN" else " " for c in t)
    return t.split()
