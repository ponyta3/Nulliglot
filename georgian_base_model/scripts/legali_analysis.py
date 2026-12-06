"""Measure the `legali` source of the crawl mewmeters/georgian-web-raw (court judgments as
republished by the private site legali.ge). Analysis only: nothing is written for the corpus.
The verdict that rests on these figures is in survey/legali.md.

    python legali_analysis.py <legal_raw_dir> <out_dir> <docs_dir>

<legal_raw_dir> is data/raw/legal (filled by download_legal.py: legali, ecd-court, const-court);
<out_dir> is survey/legali (summary.tsv, by_court_year.tsv); <docs_dir> is data/interim/legali, outside
git, for docs.tsv (one line per document; it quotes names found in the texts). No language model and no language-identification model is used:
only regular expressions, the address of the page and textutil.

Per document (docs.tsv): the group in legali's address (1, 2, 3 = first, second, third instance,
text as on ecd.court.ge; 4 = Supreme Court, text as on supremecourt.ge; constcourt), the court
and the year read from the head of the text, Georgian words, whether the filtered version keeps
the document and with how many words, anonymisation marks, personal-data patterns, and the
best match among the documents of the `ecd-court` and `const-court` sources of the same crawl.

Matching: two documents are "exact" when their Georgian letters are the same string; otherwise
the 8-word sequences of each text are hashed and 1 in 32 is kept (the same ones in every text);
"near" means at least 80% of the kept sequences of the smaller set occur in the other.
"""
import collections, glob, hashlib, multiprocessing, os, re, sys, zlib
from array import array
import pyarrow.parquet as pq
from textutil import KAW, nwords, other_share

MONTHS = "იანვ თებერვ მარტ აპრილ მაის ივნის ივლის აგვისტ სექტემბ ოქტომბ ნოემბ დეკემბ".split()
DATE = re.compile(r"(?<!\d)(\d{1,2})\s*(" + "|".join(MONTHS) + r")[ა-ჰ]*\s*,?\s*((?:19|20)\d\d)")
YEAR = re.compile(r"(?<!\d)((?:19|20)\d\d)\s*(?:წ\b|წელ|წლ)")
COURT = re.compile(r"([ა-ჰ]+ის)\s+(რაიონულ|საქალაქო|სააპელაციო|საოლქო)[ა-ჰ]*\s+სასამართლო")
SUPREME = re.compile(r"უზენაეს[ა-ჰ]*\s+სასამართლო")
CHAMBER = [("administrative", re.compile(r"ადმინისტრაციულ[ა-ჰ]*\s+(?:და\s+სხვა\s+კატეგორიის\s+)?საქმეთა")),
           ("civil", re.compile(r"სამოქალაქო[ა-ჰ ,]*საქმეთა")),
           ("criminal", re.compile(r"სისხლის\s+სამართლის\s+საქმეთა"))]
PREFIX = [("administrative", re.compile(r"^\W*ბს")), ("civil", re.compile(r"^\W*(?:ას|ა-|3კ|3გ|სს)")),
          ("criminal", re.compile(r"^\W*(?:\d*აპ|2კ|კ-|\d+კ|\d+აგ|\d+-კ|\d+დ)"))]
