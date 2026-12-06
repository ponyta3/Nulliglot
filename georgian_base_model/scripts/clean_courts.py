"""Clean the court decisions: common courts (ecd.court.ge) and the Constitutional Court (constcourt.ge).

    python clean_courts.py <legal_raw_dir> <clean_dir> --excluded-dir <dir> [--min-words 50]

<legal_raw_dir> is data/raw/legal, as filled by download_legal.py. Only the RAW crawl is read
(<legal_raw_dir>/<source>/raw/*.parquet): the filtered version of the crawl has recurring lines
deleted, so it is not a copy of the official text. The text is used on one basis only: court
acts are official documents (Article 8(1)(a) of the copyright law). So every kept document
must be an act of a court, and nothing is added to its text.

Writes <clean_dir>/ecd_court/ and <clean_dir>/const_court/: one text file per kept act
(paragraphs separated by blank lines), clean_stats.tsv (one line per document of the crawl),
SUMMARY.tsv; and in <excluded-dir>: ecd_court_excluded.tsv, const_court_excluded.tsv (every
document left out, with the reason) and const_court_kept_acts.tsv (act number, type and date of
every kept Constitutional Court act, for removing the copies published on matsne.gov.ge).

COMMON COURTS. A crawl row is the text version of one act, exactly as the site serves it
(/Decision/DecisionDocumentText): plain text, one paragraph per line, no page furniture. The
crawl gives no address or number per act, so the id is `ecd_` plus the first 12 hex digits of
the sha1 of the raw text; court, kind of case, act type, year and case number are read from
the caption of the act.

CONSTITUTIONAL COURT. A crawl row is one page /ka/judicial-acts?legal=<n>: a card (document
type, number, bench, date), then the text. Kept: the court's own acts (decision, ruling,
recording notice, conclusion, dissenting and concurring opinions of judges). Left out:
constitutional claims, constitutional submissions and amicus curiae briefs (written by the
parties, by other courts or by third persons), pages that are not Georgian.

What is removed inside an act (whole lines only; no line is rewritten except as listed below):
  - the caption (case numbers, date and place, bench, secretary, parties): everything above
    the heading of the descriptive or reasoning part when one stands in the first 60 lines,
    otherwise above the first line of 12 or more words that is not a caption field.
    Constitutional Court: everything above "name of the case" / "subject of the dispute";
  - the signatures under the act (lines of at most 4 words, and lines that start with a
    title such as "judge" or "members of the board");
  - lines that are not Georgian (textutil.is_georgian), lines with question marks in place of
    letters (damaged in the source), lines where anonymisation marks outnumber the words,
    a line that repeats the line before it;
  - common courts only: a line that still holds an identifier of a person, because the
    anonymisation of the site leaks: an 11-digit number (personal number), a mobile telephone
    number, an e-mail address, a bank account, a cadastral code, a street with a house number
    (a street and number found in 20 or more acts is the address of a court or an office and
    stays). Full names left in clear cannot be found by a safe rule and stay (survey/courts.md).
Changes inside a line:
  - letter-spaced headings are closed up ("დ ა ა დ გ ი ნ ა" becomes "დაადგინა");
  - anonymisation: the site replaces names, dates, addresses and numbers by the first letter
    or two and a run of dashes of varying length ("ზ------ ყ-----–---–-ს"). Every run of two
    or more dash characters is written as exactly three hyphens ("ზ--- ყ---ს"). No letter is
    added or removed;
  - link addresses left in angle brackets ("<https://matsne.gov.ge/...>") are removed;
  - Constitutional Court: the crawl put every raised number and every bold label on a line of
    its own. A line of one or two digits is joined to its neighbours as a raised number
    ("27", "1", "მუხლის" becomes "27¹ მუხლის"), and the labels "name of the case", "subject
    of the dispute", "participants" are joined to the line after them, as on the live page.

Documents left out, in this order: not an act of the court; not Georgian; fewer than
--min-words Georgian words left; exact duplicates (same letters); near duplicates (at least
80% of the 8-word sequences of the shorter act occur in the longer one; names, numbers and
anonymisation marks are ignored, so serial acts that differ only in party and amount count
as duplicates). The longer act is kept, then the smaller id.

Word counts: `words` counts Georgian words without the letters attached to an anonymisation
mark (in "ზ--- ყ---ს" nothing is counted).
"""
import argparse, collections, glob, hashlib, os, re, sys, zlib
import duckdb, numpy as np
from textutil import KAW, is_georgian, tidy

