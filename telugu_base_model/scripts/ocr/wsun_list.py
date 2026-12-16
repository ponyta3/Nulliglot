"""List the Telugu Wikisource scan pages that nobody has proofread yet, for reading with our readers.

    python wsun_list.py <tewikisource-...-pages-articles.xml.bz2> <flags.tsv> <pool.tsv> <out_dir>
                        [--per-set 22000] [--words-per-page 124]

Proofread and validated pages (quality levels 3 and 4) are already in the corpus as text
(clean_wikisource.py). Wanted here is every other page of the same kind of book:
  level 1 (not proofread), level 2 (problematic), a page with no level, and a page of the scan
  for which no wiki page exists yet. Level 0 (marked "without text") is left out.
The dump gives the index files (the scanned books) and the level of every page that exists; the
number of pages of each scan, its address and its licence come from the Wikisource and Commons
API (one request per 10 files, User-Agent research-downloader/1.0).
Left out, with the reason in <out_dir>/left_out.tsv:
  - translation: same rule as clean_wikisource.py (translator named, title says so, <flags.tsv>);
  - language given on the index page and not Telugu;
  - the scan is a book of the public-domain pool (<pool.tsv>, first column an Internet Archive
    identifier): the Digital Library of India number in the file name or in the file's source
    line is the same. Those books are read whole in the pool run; <out_dir>/pool_overlap.tsv
    lists them with their proofread pages, which the pool text must not repeat;
  - no file behind the index, a file that is neither PDF nor DjVu, or nothing left to read.
Licence class of the file (column status): PD (public domain or CC0), GOV (a government open
licence), CC-VRT (a Creative Commons licence with a permission ticket from the rights holder
on file), CC-unverified (a Creative Commons licence with no ticket: it may be only the
uploader's claim), other. Nothing is dropped by licence here; the class is kept for the step
that builds the text.
Writes in <out_dir>:
  books.tsv         identifier, title, creator, year, era, status, pages (to read), est_raw_words, notes
  files.tsv         identifier, set, file name, address, kind (pdf or djvu), pages in the file, index name
  pages_wanted.tsv  identifier, page in the cut-down PDF (from 1), page in the scan (from 1)
  wsun<k>.tsv       books.tsv rows of set k (sets of about --per-set pages)
  left_out.tsv, pool_overlap.tsv
est_raw_words: pages to read times the book's own words per proofread page (at least five such
pages), else times --words-per-page.
"""
import argparse, collections, json, os, re, sys, time, urllib.parse, urllib.request
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import wikitext

UA = {"User-Agent": "research-downloader/1.0"}
QUAL = re.compile(r'<pagequality level="(\d)"')
NOINC = re.compile(r"<noinclude\b[^>]*>.*?</noinclude\s*>", re.S | re.I)
FIELD = re.compile(r"^\|\s*([^=|\n]{1,30}?)\s*=[ \t]*(.*)$", re.M)
WORD = re.compile(r"[ఀ-౿]+")
TRANSLATION_WORDS = ("అనువాద", "ఆంధ్రీకరణ", "తెనిగింపు")
DLI = re.compile(r"(?<!\d)(?:2015|2020|2040|4990010|5010010|2030020|2990100)[._ ]?(\d{5,7})(?!\d)")
IA = re.compile(r"archive\.org/(?:details|download|stream)/([A-Za-z0-9._-]+)")
ERAS = ((1900, "pre-1900"), (1930, "1900-29"), (1950, "1930-49"), (1966, "1950-65"), (9999, "post-1965"))

def norm(t):
    return re.sub(r"\s+", " ", t.replace("_", " ")).strip()

def plain(v):
    v = re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]", r"\1", v)
    return norm(re.sub(r"<[^>]+>|\{\{[^{}]*\}\}|'{2,}", " ", v))

