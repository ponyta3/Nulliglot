"""Clean Hindi Wikipedia (and Wikibooks, Wikiversity): one plain text file per page that is kept.

    python clean_wikipedia.py <...-pages-articles.xml.bz2> <out_dir> <wikipedia_origin.tsv | none>
                              <excluded.tsv> [--project wikipedia|wikibooks|wikiversity]
                              [--min-hindi 0.9] [--min-words N] [--jobs 8]

Main-namespace pages that are not redirects. Adapted from the Georgian cleaner
(georgian_base_model/scripts/clean_wikipedia.py): the same steps, with the Hindi headings,
labels, titles and notices, and one added check for the language (condition 1).

TEXT (all projects)
  - The tail sections that only list footnotes, literature, links and pictures are cut
    (STOP below: सन्दर्भ, बाहरी कड़ियाँ, इन्हें भी देखें, टिप्पणी, चित्र दीर्घा, ...).
  - Wiki markup, templates (infoboxes, navigation boxes, citations, coordinates, flags),
    references, tables, galleries, code, images with their captions and category links are
    removed (wikitext.py).
  - Names in other languages are removed where they are marked as such: {{lang-en|...}},
    "(अंग्रेज़ी: Carol Ann Duffy; ...)", and a bracket that holds only foreign-script words,
    unless it is an abbreviation in capitals such as (NBA). What is left of the bracket is tidied.
  - A paragraph is kept when at least 90% of its words are in Devanagari (condition 11;
    Roman numerals such as XIX are counted as numbers, not as words) and, for 12 words or
    more, at least 10% of its words are Hindi function words and it has no Sanskrit endings
    (condition 1; textutil.is_hindi). This drops Sanskrit verses, quotations in Marathi or
    Nepali and bare lists of names.
  - A paragraph that held a formula (<math>, <chem>) is dropped: it cannot be written as
    text and the sentence around it would have a hole.
  - List items (lines starting with * or #): Wikipedia keeps only items that read as a
    sentence (LIST_MIN Hindi words or more, ending in । . ! ? or ;) and are not a book or
    article reference; names, credits, track lists and bare links go. Wikibooks and
    Wikiversity keep items of 4 words or more.
  - A heading is kept only when text follows it.
EXCLUSIONS (Wikipedia; the first that applies, counted separately in SUMMARY.tsv)
  disambiguation page       page_props of the dump
  translation tool          any revision carries a Content Translation tag (condition 4)
  language-model paste      a revision carries an editcheck-llm-paste tag (condition 4)
  created by a bot          the first revision was made by an account with the bot flag or a
                            bot name: text generated from a data table (condition 4)
  translation or copy notice  the page carries {{ख़राब अनुवाद}}, {{अनुवाद}}, {{हिन्दी नहीं}},
                            {{कॉपी पेस्ट}} or one of their other names (NOTICE below)
  year or date page         the title is a year, decade, century, day or month, a line of
                            latitude or longitude, or "<year> में ..."
  list page                 the title has सूची (list) as a word
  template stub             an article under 150 words written from a sentence pattern that
                            many articles share (villages, stations, years; see STUB below)
  not Hindi prose           50 words or more, of which under 12% are Hindi function words
  under MIN words           fewer Hindi words of running text than --min-words
Wikibooks and Wikiversity have no origin table ("none"); they drop pages under --min-words
and pages that are not Hindi prose.
Writes <out_dir>/<page id>.txt (title, blank line, paragraphs separated by blank lines),
<out_dir>/clean_stats.tsv (one row per page), <out_dir>/dropped_templates.tsv,
<out_dir>/SUMMARY.tsv, and <excluded.tsv> (page id, title, reason, words) for every page
left out.
"""
import argparse, collections, multiprocessing, os, re, sys
import wikitext
from textutil import DEVW, hindi_share, is_hindi, nwords, tidy

D = "ऀ-ॿ"                                      # Devanagari, for the patterns below

