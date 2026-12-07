"""Turn MediaWiki markup into plain text. Used for Belarusian Wikisource, Wikipedia, Wikibooks, Wikiquote.

strip(text, counts) returns a list of paragraphs; the lines of a poem (and <br> breaks) are
separated by a single newline inside a paragraph. Templates are handled by name:
  KEEP_LAST   formatting wrappers: the wrapped text is kept
  BLOCK       wrappers that also start a new paragraph (centred headings, quote boxes)
  QUOTE       quotation boxes: the quotation is kept as a paragraph, the name of the speaker
              and the source are dropped
  special     a few with their own rule (hyphenated words, initials, gaps, breaks, lists,
              numbers, play dialogue)
  all others  dropped (infoboxes, navigation boxes, citations, foreign-language names such as
              {{lang-en|...}}, coordinates, flags, maintenance notes). `counts` (a Counter)
              records every dropped template that contained Belarusian words in its unnamed
              parameters, so that nothing is lost unnoticed.
Optional arguments (the defaults give the plain behaviour):
  title   the page title, used for {{PAGENAME}}
  marks   True: a heading paragraph starts with HEAD_MARK and its level (2 to 6; 7 for a
          ";" line) and a list item (* or #) with LIST_MARK, so that the caller can treat
          them differently; the caller removes the marks
After strip, tidy_brackets(paragraph) removes what a dropped template leaves behind in running
text: empty brackets, "(; born 1939)", a space before a comma.
"""
import bz2, html, re
import xml.etree.ElementTree as ET
from textutil import CYRW as KAW

NL = "\x01"            # a line break that must survive (poem line, <br>)
PB = "\n\n"
HEAD_MARK = "\x04"
LIST_MARK = "\x05"
INLINE = None          # diagnostics only: set to a Counter to record dropped templates that stand inside a line of text

KEEP_LAST = {
    "larger", "x-larger", "xx-larger", "xxx-larger", "xxxx-larger", "x–larger", "smaller", "x-smaller",
    "xx-smaller", "fine", "small", "big", "bold", "b", "i", "u", "em", "sc", "fs", "font-size", "red",
    "darkred", "left margin", "hanging indent", "hi", "indent", "text-indent",
    "letter-spacing", "justify", "unicode", "lang", "nowrap", "nobr", "nobreak", "float left", "left",
    "border-radius", "background color", "dual line", "smallcaps", "resize", "font", "font color",
    "fontcolor", "color", "colour", "big2", "larger2", "nowr", "no wrap", "nowraplinks",
    "transl", "transliteration", "strong", "bigger", "huge", "large", "midsize", "normal", "s", "strike",
    "underline", "abbrlink", "outdent", "dent", "small-caps", "small caps", "larger block", "fine block",
    "lang-be", "lang-be-tarask", "няма пераносу", "мова-be", "мова-бел", "мова-be-old", "мова-наркамаўка",
    "разьбіўка", "разбіўка", "разрадка", "капітэль", "падкрэсьліваньне", "падкрэсліванне", "драбнейшы шрыфт",
    "буйнейшы шрыфт", "цёмна-чырвоны", "гранатавы", "зялёны", "чырвоны", "колер", "ініцыял", "ініцыял2",
    "спасылка на вікіпедыю", "спасылка на вікіпэдыю", "2ў",
}
BLOCK = {
    "center", "c", "centre", "block center", "bc", "center block", "centered box", "box", "border",
    "block left", "block indent", "dialogue indented", "ppoem", "playscript", "nodent", "poem",
    "blockcenter", "block centre", "block  center", "columns-list", "column list", "div col list",
    "цэнтр", "па цэнтры", "цэнтар", "ц", "арц", "зьлева", "злева",
}
# quotation, then who said it and where: only the quotation is kept
QUOTE = {"cquote", "quote", "quote box", "blockquote", "quotation", "rquote", "bquote", "quote frame", "epigraph",
         "pull quote", "pullquote", "цытата", "цытата2", "пачатак цытаты", "quote2", "centered pull quote"}
