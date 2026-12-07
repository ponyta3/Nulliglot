"""Turn MediaWiki markup of the Bulgarian Wikimedia projects into plain text.

strip(text, counts) returns a list of paragraphs. A paragraph that was a section heading starts
with HEADING. The lines of a poem are kept as single newlines inside one paragraph. Templates are
handled by name:
  KEEP_LAST   formatting wrappers: the wrapped text is kept
  BLOCK       quotations: the quoted text is kept as its own paragraph
  special     century, line break, pipe
  all others  dropped. `counts` (a Counter) records every dropped template that contained
              Bulgarian words, so that nothing is lost unnoticed.
Adapted from tamil_base_model/scripts/wikitext.py.
"""
import bz2, html, re
import xml.etree.ElementTree as ET

CYRW = re.compile(r"[А-Яа-яЀ-ӿ]+")
NL = "\x01"            # a line break that must survive (poem line, <br>)
PB = "\n\n"
HEADING = "\x02"       # first character of a paragraph that was a section heading

KEEP_LAST = {"small", "big", "smaller", "larger", "nowrap", "nobr", "nobreak", "резервиран", "b", "i", "u",
             "color", "цвят", "font color", "center", "център", "sc", "smallcaps", "unicode", "script/slavonic",
             "старобълг", "cyrs", "выдел", "abbr-last", "отстъп"}
BLOCK = {"цитат", "cquote", "quote", "quotation", "цитат2", "blockquote", "рамка", "poem", "стих"}
FIRST = {"abbr", "съкр", "tooltip", "sic", "nihongo", "s", "u-s"}
BREAK = {"br", "clear", "-", "clr", "нов ред", "rule", "***", "col-begin", "col-end", "col-2", "col-break",
         "колони", "край на колони"}
SPACE = {"spaces", "space", "nbsp", "интервал", "ndash", "mdash", "—", "–", "snd", "spnd"}
ROMAN = ["", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII", "XIII", "XIV", "XV", "XVI",
         "XVII", "XVIII", "XIX", "XX", "XXI", "XXII"]


def _template(m, counts):
    parts = m.group(1).split("|")
    name = re.sub(r"[\s_]+", " ", parts[0].lower().replace("\u200e", "")).strip()
    pos = [p for p in parts[1:] if not _NAMED.match(p)]
    if name in KEEP_LAST: return pos[-1].strip() if pos else ""
    if name in BLOCK: return PB + pos[0].strip() + PB if pos else PB
    if name in FIRST: return pos[0].strip() if pos else ""
    if name in BREAK: return PB if name != "br" else NL
    if name in SPACE: return " "
    if name == "!": return "|"
    if name == "век" and pos and pos[0].strip().lstrip("-").isdigit():      # {{век|19}} -> XIX век
        n = int(pos[0].strip())
        era = " пр.н.е." if n < 0 else ""
        return f"{ROMAN[abs(n)]} век{era}" if 0 < abs(n) < len(ROMAN) else f"{abs(n)} век{era}"
    if counts is not None:
        lost = len(CYRW.findall(" ".join(pos)))
        if lost >= 3: counts[name] += lost
    return ""

_COMMENT = re.compile(r"<!--.*?-->", re.S)
_DROP_TAGS = re.compile(r"<(noinclude|ref|math|gallery|source|syntaxhighlight|pre|code|timeline|score|"
                        r"imagemap|templatestyles|nowiki|chem|hiero|graph|mapframe|score)\b[^>]*?(/>|>.*?</\1\s*>)", re.S | re.I)
