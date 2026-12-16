"""Universal Library (archive.org collection 'universallibrary') Telugu items: genre class, cross-script duplicate check
against the DLI table / Wikisource / lists already used, author matching against the rebuilt author table, status and decision.
Rule-based only. Usage: ul_match.py ul.json workdir surveydir   -> workdir/ul_items.json (one record per item)"""
import json, sys, re, os, csv, collections, difflib, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ul_translit import ftokens, k2, TEL, fold_word
import names as N, genre as G
ULJ, W, S = sys.argv[1:4]; CUT = 1965
items = json.load(open(ULJ, encoding="utf8"))["response"]["docs"]
SC = {}
for f in ("ul_scrape.jsonl", "ul_scrape2.jsonl"):
    for l in open(os.path.join(W, f), encoding="utf8"):
        x = json.loads(l); SC.setdefault(x["identifier"], {}).update(x)
def vm(t):
    t = t.replace("e", "i").replace("o", "u"); return t[:1] + t[1:].replace("h", "")
def nk(s): return "".join(vm(t) for t in ftokens(s, keep_stop=True))
TELDIG = str.maketrans("౦౧౨౩౪౫౬౭౮౯", "0123456789")
def tkey(title, strip=True):
    t = re.sub(r"^\s*\d{4,6}\s+", "", title or "")
    t = re.sub(r"\.(pdf|djvu)$", "", t)
    if strip: t = re.sub(r"\([^)]*\)\s*$", "", t) or t       # trailing bracket (author name on Wikisource, genre note in DLI titles)
    d = "".join(sorted(re.findall(r"\d+", t.translate(TELDIG))))
    return "".join(k2(x) for x in ftokens(t)) + ("|" + d if d else "")
def atoks(c):
    if isinstance(c, list): c = " ".join(c)
    return [k2(x) for x in ftokens(c or "") if len(x) > 1]
def aover(a, b):
    """author overlap of two token lists (glued or split names)"""
    ja, jb = "".join(a), "".join(b)
    if not ja or not jb: return False
    return any(len(t) >= 5 and t in jb for t in a) or any(len(t) >= 5 and t in ja for t in b)
def ptol(a, b, tol=0.15): return bool(a and b) and abs(a - b) <= tol * max(a, b)
def toint(x):
    try: return int(x)
    except Exception: return None
# ---------- author table ----------
P = json.load(open(W + "/people_all.json", encoding="utf8"))
for l in list(open(S + "/pd_book_pool/manual_people.tsv", encoding="utf8"))[1:]:
    nm, dy, note = l.rstrip("\n").split("\t")
    P["M:" + nm.split("|")[0]] = dict(names=nm.split("|"), by=None, dy=int(dy), src=["manual"], en=None)
E1 = collections.defaultdict(set); R1 = collections.defaultdict(set); R2 = collections.defaultdict(set); SUF = collections.defaultdict(set); DEL = collections.defaultdict(set)
def rots(t):
    r = {"".join(t)}
    if 2 <= len(t) <= 5:
        for i in range(1, len(t)): r.add("".join(t[i:] + t[:i]))
    return r
def dels(k): return {k[:i] + k[i + 1:] for i in range(len(k))} | {k}
for pid, v in P.items():
    nms = [(n, "te") for n in v["names"] if TEL.search(n)] + [(n, "en") for n in ([v.get("en")] + v.get("en_names", [])) if n and not TEL.search(n)]
    for n, lg in nms:
        n = re.sub(r"\([^)]*\)", " ", n)
        if lg == "te": n = " ".join(N.tokens(n))
        t = ftokens(n)
        if not t or len("".join(t)) < 5: continue
        nt = len([x for x in t if len(x) > 1])
        E1["".join(t)].add((pid, nt))
        if "," not in n and len(t) >= 2: E1["".join(t[-1:] + t[:-1])].add((pid, nt)); E1["".join(t[1:] + t[:1])].add((pid, nt))
        for r in rots(t): R1[r].add((pid, nt))
        t2 = [k2(x) for x in t]
        for r in rots(t2): R2[r].add((pid, nt))
        full = [x for x in t2 if len(x) > 1]
        for i in range(1, len(full)): SUF["".join(full[i:])].add((pid, "".join(x[0] for x in full[:i])))
        j2 = "".join(t2)
        if len(j2) >= 11:
            for x in dels(j2): DEL[x].add((pid, j2))