QUOTE_FIELDS = ("text", "quote", "1", "content", "quotetext", "тэкст", "цытата")
LIST = {"bulleted list", "ordered list", "unbulleted list", "plainlist", "flatlist", "ubl", "hlist", "flat list",
        "plain list", "ublist", "unbulleted"}   # one paragraph per item
INVISIBLE = {"white", "hidden", "invisible"}
RIGHT = {"right", "float right", "block right", "r", "справа"}
FIRST = {"sic", "tooltip", "largeinitial", "dropinitial", "drop initial", "di", "reconstruct", "abbr", "comment",
         "ruby", "explain", "h:title", "hover title", "mvar", "var", "nts", "ntsh", "formatnum", "ucfirst", "lcfirst",
         "lc", "uc", "nobold", "noitalic", "linktext", "no", "yes", "partial", "visible anchor", "vanchor", "nihongo",
         "nihongo2", "citation needed span", "cns", "f1", "ill", "interlanguage link", "ill-wd", "link-interwiki"}
BREAK = {"накіравальная рыса", "наладжвальная рыса", "лінія", "вертыкальны водступ", "разрыў старонкі",
         "выроўніваньне-пачатак", "выроўніваньне-канец", "выроўніванне-пачатак", "выроўніванне-канец",
         "верш-пачатак", "верш-канец", "poem-on", "poem-off", "цэнтраваны блёк/пачатак", "цэнтраваны блёк/канец",
         "водступ2-пачатак", "водступ2-канец", "гэ водступ пачатак", "гэ водступ канец", "***2", "***3", "* * *",
         "nop", "nopt", "dhr", "***", "rule", "custom rule", "bar", "clear", "psm rule", "-", "clr", "br",
         "clear left", "clear right", "break", "crlf", "paragraph break", "pb", "col-begin", "col-end", "col-break",
         "col-2", "col-3", "col-4", "div col", "div col end", "colbegin", "colend", "refbegin", "refend",
         "poem begin", "poem end", "outdent/s", "outdent/e", "fine block/s", "fine block/e", "multicol", "multicol-break", "multicol-end", "columns",
         "block center/s", "block center/e", "border/s", "border/e", "hanging indent/s", "hanging indent/e",
         "hanging indent/m", "end", "top", "bottom", "mid",
         "quote begin", "quote end", "col-start", "col-1-of-2", "col-2-of-2", "col-1-of-3",
         "col-2-of-3", "col-3-of-3", "col-1-of-4", "col-2-of-4", "col-3-of-4", "col-4-of-4"}
SPACE = {"водступ", "прахон", "gap", "gap+", "gap2", "spaces", "space", "nbsp", "sp", "thinsp", "0", "nnbsp", "hair space", "px2"}
CHARS = {"!": "|", "=": "=", "!!": "||", "(": "{", ")": "}", "((": "{{", "))": "}}", "ndash": " – ", "–": " – ",
         "snd": " – ", "spnd": " – ", "mdash": " — ", "—": " — ", "em dash": " — ", "spaced ndash": " – ",
         "en dash": "–", "emdash": "—", "nbh": "-", "nbhyph": "-", "'": "'", "·": " · ", "•": " • ", "dot": " · ",
         "bull": " • ", "middot": " · ", "pipe": "|", "colon": ":", "\\": " / ", "x": "×", "times": "×",
         "°": "°", "prime": "′", "shy": "", "wbr": "", "zwsp": "", "sup2": "²"}
FLAGS = {"flag", "flagcountry", "flagu", "сцяг", "сьцяг", "сцягафікацыя", "флагіфікацыя", "сьцягафікацыя"}
DATES = {"birth date", "birth date and age", "death date", "death date and age", "start date",
         "start date and age", "bda", "dda", "дата нараджэння", "дата смерці", "дата нараджэньня", "дата сьмерці"}       # year, month, day
