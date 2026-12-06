"""Clean the documents of the Legislative Herald of Georgia (matsne.gov.ge) held in the crawl
mewmeters/georgian-web-raw (folder data/matsne, pages fetched on 5 October 2026).

    python clean_matsne.py <raw_dir> <out_dir> --excluded <excluded.tsv> [--min-words 30] [--jobs 12]

<raw_dir> is data/raw/legal/matsne/raw, as filled by download_legal.py. The crawl is only a
copy: a document is used because it is an official document (Article 8(1)(a) of the Law of
Georgia on Copyright and Related Rights), so every document is typed from its own heading and
only official acts written in Georgian are kept. The collector's "filtered" version is not
used: it deleted every line of up to 200 characters that occurs in 20 documents, which in the
raw copy includes pieces of sentences (survey/matsne.md).

One plain text file per kept document: the title, then the paragraphs, separated by blank
lines. How a crawl line becomes a paragraph is in matsne_text.py.

Documents left out, in this order (each is counted once, under the first that applies):
  - pages that are another view of a document (address with ?impose=: first version, English
    or Russian translation, two-language view); the plain page of the same number is used;
  - empty pages, and pages that hold only a notice that the document has to be downloaded;
  - documents not in Georgian (more than half of the words in another alphabet);
  - international treaties, agreements, conventions and the like: translations into Georgian;
  - documents whose type could not be established from their heading (not shown to be an
    official act);
  - acts that only amend another act (title "... ცვლილების შეტანის შესახებ" and the like):
    their text is either the formula "in article X the words ... are replaced" or the new
    wording, which the consolidated text of the amended act already holds;
  - documents left with fewer than --min-words Georgian words;
  - exact duplicates and near duplicates (at least 80% of the 8-word sequences of the shorter
    text occur in a longer kept one): the longer text is kept, then the lower number.

Removed inside a kept document:
  - the style sheet of the page; the heading block (issuer, kind and number of the act, date,
    place) and the repeated title: the title is written once, as the first paragraph;
  - the editor's notes on amendments under an article ("საქართველოს 2005 წლის 3 ივნისის კანონი
    №1585 - სსმ I, №31, ...") and the marks of repealed provisions ("(ამოღებულია - ...)");
  - paragraphs that are not Georgian text (textutil.is_georgian: 90% of the words; this takes
    the number cells of tables), form blanks, the place and date of signing;
  - lines that are not sentences: a paragraph that does not end with . ; : ! ? and is neither a
    heading (მუხლი, თავი, ...) nor a numbered item, or one of fewer than 3 words. These are
    table cells, labels, signatures;
  - runs of table cells: a paragraph joined from six or more crawl lines, of 20 words or more,
    with fewer than 3 commas, colons or full stops per 100 words (a numbered item that ends
    with a full stop is not counted as such).
Nothing is removed for being repeated in many documents; the repetition is measured instead
(clean_stats.tsv, column repeated_share: share of the words of a document that are in
paragraphs found in 20 or more kept documents, digits ignored).

Writes <out_dir>/<document number>.txt, <out_dir>/clean_stats.tsv (one line per plain page of
the crawl), <out_dir>/SUMMARY.tsv, and the list of excluded documents with reasons.
"""
import argparse, collections, glob, hashlib, multiprocessing, os, re, sys, zlib
import numpy as np
import pyarrow.parquet as pq
import matsne_text as mt
from textutil import KAW, is_georgian, nwords, other_share, tidy

MASK = re.compile(r"\d+")
FORM = re.compile(r"_{4,}|[–—-]{5,}|\.{6,}|…{3,}|(?:\.\s){4,}")
DATE2 = re.compile(r"(\d{1,2})\s*([ა-ჰ]{3,12})\s*((?:19|20)\d\d)\s*წ")           # "12 ივნისი 2015 წ."
SIGNED = re.compile(r"^.{0,120}?(?:თბილისი|ქუთაისი|ბათუმი)\s*,?\s*(?:(?:19|20)\d\d\s*წლის\s*\d{1,2}\s*[ა-ჰ]+|\d{1,2}\s*[ა-ჰ]+\s*(?:19|20)\d\d\s*წ)"
                    r"\.?(?:\s*[№N]\s*\S+(?:\s?[IVX]+\s?ს)?)?\.?$")
