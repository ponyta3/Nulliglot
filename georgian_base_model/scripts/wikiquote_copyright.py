"""Wikiquote: find the quotations whose author is still in copyright in Georgia.

    python wikiquote_copyright.py <kawikiquote dump> <clean wikiquote dir> <wikipedia_origin.tsv>
                                  <exclusions dir> [--wikisource metadata.tsv] [--offline]

The site licence (CC BY-SA) covers the work of the Wikiquote editors, not the rights of the
quoted author. A quotation stays only when its author died in 1955 or earlier (life + 70 years,
counted on 4 Dec 2026). Unknown year of death = out (not assumed public domain). Proverbs and
folk sayings stay. The cleaner (clean_wikipedia.py) is not changed: this script reads its
output and the dump, and writes a drop list that corpus_dedup.py applies.

Page kinds (from the page's own categories)
  proverbs  category with ანდაზ                     kept whole
  person    category პიროვნებები ... or ქართველი ... the page is in or out with its subject
  work      novel, poem, story                      in or out with the author of the work: a
            known person linked or named (genitive) in the lead, in a category, the author of
            the Wikisource work of the same title, or wikiquote_works_manual.tsv; none found =
            unknown = out
  film      film, series, cartoon                   out: a joint work; no Georgian film here can
            be shown to have all its authors dead by 1955
  theme     (love, time, ...) one quotation per paragraph, each with its own author: the
            paragraph is matched to its {{Q}} template in the dump and judged by the author
            field; a paragraph with no template or no author = out
A page left with fewer than 30 Georgian words (the cleaner's own minimum) is dropped.

Year of death of a person, first source that answers:
  1. wikiquote_authors_manual.tsv (documented corrections; died = folk: a folk text, kept;
     died = foreign: a foreign author quoted on a Georgian page, a translation, dropped)
  2. the lead of the person's Wikiquote page: "(დ. ... ― გ. ..., 1907"
  3. categories of the ka.wikipedia article of the same title (გარდაცვლილი_1907); a person
     born after 1905 with no year of death is alive or died after 1955 = in copyright
  4. wikisource_authors.tsv
  5. ka.wikipedia API (exact title or redirect only, never a search) -> Wikidata P569 / P570;
     answers are cached in wikiquote_author_lookup.tsv, so a rerun asks nothing again.
     Generic User-Agent, 1 request per second, stops at the first HTTP 429.
Output (exclusions dir)
  wikiquote_authors.tsv        every person: years, source, verdict, pages, quotations
  wikiquote_copyright.tsv      one row per page: kind, author, verdict, words kept and dropped
  wikiquote_copyright_drops.tsv  drop list: source, doc, paragraph index (* = whole page), words, reason
"""
import argparse, collections, csv, json, os, re, sys, time, urllib.parse, urllib.request, urllib.error
import clean_wikipedia as cw
from textutil import KAW, tidy, nwords

LIMIT, MIN_WORDS = 1955, 30
UA = "corpus-research-script/1.0 (python-urllib)"
LINK = re.compile(r"\[\[\s*:?\s*(?:w:)?\s*([^\]|#]+)")

def kind(cats):
    if any("ანდაზ" in c for c in cats): return "proverbs"
    if any("ფილმ" in c or "სერიალ" in c for c in cats): return "film"
    if any(k in c for c in cats for k in ("ნაწარმოებ", "რომან", "პოემ", "მოთხრობ", "პროზა")): return "work"
    if any(c.startswith("პიროვნებები") or c.startswith("ქართველი ") or c.startswith("საქართველოს ") for c in cats): return "person"
    if any(c.startswith("თემატური") for c in cats): return "theme"
    return "other"

def lead_years(text):
    """(born, died) from '(დ. 8 ნოემბერი, 1837 ― გ. 12 სექტემბერი, 1907' in the lead."""
    lead = text[:1500]
    m = re.search(r"\(\s*დ\.([^)]{0,200}?)\bგ\.([^)]{0,120})", lead)
    if m:
        b = re.findall(r"\b(\d{3,4})\b", m.group(1)); d = re.findall(r"\b(\d{3,4})\b", m.group(2))
        return (b[-1] if b else ""), (d[0] if d else "")
    m = re.search(r"\(\s*დ\.([^)]{0,120})\)", lead)
    if m:
        b = re.findall(r"\b(\d{4})\b", m.group(1))
        return (b[-1] if b else ""), ""
    return "", ""