def lookup(name):
    """-> (list of pids, confidence, method)"""
    t = ftokens(name)
    if not t: return [], "", ""
    ini = [x for x in t if len(x) == 1]; full = [x for x in t if len(x) > 1]; base = "".join(t); L = len("".join(full))
    if L < 5: return [], "", ""
    def conf(hits):
        if max(nt for _, nt in hits) < 2: return "low"       # the person is known under a single name only: homonyms cannot be told apart
        if ini: return "medium"
        return "high" if L >= 10 else "medium"
    if base in E1: h = E1[base]; return sorted({p for p, _ in h}), conf(h), "exact-with-initials" if ini else "exact"
    h = set()
    for r in rots(t): h |= R1.get(r, set())
    if h: return sorted({p for p, _ in h}), conf(h), "reordered-with-initials" if ini else "exact-reordered"
    t2 = [k2(x) for x in t]
    if L >= 8:
        for r in rots(t2): h |= R2.get(r, set())
        if h: return sorted({p for p, _ in h}), "low" if (ini or max(nt for _, nt in h) < 2) else "medium", "variant-with-initials" if ini else "spelling-variant"
    if ini and L >= 6:
        f2 = "".join(k2(x) for x in full); il = "".join(ini)
        c = {p for p, fl in SUF.get(f2, ()) if len(fl) == len(il) and all(a == b or {a, b} <= set("cks") or {a, b} <= set("vw") for a, b in zip(il, fl))}
        if c: return sorted(c), "low", "initials"
        return [], "", "initials-unmatched"
    j2 = "".join(t2)
    if len(j2) >= 11:
        c = set()
        for x in dels(j2): c |= {p for p, kk in DEL.get(x, ()) if kk[:3] == j2[:3] and kk[-2:] == j2[-2:]}
        if c: return sorted(c), "low", "fuzzy-1"
    return [], "", ""
def TELW(p):
    return p.startswith(("WS:", "M:")) or any(x in ("wd:tewikisource", "wd:lang_spoken", "wd:native", "wd:writing_lang", "wikisource", "manual") for x in P[p]["src"])
def pstate(p):
    v = P[p]
    if v["dy"]: return "pd" if v["dy"] <= CUT else "copy"
    if v["by"]: return "pd-age" if v["by"] <= 1865 else ("copy-age" if v["by"] >= 1906 else "nodate")
    return "nodate"
# ---------- creator parsing (Latin strings) ----------
ORG = re.compile(r"(?i)govern|minist|univers|societ|depart|academy|acadamy|acadmy|akademi|board|committee|trust|mission|press\b|library|institute|association|sangham|sangam\b|samithi|samiti|parishat|parishad|mandali|karyalayam|samajam|granthamala|devasthanam|company|publications?|prachuranalu|kavulu$|pandit(h)?ulu$|parishkaramu|\bvavilla\b")   # Vavilla (Ramaswami Sastrulu and Sons): publishing house entered as creator
ROLE_TR = re.compile(r"(?i)\(\s*tr\.?\s*\)|\btr\.|transl|anuvad|anuvaad|andhrikar")
ROLE_ED = re.compile(r"(?i)\(\s*ed\.?\s*\)|\bed\.|\bedit|sampad|parishkar|sankalan")
JUNK = re.compile(r"(?i)^(not available|unknown|anonymous|various|none|vacant|ccl|na|nil|null|author|enter .*|[\W\d_]*)$")
def parse_ul_creator(c):
    """-> list of (name, role)"""
    if c is None: return []
    if isinstance(c, list): return [y for x in c for y in parse_ul_creator(x)]
    c = unicodedata.normalize("NFC", c).replace("&Amp;", "&").replace("&amp;", "&").strip()
    if JUNK.match(c): return []
    c = re.sub(r"(?i),?\s*\d+(st|nd|rd|th)\s+cent\w*", "", c)
    c = re.sub(r"(?i)\s*(virachitha?mu?|virachitha?|pranitha?mu?|kru?i?tha?mu?|rachitha?mu?)\b.*?(?=[-;&]|$)", "", c)
    segs = re.split(r"\s*;\s*|\s*&\s*|\s+and\s+|--+|\s+-\s+|(?<=[a-z]{4})-(?=[A-Z][a-z]{3})", c)
    out = []
    for seg in segs:
        parts = [seg] if seg.count(",") == 1 else seg.split(",")
        for p in parts:
            role = "translator" if ROLE_TR.search(p) else "editor" if ROLE_ED.search(p) else "author"
            p = re.sub(r"(?i)\(\s*(tr|ed)\.?\s*\)|translation\s*:|translated by|edited by|anuvada(m|mu)?\b", " ", p)
            p = re.sub(r"\(([^)]*)\)", r" ", p).strip(" .-:")
            if "," in p: a, b = p.split(",", 1); p = b.strip() + " " + a.strip()
            if not re.search(r"[A-Za-z]{3}", p) or JUNK.match(p): continue
            out.append((p, "organisation" if ORG.search(p) else role))
    return out
