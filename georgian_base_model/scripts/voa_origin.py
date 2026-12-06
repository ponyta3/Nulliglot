"""Voice of America Georgian (amerikiskhma.com, MOT archive): for every article, say by rule
whether it is the Georgian service's own reporting or a version of an English text, and whether
it is credited to a news agency.

    python voa_origin.py <raw_dir> <out.tsv> [<pages.jsonl.gz>]

<raw_dir> is data/raw, as filled by download_voa.py. No model is used: only bylines, credit
lines, datelines, sections, links and web addresses.

Two passes. The first, without <pages.jsonl.gz>, judges from the MOT archive alone; its table
tells download_voa_site.py which pages to fetch. The second, with the page records written by
voa_page.py, judges every article that has a page from the page: the complete text (the
archive lost what stood in links, bold and italics, where credit lines often are), the byline
and section shown on the page, and the links inside the text. Articles without a page are
judged from the archive as in the first pass. Column `text_source` says which was used.

BUCKET (column `bucket`) and the rule that decided it (column `rule`). A rule for "translated"
wins over a rule for "original".

  translated   the article is a version of a text in another language
    twin: same address          the web-address slug equals the slug of an English VOA page
                                (a headline of at least 5 content words)
    twin: similar address       slug words overlap an English VOA slug of at least 5 content
                                words: Jaccard >= 0.6
                                Both rules ask that the English page was published within days
                                (article number close to the Georgian one). English pages of
                                2019 to 2021 were renumbered later, so for Georgian articles of
                                those years the time test is replaced by a stricter word test
                                (same slug, or Jaccard >= 0.8)
    english correspondent       the text credits a VOA correspondent who is not on the Georgian
                                service ("ამერიკის ხმის კორესპონდენტი დორიან ჯონსი იუწყება")
    foreign byline              the author field holds a reporter of the English service, or
                                another language service of VOA
    other voa service           a credit line names another VOA service as the maker
    editorial                   US government editorial (written in English by the editorial
                                office, published in every VOA language)
    press review                "foreign press review": passages of English newspaper articles
                                put into Georgian
    translation note            a line says who translated the piece, or that it is a translation
    link to voa original        (pages only) the running text links to an article of the English
                                service or of another VOA language service
  original     the Georgian service's own reporting
    staff byline                the author field holds a reporter of the Georgian service
    staff sign-off              the text ends or begins with a Georgian-service reporter's name
    georgian service credit     the text says the Georgian service made it or was spoken to
    georgia dateline            dateline from a town in Georgia
    staff correspondent credit  the text credits a Georgian-service reporter as correspondent
  unknown      no rule applies. Column `rule` then holds a hint, not a verdict:
  (the first hint that applies, in this order)
    possible twin               weaker slug overlap near in time (Jaccard 0.4 to 0.6), or a short
                                topic slug (under 5 content words) equal or close to an English
                                one near in time: the same subject, not provably the same text
    english headline slug       not a Georgia topic; the slug is an English headline of 5 or more words, but no
                                English VOA page with that slug was found (agency stories and
                                deleted pages are not in the English list)
    interview section           filed under "interview", no other evidence
    georgia topic               filed under or tagged "Georgia", or Georgia named in the headline; no
                                other evidence (the English service seldom covers these)
    no evidence

AGENCY (column `agency`, with `agency_rule`): the article is credited to or made from agency
or RFE/RL material, which is not public domain.
    byline        the author field names the agency or RFE/RL
    credit line   a line at the start or end says the piece was made from or uses its material
                  ("მასალაში გამოყენებულია ...", "სტატია მომზადდა ... საფუძველზე")
    twin          the English twin carries the agency's byline or credit line (MOT English
                  index), or its address is marked "reu-", "ap-", "afp-"
Column `agency_cited` lists agencies that are only quoted as a source in the running text
("as Reuters reports"); these articles are VOA's own text and are not marked.

The English lists reach back to 2012: for older articles no twin can be found.
"""
import bisect, collections, glob, gzip, json, os, re, sys
import textutil as T