DASH = "-–—−‐‑"
RUN = re.compile(f"[{DASH}]{{2,}}")
MARKTOK = re.compile(r"\S*---\S*")
LINK = re.compile(r"\s*<\s*(?:https?://|www\.)[^>\s]*\s*>")
DAMAGED = re.compile(r"\?{2,}|[ა-ჰ]\?[ა-ჰ]|�")
SPACED = re.compile(f"(?<![ა-ჰ{DASH}])[ა-ჰ](?: +[ა-ჰ](?![ა-ჰ{DASH}])){{2,}}")
ODDSPACE = re.compile("[\\t\\xa0\\u2000-\\u200a\\u3000]")           # other space characters, each read as one space
ZEROW = re.compile("[\\u200b-\\u200d\\u2060\\xad\\ufeff]")
# identifiers of a person that the anonymisation left in clear: a line that holds one is removed
PERSONAL = {
    "11-digit number (personal number)": re.compile(r"(?<![\d\-.,/])\d{11}(?![\d\-/])"),
    "mobile telephone number": re.compile(r"(?<![\d\-.,/])(?:\+?995[\s-]?)?5\d{2}[\s-]?\d{2}[\s-]?\d{2}[\s-]?\d{2}(?![\d\-/])"),
    "e-mail address": re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"),
    "bank account": re.compile(r"\bGE\d{2}[A-Z]{2}\d{16}\b"),
    "cadastral code": re.compile(r"(?<!\d)\d{2}\.\d{2}\.\d{2}\.\d{3}\.\d{3}(?!\d)"),
}
# a street with a house number; the same street and number in 20 or more acts is the address of a
# court or an office (it stands in the appeal instructions) and stays
STREET = re.compile(r"(-?)([ა-ჰ]+)\.?\s*(?:ქუჩ[ა-ჰ]*|ქ\.|გამზ[ა-ჰ]*\.?|ჩიხ[ა-ჰ]*|შესახვევ[ა-ჰ]*)\s*[N№#]?\s*(\d+)(?!-*\d*---)")
LABEL = re.compile(r"^[^:\-–]{1,45}?\s*(?::|\s[-–]\s|[-–]\s)")     # "label: text" or "label - text"
SUP = str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹")
SENT = re.compile(r"(?<=[.;!?])\s+")
LISTITEM = re.compile(r"^\(?\d{1,2}[.)]")
SIGN = re.compile(r"^(?:სხდომის\s+)?(?:თავმჯდომარე|მოსამართლე|კოლეგიის წევრები|პლენუმის წევრები|კოლეგიის შემადგენლობა|"
                  r"პლენუმის შემადგენლობა|სხდომის მდივანი|საქართველოს საკონსტიტუციო სასამართლოს წევრ)")
COURT = re.compile(r"([ა-ჰ]+(?:-[ა-ჰ]+)?ის)\s+(რაიონულ|საქალაქო|სააპელაციო|მაგისტრატ)[ა-ჰ]*\s+სასამართლო|(უზენაეს)[ა-ჰ]*\s+სასამართლო")
ACT = re.compile(r"^\W*(?:დაუსწრებელი |საოქმო |დამატებითი |განმარტებითი |გამამტყუნებელი |გამამართლებელი )?"
                 r"(განჩინება|გადაწყვეტილება|განაჩენი|დადგენილება|ბრძანება|განკარგულება)\b")
ACT_EN = {"განჩინება": "ruling", "გადაწყვეტილება": "decision", "განაჩენი": "verdict", "დადგენილება": "resolution",
          "ბრძანება": "order", "განკარგულება": "order"}
MONTHS = "იანვ|თებერვ|მარტ|აპრილ|მაის|ივნის|ივლის|აგვისტ|სექტემბ|ოქტომბ|ნოემბ|დეკემბ"
DATE = re.compile(rf"(?<!\d)(?:\d{{1,2}}\s*(?:{MONTHS})[ა-ჰ]*[\s,]*((?:19|20)\d\d)(?!\d)|\d{{1,2}}[./]\d{{1,2}}[./]((?:19|20)\d\d)(?!\d)|"
                  rf"((?:19|20)\d\d)\s*წლის\s+\d{{1,2}}\s*(?:{MONTHS}))")