# anonymisation
DASHMASK = re.compile(r"[ა-ჰ]*[-–—]{2,}[ა-ჰ–—-]*")                  # ა--- , დ---–-–---–ი , ------
INITIAL = re.compile(r"(?<![ა-ჰ])[ა-ჰ]\.\s?[ა-ჰ]{1,2}\.?\s?[-–—][ა-ჰ]{1,6}(?![ა-ჰ])|(?<![ა-ჰ.])[ა-ჰ]\.\s?[ა-ჰ]\.(?![ა-ჰ])")   # ფ. პ-ი , ლ. ჯ-ძე , ნ.ტ–ის , მ. დ.-ე , ი.ბ.
DOTMASK = re.compile(r"\.{3,}|…")
# personal-data patterns
ELEVEN = re.compile(r"(?<![\d.,/№#-])\d{11}(?![\d.,/-])")
PNUM = re.compile(r"(?:პ/ნ|პირადი\s+(?:ნომ[ა-ჰ]*|№|N)|პ\.ნ\.?)\W{0,6}\d{11}(?!\d)")
PHONE = re.compile(r"(?<![\d.,/-])(?:\+?995[ -]?)?5\d{2}[ -]?\d{2}[ -]?\d{2}[ -]?\d{2}(?![\d.,/-])")
PHONE_CTX = re.compile(r"(?:ტელ[ა-ჰ.]*|მობ[ა-ჰ.]*|ნომერ[ა-ჰ]*)\W{0,12}(?:\+?995[ -]?)?5\d{2}[ -]?\d{2}[ -]?\d{2}[ -]?\d{2}(?!\d)")
ADDRESS = re.compile(r"(?:მცხოვრებ[ა-ჰ]*|რეგისტრირებულ[ა-ჰ]*)[^.\n;]{0,80}?(?:ქუჩ[ა-ჰ]*|ქ\.|გამზ[ა-ჰ.]*|მ/რ[ა-ჰ.]*|კორპ[ა-ჰ.]*)\s*(?:№|N|#)?\s*\d+")
# a party named in full: a party word, then a first name and a surname in -შვილი or -ძე (the two commonest
# endings; other surnames are not counted, so this is a floor), with or without a colon or dash between
ROLES = "მოსარჩელე|მოპასუხე|ბრალდებული|მსჯავრდებული|განსასჯელი|დაზარალებული|კასატორი|აპელანტი|მოწმე|გამართლებული|მომჩივანი|მოვალე|კრედიტორი"
NAME = re.compile(r"(?<![ა-ჰ])(?:" + ROLES + r")(?:\s*\([^)\n]{0,40}\))?\s*[:–—_-]{0,2}\s*"
                  r"([ა-ჰ]{3,12})\s+([ა-ჰ]{2,12}(?:შვილი|შვილმა|შვილს|შვილის|ძე|ძემ|ძეს|ძის))(?![ა-ჰ-])")
NOTNAME = set("საქართველოს თბილისის ქუთაისის ბათუმის რუსთავის სსიპ შპს ააიპ იმავე ამავე არის იყო მიერ მხარე და ან რომ ასევე თავად ვერ არ".split())
SPACED = re.compile(r"(?:(?<=\s)|^)(?:[ა-ჰ] ){3,}[ა-ჰ](?=[\s:.,;]|$)", re.M)
SUP1 = re.compile("¹")                                                # the № sign of the old AcadNusx-era fonts, left as ¹

def head(text, n=1500):
    return text[:n]

def court_year(group, title, text):
    h = head(text)
    m = DATE.search(h); year = m.group(3) if m else ""
    if not year:
        m = YEAR.search(h); year = m.group(1) if m else ""
    if not year and group == "4":                                    # the case number often ends in the year
        m = re.search(r"-((?:19|20)\d\d)\s*$|-(\d\d)\)?\s*$", title)
        if m: year = m.group(1) or ("20" + m.group(2) if int(m.group(2)) <= 26 else "19" + m.group(2))
    if group == "constcourt": return "Constitutional Court", year
    if group in ("3", "4"):
        case = title.split("№")[-1] if "№" in title else ""
        ch = next((k for k, r in CHAMBER if r.search(h)), None) or next((k for k, r in PREFIX if r.search(case)), None) \
            or next((k for k, r in CHAMBER if r.search(text[:6000])), "chamber not found")
        return f"Supreme Court, {ch}", year
    m = COURT.search(h)
    if m:
        kind = {"რაიონულ": "district court", "საქალაქო": "city court", "სააპელაციო": "court of appeal", "საოლქო": "regional court"}[m.group(2)]
        return f"{m.group(1)} ({kind})", year
    if SUPREME.search(h): return "Supreme Court, chamber not found", year
    return "court not found", year

def sketch(words):
    out = set()
    for i in range(len(words) - 7):
        x = zlib.crc32(" ".join(words[i:i + 8]).encode())
        if x % 32 == 0: out.add(x)
    return array("I", sorted(out))

