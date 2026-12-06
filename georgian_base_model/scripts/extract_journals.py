"""Read the text layer of the journal PDFs: lines with their position, type size and font.

    python extract_journals.py <raw_dir> <interim_dir> [--journals a,b] [--force]

<raw_dir> is data/raw/journals (download_journals.py); <interim_dir> gets one JSON file per PDF
(<journal>/<file>.json; the Constitutional Court journal: constcourt/<issue>_<NN>.json) and
extract_stats.tsv. Only the text layer is read (PyMuPDF); a PDF without one is listed with
status "no text layer" and not used. No OCR and no model of any kind.

Per page: width, height, the rectangles of ruled tables (PyMuPDF find_tables, strategy
"lines_strict": cells drawn with lines) and the lines of text in the order of the file. Per
line: x0, y0, x1, y1, type size (the size that sets most characters of the line), flags, text.
  flag 1   the line starts with a footnote mark (a raised or small number or asterisk)
  flag 2   most of the line is bold
  flag 4   part of the line was converted from an old font
  flag 8   part of the line is in a font whose character table is broken (see below)
  flag 16  most of the line is italic
Raised numbers and asterisks (footnote marks) are taken out of the text (a space set in the
same raised style stays). Text that does not run left to right (rotated) is skipped.

Spaces that are not there on the page
  Some layout programs write a space of no width into the text layer where a word may be broken
  ("კონსტი ტუციური"). A space between two Georgian letters is taken out when it moves the
  pen by less than 0.03 of the type size and the two letters stand less than 0.07 of the type
  size apart on the page; they are counted in "joined_spaces".

Words without spaces
  A few files have no space characters; the words are only placed apart ("ციფრული
  ტრანსფორმაცია" is stored as "ციფრულიტრანსფორმაცია"). A space is written between two
  neighbouring characters of a line, at least one of them a Georgian letter, that stand 0.2
  of the type size or more apart with no space character between them.

Soft hyphens
  A soft hyphen (U+00AD) inside a line is normally an unused break point with no width; the
  cleaner takes those out. Some files use the same character for a hyphen that is printed
  ("ოპერატიულ-სამძებრო"): a soft hyphen inside a line that moves the pen by 0.15 of the type
  size or more is written as "-". At the end of a line it stays as it is.

Old (non-Unicode) Georgian fonts
  Fonts of the AcadNusx keyboard family store Georgian letters in the places of Latin letters,
  so the text layer reads "saqarTvelo" for "საქართველო". A span is converted only when its font
  is one of the families in LEGACY (matched on the font name); Latin text in any other font is
  never touched. The table was checked on the files that use these fonts against the rendered
  pages and against the vocabulary of the Unicode articles of the same journals. A
  character of such a span that is not in the table and is not a digit, space or punctuation
  mark (these fonts draw special phonetic signs there) becomes U+FFFD and is counted in
  "legacy_unknown"; Roman numerals written with I, V, X stay as they are.

Fonts with a broken character table
  Some issues of the Constitutional Court journal embed the footnote and name fonts (BPGNateli,
  AKolkhetyN) without a usable character table: Georgian text comes out as a letter soup
  ("ZJUJjQTRZ"). Such spans cannot be read; they are replaced by U+FFFD so that the cleaner can
  drop the line. A span is taken as soup when it has no Georgian letter and at least half of
  its words of 6 or more Latin letters have a capital after a small letter.
"""
import argparse, collections, glob, json, os, re, sys, unicodedata
import pymupdf

pymupdf.TOOLS.mupdf_display_errors(False)

# AcadNusx keyboard layout, shared by the families below (checked per family)
NUSX = dict(zip("abgdevzTiklmnopJrstufqRySCcZwWxjh", "აბგდევზთიკლმნოპჟრსტუფქღყშჩცძწჭხჯჰ"))
LEGACY = [                                   # (family, pattern on the font name)
    ("AcadNusx", re.compile(r"^acad\s*_?(nusx|mtavr)", re.I)),
    ("LitNusx", re.compile(r"^lit\s*_?(nusx|mtavr)", re.I)),
    ("Grigolia", re.compile(r"^grigolia", re.I)),
    ("Chveulebrivi", re.compile(r"^(new_)?chveul", re.I)),
    ("Levan", re.compile(r"^(levan[_ ]?(norm|bold|ital)|new_lvas)", re.I)),
    ("Kolhety", re.compile(r"kolk?het", re.I)),
    ("Avaza", re.compile(r"^avaza", re.I)),
    ("Geo", re.compile(r"^geo[_ -]?(times|dumba|grigolia|literaturuli|abc|academiuri|arial(?!.*unicode))", re.I)),
]
SOUP_WORD = re.compile(r"[A-Za-z`\\\[\]^_]{6,}")
KA = re.compile("[ა-ჿᲐ-Ჿ]")
MARK = re.compile(r"^[\s\d*,†‡]+$")
FLAGS = pymupdf.TEXTFLAGS_DICT & ~pymupdf.TEXT_PRESERVE_IMAGES