KIND18 = {"1": "criminal", "2": "civil", "3": "administrative"}
# headings that open a part of an act (tested on lines of at most 6 words)
P_DESC, P_REAS, P_OPER = re.compile(r"აღწერილობით|^\W*გამოარკვია\W*$"), re.compile("სამოტივაციო|სამართლებრივი შეფასება"), \
    re.compile(r"სარეზოლუციო|^\W*(?:დაადგინა|გადაწყვიტა|ადგენს|გადაწყვეტს|განაჩენი გამოიტანა)\W*$")
PARTS = ("opening", "descriptive", "descriptive and reasoning", "reasoning", "operative")
CC_ACTS = {"გადაწყვეტილება": "decision", "განჩინება": "ruling", "საოქმო ჩანაწერი": "recording notice", "დასკვნა": "conclusion",
           "განსხვავებული აზრი": "dissenting opinion", "თანმხვედრი აზრი": "concurring opinion"}
CC_NOT = {"კონსტიტუციური სარჩელი": "constitutional claim (written by the claimant)",
          "კონსტიტუციური წარდგინება": "constitutional submission (written by another court)",
          "amicus curiae": "amicus curiae brief (written by a third person)"}
CC_CARD = ("დოკუმენტის ტიპი", "ნომერი", "კოლეგია/პლენუმი", "თარიღი", "გამოქვეყნების თარიღი", "ავტორ(ებ)ი")
CC_START = re.compile(r"^(?:საქმის დასახელება|დავის საგანი)\s*:?")
CC_LABEL = re.compile(r"^(?:საქმის დასახელება|დავის საგანი|საქმის განხილვის მონაწილე[ა-ჰ]*|დავის განხილვის მონაწილე[ა-ჰ]*)\s*:$")
QUOTE = re.compile(r"[„“\"«]([^„“”\"«»]{150,})[“”\"»]")
FOREIGN = re.compile(r"ევროპულ[ა-ჰ]* სასამართლო|ადამიანის უფლებათა ევროპულ|სტრასბურგ|\bv\.|გერმანიის ფედერალურ|აშშ-ის უზენაეს|"
                     r"გაერთიანებული სამეფო|საკონსტიტუციო საბჭო")

def collapse(line):
    """Every run of two or more dash characters becomes '---'. A run that stands alone between
    spaces and is 2 or 3 characters long is a punctuation dash and is left as it is."""
    def one(m):
        s, e = m.span(); alone = (s == 0 or line[s - 1] == " ") and (e == len(line) or line[e] == " ")
        return m.group(0) if alone and e - s <= 3 else "---"
    return RUN.sub(one, line)

def marks(line):
    return line.count("---")

def real(line):
    """Georgian words of a line, without the letters attached to an anonymisation mark."""
    return KAW.findall(MARKTOK.sub(" ", line) if "---" in line else line)

def key_words(line):
    """Words used for comparing texts: at least 2 letters, no anonymised tokens, no digits."""
    return [w for w in real(line) if len(w) > 1]

class Unspacer:
    """Closes up letter-spaced words. Words of a spaced heading are told apart by the wider
    gap between them; when every gap is the same, the run is split into words of the corpus."""
    def __init__(self, vocab):
        self.vocab = vocab; self.memo = {}; self.failed = 0
    def split(self, s):
        if s not in self.memo:
            v = self.vocab; best = None
            if v[s] >= 20: best = [s]
            else:
                cuts = [(min(v[s[:i]], v[s[i:]]), [s[:i], s[i:]]) for i in range(2, len(s) - 1)]
                cuts += [(min(v[s[:i]], v[s[i:j]], v[s[j:]]), [s[:i], s[i:j], s[j:]])
                         for i in range(2, len(s) - 3) for j in range(i + 2, len(s) - 1)]
                top = max(cuts, key=lambda c: (c[0], -len(c[1])), default=None)
                if top and top[0] >= 100: best = top[1]
            self.memo[s] = best
        return self.memo[s]
    def __call__(self, line):
        """(line, ok): ok is False when a spaced run could not be resolved into words."""
        ok = True
        def one(m):
            nonlocal ok
            letters = re.findall("[ა-ჰ]", m.group(0)); gaps = [len(g) for g in re.findall(" +", m.group(0))]
            if min(gaps) < max(gaps):
                words, cur = [], letters[0]
                for g, ch in zip(gaps, letters[1:]):
                    if g > min(gaps): words.append(cur); cur = ch
                    else: cur += ch
                words.append(cur)
                if all(len(w) > 1 for w in words): return " ".join(words)
            parts = self.split("".join(letters))
            if parts is None: ok = False; return m.group(0)
            return " ".join(parts)
        return SPACED.sub(one, line), ok