# ---------- genre (keyword class), Latin titles ----------
def alts(rx):
    out = []
    for a in rx.split("|"):
        end = a.endswith("$"); a0 = a.rstrip("$")
        if re.fullmatch(r"[ఀ-౿ ]+", a0) and len(a0) >= 3: out.append((nk(a0), end))
    return out
KW = {k: alts(rx) for k, rx in G.R}
def add(k, words, end=False): KW[k] += [(nk(w), end) for w in words.split()]
KW["drama"] = [x for x in KW["drama"] if not re.match(r"yaksagan|ikapatr|burakat|harikat|naty", x[0])]
KW["periodical"] = [x for x in KW["periodical"] if not re.match(r"jun|ipril|julai|marci|aktuba|agastu|navanba|ipriyal|siptinba|pibravari|disinba|janavari", x[0])]
KW["reference"] = [x for x in KW["reference"] if x[0] not in ("candu",)]
add("verse", "yakshaganamu burrakatha harikatha satakamu sathakam dandakamu kirtanalu keerthanalu padyamulu padyalu geyalu geethalu kavithalu kavyamu prabandhamu dwipada parinayamu vilasamu mahatyam mahatmyamu puranamu stavamu ashtakamu bhajanalu tarangalu sankeerthanalu padamulu patalu ragamalika slokamulu")
add("periodical", "patrika sanchika samchika magazine journal masapatrika varapatrika souvenir")
add("reference", "nighantuvu nighantu dictionary grammar catalogue vyakaranamu vyakaranam kosamu padakosam suchika panchangam chandassu lexicon index bibliography directory")
add("prose", "kathala kadhala navala novel kathalu kadhalu kathanikalu vyasamulu vyasalu vyasavali upanyasamulu upanyasalu lekhalu swiyacharitra sweeyacharitra atmakatha jeevitham jeevitamu jivitacharitra yatra vachanamu essays stories")
add("drama", "natakamu natakam natika natikalu prahasanamu rupakamu ekankikalu drama")
TRANS = [nk(w) for w in ("anuvadamu anuvadam andhrikaranamu translation translated tolstoy talstoy gorky tagore ravindranath saratchandra sarat bankim premchand shakespeare sankrutyayan sankrityayan "
         "kalidasu kalidasa bhavabhuti sudraka valmiki sankaracharya shankarabhagavat dutt chekhov dickens goldsmith khayyam gandhi nehru vivekananda aurobindo aravinda radhakrishnan rajagopalachari munshi "
         "khandekar chatterjee chattopadhyaya tulasidas kabir tiruvalluvar tirukkural bible quran khuran yesu christ islam islahi maudoodi lenin marx stalin mao engels "
         "sakuntalam shakuntala raghuvamsa kumarasambhava meghaduta meghasandesam mricchakatika uttararamacharitra malatimadhava mudrarakshasa venisamhara nagananda ratnavali priyadarsika kadambari "
         "dasakumaracharitra hitopadesa panchatantra kathasaritsagara vikramorvasiya malavikagnimitra swapnavasavadatta vasavadatta harshacharitra arthasastra yogavasishta arabian aesop").split()]
SKT = [nk(w) for w in ("stotram stotramu suprabhatam sahasranama ashtottara namavali mantra sutra sutramulu bhashyam bhashyamu samhita upanishad upanishat vedamu smriti karika tika teeka vyakhya vyakhyanamu "
       "tatparyamu tatparya sandhyavandanam gita geeta bhagavadgita vedanta mimamsa agama tantra kalpamu prayoga dipika chandrika sanskrit samskrita samskruta puja vratakalpamu vratamu sloka").split()]