import voa_page

RAW, OUT = sys.argv[1], sys.argv[2]
PAGES = sys.argv[3] if len(sys.argv) > 3 else None
ART = f"{RAW}/voa/unpacked/kat_amerikiskhma/article"

# Reporters of the Georgian service: author fields, sign-off lines and correspondent credits
# of the archive (surname stems, so that case endings match).
STAFF = ["ზაზა წულაძ", "ნინო დალაქიშვილ", "ია მეურმიშვილ", "მაია ქვარცხავა", "ანი ჩხიკვაძ", "ეკა მაღალდაძ",
         "საბა გუჯაბიძ", "მარიამ უგრეხელიძ", "ქართლოს შარაშენიძ", "ანა კალანდაძ", "გია მელიქიშვილ",
         "ალექსანდრე მელიქიშვილ", "ლევან ღირსიაშვილ", "ელენე ბარათაშვილ", "ქეთი გაბუნია", "ქეთევან გაბუნია",
         "ნინია კაკაბაძ", "ზაქარია კიკნაძ", "ირინა ცერცვაძ", "თეა თუაშვილ", "ნანა საჯაია"]
STAFF_RE = re.compile("|".join(s.replace(" ", r"\s+") for s in STAFF))
GEORGIAN_SURNAME = re.compile(r"(?:შვილ[ა-ჰ]{1,3}|ძე|ია|ავა|უა)(?:მ|ს|სთან)?$")
NOT_AUTHOR = ("ამერიკის ხმა", "ახალი ამბების რედაქცია")          # desk names: no evidence
OWN_DESK = ("ქართული რედაქცია",)
AGENCIES = [("rferl", re.compile(r"RFE|რადიო\s*[„\"“”']?\s*თავისუფ|თავისუფალი ევროპა", re.I)),
            ("reuters", re.compile(r"როიტერ|reuters", re.I)),
            ("ap", re.compile(r"ასოშ[იე]+[ჲი]?[თტ][ეი]დ|ასოშეი[თტ]ედ|associated press|\bAP\b|(?<![ა-ჰ])ეი[- ]?პი(?![ა-ჰ])", re.I)),
            ("afp", re.compile(r"\bAFP\b|ფრანს[- ]?პრეს|france[- ]presse|(?<![ა-ჰ])ეი[- ]?ეფ[- ]?პი", re.I))]
# "the piece was prepared from / uses material of ..."
CREDIT = re.compile(r"^\W*(?:ეს\s+)?(?:მასალა|მასალაში|სტატია|სტატიაში|სიუჟეტი|სიუჟეტში|რეპორტაჟი)\s.{0,200}?(?:დაყრდნობით|დაყარდნობით|"
                    r"საფუძველზე|ეყრდნობა|გამოყენებულია|მომზადდა|მომზადებულია|მოამზადა)"
                    r"|რადიო\s*[„\"“”']?თავისუფლების[„\"“”']?\s+ჟურნალისტ.{0,80}(?:სიუჟეტ|სტატი|მასალ)[ა-ჰ]*.{0,40}(?:მოამზადა|გთავაზობთ)")
OTHER_SERVICE = re.compile(r"ამერიკის\s+ხმის[\"“”„']*\s*[ა-ჰ]*\s*(?:რუსულ|უკრაინულ|აზერბაიჯანულ|სომხურ|კორეულ|სპარსულ|თურქულ|"
                           r"ინგლისურ|ჩინურ|ექსტრემიზმის)[ა-ჰ ]{0,25}(?:რედაქცი|განყოფილებ|სამსახურ|ოფის)")