def names(text):
    found = set()
    for m in NAME.finditer(text):
        if m.group(1) not in NOTNAME and m.group(2) not in NOTNAME: found.add(m.group(1) + " " + m.group(2))
    return found

def work(task):
    kind, path = task
    rows = []
    t = pq.read_table(path, columns=["text", "title", "url"])
    for text, title, url in zip(t["text"].to_pylist(), t["title"].to_pylist(), t["url"].to_pylist()):
        text = text or ""; title = title or ""
        words = KAW.findall(text)
        r = {"url": url, "title": title, "words": len(words), "sha": hashlib.sha1("".join(words).encode()).hexdigest(),
             "sketch": sketch(words)}
        if kind == "legali-filtered":
            r = {"url": url, "words": len(words)}
        elif kind == "legali":
            m = re.search(r"legali\.ge/[a-z]+/([0-9a-z]+)-([0-9]+)/", url)
            r["group"], r["id"] = m.group(1), m.group(2)
            r["court"], r["year"] = court_year(r["group"], title, text)
            r["chars"] = len(text); r["title_words"] = nwords(title); r["other_share"] = round(other_share(text), 4)
            r["dashmask"] = len(DASHMASK.findall(text)); r["initial"] = len(INITIAL.findall(text)); r["dotmask"] = len(DOTMASK.findall(text))
            r["eleven"] = len(ELEVEN.findall(text)); r["pnum"] = len(PNUM.findall(text))
            r["phone"] = len(PHONE.findall(text)); r["phone_ctx"] = len(PHONE_CTX.findall(text))
            r["address"] = len(ADDRESS.findall(text)); nm = names(text); r["names"] = len(nm); r["name_sample"] = "; ".join(sorted(nm)[:3])
            r["spaced"] = len(SPACED.findall(text)); r["sup1"] = len(SUP1.findall(text))
            r["case_masked"] = int(bool(re.match(r"\W*(?:საქმე)?\W*\d?[-–—]{6,}", text)) and bool(re.search(r"\d{15,}", title)))
        rows.append(r)
    return kind, rows

def best(sk, index, sizes):
    """Best reference document for a sketch: (reference number, containment) or (None, 0)."""
    if len(sk) < 5: return None, 0.0
    cand = collections.Counter()
    for x in sk:
        for o in index.get(x, ()): cand[o] += 1
    top = 0.0; who = None
    for o, c in cand.most_common(3):
        v = c / min(len(sk), sizes[o])
        if sizes[o] >= 5 and v > top: top, who = v, o
    return who, top