_SELF_REF = re.compile(r"<(ref|references|section|pagequality|templatestyles)\b[^>]*/?>", re.I)
_POEM = re.compile(r"<poem\b[^>]*>(.*?)</poem\s*>", re.S | re.I)
_TABLE = re.compile(r"\{\|(?:(?!\{\||\|\}).)*\|\}", re.S)
_TPL = re.compile(r"\{\{((?:(?!\{\{|\}\}).)*)\}\}", re.S)
_LINK = re.compile(r"\[\[((?:(?!\[\[|\]\]).)*)\]\]", re.S)
_EXT = re.compile(r"\[(?:https?:|ftp:|//)[^\s\]]*\s*([^\]]*)\]")
_URL = re.compile(r"(?:https?://|www\.)\S+")
_TAG = re.compile(r"</?[A-Za-z][A-Za-z0-9]*\b[^<>]*>")
_NAMED = re.compile(r"^\s*[\w .-]{1,25}=", re.A)
_NS = re.compile(r"^\s*:?\s*(file|image|файл|картинка|category|категория|media|медия|[a-z-]{2,12})\s*:", re.I)
_TEXT_NS = re.compile(r"^\s*:?\s*(w|wikt|s|q|b|n|wikipedia|wiktionary|уикипедия|автор|author|портал|portal)\s*:", re.I)

def _link(m):
    body = m.group(1)
    parts = body.split("|")
    if _TEXT_NS.match(parts[0]):
        return parts[-1] if len(parts) > 1 else parts[0].split(":", 1)[1]
    if _NS.match(parts[0]):
        return ""                                   # files, categories, interlanguage links
    return parts[-1] if len(parts) > 1 else parts[0].split("#")[0]

def strip(text, counts=None, drop_tables=True):
    t = _COMMENT.sub("", text)
    t = _DROP_TAGS.sub(" ", t)
    t = _SELF_REF.sub("", t)
    # poems: every line break counts
    t = _POEM.sub(lambda m: PB + PB.join(st.strip("\n").replace("\n", NL) for st in
                                          re.split(r"\n[ \t]*\n", m.group(1).strip("\n"))) + PB, t)
    t = re.sub(r"<br\s*/?>", NL, t, flags=re.I)
    for _ in range(8):                               # links, innermost first
        t, n = _LINK.subn(_link, t)
        if not n: break
    for _ in range(12):                              # templates, innermost first
        t, n = _TPL.subn(lambda m: _template(m, counts), t)
        if not n: break
    if drop_tables:
        for _ in range(4):
            t, n = _TABLE.subn(PB, t)
            if not n: break
    t = _EXT.sub(lambda m: m.group(1), t)
    t = _URL.sub("", t)
    t = re.sub(r"</?(p|div|center|blockquote|li|ul|ol|table|tr|td|th|h[1-6]|hr|dd|dt|dl)\b[^<>]*>", PB, t, flags=re.I)
    t = _TAG.sub("", t)
    t = html.unescape(t).replace(" ", " ")
    t = re.sub(r"'{2,5}", "", t)
    t = re.sub(r"__[A-Z]+__", "", t)
    t = re.sub(r"\{\{|\}\}|\[\[|\]\]", "", t)        # unbalanced leftovers
    out = []
    for block in re.split(r"\n\s*\n", t):
        lines = []
        for l in block.split("\n"):
            h = re.match(r"^\s*(={1,6})\s*(.*?)\s*\1\s*$", l)
            if h: lines.append(PB + HEADING + h.group(2) + PB); continue
            if re.match(r"^\s*-{4,}\s*$", l): lines.append(PB); continue
            if re.match(r"^\s*(\{\||\|\}|\|-|[|!])", l): lines.append(PB); continue   # stray table rows
            b = re.match(r"^[*#:;]+\s*(.*)$", l)
            lines.append(PB + b.group(1) + PB if b else l)
        out.append(" ".join(lines))
    t = PB.join(out)
    paras = []
    for p in re.split(r"\n\s*\n", t):
        p = "\n".join(x for x in (re.sub(r"[ \t]+", " ", l).strip() for l in p.replace("\n", " ").split(NL)) if x)
        if p: paras.append(p)
    return paras


def dump_pages(path):
    """Yield (page id, title, namespace, wikitext, is_redirect) from a pages-articles dump."""
    for _, el in ET.iterparse(bz2.open(path, "rb")):
        if el.tag.endswith("}page"):
            tx = el.find("./{*}revision/{*}text")
            yield (el.find("./{*}id").text, el.find("./{*}title").text, int(el.find("./{*}ns").text),
                   (tx.text or "") if tx is not None else "", el.find("./{*}redirect") is not None)
            el.clear()