GEO_SERVICE = re.compile(r"ამერიკის\s+ხმის[\"“”„']*\s*,?\s*ქართულ[ა-ჰ]*\s+(?:რედაქცი|განყოფილებ|სამსახურ)")
TRANSLATED_BY = re.compile(r"(?:^|[\s,.])(?:თარგმნა|თარგმანი\s*:|მთარგმნელი\s*:)\s*[ა-ჰ]+\s+[ა-ჰ]+")
CORR = re.compile(r"ამერიკის\s+ხმის[\"“”„'«»]*\s*,?\s*(?:[ა-ჰ]+\s+){0,2}?(?:კორესპონდენტ|ჟურნალისტ|რეპორტიორ)[ა-ჰ]*\s*,?\s*"
                  r"([ა-ჰ]{2,})\s+((?:დე\s+|ო['’]?)?[ა-ჰ]{3,})(.{0,90})")
REPORTS = re.compile(r"იუწყებ|მოგვითხრობ|გვატყობინებ|გადმოგვცემ|იტყობინებ|არკვევ|გვიყვებ|აშუქებ|მოამზად|რეპორტაჟ|დაინტერესდა|გაესაუბრა|ესაუბრა")
NOT_NAME = re.compile(r"(?:ში|დან|თან|ზე|ის|ით|ად|მა|ებს|ები)$")       # first word: a place or common word, not a first name
NOT_SURNAME = re.compile(r"(?:ში|დან|ზე|ების)$")
STOPWORD = set("ცნობით საუბრისას განუცხადა განაცხადა იუწყება მოგვითხრობს თანამშრომლები უნივერსიტეტის კითხვაზე დაუსვა "
               "სახელმწიფო პოლიტიკურ საგარეო ყოფილ დასავლეთ ადგილიდან საუბარში ეწვია ესტუმრა იყო რომ და თუ გაერთიანებული თეოლოგ "
               "ნიუ პორტ რომელიც მიერ".split())
GEO_TOWNS = "თბილისი|გორი|ქარელი|ურეკი|ბათუმი|ქუთაისი|ზუგდიდი|რუსთავი|ფოთი|თელავი|ახალციხე|ხურვალეთი|ანაკლია"
DATELINE = re.compile(r"^(.{0,45}?)\s*[—–]$")
SIGNOFF = re.compile(r"^(?:რადიო\s+)?(?:ამერიკის\s+ხმა[\s,.]*)?(" + STAFF_RE.pattern + r")[ა-ჰ]*[\s,.\-–—]*"
                     r"(?:(?:რადიო\s+)?ამერიკის\s+ხმა|თბილისი(?:დან)?|ვაშინგტონი(?:დან)?|ნიუ[- ]იორკი(?:დან)?|[\d.\s,]+)*[\s,.]*$")
EDITORIAL = "ეს არის სარედაქციო წერილი"
GEO_TOPIC = re.compile(r"საქართველო|ქართულ|ქართველ|თბილის|აფხაზეთ|ცხინვალ|სამხრეთ ოსეთ")
PRESS_REVIEW = re.compile(r"უცხოური\s+პრესის\s*მიმოხილვ")
CITED = re.compile(r"(ცნობით|იუწყება|იტყობინება|ინფორმაციით|გადმოსცემს|წერს|ავრცელებს|თქმით)")
# Addresses of the English service and of other VOA language services (not the Georgian
# service's own old address voanews.com/georgian, its blog, or the English-teaching site)
VOA_HOST = re.compile(r"^https?://(?:[a-z0-9-]+\.)*(voanews\.com|voa\.gov|golosameriki\.(?:com|ru)|golos-ameriki\.ru|holosameryky\.com|"
                      r"amerikaninsesi\.(?:com|org)|amerikayidzayn\.com|voachinese\.com|voaafrique\.com|voakorea\.com|"
                      r"zeriamerikes\.com|glasamerike\.net|voaindonesia\.com|voazimbabwe\.com|voahausa\.com|voaswahili\.com|"
                      r"voatiengviet\.com|voathai\.com|urduvoa\.com|voabangla\.com|darivoa\.com|pashtovoa\.com|"
                      r"amerikaovozi\.com|dengiamerika\.com|voanoticias\.com|voaportugues\.com)(/[^?#]*)?", re.I)