def api(host, params):
    data = urllib.parse.urlencode(dict(params, format="json", formatversion="2")).encode()
    for attempt in range(6):
        try:
            return json.loads(urllib.request.urlopen(urllib.request.Request(f"https://{host}/w/api.php", data=data, headers=UA), timeout=120).read())
        except Exception as e:
            body = e.read()[:300] if hasattr(e, "read") else b""
            wait = int(e.headers.get("Retry-After") or 0) if getattr(e, "headers", None) else 0
            print("retry", host, e, body, flush=True); time.sleep(max(wait, 30 * (attempt + 1)))
    return None

def file_info(names):
    """names: file names without namespace. Returns name -> dict(url, pages, mime, size, repo, meta) for files that exist."""
    out = {}
    for i in range(0, len(names), 10):
        part = names[i:i + 10]
        r = api("te.wikisource.org", dict(action="query", prop="imageinfo", titles="|".join("File:" + n for n in part),
                                           iiprop="url|size|mime|extmetadata",
                                           iiextmetadatafilter="LicenseShortName|License|UsageTerms|Artist|Credit|Permission|ImageDescription"))
        if not r: print("no answer for", len(part), "files", flush=True); continue
        back = {}                                     # title in the answer -> name we asked for
        for n in part: back["File:" + n] = n
        for m in r.get("query", {}).get("normalized", []):
            back[m["to"]] = back.get(m["from"], m["from"].split(":", 1)[1])
        for p in r.get("query", {}).get("pages", []):
            ii = (p.get("imageinfo") or [None])[0]
            n = back.get(p["title"]) or norm(p["title"].split(":", 1)[1])
            if not ii: continue
            em = {k: re.sub(r"<[^>]+>", " ", str(v.get("value", ""))) for k, v in (ii.get("extmetadata") or {}).items()}
            out[n] = dict(url=ii.get("url", "").split("?")[0], pages=int(ii.get("pagecount", 0) or 0), mime=ii.get("mime", ""),
                          size=int(ii.get("size", 0) or 0), repo=p.get("imagerepository", ""), meta=em)
        time.sleep(2)
    return out

def tickets(names):
    """Commons files (of names) that carry a permission ticket: a category naming VRT or OTRS."""
    out = set()
    for i in range(0, len(names), 20):
        part = names[i:i + 20]; cont = {}
        while True:
            r = api("commons.wikimedia.org", dict(action="query", prop="categories", cllimit="500",
                                                    titles="|".join("File:" + n for n in part), **cont))
            if not r: break
            back = {"File:" + n: n for n in part}
            for m in r.get("query", {}).get("normalized", []): back[m["to"]] = back.get(m["from"])
            for p in r.get("query", {}).get("pages", []):
                if any(re.search(r"\b(VRT|OTRS)\b", c["title"]) for c in p.get("categories", [])):
                    out.add(back.get(p["title"]) or norm(p["title"].split(":", 1)[1]))
            cont = r.get("continue") or {}
            if not cont: break
        time.sleep(1)
    return out