def main():
    raw, out, docs_dir = sys.argv[1], sys.argv[2], sys.argv[3]
    os.makedirs(out, exist_ok=True); os.makedirs(docs_dir, exist_ok=True)
    tasks = [("legali", f) for f in sorted(glob.glob(f"{raw}/legali/raw/*.parquet"))] + \
            [("legali-filtered", f) for f in sorted(glob.glob(f"{raw}/legali/filtered/*.parquet"))] + \
            [("ecd-court", f) for f in sorted(glob.glob(f"{raw}/ecd-court/raw/*.parquet"))] + \
            [("const-court", f) for f in sorted(glob.glob(f"{raw}/const-court/raw/*.parquet"))]
    got = collections.defaultdict(list)
    with multiprocessing.Pool(6) as pool:
        for kind, rows in pool.imap(work, tasks): got[kind].extend(rows)
    docs = sorted(got["legali"], key=lambda r: (r["group"], int(r["id"])))
    # ecd.court.ge masks letters of some court names too ("სის საქალაქო სასამართლო"): rare spellings are put together
    seen_court = collections.Counter(r["court"] for r in docs)
    for r in docs:
        if seen_court[r["court"]] < 20: r["court"] = "court name damaged by the masking, or rare"
    filt = {r["url"]: r["words"] for r in got["legali-filtered"]}
    # reference documents: the court's own sites as held by the same crawl
    refs = [("ecd-court", r) for r in got["ecd-court"]] + [("const-court", r) for r in got["const-court"]]
    index = collections.defaultdict(list); sizes = []; shas = {}
    for n, (src, r) in enumerate(refs):
        sizes.append(len(r["sketch"])); shas.setdefault(r["sha"], n)
        for x in r["sketch"]: index[x].append(n)
    # inside legali: group 4 (supremecourt.ge) as reference for group 3 (Supreme Court texts from ecd.court.ge)
    index4 = collections.defaultdict(list); sizes4 = []; shas4 = {}; g4 = [r for r in docs if r["group"] == "4"]
    for n, r in enumerate(g4):
        sizes4.append(len(r["sketch"])); shas4.setdefault(r["sha"], n)
        for x in r["sketch"]: index4[x].append(n)
    seen = {}
    for r in docs:
        r["in_filtered"] = int(r["url"] in filt); r["filtered_words"] = filt.get(r["url"], 0)
        r["dup_in_legali"] = seen.get(r["sha"], ""); seen.setdefault(r["sha"], r["group"] + "-" + r["id"])
        if r["sha"] in shas: n, c, kind = shas[r["sha"]], 1.0, "exact"
        else:
            n, c = best(r["sketch"], index, sizes); kind = "near" if c >= 0.8 else ("partial" if c >= 0.3 else "none")
        r["ref_match"] = kind; r["ref_source"] = refs[n][0] if n is not None and kind != "none" else ""
        r["ref_containment"] = round(c, 3); r["ref_words"] = refs[n][1]["words"] if n is not None and kind != "none" else 0
        r["g4_match"] = ""
        if r["group"] == "3":
            if r["sha"] in shas4: r["g4_match"] = "exact"
            else:
                n4, c4 = best(r["sketch"], index4, sizes4); r["g4_match"] = "near" if c4 >= 0.8 else ("partial" if c4 >= 0.3 else "none")
    # the other direction: documents of ecd-court and const-court that legali has
    lindex = collections.defaultdict(list); lsizes = []; lshas = set()
    for n, r in enumerate(docs):
        lsizes.append(len(r["sketch"])); lshas.add(r["sha"])
        for x in r["sketch"]: lindex[x].append(n)
    back = collections.Counter()
    for src, r in refs:
        if r["sha"] in lshas: k = "exact"
        else:
            n, c = best(r["sketch"], lindex, lsizes); k = "near" if c >= 0.8 else ("partial" if c >= 0.3 else "none")
        back[(src, k)] += 1; back[(src, k, "w")] += r["words"]
    cols = ["group", "id", "court", "year", "words", "chars", "title_words", "other_share", "in_filtered", "filtered_words",
            "ref_match", "ref_source", "ref_containment", "ref_words", "g4_match", "dup_in_legali", "dashmask", "initial", "dotmask",
            "eleven", "pnum", "phone", "phone_ctx", "address", "names", "spaced", "sup1", "case_masked", "name_sample", "title", "url"]
    with open(f"{docs_dir}/docs.tsv", "w", encoding="utf-8") as o:
        o.write("\t".join(cols) + "\n")
        for r in docs: o.write("\t".join(str(r[c]).replace("\t", " ").replace("\n", " ") for c in cols) + "\n")
    G = ["1", "2", "3", "4", "constcourt"]
    def agg(rows, f): return sum(f(r) for r in rows)
    with open(f"{out}/summary.tsv", "w", encoding="utf-8") as o:
        o.write("measure\t" + "\t".join(f"group {g}" for g in G) + "\tall\n")
        def line(name, f, fmt="{}"):
            vals = [f([r for r in docs if r["group"] == g]) for g in G] + [f(docs)]
            o.write(name + "\t" + "\t".join(fmt.format(v) for v in vals) + "\n")
        W = lambda rows: max(1, agg(rows, lambda r: r["words"]))
        line("documents, raw crawl", len)
        line("Georgian words, raw crawl", lambda rows: agg(rows, lambda r: r["words"]))
        line("words of legali's page title (its own wording)", lambda rows: agg(rows, lambda r: r["title_words"]))
        line("documents under 50 Georgian words", lambda rows: sum(r["words"] < 50 for r in rows))
        line("documents with over 10% words in another script", lambda rows: sum(r["other_share"] > 0.1 for r in rows))
        line("documents kept by the filtered version", lambda rows: sum(r["in_filtered"] for r in rows))
        line("Georgian words in the filtered version", lambda rows: agg(rows, lambda r: r["filtered_words"]))
        line("share of words the filter deleted inside kept documents", lambda rows: 1 - agg(rows, lambda r: r["filtered_words"]) / max(1, agg(rows, lambda r: r["words"] * r["in_filtered"])), "{:.4f}")
        line("exact repeat of an earlier legali document", lambda rows: sum(bool(r["dup_in_legali"]) for r in rows))
        for k in ("exact", "near", "partial", "none"):
            line(f"match in ecd-court / const-court of the crawl: {k}, documents", lambda rows: sum(r["ref_match"] == k for r in rows))
            line(f"match in ecd-court / const-court of the crawl: {k}, words", lambda rows: agg(rows, lambda r: r["words"] * (r["ref_match"] == k)))
        for k in ("exact", "near", "partial", "none"):
            line(f"group 3 against group 4: {k}", lambda rows: sum(r["g4_match"] == k for r in rows))
        line("dash masks per 1,000 words", lambda rows: 1000 * agg(rows, lambda r: r["dashmask"]) / W(rows), "{:.2f}")
        line("initial masks (ფ. პ-ი) per 1,000 words", lambda rows: 1000 * agg(rows, lambda r: r["initial"]) / W(rows), "{:.2f}")
        line("dot masks (...) per 1,000 words", lambda rows: 1000 * agg(rows, lambda r: r["dotmask"]) / W(rows), "{:.2f}")
        line("documents with no mask of any kind", lambda rows: sum(r["dashmask"] + r["initial"] + r["dotmask"] == 0 for r in rows))
        line("documents with an 11-digit number", lambda rows: sum(r["eleven"] > 0 for r in rows))
        line("documents with an 11-digit number after a personal-number label", lambda rows: sum(r["pnum"] > 0 for r in rows))
        line("documents with a mobile-number pattern", lambda rows: sum(r["phone"] > 0 for r in rows))
        line("documents with a mobile number after a telephone label", lambda rows: sum(r["phone_ctx"] > 0 for r in rows))
        line("documents with a home-address pattern", lambda rows: sum(r["address"] > 0 for r in rows))
        line("documents with a full name next to a party word", lambda rows: sum(r["names"] > 0 for r in rows))
        line("documents with letter-spaced headings", lambda rows: sum(r["spaced"] > 0 for r in rows))
        line("documents with the old-font number sign", lambda rows: sum(r["sup1"] > 0 for r in rows))
        line("case number masked in the text but printed in legali's title", lambda rows: sum(r["case_masked"] for r in rows))
        o.write("\n")
        for src in ("ecd-court", "const-court"):
            for k in ("exact", "near", "partial", "none"):
                o.write(f"{src} documents of the crawl found in legali: {k}\t{back[(src, k)]}\twords\t{back[(src, k, 'w')]}\n")
    by = collections.Counter()
    for r in docs:
        for key in ((r["group"], r["court"], r["year"] or "unknown"), (r["group"], r["court"], "all years"), (r["group"], "all courts", r["year"] or "unknown"),
                    (r["group"], "all courts", "all years"), ("all", "all courts", r["year"] or "unknown"), ("all", "all courts", "all years")):
            by[key] += 1; by[key + ("w",)] += r["words"]; by[key + ("f",)] += r["in_filtered"]; by[key + ("fw",)] += r["filtered_words"]
            by[key + ("m",)] += r["ref_match"] in ("exact", "near")
    with open(f"{out}/by_court_year.tsv", "w", encoding="utf-8") as o:
        o.write("group\tcourt\tyear\tdocuments_raw\tgeorgian_words_raw\tdocuments_filtered\tgeorgian_words_filtered\talso_in_ecd_or_const_court\n")
        for key in sorted(k for k in by if len(k) == 3):
            o.write("\t".join(key) + f"\t{by[key]}\t{by[key + ('w',)]}\t{by[key + ('f',)]}\t{by[key + ('fw',)]}\t{by[key + ('m',)]}\n")
    print(open(f"{out}/summary.tsv", encoding="utf-8").read())

if __name__ == "__main__":
    main()