NOT_ORIGINAL_LINK = re.compile(r"^https?://(?:blogs|learningenglish|www\.insidevoa)\.|voanews\.com/georgian|^https?://[^/]+/?$", re.I)

def voa_links(links):
    """Links of the running text that lead to a text of the English service or of another VOA
    language service (an article, an editorial; not a front page, not the Georgian service)."""
    out = []
    for u, t in links:
        m = VOA_HOST.match(u)
        if m and not NOT_ORIGINAL_LINK.search(u) and re.search(r"/(?:a|content)/|\.html$|editorials", u): out.append(u)
    return out

STOP = set("the a an of in to for and on at as with by from is are after over amid says say us s t".split())

def tok(slug):
    return frozenset(w for w in slug.split("-") if w and w not in STOP)

def real_date(d):
    """Articles written before May 2010 were moved to the present site in 2010 and carry the
    date of the move; their address keeps the true date (a-54-2008-08-13-voa1-..., a-54-a-2004-07-09-...)."""
    m = re.search(r"/a/a-54-(?:a-|copy-of-)?((?:19|20)\d\d)-(\d\d)-(\d\d)-", d["url"])
    return "-".join(m.groups()) if m else d["time_published"][:10]

def load_english():
    slugs = collections.defaultdict(list)          # slug -> article numbers
    for f in sorted(glob.glob(f"{RAW}/voa/eng_sitemaps/sitemap_*_*.xml.gz")):
        for m in re.finditer(r"<loc>https://www\.voanews\.com/a/([^<]*)/(\d+)\.html</loc>", gzip.open(f, "rt", encoding="utf-8").read()):
            s = m.group(1).lower().rsplit("_", 1)[-1].strip("-")       # 2019-2021 addresses: section_topic_slug
            if s: slugs[s].append(int(m.group(2)))
    byid = {}                                      # article number -> (authors, agency credit)
    for l in open(f"{RAW}/voa/eng_voanews_index.tsv", encoding="utf-8"):
        p = l.rstrip("\n").split("\t")
        if p[0] != "content_type":
            byid[p[1]] = (p[4], p[5])
            if p[2] and p[1].isdigit(): slugs[p[2].lower().rsplit("_", 1)[-1].strip("-")].append(int(p[1]))
    return slugs, byid

def agency_names(s):
    return [a for a, rx in AGENCIES if rx.search(s)]