OFFICE = re.compile(r"^(?:საქართველოს\s+)?(?:[ა-ჰ-]+\s+){0,5}?(?:პრეზიდენტი|პრემიერ-მინისტრი|მეთაური|თავმჯდომარე|მინისტრი|მერი|გამგებელი|უფროსი|დირექტორი)"
                    r"(?:ს მოვალეობის შემსრულებელი)?\s+(?:[ა-ჰ]\.\s?){0,2}(?:[ა-ჰ]+(?:\s[ა-ჰ]+)?)?\.?$")
ITEM = re.compile(r"^(?:\d{1,3}(?:\.\d{1,3}){0,4}[⁰¹²³⁴-⁹]*[.)]|[ა-ჰ](?:\.[ა-ჰ]){0,3}[⁰¹²³⁴-⁹]*\))\s")
HEAD = re.compile(r"^(?:მუხლი|თავი|კარი|ნაწილი|წიგნი|განყოფილება|ქვეთავი|პარაგრაფი|დანართი|პრეამბულა)(?=[\s:.№]|$)|^§")
SEP = re.compile(r"[,;:](?=\s)|\.(?=\s[^\d])")
STUB = re.compile(r"დოკუმენტის სანახავად|დოკუმენტი ძალიან დიდია")
AMEND = re.compile(r"ცვლილებ[ა-ჰ]*\s+(?:და\s+დამატებ[ა-ჰ]*\s+)?შეტან|დამატებ[ა-ჰ]*\s+შეტან|ცვლილებ[ა-ჰ]*\s+და\s+დამატებ[ა-ჰ]*\s+შე")
LAWLINE = re.compile(r"(საქართველოს|აფხაზეთისავტონომიურირესპუბლიკის|აჭარისავტონომიურირესპუბლიკის)(?:რესპუბლიკის)?(ორგანული|კონსტიტუციური)?კანონი")
KINDS = (("ბრძანებულ", "decree"), ("დადგენ[იე]ლება", "resolution"), ("განკარგულება", "ordinance"), ("ბრძანება", "order"),
         ("გადაწყ?ვეტილება", "decision"), ("განჩინება", "ruling"), ("საოქმოჩანაწერი", "record"))
TREATY = re.compile(r"^[„“\"«,\s]*(?:[ა-ჰ]+\s){0,3}?(?:შეთანხმება|კონვენცია|ხელშეკრულება|ოქმი|მემორანდუმი|პროტოკოლი|ქარტია|პაქტი|წესდება|დეკლარაცია|"
                    r"ნოტების გაცვლ[ა-ჰ]*|ნოტა|კომუნიკე|შესწორებ[ა-ჰ]*|წერილების გაცვლ[ა-ჰ]*)(?=[\s,“”\"]|$)")
TREATY2 = re.compile(r"შეთანხმებ|ხელშეკრულებ|მემორანდუმ|ოქმ|კონვენცი|ნოტ|პროგრამა|გეგმა|დეკლარაცი|წერილ")
GROUPS = collections.OrderedDict([
    ("laws and codes", ("constitution", "constitutional law", "organic law", "code", "law")),
    ("parliament, president, government", ("parliament resolution", "presidential decree", "presidential order",
                                           "government resolution", "government ordinance")),
    ("ministers and other state bodies", ("ministerial order", "national bank act", "election commission act",
                                          "regulatory commission act", "act of another state body")),
    ("municipal and autonomous republics", ("municipal act", "autonomous republic act")),
    ("constitutional court", ("constitutional court act",)),
])
TYPES = [t for g in GROUPS.values() for t in g]