ENGW = {"the", "of", "and", "in", "on", "to", "for", "with", "from", "an", "at", "or", "its", "their", "history", "report", "study", "introduction", "english", "language", "notes", "manual"}
OTHERLANG = re.compile(r"(?i)\b(sanskrit|hindi|urdu|kannada|tamil|english|persian|arabic|marathi|oriya|bengali)\b")
SUBJ = [("verse", r"(?i)poe[tm]|verse|kavit|keert|kirt|padya|geet|satak|sathak|kavya|stotr|bhajan|music|song|sangeet"), ("drama", r"(?i)drama|natak|natik|play"),
        ("reference", r"(?i)dictionar|grammar|nighant|vyakaran|linguistic|catalog|encyclop"), ("periodical", r"(?i)periodical|magazine|journal|patrika"),
        ("sanskrit", r"(?i)sanskrit|veda|upanish|mantra|stotra|gita\b|tika|tatparya"), ("prose", r"(?i)novel|stor(y|ies)|essay|fiction|vyasa|katha|kadha|biograph|jeevitha|travel")]
def kclass(title, subject, roles, creator):
    t = re.sub(r"^\s*\d{4,6}\s+", "", title or "")
    toks = [vm(x) for x in ftokens(t, keep_stop=True)]
    TN = " " + " ".join(toks) + " "; TG = "".join(toks)
    cg = nk(creator or "")
    def has(k):
        for w, end in KW[k]:
            if len(w) < 3: continue
            if end:
                if TG.endswith(w): return True
            elif (w in TG) if len(w) >= 6 else (w in TN): return True
        return False
    raw = [x.lower() for x in re.findall(r"[A-Za-z]+", t)]
    subj = " ".join(subject) if isinstance(subject, list) else (subject or "")
    if has("periodical") or re.search(r"(?i)\b(vol|volume|issue)\b.*\b(no|issue)\b|\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\W+(1[89]|20)\d\d", t): return "periodical"
    if (len(raw) >= 3 and sum(w in ENGW for w in raw) >= 1 and sum(w in ENGW for w in raw) / len(raw) >= 0.25) or OTHERLANG.search(t) or OTHERLANG.search(subj): return "not-telugu-title"
    if any(r in ("translator",) for r in roles) or any(w in TG or w in cg for w in TRANS if len(w) >= 5): return "transl-role"
    if any((w in TG) if len(w) >= 6 else (" " + w in TN or TG.endswith(w)) for w in SKT) or re.search(r"ah$", t.strip().lower()): return "sanskrit"
    if toks and toks[0] in ("andra", "andriya") and len(toks) > 1 and not re.match(r"disa|pradis|rastr|vanmay|vajmay|sahity|kavul|kavi|basa|natak|caritr|jatiy|praja|mahasab|vir|ratn|yudy|jyuti|patrik|granta", toks[1]): return "transl-title"
    for k in ("prose", "reference", "transl-title", "drama", "verse", "charitra", "prose2"):
        if has(k): return k
    for k, rx in SUBJ:
        if re.search(rx, subj): return k + "(subject)"
    return "unclassified"
GENRE = {"prose": "prose", "prose(subject)": "prose", "drama": "drama", "drama(subject)": "drama", "verse": "verse", "verse(subject)": "verse", "reference": "reference", "reference(subject)": "reference",
         "periodical": "periodical", "periodical(subject)": "periodical", "transl-role": "translation", "transl-title": "translation", "sanskrit": "sanskrit", "sanskrit(subject)": "sanskrit",
         "charitra": "uncertain", "prose2": "uncertain", "unclassified": "uncertain", "not-telugu-title": "not-telugu"}
# ---------- DLI table, Wikisource, used lists ----------
DT = collections.defaultdict(list); DA = collections.defaultdict(list); BYP = collections.defaultdict(list)
for r in csv.DictReader(open(S + "/pd_book_pool/dli_items_status.tsv", encoding="utf8"), delimiter="\t"):
    a = atoks(r["creator"])
    for k in {tkey(r["title"]), tkey(r["title"], False)}:       # with and without the trailing bracket
        rec = (r["identifier"], k, a, toint(r["pages"]), r["status"], toint(r["year"]))
        DT[k].append(rec)
        if rec[3]: BYP[rec[3]].append(rec)
        for x in set(a) | {"".join(atoks(p)) for p in re.split(r"[,;]", r["creator"] or "")}:      # single name parts and each person's joined name
            if len(x) >= 6: DA[x].append(rec)