MONTHS = ("студзеня", "лютага", "сакавіка", "красавіка", "мая", "чэрвеня", "ліпеня", "жніўня", "верасня", "кастрычніка", "лістапада", "снежня")
_SUP = str.maketrans("0123456789-+", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺")
HYPH_START = {"hws", "hyphenated word start"}
HYPH_END = {"hwe", "hyphenated word end"}
# Belarusian Wikisource: {{перанос пачатак|п=са|к=мую}} at the end of a page, {{перанос канец|...}} on the next
BE_HYPH_START = {"перанос пачатак", "перанос-пачатак"}
BE_HYPH_END = {"перанос канец", "перанос-канец"}
BE_UNTRANSLATED = {"нп", "нп2", "нп3", "нп4", "нп5", "н", "не перакладзена", "не перакладзена 2", "не перакладзена 3",
                   "не перакладзена 4", "не перакладзена 5"}
BE_DATES = {"дн", "дс", "дд", "нарадзіўся", "памёр", "дата пачатку"}
BE_SILENT = {"калёнтытул", "калонтытул", "№", "нумар старонкі", "сапраўдны нумар старонкі", "загаловак", "скан",
             "вікіпэдыя", "вікіпедыя", "абтэксце", "крыніцы", "зноскі", "заўвагі", "накід", "commons", "commonscat",
             "сартыроўка па змоўчваньні", "сартыроўка па змаўчанні"}
SILENT = {"defaultsort", "displaytitle", "notoc", "toc", "tocright", "tocleft", "noeditsection"}   # no text at all

KNOWN = BE_UNTRANSLATED | BE_DATES | BE_HYPH_START | BE_HYPH_END | BE_SILENT | {"абмылка", "рэпліка", "эпіграф"} | KEEP_LAST | BLOCK | QUOTE | RIGHT | FIRST | FLAGS | DATES | BREAK | SPACE | HYPH_START | HYPH_END | LIST | set(CHARS) | {
    "dialogue", "fqm", "sfrac", "sfrac nobar", "frac", "fraction", "val", "convert", "cvt",
    "css image crop", "raw image", "rh", "dtpl", "tlr", "dlr", "djvu page link", "djvu page link 2",
    "dotted toc page listing", "toc page listing", "ts", "cs", "anchor", "reflist", "smallrefs", "sup", "sub",
    "runningheader/core", "table", "familytree", "rotate", "wdl", "pline", "brace", "brace2", "overfloat left",
    "overfloat image", "overfloat right", "e", "circa", "c.", "music", "ditto", "rvh", "running header", "runningheader",
    "rh/5", "letter position", "smallrefs", "oldstyledate", "pagename", "pagenamee", "fullpagename", "basepagename", "subpagename", "math", "chem"}

_COMMENT = re.compile(r"<!--.*?-->", re.S)
_DROP_TAGS = re.compile(r"<(noinclude|ref|math|gallery|source|syntaxhighlight|pre|code|timeline|score|"
                        r"imagemap|templatestyles|nowiki|chem|ce|hiero|graph|mapframe|maplink|inputbox|"
                        r"categorytree|indicator|charinsert|dynamicpagelist)\b[^>]*?(/>|>.*?</\1\s*>)", re.S | re.I)
_SELF_REF = re.compile(r"<(ref|references|section|pagequality|templatestyles|onlyinclude|includeonly)\b[^>]*/?>|"
                       r"</(references|onlyinclude|includeonly|ref)\s*>", re.I)
_POEM = re.compile(r"<poem\b[^>]*>(.*?)</poem\s*>", re.S | re.I)
_TABLE = re.compile(r"\{\|(?:(?!\{\||\|\}).)*\|\}", re.S)
_TPL = re.compile(r"\{\{((?:(?!\{\{|\}\}).)*)\}\}", re.S)
_LINK = re.compile(r"\[\[((?:(?!\[\[|\]\]).)*)\]\]", re.S)
_EXT = re.compile(r"\[(?:https?:|ftp:|//)[^\s\]]*\s*([^\]]*)\]")
_URL = re.compile(r"(?:https?://|ftp://|www\.)\S+")
_TAG = re.compile(r"</?[A-Za-z][A-Za-z0-9]*\b[^<>]*>")
# a named parameter: an ASCII name, or a Cyrillic name of at most three words
_BROKEN_REF = re.compile(r"</?ref\b[^<>\n]{0,60}/?>?|\bref name ?= ?[^<>\n]{0,40}/?>|\bref>")    # damaged reference tags
_NAMED = re.compile(r"^\s*(?:[\w .-]{1,25}|[Ѐ-ӿ][Ѐ-ӿ0-9_.-]*(?: [Ѐ-ӿ0-9_.-]+){0,3}\s*)=", re.A)
# namespaces whose links show nothing in the text: files, categories, links to other language editions
_NS = re.compile(r"^\s*(?:(?:file|image|файл|выява|малюнак|выяву|category|катэгорыя|катэгорыі|media|медыя|мэдыя)|"
                 r"(?:[a-z]{2,3}|[a-z]{2,3}-[a-z-]{1,12}|simple))\s*:", re.I)
_FILE_NS = re.compile(r"^\s*:?\s*(?:file|image|файл|выява|малюнак|media|медыя|мэдыя)\s*:", re.I)
# namespaces whose links show their label
_TEXT_NS = re.compile(r"^\s*:?\s*(w|wikt|s|q|b|n|d|m|c|v|wikipedia|wiktionary|wikisource|wikiquote|wikibooks|commons|"
                      r"вікіпедыя|вікіпэдыя|вікікрыніцы|вікіцытатнік|вікікнігі|вікіслоўнік|аўтар|author|старонка|page|індэкс|index|"
                      r"партал|portal|катэгорыя|category|iarchive|doi)\s*:", re.I)

def _link(m):
    body = m.group(1)
    parts = body.split("|")
    first = parts[0]
    if _FILE_NS.match(first):
        return ""                                   # files (with their captions), also when written [[:Файл:...]]
    if not first.lstrip().startswith(":") and _NS.match(first):
        return ""                                   # categories, interlanguage links
    label = parts[-1] if len(parts) > 1 else ""
    if label.strip(): return label
    t = first.lstrip().lstrip(":")
    if _TEXT_NS.match(first) or len(parts) > 1:     # [[w:Title]] or the pipe trick [[Title (film)|]]
        if ":" in t and (_TEXT_NS.match(first) or _NS.match(t)): t = t.split(":", 1)[1]
        if len(parts) > 1: t = re.sub(r"\s*\([^()]*\)\s*$", "", t)
    return t.split("#")[0] if not t.startswith("#") else t[1:]

_OPT = re.compile(r"^\s*(?:[\d.]+\s*(?:em|px|pt|ex|%)?|[A-Za-z-]{1,10}|#[0-9A-Fa-f]{3,6})\s*$")
_SIZE = re.compile(r"^[\d.]+\s*(?:em|px|pt|ex|%)$")

def _body(pos):
    """The wrapped text of a formatting template. Leading size, colour or language options are
    skipped; what follows is joined again, because verse uses "|" as a punctuation mark and
    the template syntax splits the text there."""
    i = 0
    while i < len(pos) - 1 and _OPT.match(pos[i]): i += 1
    t = "|".join(pos[i:]).strip()
    return "" if _SIZE.match(t) else t          # {{left margin|5em}}: an option and no text

def _named(parts):
    d = {}
    for p in parts:
        if _NAMED.match(p):
            k, v = p.split("=", 1); d[k.strip().lower()] = v.strip()
    return d

def _template(m, counts, title):
    raw = m.group(1)
    parts = raw.split("|")
    name = re.sub(r"[\s_]+", " ", parts[0].lower().replace("‎", "")).strip()
    if name.startswith(("шаблон:", "template:")): name = name.split(":", 1)[1].strip()
    if ":" in name and not name.startswith("#"):    # magic words written {{name:value}}
        fn, _, arg = parts[0].partition(":"); fn = fn.strip().lower()
        if fn in ("formatnum", "lc", "uc", "ucfirst", "lcfirst", "padleft", "padright", "urlencode", "anchorencode", "nowrap"):
            return arg.strip()
        if fn in SILENT or fn in ("int", "ns", "localurl", "fullurl", "filepath", "plural", "grammar", "gender",
                                  "subst", "safesubst", "msg", "raw", "msgnw", "canonicalurl", "pagesincategory",
                                  "numberofarticles", "pagesize"):
            return ""
    if name.startswith("#"):                        # parser functions: {{#if:...}}, {{#tag:ref|...}}, {{#expr:...}}
        return ""
    pos = [p for p in parts[1:] if not _NAMED.match(p)]
    if name in INVISIBLE or name in SILENT or name in BE_SILENT or name in BE_HYPH_END: return ""
    if name in BE_HYPH_START:                       # the whole word stands on the first page
        d = _named(parts[1:])
        return (d.get("п", "") + d.get("к", "")) or "".join(p.strip() for p in pos[:2])
    if name in BE_UNTRANSLATED:                     # link to an article that exists only in another wiki: title, shown text
        return (pos[1] if len(pos) > 1 and pos[1].strip() else pos[0] if pos else "").strip()
    if name in BE_DATES:                            # day, month, year
        n = [p.strip() for p in pos if p.strip().isdigit()]
        if len(n) >= 3 and 1 <= int(n[1]) <= 12: return f"{int(n[0])} {MONTHS[int(n[1]) - 1]} {n[2]}"
        return n[-1] if n else ""
    if name == "абмылка":                           # misprint, corrected reading: the correction is kept
        return (pos[1] if len(pos) > 1 else pos[0] if pos else "").strip()
    if name == "рэпліка":                           # play: speaker, (stage direction,) speech
        p = [x.strip() for x in pos if x.strip()]
        if len(p) >= 3: return PB + f"{p[0]} ({p[1]}). " + " ".join(p[2:]) + PB
        return PB + ". ".join(p) + PB
    if name == "эпіграф":                           # width, text, width, source: the text is kept
        p = [x for x in pos if not _OPT.match(x)]
        return PB + (p[0].strip() if p else "") + PB
    if name.startswith(("мова-", "lang-")) and name not in KEEP_LAST: return ""      # a name in another language
    if name in CHARS: return CHARS[name]
    if name not in KNOWN:                           # misspelt or rarer wrappers
        if "larger" in name or "smaller" in name or "underline" in name: name = "larger"
        elif name.endswith(" block") or name.startswith("block ") or name in ("centered", "centred"): name = "center"
    if name in ("pagename", "pagenamee", "fullpagename", "basepagename", "subpagename"):
        return title or ""
    if name in LIST:
        return PB + PB.join(x.strip() for x in pos) + PB
    if name in QUOTE:                               # quotation, then who said it
        d = _named(parts[1:])
        t = pos[0].strip() if pos and pos[0].strip() else next((d[k] for k in QUOTE_FIELDS if d.get(k)), "")
        return PB + t + PB
    if name == "dialogue":                                       # speaker, speech
        return PB + " ".join(x.strip() for x in pos[:2]) + PB
    if name in KEEP_LAST:
        return _body(pos) if pos else ""
    if name in BLOCK:
        return PB + _body(pos) + PB if pos else PB
    if name in RIGHT:                               # right-aligned: a signature, or a verse number
        t = _body(pos) if pos else ""
        return PB + t + PB if KAW.search(t) else " "
    if name in FIRST:
        return pos[0].strip() if pos else ""
    if name in BREAK: return PB
    if name in SPACE: return " "
    if name in HYPH_START:                          # word split over two pages: whole word here
        return (pos[1] if len(pos) > 1 else pos[0] if pos else "").strip()
    if name in HYPH_END: return ""
    if name == "fqm": return pos[0].strip() if pos else "“"
    if name in ("sfrac", "sfrac nobar", "frac", "fraction"):
        return "/".join(p.strip() for p in pos[-2:]) if len(pos) >= 2 else ("1/" + pos[0].strip() if pos else "")
    if name == "val":                               # a number with its unit
        d = _named(parts[1:]); u = d.get("u") or d.get("ul") or ""
        return ((pos[0].strip() if pos else "") + (" " + u if u else "")).strip()
    if name in ("convert", "cvt"):                  # 10|km|mi: the number and its first unit
        return " ".join(p.strip() for p in pos[:2])
    if name in ("sup", "sub"): return pos[0].strip() if pos else ""
    if name == "oldstyledate":                      # day, month, year (new style), then the old-style day
        return (" ".join(p.strip() for p in pos[:2]) + (", " + pos[2].strip() if len(pos) > 2 and pos[2].strip() else "")).strip()
    if name in DATES:                               # 1939|4|7 is written as on the page: 7 красавіка 1939
        n = [p.strip() for p in pos if p.strip().isdigit()]
        if len(n) >= 3 and 1 <= int(n[1]) <= 12: return f"{int(n[2])} {MONTHS[int(n[1]) - 1]} {n[0]}"
        if len(n) == 2 and 1 <= int(n[1]) <= 12: return f"{MONTHS[int(n[1]) - 1]} {n[0]}"
        return n[0] if n else ""
    if name == "e": return "×10" + pos[0].strip().translate(_SUP) if pos else ""
    if name in ("circa", "c."): return "каля " + (pos[0].strip() if pos else "")
    if name == "music": return {"flat": "♭", "b": "♭", "sharp": "♯", "#": "♯", "natural": "♮"}.get(pos[0].strip(), "") if pos else ""
    if name in ("ditto", "rvh", "running header", "runningheader", "rh/5", "letter position", "smallrefs", "overfloat right"): return ""
    if name == "chem": return "".join(p.strip() for p in pos)            # {{chem|C|2|H|2}}
    if name in FLAGS:                               # flag and country name: the name is kept when it is written in Belarusian
        return pos[0].strip() if pos and KAW.search(pos[0]) else ""
    if INLINE is not None:
        s = m.string; a = s.rfind("\n", 0, m.start()) + 1; b = s.find("\n", m.end()); b = len(s) if b < 0 else b
        before, after = s[a:m.start()], s[m.end():b]
        if re.search(r"\w", re.sub(r"^[*#:;|!\s]+", "", before)) and not before.lstrip().startswith(("|", "!")):
            INLINE[name] += 1
            if INLINE[name] <= 3: INLINE["~" + name + "~" + (before[-60:] + "{{" + raw[:80] + "}}" + after[:40]).replace("\n", " ")] = 0
    if counts is not None:
        lost = len(KAW.findall(" ".join(pos)))
        if lost >= 3: counts[name] += lost
    return ""

_HEADING = re.compile(r"^\s*(={1,6})\s*(.*?)\s*\1\s*$")

def strip(text, counts=None, drop_tables=True, title=None, marks=False):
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
        t, n = _TPL.subn(lambda m: _template(m, counts, title), t)
        if not n: break
    if drop_tables:
        for _ in range(4):
            t, n = _TABLE.subn(PB, t)
            if not n: break
    t = _EXT.sub(lambda m: m.group(1), t)
    t = _URL.sub("", t)
    t = re.sub(r"</?(p|div|center|blockquote|li|ul|ol|table|tr|td|th|h[1-6]|hr|dd|dt|dl)\b[^<>]*>", PB, t, flags=re.I)
    t = _TAG.sub("", t)
    t = _BROKEN_REF.sub("", t)
    t = html.unescape(t).replace(" ", " ")
    t = re.sub(r"'{2,5}", "", t)
    t = re.sub(r"__[A-ZЀ-ӿ_]+__", "", t)
    t = re.sub(r"\{\{|\}\}|\[\[|\]\]", "", t)        # unbalanced leftovers
    hm, lm = (HEAD_MARK, LIST_MARK) if marks else ("", "")
    out = []
    for block in re.split(r"\n\s*\n", t):
        lines = []
        for l in block.split("\n"):
            h = _HEADING.match(l)
            if h: lines.append(PB + (hm + str(len(h.group(1))) if marks else "") + h.group(2) + PB); continue
            if re.match(r"^\s*-{4,}\s*$", l): lines.append(PB); continue
            if re.match(r"^\s*(\{\||\|\}|\|-|[|!])", l): lines.append(PB); continue   # stray table rows
            b = re.match(r"^([*#:;]+)\s*(.*)$", l)
            if b:
                k = b.group(1)
                lines.append(PB + (hm + "7" if k == ";" and marks else lm if k[-1] in "*#" else "") + b.group(2) + PB)
            else:
                lines.append(l)
        out.append(" ".join(lines))
    t = PB.join(out)
    paras = []
    for p in re.split(r"\n\s*\n", t):
        p = "\n".join(x for x in (re.sub(r"[ \t]+", " ", l).strip() for l in p.replace("\n", " ").split(NL)) if x)
        if p and not (marks and re.fullmatch(HEAD_MARK + r"\d?|" + LIST_MARK, p)): paras.append(p)
    return paras

_EMPTY = re.compile(r"\s*\(\s*[;,:.\s–—-]*\s*\)|\[\s*[;,:\s]*\]|«\s*»|„\s*“|\"\s*\"")
_OPEN = re.compile(r"([(\[])\s*(?:[;,:—–]\s*)+")
_CLOSE = re.compile(r"\s*(?:[;,:]\s*)*([)\]])")
_DOUBLE = re.compile(r"([;,])(?:\s*[;,])+")

def tidy_brackets(p):
    """Repair running text after templates were dropped from it: "( )" and "(, )" go, "(; born
    1939)" becomes "(born 1939)", "a , b" becomes "a, b", "a ( b )" becomes "a (b)"."""
    for _ in range(3):
        q = _OPEN.sub(r"\1", p)
        q = re.sub(r"\s*[;,:]+\s*([)\]])", r"\1", q)
        q = re.sub(r"([(\[])[ \t]+", r"\1", q); q = re.sub(r"[ \t]+([)\]])", r"\1", q)
        q = _EMPTY.sub("", q)
        q = _DOUBLE.sub(r"\1", q)
        q = re.sub(r"([—–])(?:[ \t]*[—–])+", r"\1", q)                 # "X — — a town": a name was dropped between the dashes
        q = re.sub(r"[ \t]+([,;.!?:])(?=\s|$)", r"\1", q)
        q = re.sub(r"[ \t]{2,}", " ", q)
        if q == p: break
        p = q
    return "\n".join(l.strip() for l in p.split("\n") if l.strip())


def dump_pages(path):
    """Yield (page id, title, namespace, wikitext, is_redirect) from a pages-articles dump."""
    for _, el in ET.iterparse(bz2.open(path, "rb")):
        if el.tag.endswith("}page"):
            tx = el.find("./{*}revision/{*}text")
            yield (el.find("./{*}id").text, el.find("./{*}title").text, int(el.find("./{*}ns").text),
                   (tx.text or "") if tx is not None else "", el.find("./{*}redirect") is not None)
            el.clear()