def prepare(text, unspace):
    """Lines of a raw text: link residue removed, spaced headings closed up, dash runs collapsed."""
    out = []
    for x in text.split("\n"):
        x = ODDSPACE.sub(" ", ZEROW.sub("", LINK.sub("", x)))
        if SPACED.search(x): x, ok = unspace(x)
        else: ok = True
        x = collapse(tidy(x))
        if x: out.append((x, ok))
    return out

def street_keys(line):
    """Street name and house number of every address in the line; an address whose street name
    is anonymised ("პ---ის ქუჩა 8") identifies nobody and is not counted."""
    return {f"{m.group(2)} {m.group(3)}" for m in STREET.finditer(line) if not m.group(1)}

def personal_reason(line, office):
    """Name of the first personal identifier found in the line, or None."""
    for name, pat in PERSONAL.items():
        if pat.search(line): return name
    if any(k not in office for k in street_keys(line)): return "street with a house number"
    return None

def body(lines, start, cut, office=None):
    """Filter the lines from `start` on. Returns kept lines and counts the removed words in cut.
    office: street addresses that are not personal (None: the personal-identifier rule is off)."""
    end = len(lines)
    while end > start:
        x = lines[end - 1][0]
        if (len(real(x)) <= 4 and not LISTITEM.match(x)) or (SIGN.match(x) and len(real(x)) <= 12): end -= 1
        else: break
    for x, _ in lines[:start]: cut["caption"] += len(real(x))
    for x, _ in lines[end:]: cut["signatures"] += len(real(x))
    kept = []
    for x, ok in lines[start:end]:
        w = len(real(x)); why = None
        if DAMAGED.search(x): cut["line with question marks in place of letters"] += w
        elif not ok: cut["spaced heading that could not be closed up"] += w
        elif not is_georgian(x): cut["not georgian"] += w
        elif marks(x) > w: cut["more anonymisation marks than words"] += w
        elif office is not None and (why := personal_reason(x, office)):
            cut[f"line with a personal identifier left in clear: {why}"] += w; cut["__personal lines"] += 1
        elif kept and kept[-1] == x: cut["line repeated"] += w
        else: kept.append(x)
    return kept

def part_words(lines, start, kept):
    """Words of the kept lines by part of the act; the headings above `start` set the first part."""
    state = "opening"; count = collections.Counter(); keep = collections.Counter(kept)
    for i, (x, _) in enumerate(lines):
        if len(real(x)) <= 6:
            d, r, o = P_DESC.search(x), P_REAS.search(x), P_OPER.search(x)
            if o: state = "operative"
            elif d and r: state = "descriptive and reasoning"
            elif d: state = "descriptive"
            elif r and state != "operative": state = "reasoning"
        if i >= start and keep[x] > 0:
            keep[x] -= 1; count[state] += len(real(x))
    return count

def is_heading(x):
    return len(real(x)) <= 6 and bool(P_DESC.search(x) or P_REAS.search(x))

def ecd_start(lines):
    """Index of the first line of the act's text. The caption ends at the heading of the
    descriptive or reasoning part when one stands in the first 60 lines; otherwise at the
    first line of 12 or more words that is not a caption field ("label: ..."), together with
    the numbered headings right above it."""
    for i, (x, _) in enumerate(lines[:60]):
        if i >= 3 and is_heading(x): return i
    start = next((i for i, (x, _) in enumerate(lines) if len(key_words(x)) >= 12 and not
                  (LABEL.match(x) and len(key_words(LABEL.match(x).group(0))) <= 5)), len(lines))
    while start > 3 and len(real(lines[start - 1][0])) <= 6 and LISTITEM.match(lines[start - 1][0]): start -= 1
    return start