WS = {}
for l in open(W + "/ws_titles.tsv", encoding="utf8"):
    kind, t = l.rstrip("\n").split("\t", 1)
    if t.startswith(("వేదిక:", "రచయిత:")): continue
    WS.setdefault(tkey(t), t)
for f, col in (("pd_book_pool/wikisource_unproofread_by_index.tsv", "title"), ("pd_book_pool/wikisource_unproofread_by_index.tsv", "index")):
    for r in csv.DictReader(open(S + "/" + f, encoding="utf8"), delimiter="\t"): WS.setdefault(tkey(r[col]), r[col])
WSTXT = open(W + "/ws_titles.tsv", encoding="utf8").read().lower() + open(S + "/wikisource_unproofread/ia_match.tsv", encoding="utf8").read().lower() + open(S + "/wikisource_unproofread/books.tsv", encoding="utf8").read().lower()
USED = set()
for f in ("ocr_pool/books_in_corpus.tsv", "ocr_pool/drama.tsv", "pd_book_pool/pd_prose_candidates.tsv"):
    USED |= {r["identifier"] for r in csv.DictReader(open(S + "/" + f, encoding="utf8"), delimiter="\t")}
def dli_dup(k, a, pages, deep=False, year=None):
    """-> (dli id, basis) or None"""
    kt = k.split("|")[0]
    # same scan under another title (series name in the title etc.): same author, same year, page count within 1 page
    if pages and year:
        seen = set()
        for x in set(a) | {"".join(a)}:
            if len(x) >= 6:
                for rec in DA.get(x, ()):
                    if rec[0] not in seen and rec[3] and abs(rec[3] - pages) <= 1 and rec[5] == year and not DT.get(k):
                        rk = rec[1].split("|")[0]
                        if min(len(rk), len(kt)) >= 6 and (rk in kt or kt in rk): return rec[0], "author+year+pages, title contained"
                        seen.add(rec[0])
        if deep and seen: return sorted(seen)[0], "author+year+pages, other title"
    for rec in DT.get(k, ()):
        if aover(a, rec[2]): return rec[0], "title+author"
    for rec in DT.get(k, ()):
        if ptol(pages, rec[3]): return rec[0], "title+pages"
    if len(kt) >= 10 and DT.get(k): return DT[k][0][0], "title only (long title)"
    if deep:
        cand = {}
        for x in set(a) | {"".join(a)}:
            if len(x) >= 6:
                for rec in DA.get(x, ()): cand[rec[0]] = rec
        for rec in cand.values():
            rk = rec[1].split("|")[0]
            if min(len(rk), len(kt)) >= 6 and (rk.startswith(kt) or kt.startswith(rk) or difflib.SequenceMatcher(None, rk, kt).ratio() >= 0.85): return rec[0], "similar title+author"
        if len(kt) >= 8:
            for rk0, recs in DT.items():
                rk = rk0.split("|")[0]
                if len(rk) >= 8 and (rk.startswith(kt) or kt.startswith(rk)):
                    for rec in recs:
                        if ptol(pages, rec[3], 0.05): return rec[0], "title prefix+pages"
            for rk0, recs in DT.items():
                rk = rk0.split("|")[0]
                if len(rk) >= 8 and (rk in kt or kt in rk):
                    for rec in recs:
                        if ptol(pages, rec[3], 0.02): return rec[0], "title contained+pages"
    # same scan with a misspelt title: same page count (+-1) and title similarity >= 0.9, or >= 0.8 with the same year or author, or >= 0.7 with the same author
    if pages and len(kt) >= 6:
        sm = difflib.SequenceMatcher(None); sm.set_seq2(kt); best = (0, None)
        for dp in (0, -1, 1):
            for rec in BYP.get(pages + dp, ()):
                rk = rec[1].split("|")[0]
                if len(rk) < 6: continue
                sm.set_seq1(rk)
                if sm.real_quick_ratio() < 0.7 or sm.quick_ratio() < 0.7: continue
                r = sm.ratio()
                if r >= 0.9 or (r >= 0.8 and ((year and rec[5] == year) or aover(a, rec[2]))) or (r >= 0.7 and aover(a, rec[2])):
                    if r > best[0]: best = (r, rec)
        if best[1]: return best[1][0], "similar title (%.2f)+same pages" % best[0]
    if DT.get(k): return None, "short title equal, author/pages differ (kept)"
    return None