def classify(title, head):
    """(type, kind) of a document from the lines above its title (issuer, kind of act) and the
    title. 'international treaty' and 'other' are not kept."""
    lines = [l.replace(" ", "") for l in head[:12]]
    Hc = "".join(lines)
    kind = next((name for rx, name in KINDS if re.search(rx, Hc)), "")
    law = None
    for i in range(len(lines)):                     # the line "საქართველოს კანონი", whole, possibly cut in pieces
        acc = ""
        for j in range(i, min(i + 4, len(lines))):
            acc += lines[j]
            m = LAWLINE.fullmatch(acc)
            if m: law = m; break
        if law: break
    if "საკონსტიტუციოსასამართლო" in Hc and kind in ("decision", "ruling", "record", "resolution", "order", "ordinance"):
        return "constitutional court act", kind
    if law:
        if not law.group(1).startswith("საქართველოს"): return "autonomous republic act", "law"
        if law.group(2) == "კონსტიტუციური": return "constitutional law", "law"
        if re.search(r"კოდექსი[“”\"]?$", title): return "code", "law"
        return ("organic law" if law.group(2) else "law"), "law"
    if title == "საქართველოს კონსტიტუცია": return "constitution", "law"
    if not kind: return ("international treaty" if TREATY.match(title) or ("შორის" in title and TREATY2.search(title)) else "other"), ""
    if re.search(r"აფხაზეთის|აჭარის", Hc): return "autonomous republic act", kind
    if re.search(r"საკრებულო|მერის|გამგებლის|მუნიციპალიტეტის|თვითმმართველი", Hc): return "municipal act", kind
    if "ეროვნულიბანკის" in Hc: return "national bank act", kind
    if "საარჩევნოკომისი" in Hc: return "election commission act", kind
    if "პარლამენტის" in Hc and kind in ("resolution", "decision", "ordinance", "order"): return "parliament resolution", kind
    if "პრეზიდენტის" in Hc and kind in ("decree", "ordinance", "order"):
        return ("presidential decree" if kind == "decree" else "presidential order"), kind
    if re.search(r"საქართველოს(?:რესპუბლიკის)?(?:მთავრობის|მინისტრთაკაბინეტის)", Hc) and kind in ("resolution", "ordinance"):
        return ("government resolution" if kind == "resolution" else "government ordinance"), kind
    if re.search(r"მინისტრის|მინისტრისა", Hc): return "ministerial order", kind
    if re.search(r"მარეგულირებელი|ეროვნულიკომისი", Hc): return "regulatory commission act", kind
    return "act of another state body", kind

def find_date(head, body):
    """(year, date as written): the date in the heading block; for a law, which carries its
    date at the end, the date next to the place of signing."""
    m = mt.DATE.search(" ".join(head))
    if not m:
        for i in range(len(body) - 1, -1, -1):
            if body[i] is not None and re.match(r"^(?:ქ\.\s*)?(?:თბილისი|ქუთაისი|ბათუმი)\s*[,.]?\s*(?:(?:19|20)\d\d.*)?$", body[i]):
                tail = " ".join(x for x in body[i:i + 5] if x)
                m = mt.DATE.search(tail)
                if m: break
                m2 = DATE2.search(tail)
                if m2: return m2.group(3), f"{m2.group(3)} წლის {m2.group(1)} {m2.group(2)}"
    if not m:
        m = mt.DATE.search(" ".join(x for x in body[:15] if x))
    return (m.group(1), f"{m.group(1)} წლის {m.group(2)} {m.group(3)}") if m else ("", "")