# ---------------------------------------------------------------- tail sections
STOP = {"सन्दर्भ", "संदर्भ", "सन्दर्भ सूची", "संदर्भ सूची", "सन्दर्भ ग्रन्थ", "संदर्भ ग्रंथ", "सन्दर्भ ग्रंथ", "सन्दर्भ और टिप्पणियाँ",
        "सन्दर्भ एवं टिप्पणियाँ", "संदर्भ और टिप्पणियाँ", "टिप्पणी और सन्दर्भ", "टिप्पणियाँ और सन्दर्भ", "सन्दर्भ एवं टीका", "उद्धरण",
        "बाहरी कड़ियाँ", "बाहरी कड़ियां", "बाहरी कडियाँ", "बाहरी कडियां", "बाहरी कड़ी", "बाहरी कड़िया", "बाह्य कड़ियाँ", "बाह्य कड़ियां",
        "बाह्य कड़ीयाँ", "बाह्य कडियाँ", "बाह्य सूत्र", "बाहरी सूत्र", "बाहरी लिंक", "बाहरी लिंक्स", "बाहरी संबंध", "बाहरी सम्बन्ध", "बाहरी जोड़",
        "बाहरी कड़ियाँ एवं स्रोत", "इन्हें भी देखें", "इन्हें भी देखे", "इन्हे भी देखें", "इन्हें भी देखिए", "इन्हें भी देखिये", "यह भी देखें",
        "यह भी देखे", "यह भी देखिए", "यह सभी देखें", "ये भी देखें", "इसे भी देखें", "और देखें", "देखें", "यह भी पढ़ें", "इन्हें भी पढ़ें",
        "टिप्पणी", "टिप्पणियाँ", "टिप्पणियां", "टिप्पणीसूची", "टीका टिप्पणी", "पाद टिप्पणी", "पादटिप्पणी", "पादटिप्पणियाँ", "फुटनोट", "फुटनोट्स",
        "नोट", "नोट्स", "स्रोत", "स्त्रोत", "स्रोत और टिप्पणियाँ", "प्राथमिक स्रोत", "द्वितीयक स्रोत", "ग्रन्थसूची", "ग्रंथसूची", "ग्रन्थ सूची",
        "ग्रंथ सूची", "सन्दर्भग्रन्थ", "चित्र दीर्घा", "चित्रदीर्घा", "चित्र वीथिका", "चित्र वीथी", "चित्रशाला", "चित्र गैलरी", "गैलरी", "दीर्घा",
        "छवि दीर्घा", "चित्र", "चित्रावली", "आगे पढ़ें", "आगे पढ़ने के लिए", "अग्रिम पठन", "अतिरिक्त पठन", "अधिक पठन", "और पढ़ें", "आगे अध्ययन के लिए",
        "पठनीय", "पठनीय सामग्री", "मानचित्र", "नक्शा", "स्टेशन नक्शा", "फिल्मोग्राफी", "फ़िल्मोग्राफ़ी", "डिस्कोग्राफी",
        "references", "reference", "external links", "see also", "notes", "further reading", "sources", "bibliography", "gallery",
        "footnotes", "citations"}
HEAD = re.compile(r"^(={2,6})\s*(.*?)\s*\1\s*$", re.M)

def stop_heading(name):
    name = tidy(re.sub(r"[\[\]'{}]|<[^>]*>", "", name)).strip(" :.-").lower()
    return name in STOP

def cut_sections(text):
    """Remove the sections whose heading is a STOP heading (up to the next heading of the same or a higher level)."""
    out, pos, skip = [], 0, 0
    for m in HEAD.finditer(text):
        if not skip: out.append(text[pos:m.start()])
        lvl = len(m.group(1))
        if skip and lvl <= skip: skip = 0
        if not skip and stop_heading(m.group(2)): skip = lvl
        if not skip: out.append(m.group(0))
        pos = m.end()
    if not skip: out.append(text[pos:])
    return "".join(out)