def main():
    slugs, byid = load_english()
    pages = voa_page.load(PAGES)
    items = sorted((i, s) for s, v in slugs.items() for i in set(v)); ids = [i for i, _ in items]
    toks = {s: tok(s) for s in slugs}
    index = collections.defaultdict(list)          # token -> slugs with at least 5 content words
    for s, t in toks.items():
        if len(t) >= 5:
            for w in t: index[w].append(s)
    tot = collections.Counter(); rows = []
    for f in sorted(glob.glob(f"{ART}/*.json")):
        d = json.load(open(f, encoding="utf-8"))
        m = re.search(r"/a/(?:(.*)/)?(\d+)\.html$", d["url"])
        slug, gid = (m.group(1) or "").lower().strip("-"), int(m.group(2))
        paras = [T.tidy(p) for p in d["paragraphs"]]; paras = [p for p in paras if p]
        authors = [a.strip() for a in d.get("authors") or []]
        section = (d.get("section") or "").strip(); title = " ".join(T.tidy(d.get("title") or "").split())
        page = pages.get(str(gid)); links = []
        if page:
            paras = [T.tidy(t) for _, t in voa_page.page_paragraphs(page)]; paras = [p for p in paras if p]
            authors += [a for a in page["authors"] if a not in authors]
            section = page["section"] or section
            links = [(u, t) for where, u, t in page["links"] if where == "text"]
        text = "\n".join(paras)
        edge = [p for p in paras[:2] + paras[-3:] if len(p) < 300]
        tr, orig, hint, ag = [], [], [], []        # (rule, evidence)

        # --- agency and RFE/RL
        for a in authors:
            for n in agency_names(a): ag.append((n, "byline", a))
        for p in edge:
            if CREDIT.search(p):
                for n in agency_names(p): ag.append((n, "credit line", p[:160]))
                if OTHER_SERVICE.search(p): tr.append(("other voa service", p[:160]))
            if TRANSLATED_BY.search(p) and len(p) < 160: tr.append(("translation note", p[:160]))
        cited = sorted({n for p in paras for n, rx in AGENCIES for mm in rx.finditer(p) if CITED.search(p[mm.end():mm.end() + 40])})

        for u in voa_links(links): tr.append(("link to voa original", u[:200]))

        # --- twin by web address
        legacy = bool(re.match(r"a-54-|article-", slug)); t = tok(slug) if not legacy else frozenset()
        twin = None
        era = "2019" <= d["time_published"][:4] <= "2021"      # English pages of these years were renumbered later
        isnear = lambda i: -4000 <= i - gid <= 1500
        if len(t) >= 3:
            same = min(slugs[slug], key=lambda i: abs(i - gid)) if slug in slugs else None
            if same and len(t) >= 5 and (era or isnear(same)):
                twin = ("twin: same address", slug, same, 1.0)
            else:
                best = (0.0, None, None)
                lo, hi = bisect.bisect_left(ids, gid - 4000), bisect.bisect_right(ids, gid + 1500)
                for i, s in items[lo:hi]:
                    et = toks[s]
                    if et:
                        j = len(t & et) / len(t | et)
                        if j > best[0]: best = (j, s, i)
                if len(t) >= 5 and best[0] < 0.8 and era:      # no usable article number: look among all English slugs
                    cand = collections.Counter(s for w in t for s in index.get(w, ()) if len(index[w]) < 5000)
                    for s, c in cand.most_common(30):
                        j = len(t & toks[s]) / len(t | toks[s])
                        if j >= 0.8 and j > best[0]: best = (j, s, min(slugs[s], key=lambda i: abs(i - gid)))
                j, s, i = best
                near = i is not None and isnear(i)
                if s and len(t) >= 5 and len(toks[s]) >= 5 and (j >= 0.8 or (j >= 0.6 and near)):
                    twin = ("twin: similar address", s, i, j)
                elif s and near and (j >= 0.4 and len(t) >= 4 or j >= 0.6):
                    hint.append(("possible twin", f"{s} ({j:.2f})"))
        if twin:
            tr.append((twin[0], f"voanews.com/a/{twin[1]}/{twin[2]}.html" + ("" if twin[3] == 1.0 else f" ({twin[3]:.2f})")))
            au, cr = byid.get(str(twin[2]), ("", ""))
            for n in agency_names(au + " ; " + cr): ag.append((n, "twin", f"{twin[2]}: {au} | {cr}"))
            pre = re.match(r"(reu|ap|afp|rferl|rfe)-", twin[1])          # voanews.com marks agency stories in the address
            if pre: ag.append(({"reu": "reuters", "rfe": "rferl"}.get(pre.group(1), pre.group(1)), "twin", twin[1]))

        # --- bylines
        for a in authors:
            if agency_names(a) or a in NOT_AUTHOR or not a: continue
            if STAFF_RE.search(a) or a in OWN_DESK: orig.append(("staff byline", a))
            elif "რედაქცია" in a: tr.append(("foreign byline", a))
            elif not GEORGIAN_SURNAME.search(a.split()[-1]): tr.append(("foreign byline", a))
            else: hint.append(("unlisted georgian byline", a))
        # --- credits in the text
        for p in paras[:5] + paras[-3:]:
            for mm in CORR.finditer(p):
                first, sur, rest = mm.groups(); name = f"{first} {sur}"
                if STAFF_RE.search(name) or (len(sur) >= 4 and any(x.startswith(name) for x in STAFF)):      # also a cut-off staff name
                    orig.append(("staff correspondent credit", name)); continue
                if (not REPORTS.search(rest) or NOT_NAME.search(first) or NOT_SURNAME.search(sur) or REPORTS.match(sur)
                        or first in STOPWORD or sur in STOPWORD): continue
                if GEORGIAN_SURNAME.search(sur): continue          # a Georgian name that is not on the staff list: no verdict
                tr.append(("english correspondent", name))
        for p in edge:
            if len(p) < 90 and SIGNOFF.match(p): orig.append(("staff sign-off", p))
            mm = DATELINE.match(p)
            if mm and re.search(GEO_TOWNS, mm.group(1)): orig.append(("georgia dateline", p))
        mm = GEO_SERVICE.search(text)
        if mm: orig.append(("georgian service credit", text[max(0, mm.start() - 30):mm.end() + 30].replace("\n", " ")))
        if any(p.startswith(EDITORIAL) for p in paras[:2] + paras[-2:]) or section == "სარედაქციო წერილები":
            tr.append(("editorial", ""))
        if PRESS_REVIEW.search(title + " " + " ".join(paras[:2])[:300]) or "press-review" in slug or "pressreview" in slug:
            tr.append(("press review", ""))
        # --- hints for the rest
        if section == "საქართველო" or "საქართველო" in (d.get("keywords") or []) or GEO_TOPIC.search(title):
            hint.append(("georgia topic", ""))
        if not legacy and len([w for w in slug.split("-") if w.isalpha()]) >= 5: hint.append(("english headline slug", slug))
        if section == "ინტერვიუ": hint.append(("interview section", ""))

        if tr: bucket, (rule, ev) = "translated", tr[0]
        elif orig: bucket, (rule, ev) = "original", orig[0]
        else: bucket, (rule, ev) = "unknown", (hint[0] if hint else ("no evidence", ""))
        agency = ag[0] if ag else ("", "", "")
        w = T.nwords(text)
        rows.append((str(gid), real_date(d), str(w), bucket, rule, ev, "; ".join(sorted({r for r, _ in tr + orig + hint})),
                     agency[0], agency[1], agency[2], ";".join(sorted({a for a, _, _ in ag})), ";".join(cited),
                     section, "; ".join(authors), title, d["url"], "site" if page else "archive",
                     " ".join(sorted({u for u, _ in links if VOA_HOST.match(u)}))[:500]))
        tot[(bucket, rule)] += 1; tot[(bucket, rule, "w")] += w
        if agency[0]: tot[("agency", agency[0], agency[1])] += 1; tot[("agency", agency[0], agency[1], "w")] += w
    os.makedirs(os.path.dirname(os.path.abspath(OUT)), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as o:
        o.write("id\tdate\tgeorgian_words\tbucket\trule\tevidence\tall_rules\tagency\tagency_rule\tagency_evidence\tall_agencies\t"
                "agency_cited\tsection\tauthors\ttitle\tlink\ttext_source\tvoa_links\n")
        for r in rows: o.write("\t".join(x.replace("\t", " ").replace("\n", " ") for x in r) + "\n")
    print("bucket\trule\tarticles\tgeorgian_words (raw, before cleaning)")
    for k in sorted(k for k in tot if len(k) == 2): print(f"{k[0]}\t{k[1]}\t{tot[k]}\t{tot[k + ('w',)]}")
    print("agency\trule\tarticles\tgeorgian_words")
    for k in sorted(k for k in tot if len(k) == 3 and k[0] == "agency"): print(f"{k[1]}\t{k[2]}\t{tot[k]}\t{tot[k + ('w',)]}")

if __name__ == "__main__":
    main()