def judge(p, n):
    """'' when the paragraph is kept, otherwise the reason it is removed."""
    if mt.REPEALED.match(p): return "mark of a repealed provision"
    if FORM.search(p): return "form blank"
    if not is_georgian(p): return "not georgian text (numbers, formulas, other alphabets)"
    if SIGNED.match(p) or (len(p) < 110 and OFFICE.match(p)): return "signature, place and date of signing"
    w = nwords(p)
    if n >= 6 and w >= 20 and len(SEP.findall(p)) < 0.03 * w and not (ITEM.match(p) and mt.TERM.search(p)): return "run of table cells (six or more lines, almost no punctuation)"
    if HEAD.match(p) and w <= 30 and (w >= 2 or re.search(r"[\dIVX]", p)): return ""
    if mt.TERM.search(p): return "" if w >= 3 or ITEM.match(p) else "not a sentence (table cell, label, signature)"
    if ITEM.match(p) and w >= 3 and n <= 4: return ""
    return "not a sentence (table cell, label, signature)"

V = {}; ROWS = []

def clean_one(i):
    url, text = ROWS[i]
    did = re.search(r"/view/(\d+)", url).group(1)
    title, lines, css = mt.split_lines(text or "")
    d = {"id": did, "url": url, "title": " ".join(title.split()), "raw": sum(nwords(l) for l in lines), "cut": collections.Counter(),
         "paras": [], "type": "", "kind": "", "year": "", "date": "", "flag": "", "head": "", "joined": 0}
    if not lines:
        d["flag"] = "empty"; return d
    if any(STUB.search(l) for l in lines[:6]) and d["raw"] < 60:
        d["flag"] = "stub"; return d
    if other_share(" ".join(lines)) > 0.5:
        d["flag"] = "foreign"; return d
    head, body, how = mt.header_split(title, lines)
    d["head"] = how
    d["type"], d["kind"] = classify(d["title"], head if head else lines[:6])
    d["cut"]["heading block and repeated title"] = sum(nwords(l) for l in lines[:len(lines) - len(body)])
    body, notes, nw = mt.drop_notes(body)
    d["cut"]["editor's notes on amendments"] = nw
    d["year"], d["date"] = find_date(head if head else lines[:6], body)
    for p, n in mt.paragraphs(body, V):
        why = judge(p, n)
        if why: d["cut"][why] += nwords(p)
        else:
            d["paras"].append(p)
            if n > 1: d["joined"] += nwords(p)
    return d