def ecd_doc(text, unspace):
    """Caption fields of one act and its prepared lines; the text is filtered later (ecd_body)."""
    lines = prepare(text, unspace); start = ecd_start(lines)
    head = [x for x, _ in lines[:max(start, 8)][:40]]; joined = " ".join(head)
    m = COURT.search(joined) or COURT.search(" ".join(x for x, _ in lines[:80]))
    if not m: court, inst = "", ""
    elif m.group(3): court, inst = "საქართველოს უზენაესი სასამართლო", "cassation"
    else:
        court = f"{m.group(1)} {m.group(2)}{'ი' if m.group(2) in ('რაიონულ', 'მაგისტრატ') else ''} სასამართლო"
        inst = "appeal" if m.group(2) == "სააპელაციო" else "first"
    n18 = re.search(r"(?<!\d)\d{18}(?!\d)", joined)
    act = next((ACT.match(x).group(1) for x in head if ACT.match(x)), "")
    if n18 and n18.group(0)[3] in KIND18: kind = KIND18[n18.group(0)[3]]
    elif "სისხლის" in joined or act == "განაჩენი": kind = "criminal"
    elif "ადმინისტრაციულ" in joined: kind = "administrative"
    elif "სამოქალაქო" in joined: kind = "civil"
    else: kind = ""
    d = DATE.search(re.sub(r"\d{12,}", " ", joined))
    year = next((g for g in d.groups() if g), "") if d else ""
    return {"lines": lines, "start": start, "court": court, "instance": inst, "kind": kind, "act": ACT_EN.get(act, ""), "year": year,
            "case": n18.group(0) if n18 else "", "operative_only": bool(re.search(r"\(\s*სარეზოლუციო ნაწილი\s*\)", joined)),
            "streets": {k for x, _ in lines[start:] for k in street_keys(x)}}

def ecd_body(d, office):
    cut = collections.Counter(); lines = d.pop("lines")
    d["paras"] = body(lines, d["start"], cut, office); d["personal_lines"] = cut.pop("__personal lines", 0)
    d["cut"] = cut; d["parts"] = part_words(lines, d["start"], d["paras"])

def cc_doc(text, unspace):
    raw = [tidy(x) for x in text.split("\n")]; raw = [x for x in raw if x]
    card = {}; i = 1
    while i + 1 < len(raw) and raw[i] in CC_CARD:
        card[raw[i]] = raw[i + 1]; i += 2
    joined = []; k = i                                   # raised numbers and bold labels back into their lines
    while k < len(raw):
        x = raw[k]
        if re.fullmatch(r"\d{1,2}", x) and joined and k + 1 < len(raw):
            nxt = raw[k + 1]; joined[-1] += x.translate(SUP) + ("" if re.match(r"[-–,.;:)]", nxt) else " ") + nxt; k += 2; continue
        if CC_LABEL.match(x) and k + 1 < len(raw) and not re.fullmatch(r"\d{1,2}", raw[k + 1]):
            joined.append(x + " " + raw[k + 1]); k += 2; continue
        joined.append(x); k += 1
    lines = prepare("\n".join(joined), unspace)
    start = next((n for n, (x, _) in enumerate(lines[:40]) if CC_START.match(x)), None)
    if start is None:
        start = next((n for n, (x, _) in enumerate(lines) if len(key_words(x)) >= 12), len(lines))
    cut = collections.Counter(); cut["card"] += sum(len(KAW.findall(x)) for x in raw[:i])
    kept = body(lines, start, cut)
    typ = card.get("დოკუმენტის ტიპი", ""); d = re.search(r"(\d{1,2})\s+([ა-ჰ]+)\s+((?:19|20)\d\d)", card.get("თარიღი", ""))
    return {"paras": kept, "cut": cut, "type": typ, "number": card.get("ნომერი", ""), "date": card.get("თარიღი", ""),
            "year": d.group(3) if d else "", "bench": card.get("კოლეგია/პლენუმი", ""), "title": raw[0] if raw else "",
            "parts": part_words(lines, start, kept)}

def other_script_share(text):
    ka = len(KAW.findall(text)); lat = len(re.findall(r"[A-Za-zА-Яа-я]{2,}", text))
    return lat / (ka + lat) if ka + lat else 1.0

def foreign_quote_words(paras):
    """Georgian words inside quotations of 150 characters or more, in paragraphs that name the
    European Court of Human Rights or a foreign court: an upper bound for translated case law."""
    n = 0
    for p in paras:
        if FOREIGN.search(p):
            for q in QUOTE.findall(p): n += len(real(q))
    return n

def sample_shingles(paras, k=8):
    w = [x for p in paras for x in key_words(p)]
    s = {zlib.crc32(" ".join(w[i:i + k]).encode()) for i in range(max(1, len(w) - k + 1))}
    return np.array(sorted(x for x in s if x % 8 == 0), dtype=np.uint32)