# ---------- items ----------
def era_of(y):
    if not y: return "unknown"
    return "pre-1900" if y < 1900 else "1900-29" if y < 1930 else "1930-49" if y < 1950 else "1950-65" if y <= 1965 else "post-1965"
cache = {}; out = []
for it in items:
    i = it["identifier"]; sc = SC.get(i, {})
    yr = it.get("year"); yr = yr if yr and 1700 <= yr <= 2026 else None
    # record type: A library-catalogued scans (ids like 'xxxx00yyyysher'), B state-archive records in the DLI romanisation, C/D other Million Books records.
    # In C/D a year before 1900 is not trusted (4 of 12 checkable cases name a person born later; Saka-era years are likely), so it is treated as unknown.
    rt = "A" if re.search(r"\d\d[a-z]{4}(sher)?$", i) else "B" if i.endswith("mbp") and (it.get("title") or "") == (it.get("title") or "").lower() else "C" if i.endswith("mbp") else "D"
    year_note = ""
    if yr and yr < 1900 and rt in "CD": yr = None; year_note = "year %s before 1900 not trusted for this record type" % it.get("year")
    pages = toint(it.get("imagecount"))
    ppl = parse_ul_creator(it.get("creator")); res = []
    for name, role in ppl:
        if role == "organisation": res.append(dict(name=name, role=role, state="org", conf="", method="", pids=[], dy=None)); continue
        if name not in cache: cache[name] = lookup(name)
        pids, conf, method = cache[name]
        yp = yr or (1915 if rt == "B" else None)   # undated state-archive records: median print year of the dated ones (95% before 1950) used for the plausibility test only
        ok = [p for p in pids if not (yp and P[p]["by"] and P[p]["by"] > yp - 12) and not (yp and P[p]["dy"] and not P[p]["by"] and yp < P[p]["dy"] - 90)]
        states = {pstate(p) for p in ok}
        grp = {"pd" if s.startswith("pd") else "copy" if s.startswith("copy") else "nodate" for s in states}
        # fix after the hand check: a matched person who is not recorded as a Telugu-language writer (no Telugu Wikisource author page, no Telugu
        # language statement in Wikidata) is the foreign or Sanskrit original author; the Telugu text then has an unnamed translator
        if ok and conf != "low" and not any(TELW(p) for p in ok): conf = "low"; method += "+not-telugu-writer"
        if not ok: st = "homonym-rejected" if pids else ("initials-unmatched" if method == "initials-unmatched" else "unmatched")
        elif conf == "low": st = "weak"
        elif grp == {"pd"} or (grp <= {"pd", "nodate"} and "pd" in grp): st = "pd" if "pd" in states else "pd-age"
        elif "copy" in grp and grp <= {"copy", "nodate"}: st = "copy"
        elif grp == {"nodate"}: st = "nodate"
        else: st = "ambiguous"
        if st == "pd" and grp != {"pd"} and conf == "high": conf = "medium"
        best = sorted(ok, key=lambda p: (pstate(p) == "nodate", not p.startswith("Q")))[:3]
        dys = [P[p]["dy"] for p in ok if P[p]["dy"]]
        wk = {pstate(p) for p in ok} if st == "weak" else set()
        res.append(dict(name=name, role=role, state=st, conf=conf if ok else "", method=method, pids=best, dy=max(dys) if dys else None, by=min([P[p]["by"] for p in ok if P[p]["by"]] or [None]),
                        weak_copy=any(s.startswith("copy") for s in wk), ncand=len(ok)))
    rp = [r for r in res if r["state"] != "org"]; sts = [r["state"] for r in rp]
    if not ppl: status, basis = "no-creator", ""
    elif not rp: status, basis = "no-creator", "organisation as creator"
    elif any(s == "copy" for s in sts): status, basis = "in-copyright", "matched person died after 1965 or born 1906+ with no death date"
    elif all(s in ("pd", "pd-age") for s in sts):
        hi = all(r["conf"] == "high" and r["state"] == "pd" for r in rp)
        status, basis = ("PD-confident", "all named people matched exactly, died <=1965") if hi else ("PD-probable", "all named people matched (spelling variant / single name / label with initials / age-inferred), died <=1965")
    elif yr and yr < 1900: status, basis = "PD-probable", "printed before 1900, author unmatched (age inference)"
    else:
        status = "unknown-author"
        basis = ("partly matched PD" if any(s in ("pd", "pd-age") for s in sts) else "matched, no death date" if any(s in ("nodate", "ambiguous") for s in sts) else
                 "fuzzy, initials, single-name or non-Telugu-writer match only" if any(s == "weak" for s in sts) else "initials, no candidate" if any(s == "initials-unmatched" for s in sts) else "unmatched")
    if status == "no-creator" and yr and yr < 1900: basis = (basis + "; " if basis else "") + "printed before 1900"
    confs = [r["conf"] for r in rp if r["conf"]]
    mc = "none" if not status.startswith("PD") or "printed before 1900" in basis else ("high" if all(c == "high" for c in confs) else "medium" if all(c in ("high", "medium") for c in confs) else "low")
    roles = {r for _, r in ppl}
    kc = kclass(it.get("title"), sc.get("subject"), roles, it.get("creator") if isinstance(it.get("creator"), str) else " ".join(it.get("creator") or []))
    classical = any(r["dy"] and r["dy"] < 1800 for r in rp)
    scr = sc.get("ocr_detected_script")
    tk = tkey(it.get("title")); at = atoks(it.get("creator"))
    onws = None
    if i.lower() in WSTXT: onws = "identifier named on Wikisource"
    elif len(tk.split("|")[0]) >= 8 and tk in WS: onws = "title: " + WS[tk]
    out.append(dict(id=i, title=it.get("title"), creator=it.get("creator"), year=yr, year_raw=it.get("year"), era=era_of(yr), pages=pages, people=res, status=status, basis=basis, conf=mc,
                    rtype=rt, year_note=year_note, kclass=kc, genre=GENRE[kc], classical=classical, script=scr, has_pdf=any("PDF" in f for f in (sc.get("format") or [])), subject=sc.get("subject"), publisher=sc.get("publisher"),
                    description=sc.get("description"), tkey=tk, tkey2=tkey(it.get("title"), False), atoks=at, onws=onws))