def shingles(text, k=8):
    w = KAW.findall(text)
    return np.unique(np.fromiter((zlib.crc32(" ".join(w[i:i + k]).encode()) for i in range(max(1, len(w) - k + 1))), dtype=np.uint32))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("raw"); ap.add_argument("out"); ap.add_argument("--excluded", required=True)
    ap.add_argument("--min-words", type=int, default=30); ap.add_argument("--jobs", type=int, default=12)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True); os.makedirs(os.path.dirname(os.path.abspath(a.excluded)), exist_ok=True)
    for f in glob.glob(f"{a.out}/*.txt"): os.remove(f)          # a rerun leaves no file of an earlier run
    variants = []
    for f in sorted(glob.glob(f"{a.raw}/*.parquet")):
        t = pq.read_table(f, columns=["url", "text"])
        for url, text in zip(t.column("url").to_pylist(), t.column("text").to_pylist()):
            (variants if "?" in url else ROWS).append((url, text or ""))
    ROWS.sort(key=lambda r: int(re.search(r"/view/(\d+)", r[0]).group(1)))
    # word list of the collection: words inside a line (the first and last word of a line may be a piece of a word)
    for _, text in ROWS:
        for l in text.split("\n"):
            w = KAW.findall(l)
            if len(w) > 2:
                for x in w[1:-1]: V[x] = V.get(x, 0) + 1
    with multiprocessing.get_context("fork").Pool(a.jobs) as pool:
        docs = pool.map(clean_one, range(len(ROWS)), chunksize=200)
    excluded = []                                   # (id, url, type, year, reason, words in the crawl, title)
    plain = {d["id"] for d in docs}
    for url, text in variants:
        did = re.search(r"/view/(\d+)", url).group(1); view = re.search(r"impose=(\w+)", url).group(1)
        excluded.append((did, url, "", "", f"another view of the document ({view})" + ("" if did in plain else ", plain page missing"),
                         nwords(text), ""))
    for d in docs:
        d["text"] = "\n\n".join(d["paras"]); d["words"] = nwords(d["text"]); d["amend"] = bool(AMEND.search(d["title"]))
        if d["flag"] == "empty": d["status"] = "dropped: empty page"
        elif d["flag"] == "stub": d["status"] = "dropped: page holds only a notice that the document has to be downloaded"
        elif d["flag"] == "foreign": d["status"] = "dropped: not in Georgian"
        elif d["type"] == "international treaty": d["status"] = "dropped: international treaty or agreement (translation)"
        elif d["type"] == "other": d["status"] = "dropped: type not established from the heading"
        elif d["amend"]: d["status"] = "dropped: act that only amends another act"
        elif d["words"] < a.min_words: d["status"] = f"dropped: under {a.min_words} Georgian words after cleaning"
        else: d["status"] = "kept"
    # duplicates among the documents still kept: longer text first, then the lower number
    live = sorted((d for d in docs if d["status"] == "kept"), key=lambda x: (-x["words"], int(x["id"])))
    exact, index, sets = {}, collections.defaultdict(list), {}
    for d in live:
        h = hashlib.sha1(re.sub(r"\W+", "", d["text"]).encode()).hexdigest()
        if h in exact:
            d["status"] = f"dropped: exact duplicate of {exact[h]}"; continue
        s = shingles(d["text"]); cand = collections.Counter()
        for x in s[s % 4 == 0].tolist():
            lst = index.get(x)
            if lst is not None and len(lst) <= 300:             # a sequence found in hundreds of acts is a formula, not a sign of a copy
                for o in lst: cand[o] += 1
        dup = next((o for o, c in sorted(cand.items(), key=lambda t: (-t[1], int(t[0])))[:5]
                    if len(np.intersect1d(s, sets[o], assume_unique=True)) >= 0.8 * len(s)), None)
        if dup:
            d["status"] = f"dropped: near duplicate of {dup}"; continue
        exact[h] = d["id"]; sets[d["id"]] = s
        for x in s[s % 4 == 0].tolist(): index[x].append(d["id"])
    # repetition: paragraphs and sentences found in 20 or more kept documents (digits ignored)
    sent = lambda p: [x for x in re.split(r"(?<=[.;:!?])\s+", p) if x]
    pdf, sdf = collections.Counter(), collections.Counter()
    for d in docs:
        if d["status"] == "kept":
            pdf.update({MASK.sub("0", p) for p in d["paras"]})
            sdf.update({MASK.sub("0", x) for p in d["paras"] for x in sent(p)})
    tot = collections.Counter(); cuts = collections.Counter(); rep = collections.Counter(); dec = collections.Counter()
    with open(f"{a.out}/clean_stats.tsv", "w", encoding="utf-8") as o:
        o.write("id\turl\ttitle\ttype\tkind\tyear\tdate\tversion_kept\tstatus\tparas\twords\twords_in_crawl\trepeated_words\trepeated_share\t"
                "repeated_sentence_words\twords_in_joined_paragraphs\tamending_act\theading_found_by\n")
        for d in docs:
            st = d["status"]; rw = rs = 0
            if st == "kept":
                rw = sum(nwords(p) for p in d["paras"] if pdf[MASK.sub("0", p)] >= 20)
                rs = sum(nwords(x) for p in d["paras"] for x in sent(p) if sdf[MASK.sub("0", x)] >= 20)
                head = [d["title"]] if is_georgian(d["title"]) else []
                with open(f"{a.out}/{d['id']}.txt", "w", encoding="utf-8") as f: f.write("\n\n".join(head + d["paras"]) + "\n")
                t = d["type"]; decade = d["year"][:3] + "0s" if d["year"] else "year not found"
                tot[("kept", t)] += 1; tot[("kept", t, "w")] += d["words"]
                rep[(t, "p")] += rw; rep[(t, "s")] += rs; rep[(t, "j")] += d["joined"]
                dec[decade] += 1; dec[(decade, "w")] += d["words"]
                for k, v in d["cut"].items(): cuts[k] += v
            else:
                key = re.sub(r" of \d+$", "", st)
                tot[("dropped", key)] += 1; tot[("dropped", key, "w")] += d["raw"]
                tot[("dropped", key, d["type"] or "-")] += 1; tot[("dropped", key, d["type"] or "-", "w")] += d["raw"]
                excluded.append((d["id"], d["url"], d["type"], d["year"], st.replace("dropped: ", ""), d["raw"], d["title"]))
            o.write("\t".join([d["id"], d["url"], d["title"], d["type"], d["kind"], d["year"], d["date"],
                               "the one version in the crawl (page as shown on 2026-10-05)", st, str(len(d["paras"])), str(d["words"]),
                               str(d["raw"]), str(rw), f"{rw / d['words']:.3f}" if st == "kept" and d["words"] else "", str(rs),
                               str(d["joined"]) if st == "kept" else "", "yes" if d["amend"] else "no", d["head"]]) + "\n")
    for e in excluded:
        if e[4].startswith("another view"):
            k = re.sub(r" \(.*", "", e[4]); tot[("dropped", k)] += 1; tot[("dropped", k, "w")] += e[5]
    with open(a.excluded, "w", encoding="utf-8") as o:
        o.write("id\turl\ttype\tyear\treason\tgeorgian_words_in_crawl\ttitle\n")
        for e in sorted(excluded, key=lambda e: (int(e[0]), e[1])): o.write("\t".join(str(x) for x in e) + "\n")
    with open(f"{a.out}/SUMMARY.tsv", "w", encoding="utf-8") as o:
        o.write("part\titem\tdocuments\tgeorgian_words\n")
        o.write(f"crawl\tplain pages (one per document number)\t{len(docs)}\t{sum(d['raw'] for d in docs)}\n")
        o.write(f"crawl\tother views of the same documents\t{len(variants)}\t{sum(nwords(t) for _, t in variants)}\n")
        for g, types in GROUPS.items():
            for t in types: o.write(f"kept\t{g}: {t}\t{tot[('kept', t)]}\t{tot[('kept', t, 'w')]}\n")
            o.write(f"kept\tgroup total: {g}\t{sum(tot[('kept', t)] for t in types)}\t{sum(tot[('kept', t, 'w')] for t in types)}\n")
        o.write(f"kept\tall types\t{sum(tot[('kept', t)] for t in TYPES)}\t{sum(tot[('kept', t, 'w')] for t in TYPES)}\n")
        for k in sorted(k for k in tot if k[0] == "dropped" and len(k) == 2):
            o.write(f"excluded document (words as in the crawl)\t{k[1].replace('dropped: ', '')}\t{tot[k]}\t{tot[k + ('w',)]}\n")
        for k in sorted(k for k in tot if k[0] == "dropped" and len(k) == 3 and k[2] != "w"):
            o.write(f"excluded, by type (words as in the crawl)\t{k[1].replace('dropped: ', '')} | {k[2]}\t{tot[k]}\t{tot[k + ('w',)]}\n")
        for k, v in sorted(cuts.items()): o.write(f"removed inside kept documents\t{k}\t\t{v}\n")
        for t in TYPES:
            o.write(f"kept words in paragraphs found in 20 or more documents\t{t}\t\t{rep[(t, 'p')]}\n")
            o.write(f"kept words in sentences found in 20 or more documents\t{t}\t\t{rep[(t, 's')]}\n")
            o.write(f"kept words in paragraphs joined from several crawl lines\t{t}\t\t{rep[(t, 'j')]}\n")
        for k in sorted(k for k in dec if isinstance(k, str)): o.write(f"kept, by decade\t{k}\t{dec[k]}\t{dec[(k, 'w')]}\n")
    print(open(f"{a.out}/SUMMARY.tsv", encoding="utf-8").read())

if __name__ == "__main__":
    main()