def dedup(docs):
    """Marks exact and near duplicates among docs with status 'kept' (longer act first)."""
    live = sorted((d for d in docs if d["status"] == "kept"), key=lambda d: (-d["words"], d["id"]))
    for d in live: d["sh"] = sample_shingles(d["paras"])
    df = collections.Counter()
    for d in live: df.update(d["sh"].tolist())
    exact, index, by_id = {}, collections.defaultdict(list), {}
    for d in live:
        h = hashlib.sha1("".join(w for p in d["paras"] for w in key_words(p)).encode()).hexdigest()
        if h in exact:
            d["status"] = f"dropped: exact duplicate of {exact[h]}"; d["dup_share"] = 1.0; continue
        s = d["sh"]; keys = [x for x in s.tolist() if df[x] <= 60]     # sequences shared by few acts point to the candidates
        cand = collections.Counter()
        for x in keys:
            for o in index.get(x, ()): cand[o] += 1
        best, share = None, 0.0
        for o, _ in sorted(cand.items(), key=lambda c: (-c[1], c[0]))[:8]:
            sh = len(np.intersect1d(s, by_id[o], assume_unique=True)) / max(1, len(s))
            if sh > share: best, share = o, sh
        d["dup_share"] = share; d["dup_of"] = best or ""
        if best and share >= 0.8 and len(s) >= 5:
            d["status"] = f"dropped: near duplicate of {best}"; continue
        exact[h] = d["id"]; by_id[d["id"]] = s
        for x in keys: index[x].append(d["id"])
    for d in live: del d["sh"]

def repetition(docs):
    """Per kept doc: share of words in sentences, and in lines, that occur in 20 or more acts
    (digits, punctuation and anonymised tokens ignored)."""
    sent, line = collections.Counter(), collections.Counter()
    def keys(d):
        ls = [(" ".join(key_words(p)), len(real(p))) for p in d["paras"]]
        ss = [(" ".join(key_words(s)), len(real(s))) for p in d["paras"] for s in SENT.split(p)]
        return ls, ss
    for d in docs:
        if d["status"] != "kept": continue
        ls, ss = keys(d); line.update({k for k, _ in ls if k}); sent.update({k for k, _ in ss if k})
    for d in docs:
        if d["status"] != "kept": continue
        ls, ss = keys(d); w = max(1, d["words"])
        d["rep_line"] = sum(n for k, n in ls if k and line[k] >= 20) / w
        d["rep_sent"] = sum(n for k, n in ss if k and sent[k] >= 20) / w
        d["rep_line_w"] = sum(n for k, n in ls if k and line[k] >= 20)
        d["rep_sent_w"] = sum(n for k, n in ss if k and sent[k] >= 20)
        d["sent_n"] = sum(1 for k, _ in ss if k); d["sent_marked"] = sum(1 for p in d["paras"] for s in SENT.split(p) if "---" in s and key_words(s))
    return sent

def finish(docs, min_words):
    for d in docs:
        d["text"] = "\n\n".join(d["paras"]); d["words"] = sum(len(real(p)) for p in d["paras"])
        d["marks"] = sum(marks(p) for p in d["paras"])
        d["letters_on_marks"] = len(KAW.findall(d["text"])) - d["words"]
        if d.get("status"): continue
        d["status"] = "kept" if d["words"] >= min_words else f"dropped: under {min_words} Georgian words"
    dedup(docs); repetition(docs)