# duplicates: DLI (deep comparison only for items that could otherwise reach the list), then inside the set
def eligible_pd(o): return o["status"] == "PD-confident" or (o["status"] == "PD-probable" and (o["conf"] in ("high", "medium") or "printed before 1900" in o["basis"]))
for o in out:
    deep = eligible_pd(o) and o["genre"] in ("prose", "drama")
    d = dli_dup(o["tkey"], o["atoks"], o["pages"], deep, o["year"] or o["year_raw"])
    if not (d and d[0]) and o["tkey2"] != o["tkey"]: d = dli_dup(o["tkey2"], o["atoks"], o["pages"], deep, o["year"] or o["year_raw"]) or d
    o["dli_dup"], o["dli_basis"] = (d if d else (None, ""))
    o["dli_used"] = bool(o["dli_dup"] and o["dli_dup"] in USED)
grp = collections.defaultdict(list)
for o in out:
    kt = o["tkey"].split("|")[0]
    if len(kt) < 4: continue
    grp[o["tkey"] if len(kt) >= 8 else o["tkey"] + "#" + "".join(sorted(t for t in o["atoks"] if len(t) >= 5)[:2])].append(o)
rank = {"PD-confident": 0, "PD-probable": 1, "unknown-author": 2, "no-creator": 3, "in-copyright": 4}
gi = 0
for k, g in grp.items():
    if len(g) < 2: continue
    gi += 1
    # a copy in copyright blocks the whole group (same work, one copy names a person who died after 1965)
    blocked = any(o["status"] == "in-copyright" for o in g)
    g.sort(key=lambda o: (o["genre"] not in ("prose", "drama"), not eligible_pd(o), rank[o["status"]], not o["has_pdf"], -(o["pages"] or 0), o["id"]))
    for j, o in enumerate(g):
        o["dup_group"] = "ulg%04d" % gi; o["dup_role"] = "keep" if j == 0 else "surplus"; o["dup_blocked"] = blocked
json.dump(out, open(W + "/ul_items.json", "w", encoding="utf8"), ensure_ascii=False)
C = collections.Counter
print("status", C(o["status"] for o in out)); print("kclass", C(o["kclass"] for o in out).most_common())
print("methods", C(r["method"] for o in out for r in o["people"]).most_common()); print("states", C(r["state"] for o in out for r in o["people"]).most_common())
print("dli dup", C(o["dli_basis"] for o in out).most_common()); print("onws", sum(1 for o in out if o["onws"]), "dup surplus", sum(1 for o in out if o.get("dup_role") == "surplus"))
print("script", C(o["script"] for o in out).most_common(8))