def licence(meta, ticket):
    s = " ".join(meta.get(k, "") for k in ("LicenseShortName", "License", "UsageTerms")).lower()
    if re.search(r"\bpd\b|public domain|cc0|cc-zero|pd-", s): return "PD"
    if "godl" in s or "government open data" in s: return "GOV"
    if re.search(r"\bcc[ -]by|creative commons", s):
        return "CC-VRT" if ticket or re.search(r"\b(vrt|otrs)\b|ticket", meta.get("Permission", "").lower()) else "CC-unverified"
    return "other"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dump"); ap.add_argument("flags"); ap.add_argument("pool"); ap.add_argument("out")
    ap.add_argument("--per-set", type=int, default=22000); ap.add_argument("--words-per-page", type=int, default=124)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    flags = {}
    for l in open(a.flags, encoding="utf-8"):
        p = l.rstrip("\n").split("\t")
        if len(p) >= 2 and not l.startswith("#"): flags[norm(p[0])] = p[1]
    pool = [l.split("\t")[0].strip() for l in open(a.pool, encoding="utf-8")][1:]
    pool_num = {}                                     # DLI number -> pool identifier
    for i in pool:
        m = DLI.search(i)
        if m: pool_num[m.group(1)] = i
    pool_set = set(pool)

    info = {}; level = collections.defaultdict(dict); words = collections.defaultdict(list)
    for pid, title, ns, text, red in wikitext.dump_pages(a.dump):
        if red: continue
        if ns == 106:
            f = {k.strip(): plain(v) for k, v in FIELD.findall(text)}
            info[norm(title.split(":", 1)[1])] = dict(id=pid, tr=f.get("అనువాదకులు", ""), lang=f.get("భాష", ""),
                                                      year=f.get("సంవత్సరం", ""), author=f.get("రచయిత", ""), title=f.get("శీర్షిక", ""))
        elif ns == 104:
            name = title.split(":", 1)[1]; idx, _, num = name.rpartition("/")
            if not num.isdigit(): continue
            m = QUAL.search(text); lv = m.group(1) if m else "none"
            level[norm(idx)][int(num)] = lv
            if lv in ("3", "4"): words[norm(idx)].append(len(WORD.findall(NOINC.sub("", text))))
    print("index pages:", len(info), " books with pages:", len(level), flush=True)
    for idx in level:                                 # pages whose index page is missing from the dump
        info.setdefault(idx, dict(id="0", tr="", lang="", year="", author="", title=""))

    left = []; cand = []
    for idx, f in sorted(info.items()):
        ext = idx.rsplit(".", 1)[-1].lower() if "." in idx else ""
        if idx in flags: left.append((idx, "flagged: " + flags[idx])); continue
        if f["tr"] or any(w in idx or w in f["title"] for w in TRANSLATION_WORDS): left.append((idx, "translation")); continue
        if f["lang"] and f["lang"].strip().lower() not in ("te", "tel", "telugu", "తెలుగు"): left.append((idx, "language " + f["lang"][:20])); continue
        if ext not in ("pdf", "djvu"): left.append((idx, "not a PDF or DjVu index")); continue
        cand.append(idx)
    fi = file_info(cand)
    cc = [n for n in cand if n in fi and licence(fi[n]["meta"], False) == "CC-unverified" and fi[n]["repo"] == "shared"]
    tk = tickets(cc)
    print("candidates:", len(cand), " files found:", len(fi), " CC files:", len(cc), " with ticket:", len(tk), flush=True)

    books = []; overlap = []; used = set()
    for idx in cand:
        f = info[idx]; x = fi.get(idx)
        if not x or not x["url"]: left.append((idx, "no file behind the index")); continue
        if not x["pages"]: left.append((idx, "file has no page count")); continue
        src = " ".join(x["meta"].get(k, "") for k in ("Credit", "ImageDescription", "Artist"))
        hit = None
        for m in DLI.finditer(idx + " " + src):
            if m.group(1) in pool_num: hit = pool_num[m.group(1)]
        for m in IA.finditer(src):
            if m.group(1) in pool_set: hit = m.group(1)
        lv = level.get(idx, {})
        done = sorted(p for p, v in lv.items() if v in ("3", "4"))
        if hit:
            left.append((idx, "in the pool as " + hit)); overlap.append((hit, idx, x["pages"], done)); continue
        want = [p for p in range(1, x["pages"] + 1) if lv.get(p, "missing") not in ("0", "3", "4")]
        if not want: left.append((idx, "nothing left to read")); continue
        slug = re.sub(r"[^A-Za-z0-9]+", "_", idx.rsplit(".", 1)[0]).strip("_")[:40]
        ident = f"wsun_{int(f['id']):07d}" + ("_" + slug if slug else "")
        assert ident not in used, ident
        used.add(ident)
        w = words.get(idx, [])
        per = sum(w) / len(w) if len(w) >= 5 else a.words_per_page
        y = re.search(r"(?<!\d)(1[5-9]\d\d|20[0-2]\d)(?!\d)", f["year"])
        era = next(e for lim, e in ERAS if int(y.group(1)) < lim) if y else "unknown"
        cnt = collections.Counter(lv.get(p, "missing") for p in want)
        note = (f"licence: {x['meta'].get('LicenseShortName', '') or 'none given'}; file pages {x['pages']}; "
                f"proofread {len(done)}; to read: " + ", ".join(f"{k} {v}" for k, v in sorted(cnt.items())))
        books.append(dict(identifier=ident, title=f["title"] or idx, creator=f["author"], year=y.group(1) if y else "",
                          era=era, status=licence(x["meta"], idx in tk), pages=len(want), est_raw_words=int(len(want) * per),
                          notes=note, idx=idx, url=x["url"], kind="djvu" if idx.lower().endswith(".djvu") else "pdf",
                          file_pages=x["pages"], want=want))
    # sets of about --per-set pages, filled largest book first
    k = max(1, round(sum(b["pages"] for b in books) / a.per_set)); load = [0] * k
    for b in sorted(books, key=lambda b: -b["pages"]):
        i = load.index(min(load)); b["set"] = f"wsun{i + 1}"; load[i] += b["pages"]
    cols = ["identifier", "title", "creator", "year", "era", "status", "pages", "est_raw_words", "notes"]
    row = lambda b: "\t".join(str(b[c]).replace("\t", " ").replace("\n", " ") for c in cols) + "\n"
    books.sort(key=lambda b: b["identifier"])
    with open(f"{a.out}/books.tsv", "w", encoding="utf-8") as o:
        o.write("\t".join(cols) + "\n"); o.writelines(row(b) for b in books)
    for i in range(k):
        with open(f"{a.out}/wsun{i + 1}.tsv", "w", encoding="utf-8") as o:
            o.write("\t".join(cols) + "\n"); o.writelines(row(b) for b in books if b["set"] == f"wsun{i + 1}")
    with open(f"{a.out}/files.tsv", "w", encoding="utf-8") as o:
        o.write("identifier\tset\tfile\taddress\tkind\tfile_pages\tindex\n")
        for b in books: o.write(f"{b['identifier']}\t{b['set']}\t{b['url'].rsplit('/', 1)[-1]}\t{b['url']}\t{b['kind']}\t{b['file_pages']}\t{b['idx']}\n")
    with open(f"{a.out}/pages_wanted.tsv", "w", encoding="utf-8") as o:
        o.write("identifier\tpage_in_pdf\tpage_in_scan\n")
        for b in books:
            for j, p in enumerate(b["want"]): o.write(f"{b['identifier']}\t{j + 1}\t{p}\n")
    with open(f"{a.out}/left_out.tsv", "w", encoding="utf-8") as o:
        o.write("index\treason\n"); o.writelines(f"{i}\t{r}\n" for i, r in sorted(left))
    with open(f"{a.out}/pool_overlap.tsv", "w", encoding="utf-8") as o:
        o.write("pool_identifier\tindex\tfile_pages\tproofread_pages\n")
        for h, i, n, d in sorted(overlap): o.write(f"{h}\t{i}\t{n}\t{','.join(map(str, d))}\n")
    tot = collections.Counter()
    for b in books:
        for key in ("ALL", b["status"], "kind " + b["kind"], "era " + b["era"]):
            tot[key, "books"] += 1; tot[key, "pages"] += b["pages"]; tot[key, "words"] += b["est_raw_words"]
    for key in sorted({k for k, _ in tot}): print(f"{key}\tbooks {tot[key, 'books']}\tpages {tot[key, 'pages']}\test words {tot[key, 'words']}")
    print("sets:", load)
    for r, n in collections.Counter(re.sub(r"(in the pool as|language|flagged:) .*", r"\1", r) for _, r in left).most_common(): print("left out:", r, n)

if __name__ == "__main__":
    main()