# ---------------------------------------------------------------- paragraph rules
FORMULA = "\x06"
MATH = re.compile(r"<(math|chem|ce)\b[^>]*>.*?</\1\s*>|\{\{\s*(?:math|mvar|tmath)\s*\|[^{}]*\}\}", re.S | re.I)
ROMAN = re.compile(r"\b[IVXLCDM]+\b|[²³¹⁰-⁹₀-₉]")      # Roman numerals; raised and lowered digits (किमी²)
# language labels written by hand before a foreign name, as {{lang-en}} prints them
LABELS = ("अंग्रेज़ी|अंग्रेज़ी|अंग्रेजी|अँग्रेज़ी|अँग्रेजी|अंग्रेजी़|अग्रेज़ी|आंग्ल|इंग्लिश|इंगलिश|जर्मन|फ्रांसीसी|फ़्रांसीसी|फ़्रांसिसी|फ्रेंच|फ़्रेंच|"
          "इतालवी|इटालियन|स्पेनिश|स्पेनी|स्पैनिश|पुर्तगाली|लैटिन|लातिन|लातीनी|यूनानी|ग्रीक|रूसी|अरबी|फ़ारसी|फारसी|उर्दू|चीनी|जापानी|कोरियाई|"
          "तुर्की|डच|पोलिश|स्वीडिश|हिब्रू|इब्रानी|बंगाली|बांग्ला|बाङ्ला|तमिल|तेलुगु|मलयालम|कन्नड़|मराठी|गुजराती|पंजाबी|नेपाली|सिंहली|तिब्बती|"
          "बर्मी|थाई|वियतनामी|मलय|इंडोनेशियाई|कैटलन|चेक|हंगेरियाई|हंगेरियन|फिनिश|नॉर्वेजियाई|डेनिश|यूक्रेनी|सर्बियाई|क्रोएशियाई|रोमानियाई|"
          "वानस्पतिक नाम|वैज्ञानिक नाम|जीववैज्ञानिक नाम|द्विपद नाम|मूल नाम|मूल शीर्षक|स्टेशन कोड|कोड|संक्षेप|आईएटीए|आईसीएओ")
FOREIGN = r"A-Za-zÀ-ɏͰ-ϿЀ-ӿ԰-֏א-ۿݐ-ݿঀ-෿฀-࿿぀-ヿ㐀-鿿가-힯"
# "अंग्रेज़ी: Carol Ann Duffy" inside a bracket, up to the next ; , or the end of the bracket
GLOSS = re.compile(r"(?<=[(;,])\s*(?:" + LABELS + r")(?:\s+(?:में|भाषा|भाषा में|नाम))?\s*[.:：\-–]?\s*(?=[^" + D + r"();,]*[" + FOREIGN +
                   r"])[^" + D + r"();]{2,120}?(?=[;)]|,\s*[" + D + r"])")
# a bracket with foreign-script words only (not an abbreviation in capitals or a formula)
FBRACKET = re.compile(r"\s*\(([^()" + D + r"]{2,200})\)")
LOWER = re.compile(r"[a-zà-ɏα-ωа-ӿ԰-֏א-ۿݐ-ݿঀ-෿฀-࿿぀-ヿ㐀-鿿가-힯]{2}")
CITATION = re.compile(r"पृ\.|पृ॰|पृष्ठ ?[\d०-९]|ISBN|ISSN|आई॰?एस॰?बी॰?एन|प्रकाशन|प्रकाशक|संस्करण|//|[,.] ?[\d०-९]{4} ?\.?;?$|Vol\.|pp?\.")
SENT_END = re.compile(r"[।॥.!?;][\"“”»)'’]*$")
LIST_MIN = 10
# pronunciation in phonetic letters: [miˈʃɛl fuˈko], /ˈɪŋɡlənd/, with a label before it
IPA = re.compile(r"(?:IPA|उच्चारण)?:?\s*(?:\[[^\[\]]*[ˈˌɪəʃʒŋɔɛæɐθʎɣɾːɑʊʁχɨɫɲɕʑɒʌðβɡ][^\[\]]*\]|/[^/\s][^/]*[ˈˌɪəʃʒŋɔɛæɐθʎɣɾːɑʊʁχɨɫɲɕʑɒʌð][^/]*/)")
REFNUM = re.compile(r"\s*\[(?:[\d०-९]{1,3}|[a-z])\](?:\[(?:[\d०-९]{1,3}|[a-z])\])*")      # reference numbers typed by hand: [1], [14][4]
LINE_MARK = re.compile(r"^[*#:;]+\s*")
CONNECT = re.compile(r"(?:(?<=\()|[;,])\s*(?:और|या|तथा|एवं|अथवा)\s*(\))")     # "(...; और)": the names joined by "and" were dropped
STRAY_NS = re.compile(r"^(?:श्रेणी|category|चित्र|फ़ाइल|फ़ाइल|फाइल|file|image)\s*:", re.I)