def family(font):
    f = font.split("+")[-1]
    for name, pat in LEGACY:
        if pat.search(f): return name
    return None

PUNCT = {'"': "„", "”": "“", "`": "„", "~": "“", "_": "–"}        # as these fonts draw them
ROMAN = re.compile(r"(?<![A-Za-z])[IVX]+(?![A-Za-z])")

def convert(text):
    """Old-font text to Unicode. Returns (text, number of letters that are not in the table).
    Roman numerals written with I, V, X stay. Any other letter outside the table (these fonts
    draw special phonetic signs there) becomes U+FFFD, so that the cleaner drops the paragraph."""
    keep = set()
    for m in ROMAN.finditer(text): keep.update(range(m.start(), m.end()))
    out, unknown = [], 0
    for k, ch in enumerate(text):
        if ch in NUSX: out.append(NUSX[ch])
        elif ch in PUNCT: out.append(PUNCT[ch])
        elif ch.isalpha() and k not in keep:
            unknown += 1; out.append("\ufffd")
        else: out.append(ch)
    return "".join(out), unknown

def is_soup(text):
    if KA.search(text) or re.search(r"[%=]|://|www\.|\.pdf|\.com|\.org|\.ge\b", text): return False
    w = SOUP_WORD.findall(text)
    if not w: return False
    bad = sum(1 for x in w if re.search(r"[a-z`\\\[\]^_][A-Z]", x))
    return bad >= 0.5 * len(w)

def span_texts(spans):
    """The text of each span of a line, without the spaces of no width inside Georgian words
    with a space where words are only placed apart, and with printed soft hyphens as "-".
    Returns (texts, number of spaces taken out)."""
    cs = [(c["c"], c["origin"][0], c["bbox"][0], c["bbox"][2], s["size"], n)
          for n, s in enumerate(spans) for c in s["chars"]]
    out, gone = [[] for _ in spans], 0
    def ka(c): return "ა" <= c <= "ჰ"
    for k, (ch, ox, x0, x1, size, n) in enumerate(cs):
        # words that are only placed apart, with no space character between them
        if k and not ch.isspace() and not cs[k - 1][0].isspace() and (ka(ch) or ka(cs[k - 1][0])) \
                and x0 - cs[k - 1][3] >= 0.2 * size:
            out[n].append(" ")
        if ch == " " and 0 < k < len(cs) - 1:
            a, b = cs[k - 1], cs[k + 1]
            if "ა" <= a[0] <= "ჰ" and "ა" <= b[0] <= "ჰ" and abs(b[1] - ox) < 0.03 * size \
                    and -0.3 * size < b[2] - a[3] < 0.07 * size:
                gone += 1; continue
        if ch == "\u00ad" and k < len(cs) - 1 and cs[k + 1][0].strip() and cs[k + 1][1] - ox >= 0.15 * size:
            ch = "-"                                   # a soft hyphen that is printed inside the line
        out[n].append(ch)
    return ["".join(o) for o in out], gone