def write(out, docs, cols, excluded_path, group, source_words):
    os.makedirs(out, exist_ok=True)
    for f in glob.glob(f"{out}/*.txt"): os.remove(f)             # a rerun leaves no file of an earlier run
    tot, cuts, parts = collections.Counter(), collections.Counter(), collections.Counter()
    with open(f"{out}/clean_stats.tsv", "w", encoding="utf-8") as rep:
        rep.write("\t".join(c for c, _ in cols) + "\n")
        for d in docs:
            if d["status"] == "kept":
                open(f"{out}/{d['id']}.txt", "w", encoding="utf-8").write(d["text"] + "\n")
                for g in ("all",) + tuple(group(d)):
                    tot[("kept", g)] += 1; tot[("kept", g, "w")] += d["words"]; tot[("kept", g, "m")] += d["marks"]
                    tot[("kept", g, "rs")] += d["rep_sent_w"]; tot[("kept", g, "rl")] += d["rep_line_w"]
                for k, v in d["cut"].items(): cuts[k] += v
                for k, v in d["parts"].items(): parts[k] += v
            else:
                key = re.sub(r" of \S+$", "", d["status"]); tot[("dropped", key)] += 1; tot[("dropped", key, "w")] += d["raw_words"]
            rep.write("\t".join(str(f(d)) for _, f in cols) + "\n")
    with open(excluded_path, "w", encoding="utf-8") as o:
        o.write("id\turl\treason\tgeorgian_words_in_crawl\tcourt_or_type\tyear\tcase_or_number\n")
        for d in docs:
            if d["status"] != "kept":
                o.write("\t".join([d["id"], d["url"], d["status"].replace("dropped: ", ""), str(d["raw_words"]),
                                   d.get("court") or d.get("type", ""), d["year"], d.get("case") or d.get("number", "")]) + "\n")
    with open(f"{out}/SUMMARY.tsv", "w", encoding="utf-8") as o:
        o.write("part\titem\tdocuments\tgeorgian_words\tanonymisation_marks_per_1000_words\tshare_of_words_in_sentences_in_20_or_more_acts\t"
                "share_of_words_in_lines_in_20_or_more_acts\n")
        o.write(f"crawl (raw)\tall documents; every Georgian letter run counted\t{len(docs)}\t{source_words}\t\t\t\n")
        for k in sorted(k for k in tot if k[0] == "kept" and len(k) == 2):
            w = tot[k + ("w",)]
            o.write(f"kept\t{k[1]}\t{tot[k]}\t{w}\t{1000 * tot[k + ('m',)] / max(1, w):.1f}\t{tot[k + ('rs',)] / max(1, w):.4f}\t"
                    f"{tot[k + ('rl',)] / max(1, w):.4f}\n")
        for k in sorted(k for k in tot if k[0] == "dropped" and len(k) == 2):
            o.write(f"excluded document (words as in the crawl)\t{k[1].replace('dropped: ', '')}\t{tot[k]}\t{tot[k + ('w',)]}\t\t\t\n")
        for k, v in sorted(cuts.items()): o.write(f"removed inside kept acts\t{k}\t\t{v}\t\t\t\n")
        for k in PARTS: o.write(f"kept words by part of the act\t{k}\t\t{parts[k]}\t\t\t\n")
    print(open(f"{out}/SUMMARY.tsv", encoding="utf-8").read())

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("raw"); ap.add_argument("out"); ap.add_argument("--excluded-dir", required=True)
    ap.add_argument("--min-words", type=int, default=50)
    a = ap.parse_args()
    os.makedirs(a.excluded_dir, exist_ok=True)
    con = duckdb.connect()
    ecd = [r[0] for r in con.sql(f"select text from read_parquet('{a.raw}/ecd-court/raw/*.parquet')").fetchall()]
    cc = con.sql(f"select url, text from read_parquet('{a.raw}/const-court/raw/*.parquet')").fetchall()
    vocab = collections.Counter()
    for t in ecd: vocab.update(KAW.findall(t))
    for _, t in cc: vocab.update(KAW.findall(t))
    unspace = Unspacer(vocab)

    # common courts
    docs = []
    for t in ecd:
        d = ecd_doc(t, unspace)
        d.update(id="ecd_" + hashlib.sha1(t.encode()).hexdigest()[:12], url="https://ecd.court.ge/Decision/DecisionDocumentText",
                 raw_words=len(KAW.findall(t)))
        docs.append(d)
    del ecd
    docs.sort(key=lambda d: d["id"])
    assert len({d["id"] for d in docs}) == len(docs)
    streets, courts = collections.Counter(), collections.Counter(d["court"] for d in docs)
    for d in docs: streets.update(d.pop("streets"))
    office = {k for k, n in streets.items() if n >= 20}
    for d in docs:
        ecd_body(d, office)
        if courts[d["court"]] < 5: d["court"] = d["instance"] = ""        # a name damaged by the anonymisation or a typing slip
        if not d["court"] and not d["act"]: d["status"] = "dropped: no court and no act type found in the caption"
    finish(docs, a.min_words)
    base = lambda d: [f"kind: {d['kind'] or 'not found'}", f"instance: {d['instance'] or 'not found'}", f"act: {d['act'] or 'not found'}",
                      f"year: {d['year'] or 'not found'}", f"court: {d['court'] or 'not found'}",
                      "operative part only" if d["operative_only"] else "full act"]
    cols = [("id", lambda d: d["id"]), ("url", lambda d: d["url"]), ("status", lambda d: d["status"]), ("court", lambda d: d["court"]),
            ("instance", lambda d: d["instance"]), ("kind", lambda d: d["kind"]), ("act", lambda d: d["act"]), ("year", lambda d: d["year"]),
            ("case_number", lambda d: d["case"]), ("operative_part_only", lambda d: int(d["operative_only"])),
            ("paras", lambda d: len(d["paras"])), ("words", lambda d: d["words"]),
            ("marks_per_1000_words", lambda d: f"{1000 * d['marks'] / max(1, d['words']):.1f}"),
            ("letters_on_marks", lambda d: d["letters_on_marks"]), ("lines_removed_personal_identifier", lambda d: d["personal_lines"]),
            ("share_words_in_sentences_in_20_acts", lambda d: f"{d.get('rep_sent', 0):.4f}"),
            ("share_words_in_lines_in_20_acts", lambda d: f"{d.get('rep_line', 0):.4f}"),
            ("sentences", lambda d: d.get("sent_n", "")), ("sentences_with_mark", lambda d: d.get("sent_marked", "")),
            ("near_duplicate_share", lambda d: f"{d.get('dup_share', 0):.3f}"), ("most_similar_act", lambda d: d.get("dup_of", "")),
            ("foreign_case_law_quote_words", lambda d: foreign_quote_words(d["paras"])),
            ("raw_words", lambda d: d["raw_words"])] + [(f"words_{p.replace(' ', '_')}", (lambda p: lambda d: d["parts"][p])(p)) for p in PARTS]
    write(f"{a.out}/ecd_court", docs, cols, f"{a.excluded_dir}/ecd_court_excluded.tsv", base, sum(d["raw_words"] for d in docs))

    # Constitutional Court
    docs = []
    for url, t in cc:
        d = cc_doc(t, unspace)
        d.update(id="cc_" + url.rsplit("=", 1)[1], url=url, raw_words=len(KAW.findall(t)))
        if d["type"] in CC_NOT: d["status"] = f"dropped: not an act of the court: {CC_NOT[d['type']]}"
        elif d["type"] not in CC_ACTS: d["status"] = f"dropped: document type not recognised ({d['type']})"
        elif other_script_share(t) > 0.5: d["status"] = "dropped: page is not Georgian"
        docs.append(d)
    docs.sort(key=lambda d: int(d["id"][3:]))
    finish(docs, a.min_words)
    base = lambda d: [f"type: {CC_ACTS[d['type']]}", f"year: {d['year'] or 'not found'}"]
    cols = [("id", lambda d: d["id"]), ("url", lambda d: d["url"]), ("status", lambda d: d["status"]),
            ("court", lambda d: "საქართველოს საკონსტიტუციო სასამართლო"), ("kind", lambda d: "constitutional"),
            ("type", lambda d: CC_ACTS.get(d["type"], d["type"])), ("year", lambda d: d["year"]), ("number", lambda d: d["number"]),
            ("date", lambda d: d["date"]), ("paras", lambda d: len(d["paras"])), ("words", lambda d: d["words"]),
            ("marks_per_1000_words", lambda d: f"{1000 * d['marks'] / max(1, d['words']):.1f}"),
            ("share_words_in_sentences_in_20_acts", lambda d: f"{d.get('rep_sent', 0):.4f}"),
            ("share_words_in_lines_in_20_acts", lambda d: f"{d.get('rep_line', 0):.4f}"),
            ("near_duplicate_share", lambda d: f"{d.get('dup_share', 0):.3f}"), ("most_similar_act", lambda d: d.get("dup_of", "")),
            ("foreign_case_law_quote_words", lambda d: foreign_quote_words(d["paras"])),
            ("raw_words", lambda d: d["raw_words"]), ("title", lambda d: d["title"])] + \
           [(f"words_{p.replace(' ', '_')}", (lambda p: lambda d: d["parts"][p])(p)) for p in PARTS]
    write(f"{a.out}/const_court", docs, cols, f"{a.excluded_dir}/const_court_excluded.tsv", base, sum(d["raw_words"] for d in docs))
    with open(f"{a.excluded_dir}/const_court_kept_acts.tsv", "w", encoding="utf-8") as o:
        o.write("id\turl\ttype\tnumber\tdate\tyear\twords\ttitle\n")
        for d in docs:
            if d["status"] == "kept":
                o.write("\t".join([d["id"], d["url"], CC_ACTS[d["type"]], d["number"], d["date"], d["year"], str(d["words"]), d["title"]]) + "\n")
    print("spaced runs that could not be closed up:", sum(1 for v in unspace.memo.values() if v is None))

if __name__ == "__main__":
    main()