def _fbracket(m):
    t = m.group(1)
    return "" if LOWER.search(ROMAN.sub("", t)) else m.group(0)

def hindi(p, share):
    return is_hindi(ROMAN.sub("", p), share)

def clean_page(title, text, lost, project="wikipedia", share=0.9):
    """Markup to text. Returns (paragraphs, body words, dropped), where paragraphs is the list
    of kept paragraphs (headings included), body words counts the Hindi words outside
    headings, and dropped counts the words lost to each paragraph rule."""
    drop = collections.Counter()
    text = MATH.sub(FORMULA, cut_sections(text))
    items = []                                           # (kind, level, text)
    for p in wikitext.strip(text, lost, title=title, marks=True):
        kind, level = "P", 0
        if p[0] == wikitext.HEAD_MARK: kind, level, p = "H", int(p[1]), p[2:]
        elif p[0] == wikitext.LIST_MARK: kind, p = "L", p[1:]
        p = "\n".join(x for x in (LINE_MARK.sub("", tidy(l)) for l in p.split("\n")) if x)
        if STRAY_NS.match(p): continue                   # a category or file link with damaged brackets
        p = REFNUM.sub("", IPA.sub("", p))
        if kind != "H":
            q = FBRACKET.sub(_fbracket, GLOSS.sub("", p))
            if q != p: drop["foreign names in brackets (words are Hindi labels only)"] += nwords(p) - nwords(q); p = q
        p = wikitext.tidy_brackets(CONNECT.sub(r"\1", p))
        p = re.sub(r"^[\s—–\-:;,.•·*]+", "", p) if kind != "H" else p.strip(" :")
        if not p: continue
        w = nwords(p)
        if FORMULA in p:
            drop["paragraph with a formula"] += w; continue
        if not hindi(p, share):
            if w: drop["paragraph under 90% Devanagari words, or not Hindi (function words, Sanskrit endings)"] += w
            continue
        if kind == "L" and project == "wikipedia" and (w < LIST_MIN or not SENT_END.search(p) or CITATION.search(p)):
            drop["list item that is not a sentence"] += w; items.append(("X", 0, "")); continue
        if kind == "L" and project != "wikipedia" and w < 4:
            drop["list item that is not a sentence"] += w; items.append(("X", 0, "")); continue
        items.append((kind, level, p))
    # a sentence ending in a colon that introduced a list or table which is gone
    for i, (kind, level, p) in enumerate(items):
        if kind == "P" and p.endswith((":", ":-", ":–")) and (i + 1 == len(items) or items[i + 1][0] in "XH"):
            drop["sentence introducing a removed list"] += nwords(p); items[i] = ("X", 0, "")
    items = [x for x in items if x[0] != "X"]
    kept, body = [], 0                                   # a heading stays only when text follows it
    for i, (kind, level, p) in enumerate(items):
        if kind == "H":
            ok = False
            for k2, l2, _ in items[i + 1:]:
                if k2 != "H": ok = True; break
                if l2 <= level: break
            if not ok:
                drop["heading with nothing under it"] += nwords(p); continue
        else:
            body += nwords(p)
        kept.append(p)
    return kept, body, drop