def api(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r: return json.load(r)

def lookup_online(name):
    """(born, died, note) from Wikidata through the ka.wikipedia page of exactly this title."""
    q = urllib.parse.urlencode({"action": "query", "titles": name, "prop": "pageprops", "redirects": 1,
                                "ppprop": "wikibase_item|disambiguation", "format": "json"})
    d = api("https://ka.wikipedia.org/w/api.php?" + q); time.sleep(1)
    pages = list(d.get("query", {}).get("pages", {}).values())
    if not pages or "missing" in pages[0]: return "", "", "no ka.wikipedia page of this title"
    pp = pages[0].get("pageprops", {})
    if "disambiguation" in pp: return "", "", "ka.wikipedia title is a disambiguation page"
    qid = pp.get("wikibase_item")
    if not qid: return "", "", "ka.wikipedia page has no Wikidata item"
    e = api(f"https://www.wikidata.org/wiki/Special:EntityData/{qid}.json")["entities"]; time.sleep(1)
    e = next(iter(e.values())); cl = e.get("claims", {})
    def year(p):
        ys = []
        for c in cl.get(p, []):
            try: ys.append(int(c["mainsnak"]["datavalue"]["value"]["time"][:5]))
            except Exception: pass
        return str(max(ys)) if ys else ""
    human = any(c.get("mainsnak", {}).get("datavalue", {}).get("value", {}).get("id") == "Q5" for c in cl.get("P31", []))
    note = f"Wikidata {qid} via ka.wikipedia '{pages[0].get('title')}'" + ("" if human else " (not a person)")
    if not human: return "", "", note
    return year("P569"), year("P570"), note

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dump"); ap.add_argument("clean"); ap.add_argument("origin"); ap.add_argument("excl")
    ap.add_argument("--offline", action="store_true")
    ap.add_argument("--wikisource", default="", help="metadata.tsv of the cleaned Wikisource (title -> author of a work)")
    a = ap.parse_args()
    X = a.excl
    raw = {str(pid): (title, text) for pid, title, text in cw.pages(a.dump)}
    cats = {pid: [c.strip() for c in cw.QCAT.findall(t)] for pid, (ti, t) in raw.items()}
    bytitle = {ti: pid for pid, (ti, t) in raw.items()}
    kept = sorted((os.path.basename(f)[:-4] for f in os.listdir(a.clean) if f.endswith(".txt")), key=int)

    # ---- sources for years of death
    wp = {}
    for l in open(a.origin, encoding="utf-8"):
        r = l.rstrip("\n").split("\t")
        if len(r) > 10: wp[r[1]] = r[10]
    ws = {}
    for r in csv.DictReader(open(f"{X}/wikisource_authors.tsv", encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE):
        if r["death_year"]: ws[r["author"]] = r["death_year"]
    def table(name):
        p = f"{X}/{name}"
        return list(csv.DictReader(open(p, encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE)) if os.path.exists(p) else []
    manual = {r["name"]: r for r in table("wikiquote_authors_manual.tsv")}
    works_manual = {r["title"]: r for r in table("wikiquote_works_manual.tsv")}
    cache = {r["name"]: r for r in table("wikiquote_author_lookup.tsv")}
    stopped = [a.offline]

    def person(name):
        """dict(born, died, source, verdict) ; verdict: pd / copyright / unknown / folk"""
        if name in manual and manual[name]["same_as"]:        # the page title is not the person's article title
            r = dict(person(manual[name]["same_as"]))
            r["source"] = f"as {manual[name]['same_as']} ({manual[name]['note']}): " + r["source"]
            return r
        if name in manual:
            m = manual[name]; b, d, src = m["born"], m["died"], "manual: " + m["note"]
            if m["died"] in ("folk", "foreign"): return dict(born="", died="", source=src, verdict=m["died"])
        else:
            b = d = src = ""
            if name in bytitle:
                b, d = lead_years(raw[bytitle[name]][1])
                if d: src = "Wikiquote page lead"
            if not d and name in wp:
                dd = re.findall(r"(?:^|\|)გარდაცვლილი_(\d{3,4})(?:\||$)", wp[name]); bb = re.findall(r"(?:^|\|)დაბადებული_(\d{3,4})(?:\||$)", wp[name])
                if dd: d, src = dd[0], "ka.wikipedia category"
                elif bb: b, src = bb[0], "ka.wikipedia category (birth only)"
            elif d and name in wp:                 # two sources: note a disagreement
                dd = re.findall(r"(?:^|\|)გარდაცვლილი_(\d{3,4})(?:\||$)", wp[name])
                if dd and dd[0] != d: src += f"; ka.wikipedia category says {dd[0]}"
                elif dd: src += " = ka.wikipedia category"
            if not d and name in ws: d, src = ws[name], "wikisource_authors.tsv"
            if not d and not (b and b.isdigit() and int(b) > LIMIT - 50):   # born after 1905 with no year of death: no need to ask
                if name not in cache and not stopped[0]:
                    try:
                        ob, od, note = lookup_online(name)
                        cache[name] = dict(name=name, born=ob, died=od, note=note)
                    except urllib.error.HTTPError as e:
                        if e.code == 429: stopped[0] = True; print("HTTP 429: online lookups stopped", file=sys.stderr)
                        else: cache[name] = dict(name=name, born="", died="", note=f"HTTP {e.code}")
                    except Exception as e:
                        print("lookup failed", name, repr(e)[:80], file=sys.stderr)
                if name in cache:
                    c = cache[name]
                    if c["died"]: d, src = c["died"], c["note"]
                    elif c["born"] and not b: b, src = c["born"], c["note"] + " (birth only)"
                    elif not src: src = c["note"]
        if d and d.lstrip("-").isdigit():
            v = "old" if int(d) <= 1800 else "pd" if int(d) <= LIMIT else "copyright"   # old: Old or Middle Georgian, out as on Wikisource (user decision of 6 Dec 2026)
        elif b and b.isdigit() and int(b) > LIMIT - 50: v = "copyright"      # born after 1905, no year of death: alive or died after 1955
        else: v = "unknown"                                                  # out, not assumed public domain
        return dict(born=b, died=d, source=src or "no source", verdict=v)

    pc = {}
    def P(name):
        if name not in pc: pc[name] = person(name)
        return pc[name]

    geo = {ti for pid, (ti, t) in raw.items()        # the cleaner's own set of Georgian pages
           if (any(c.startswith(cw.GEORGIAN_CAT) for c in cats[pid]) or ti == "ქართული ანდაზები") and ti not in cw.OTHER_LANGUAGE}
    wstitle = {}
    if a.wikisource and os.path.exists(a.wikisource):
        for r in csv.DictReader(open(a.wikisource, encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE):
            if r["author"]: wstitle.setdefault(r["title"], r["author"])
    people = {ti for pid, (ti, t) in raw.items() if kind(cats[pid]) == "person"} | set(ws) | set(manual)
    def work_author(pid, title, text):
        """Author of a work page, by rule."""
        if title in works_manual: return works_manual[title]["author"], "manual: " + works_manual[title]["note"]
        lead = re.split(r"\n==|\{\{\s*[Qq]\s*\|", text, 1)[0]
        for n in LINK.findall(lead):
            n = tidy(n)
            if n in people and n != title: return n, "linked in the lead"
        for c in cats[pid]:
            if c in people: return c, "category"
        low = [n for n in people if n + "ს" in lead or n + "ის" in lead]
        if len(low) == 1: return low[0], "named in the lead"
        if title in wstitle: return wstitle[title], "Wikisource work of the same title (metadata.tsv)"
        return "", "no author found by rule"

    def qauthor(f):
        au = f.get("ავტორი", ""); m = LINK.search(au)
        return tidy(m.group(1) if m else re.sub(r"'{2,}", "", au))

    drops, pages, use = [], [], collections.defaultdict(lambda: [set(), 0])
    tot = collections.Counter()
    for pid in kept:
        title, text = raw[pid]
        paras = [p for p in open(f"{a.clean}/{pid}.txt", encoding="utf-8").read().split("\n\n") if p.strip()]
        w = [nwords(p) for p in paras]; k = kind(cats[pid]); who = how = ""; verdict = ""
        drop = {}                                   # paragraph index -> reason
        if k == "proverbs": verdict = "in: proverbs"
        elif k == "film": verdict = "out: film or series (joint work, not shown to be public domain)"
        elif k in ("person", "work"):
            if k == "person": who, how = title, "subject of the page"
            else: who, how = work_author(pid, title, text)
            if not who: verdict = "out: author of the work not found (unknown)"
            else:
                p = P(who); use[who][0].add(pid)
                verdict = {"pd": f"in: {who} died {p['died']}", "folk": "in: folk text",
                           "copyright": f"out: {who} " + (f"died {p['died']}" if p["died"] else f"born {p['born']}, no year of death"),
                           "old": f"out: {who} died {p['died']}, before 1801 (Old or Middle Georgian)",
                           "unknown": f"out: year of death of {who} unknown"}[p["verdict"]]
        if k in ("theme", "other") or verdict.startswith("in"):
            # judge each paragraph that comes from a {{Q}} template with a named author
            quotes = []                               # only the quotations the cleaner kept
            def rec(f):
                if not f.get("ორიგინალი") and (k != "theme" or qauthor(f) in geo):
                    quotes.append((" ".join(KAW.findall(f.get("ციტატა", ""))), qauthor(f)))
                return True
            cw.expand_quotes(text, rec)
            exact = {}
            for q, au in quotes: exact.setdefault(q, au)
            for i, p in enumerate(paras):
                if i == 0 and tidy(p) == tidy(title): continue
                key = " ".join(KAW.findall(p)); au = exact.get(key)
                if au is None and len(key) > 20:
                    c = [x for q, x in quotes if key in q or (len(q) > 20 and q in key)]
                    if c: au = c[0]
                if k in ("theme", "other"):
                    if au is None: drop[i] = "no quotation template: author unknown"; continue
                    if not au: drop[i] = "quotation without an author"; continue
                    if au in bytitle and kind(cats[bytitle[au]]) == "work":
                        wa, _ = work_author(bytitle[au], au, raw[bytitle[au]][1])
                        if not wa: drop[i] = f"author of the work {au} unknown"; continue
                        au = wa
                    pp = P(au); use[au][1] += 1
                    if pp["verdict"] not in ("pd", "folk"):
                        drop[i] = f"{au}: " + (f"died {pp['died']}, before 1801 (Old or Middle Georgian)" if pp["verdict"] == "old" else f"died {pp['died']}" if pp["died"] else f"born {pp['born']}, no year of death" if pp["verdict"] == "copyright" else "year of death unknown")
                elif au and au != who and au in people:      # a quotation by somebody else on a kept page
                    pp = P(au); use[au][1] += 1
                    if pp["verdict"] == "foreign": drop[i] = f"{au}: foreign author (translated quotation)"
                    elif pp["verdict"] not in ("pd", "folk"):
                        drop[i] = f"{au}: " + (f"died {pp['died']}, before 1801 (Old or Middle Georgian)" if pp["verdict"] == "old" else f"died {pp['died']}" if pp["died"] else "alive or year of death unknown")
            if k in ("theme", "other"):
                left = sum(w) - sum(w[i] for i in drop)
                verdict = "in part" if drop and len(drop) < len(paras) - 1 else ("in: every quotation is public domain" if not drop else "out: no public-domain quotation")
        left = 0 if verdict.startswith("out") else sum(w) - sum(w[i] for i in drop)
        if 0 < left < MIN_WORDS and k != "proverbs":
            verdict = f"out: under {MIN_WORDS} words left after the copyright filter"; left = 0
        if left == 0:
            drops.append(("wikiquote", pid, "*", sum(w), verdict))
            tot["pages out"] += 1; tot["words out (whole pages)"] += sum(w)
        else:
            for i in sorted(drop): drops.append(("wikiquote", pid, str(i), w[i], drop[i]))
            tot["pages in"] += 1; tot["words in"] += left
            tot["paragraphs dropped inside kept pages"] += len(drop); tot["words out (paragraphs in kept pages)"] += sum(w[i] for i in drop)
        tot[f"kind {k}: pages"] += 1; tot[f"kind {k}: words before"] += sum(w); tot[f"kind {k}: words in"] += left
        tot[f"kind {k}: pages in"] += left > 0
        pages.append((pid, title, k, who, how, verdict, len(paras), sum(w), left))

    with open(f"{X}/wikiquote_copyright_drops.tsv", "w", encoding="utf-8") as o:
        o.write("source\tdoc\tparagraph\twords\treason\n")
        for d in drops: o.write("\t".join(map(str, d)) + "\n")
    with open(f"{X}/wikiquote_copyright.tsv", "w", encoding="utf-8") as o:
        o.write("id\ttitle\tkind\tauthor\tauthor_found_by\tverdict\tparagraphs\twords\twords_kept\n")
        for p in pages: o.write("\t".join(map(str, p)) + "\n")
    with open(f"{X}/wikiquote_authors.tsv", "w", encoding="utf-8") as o:
        o.write("name\tborn\tdied\tsource\tverdict\tpages\tquotations_on_theme_pages\n")
        for n in sorted(pc):
            p = pc[n]; o.write(f"{n}\t{p['born']}\t{p['died']}\t{p['source']}\t{p['verdict']}\t{len(use[n][0])}\t{use[n][1]}\n")
    with open(f"{X}/wikiquote_author_lookup.tsv", "w", encoding="utf-8") as o:
        o.write("name\tborn\tdied\tnote\n")
        for n in sorted(cache): c = cache[n]; o.write(f"{n}\t{c['born']}\t{c['died']}\t{c['note']}\n")
    print(f"wikiquote copyright filter: {len(kept)} pages, {sum(p[7] for p in pages)} words read")
    for k2 in sorted(tot): print(f"  {k2}\t{tot[k2]}")
    v = collections.Counter(p["verdict"] for p in pc.values())
    print("  persons by verdict\t" + ", ".join(f"{k2} {n}" for k2, n in sorted(v.items())))

if __name__ == "__main__":
    main()