def read_pdf(path):
    doc = pymupdf.open(path)
    pages, fonts, legacy = [], collections.Counter(), collections.Counter()
    unknown = soup = chars = joined = 0
    for page in doc:
        r = page.rect
        tables = []
        try:
            for t in page.find_tables(strategy="lines_strict").tables:
                if t.row_count >= 2 and t.col_count >= 2: tables.append([round(v, 1) for v in t.bbox])
        except Exception:
            pass
        lines = []
        for b in page.get_text("rawdict", flags=FLAGS)["blocks"]:
            for l in b.get("lines", []):
                if abs(l["dir"][0] - 1) > 0.01 or abs(l["dir"][1]) > 0.01: continue        # rotated text
                texts, gone = span_texts(l["spans"])
                joined += gone
                spans = [dict(s, text=t) for s, t in zip(l["spans"], texts) if t]
                if not spans: continue
                top = max(s["size"] for s in spans)
                size, parts, flag, first = collections.Counter(), [], 0, True
                bold = ital = n = 0
                for s in spans:
                    t = s["text"]
                    raised = (s["flags"] & 1) or s["size"] < 0.8 * top
                    if raised and t.strip() and MARK.match(t):         # footnote mark
                        if first: flag |= 1
                        first = False
                        if t != t.strip(): parts.append(" ")           # the space set with the mark stays
                        continue
                    fam = family(s["font"])
                    if fam:
                        t, u = convert(t); unknown += u
                        k = len(t.strip()); legacy[fam] += k
                        if k: flag |= 4
                    elif is_soup(t):
                        soup += len(t); t = "�"; flag |= 8
                    k = len(t.strip())
                    if k:
                        first = False; size[round(s["size"], 1)] += k; n += k
                        fonts[fam or s["font"].split("+")[-1]] += k
                        bold += k if s["flags"] & 16 or "bold" in s["font"].lower() else 0
                        ital += k if s["flags"] & 2 else 0
                    parts.append(t)
                text = unicodedata.normalize("NFC", "".join(parts)).replace("\t", " ")
                if not text.strip(): continue
                if n and bold > n / 2: flag |= 2
                if n and ital > n / 2: flag |= 16
                x0, y0, x1, y1 = l["bbox"]
                if any(o[6] == text and abs(o[0] - x0) < 3 and abs(o[1] - y0) < 3 for o in lines[-8:]):
                    continue                                           # bold made by printing the same words several times
                lines.append([round(x0, 1), round(y0, 1), round(x1, 1), round(y1, 1),
                              size.most_common(1)[0][0] if size else round(top, 1), flag, text])
                chars += n
        pages.append({"w": round(r.width, 1), "h": round(r.height, 1), "tables": tables, "lines": lines})
    return {"pages": pages, "fonts": dict(fonts.most_common(12)), "legacy": dict(legacy), "legacy_unknown": unknown,
            "soup_chars": soup, "joined_spaces": joined, "chars": chars}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("raw"); ap.add_argument("interim"); ap.add_argument("--journals"); ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    js = a.journals.split(",") if a.journals else sorted(d for d in os.listdir(a.raw) if os.path.isdir(f"{a.raw}/{d}"))
    rows = []
    for j in js:
        os.makedirs(f"{a.interim}/{j}", exist_ok=True)
        pdfs = sorted(glob.glob(f"{a.raw}/{j}/*.pdf") + glob.glob(f"{a.raw}/{j}/*/*.pdf"))
        for p in pdfs:
            rel = os.path.relpath(p, f"{a.raw}/{j}")
            name = rel[:-4].replace(os.sep, "_")
            out = f"{a.interim}/{j}/{name}.json"
            if os.path.exists(out) and not a.force:
                d = json.load(open(out, encoding="utf-8"))
            else:
                try:
                    d = read_pdf(p)
                except Exception as e:
                    d = {"pages": [], "fonts": {}, "legacy": {}, "legacy_unknown": 0, "soup_chars": 0, "joined_spaces": 0, "chars": 0, "error": repr(e)[:100]}
                json.dump(d, open(out, "w", encoding="utf-8"), ensure_ascii=False)
            n = len(d["pages"])
            status = "error: " + d["error"] if d.get("error") else "no text layer" if d["chars"] < 100 * max(n, 1) else "text"
            rows.append([j, name, str(n), str(d["chars"]), status, json.dumps(d["legacy"], ensure_ascii=False),
                         str(d["legacy_unknown"]), str(d["soup_chars"]), str(d.get("joined_spaces", 0)), json.dumps(d["fonts"], ensure_ascii=False)])
        print(j, len(pdfs), "PDF files", flush=True)
    with open(f"{a.interim}/extract_stats.tsv", "w", encoding="utf-8") as o:
        o.write("journal\tfile\tpages\tchars\tstatus\tlegacy_chars\tlegacy_unknown\tsoup_chars\tjoined_spaces\tfonts\n")
        for r in rows: o.write("\t".join(r) + "\n")

if __name__ == "__main__":
    main()