# ---------------------------------------------------------------- page rules
N = r"[\d०-९]"
MONTHS = "जनवरी|फ़रवरी|फ़रवरी|फरवरी|मार्च|अप्रैल|मई|जून|जुलाई|अगस्त|सितंबर|सितम्बर|अक्टूबर|अक्तूबर|नवंबर|नवम्बर|दिसंबर|दिसम्बर"
BC = r"(?: ?(?:ईसा पूर्व|ईसापूर्व|ई\.? ?पू\.?|ई॰ ?पू॰|ईसवी|ई\.|ई॰))?"
DATE_TITLE = re.compile(rf"^{N}{{1,4}}{BC}$|^{N}+ का दशक{BC}$|^{N}+(?:वीं|वी|ली|री|थी|ठी|वाँ|वां)? ?(?:शताब्दी|सदी|सहस्राब्दी){BC}$|"
                        rf"^{N}{{1,2}} (?:{MONTHS})$|^(?:{MONTHS}) {N}{{4}}$|^{N}+ (?:रेखांश|अक्षांश) |^{N}{{3,4}} (?:में|की|के|का) \S")
LIST_TITLE = re.compile(r"(?:^| )(?:सूची|सूचियाँ|सूचियां|तालिका)(?:$| |\))")

NOTICE = re.compile(r"\{\{\s*(?:साँचा:|template:)?\s*(ख़राब अनुवाद|ख़राब अनुवाद|खराब अनुवाद|अनुवाद|अनुवादित कचरा|गूगल अनुवादित|मशीनी अनुवाद|अनुवाद[ _]आधार|"
                    r"हिन्दी नहीं|हिंदी नहीं|कॉपी पेस्ट|translation|translate|bad translation|rough translation|cleanup translation|"
                    r"not hindi|copypaste|copy paste)\s*[|}]", re.I)
def notice_reason(name):
    n = name.lower()
    if "कॉपी" in n or "copy" in n: return "copy-and-paste notice"
    if "नहीं" in n or "not hindi" in n: return "not-in-Hindi notice"
    return "translation notice"

def page_rule(title, o):
    """First exclusion that applies from the origin table and the title, or ''."""
    if o is not None:
        if o["disambiguation"]: return "disambiguation page"
        if o["translation_tags"]: return "translation tool"
        if o["other_tags"]: return "language-model paste"
        if o["bot"]: return "created by a bot"
    if o is None: return ""                          # Wikibooks, Wikiversity: no title rules
    if DATE_TITLE.search(title): return "year or date page"
    if LIST_TITLE.search(title): return "list page"
    return ""

# STUB: articles written from a fixed sentence pattern (villages of one block, railway
# stations, years, asteroids). Many were made by human accounts, so the creator does not
# identify them. Every article under STUB_MAX words is turned into a skeleton: numbers become
# 0, Latin words L, words of the title T. An article is a template stub when STUB_SHARE of
# its four-word sequences occur in STUB_DF or more articles.
STUB_MAX, STUB_DF, STUB_SHARE = 150, 50, 0.6
_TOK = re.compile(r"[ऀ-ॣॱ-ॿ]+|[\d०-९]+|[A-Za-z]+")

def skeleton(title, kept):
    tw = {w[:4] for w in DEVW.findall(title) if len(w) >= 3}
    body = kept[1:] if kept and kept[0] == title else kept
    m = ["0" if w[0].isdigit() else "L" if w[0] < "ऀ" else "T" if w[:4] in tw else w for w in _TOK.findall(" ".join(body))]
    return {" ".join(m[i:i + 4]) for i in range(len(m) - 3)}

FUNCTION_MIN_WORDS, FUNCTION_MIN = 50, 0.12

_ARGS = None
def _work(job):
    pid, title, text = job
    lost = collections.Counter()
    kept, body, drop = clean_page(title, text, lost, _ARGS.project, _ARGS.min_hindi)
    m = NOTICE.search(text)
    return pid, title, kept, body, drop, lost, notice_reason(m.group(1)) if m else ""

def _init(a):
    global _ARGS
    _ARGS = a

def pages(dump):
    for pid, title, ns, text, red in wikitext.dump_pages(dump):
        if ns == 0 and not red: yield pid, title, text

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dump"); ap.add_argument("out"); ap.add_argument("origin"); ap.add_argument("excluded")
    ap.add_argument("--project", default="wikipedia", choices=["wikipedia", "wikibooks", "wikiversity"])
    ap.add_argument("--min-hindi", type=float, default=0.9)
    ap.add_argument("--min-words", type=int, default=0)
    ap.add_argument("--jobs", type=int, default=8)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True); os.makedirs(os.path.dirname(a.excluded) or ".", exist_ok=True)
    for f in os.listdir(a.out):                          # files of an earlier run
        if re.fullmatch(r"\d+\.txt", f): os.remove(f"{a.out}/{f}")
    origin = None
    if a.origin != "none":
        origin = {}
        with open(a.origin, encoding="utf-8") as f:
            head = f.readline().rstrip("\n").split("\t")
            for l in f:
                r = dict(zip(head, l.rstrip("\n").split("\t"))); origin[r["page_id"]] = r
    docs = collections.Counter(); words = collections.Counter(); lost = collections.Counter(); para = collections.Counter()
    with multiprocessing.Pool(a.jobs, _init, (a,)) as pool:
        results = list(pool.imap(_work, pages(a.dump), chunksize=100))
    # page rules, then the template-stub rule, which needs every short article at once
    reason, grams, df = {}, {}, collections.Counter()
    for pid, title, kept, body, drop, lo, notice in results:
        o = origin.get(pid) if origin is not None else None
        reason[pid] = "not in the origin table" if origin is not None and o is None else page_rule(title, o)
        if not reason[pid] and notice: reason[pid] = notice
        if a.project == "wikipedia" and not reason[pid] and body < STUB_MAX:
            grams[pid] = skeleton(title, kept); df.update(grams[pid])
    for pid, g in grams.items():
        if g and sum(1 for x in g if df[x] >= STUB_DF) >= STUB_SHARE * len(g): reason[pid] = "template stub"
    del grams, df
    with open(f"{a.out}/clean_stats.tsv", "w", encoding="utf-8") as rep, \
         open(a.excluded, "w", encoding="utf-8") as exc:
        rep.write("id\tstatus\tparas\twords\ttitle\tbody_words\tfunction_word_share\n")
        exc.write("page_id\ttitle\treason\twords\n")
        for pid, title, kept, body, drop, lo, notice in results:
            lost.update(lo)
            text = "\n".join(kept); w = nwords(text); fs = hindi_share(text)
            why = reason[pid]
            if not why and body >= FUNCTION_MIN_WORDS and fs < FUNCTION_MIN: why = "not Hindi prose (function words)"
            if not why and body < a.min_words: why = f"under {a.min_words} Hindi words"
            status = "dropped: " + why if why else "kept"
            if status == "kept":
                para.update(drop)
                headline = [title] if a.project == "wikipedia" and hindi(title, a.min_hindi) else []
                with open(f"{a.out}/{pid}.txt", "w", encoding="utf-8") as f:
                    f.write("\n\n".join(headline + kept) + "\n")
            else:
                exc.write(f"{pid}\t{title}\t{why}\t{w}\n")
            docs[status] += 1; words[status] += w
            rep.write(f"{pid}\t{status}\t{len(kept)}\t{w}\t{title}\t{body}\t{fs:.3f}\n")
    with open(f"{a.out}/dropped_templates.tsv", "w", encoding="utf-8") as o:
        for k, v in sorted(lost.items(), key=lambda x: (-x[1], x[0])): o.write(f"{v}\t{k}\n")
    with open(f"{a.out}/SUMMARY.tsv", "w", encoding="utf-8") as o:
        o.write("item\tdocuments\thindi_words\n")
        o.write(f"pages read (main namespace, not redirects)\t{sum(docs.values())}\t{sum(words.values())}\n")
        for k in sorted(docs, key=lambda k: (k != "kept", -docs[k], k)): o.write(f"{k}\t{docs[k]}\t{words[k]}\n")
        for k, v in sorted(para.items(), key=lambda x: (-x[1], x[0])): o.write(f"inside kept pages, removed: {k}\t\t{v}\n")
        o.write(f"inside all pages, Hindi words in dropped templates (unnamed parameters)\t\t{sum(lost.values())}\n")
    sys.stdout.write(open(f"{a.out}/SUMMARY.tsv", encoding="utf-8").read())

if __name__ == "__main__":
    main()
