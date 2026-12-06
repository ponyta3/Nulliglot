"""Turn the scan (licence_scan.json) into licence_check.tsv.

    python build_licence_table.py <web_pointer_dir>

The verdict comes from the scan by fixed rules, then from the hand-read corrections below.
TYPE holds the site type of every domain with at least 1,000,000 words; it was assigned by
hand from the site's title, its own description, its addresses in the crawl and general
knowledge of the site, not from reading its articles. Domains below 1,000,000 words keep
the type "not classified" unless they were read by hand.
"""
import csv, json, re, sys
from collections import Counter, defaultdict

CLOSED = re.compile(r"all\s+rights\s+reserved|ყველა\s+უფლება\s+დაცული|უფლებები\s+დაცული|უფლება\s+დაცული|все\s+права\s+защищены", re.I)
T = {"N": "news", "G": "government", "W": "wiki", "B": "blog platform", "F": "forum-social", "R": "religious",
     "A": "academic", "C": "commercial", "M": "machine-translated content farm", "O": "other"}
TYPE = """4love.ge F|radiotavisupleba.ge N|wordpress.com B|sputnik-georgia.com N|netgazeti.ge N|airbnb.com C|bm.ge N|1tv.ge N|
interpressnews.ge N|tabula.ge N|imedinews.ge N|wikipedia.org W|on.ge N|kvirispalitra.ge N|blogspot.com B|tbiliselebi.ge N|
dzvranje.org R|bpn.ge N|newsday.ge N|kvira.ge N|amerikiskhma.com N|for.ge N|pia.ge N|matsne.gov.ge G|musicbox.ge O|
gurianews.com N|ambebi.ge N|marketer.ge N|resonancedaily.com N|rustavi2.ge N|forbes.ge N|commersant.ge N|mastsavlebeli.ge N|
allgeo.org O|fortuna.ge N|geworld.ge N|ipress.ge N|jam-news.net N|mkurnali.ge O|medgeo.net O|ucoz.com B|fanebi.com N|
lacroixx.com M|civil.ge N|ghn.ge N|aversi.ge C|meadowbrookneurology.net M|face.ge O|arilimag.ge O|ucnauri.com O|publika.ge N|
news.ge N|popsport.com N|lehighvalleylittleones.com M|primetime.ge N|bu.org.ge O|geotimes.ge N|factcheck.ge N|qronikaplus.ge N|
droni.ge N|timer.ge N|eureporter.co M|geoeconomics.ge N|versia.ge N|report.ge N|guriismoambe.com N|constcourt.ge G|etaloni.ge O|
metronome.ge N|qwelly.com F|nostal.ge N|bfm.ge N|tsu.ge A|mcm.ge N|sknews.ge N|scroll.ge O|servisebi.ge C|martech.zone M|
ttimes.ge N|saqinform.ge N|alia.ge N|akhaliganatleba.ge N|georgianforum.com F|exclusivenews.ge N|blackmilkmag.com M|
agronews.ge N|entrepreneur.com N|orthodoxy.ge R|lifebogger.com M|worldsport.ge N|armradio.am N|humanrights.ge O|indigo.com.ge N|
allnews.ge N|droa.ge N|actualidadgadget.com M|heretifm.com N|leadersport.ge N|infopostalioni.com N|confettissimo.com M|
accentnews.ge N|artinfo.ge N|erieaquariumsociety.com M|idfi.ge O|apocalypse.ge R|seamonkeyworship.com M|at.ge N|magma.ge O|
experti.ge O|euronewsgeorgia.com N|psnews.ge N|issuu.com O|mpress.ge N|entusiastaspastoraleman.com M|kavkazplus.com N|
newsreport.ge N|jw.org R|eturbonews.com M|church.ge R|funtime.ge N|mythdetector.ge N|mediamall.ge N|itv.ge N|
moonwashedrose.com O|moovitapp.com C|bazieri.ge O|2020news.ge N|rogor.ge O|jobera.com M|iliauni.edu.ge A|amerisitestorage.com M|
agrokavkaz.ge N|astroblogi.com O|chernovetskyifund.ge O|do.am B|gtu.ge A|georgiatimes.info N|palitranews.ge N|my1.ru B|
geonews.ge N|adams.ge N|euronews.ge N|mes.gov.ge G|newposts.ge N|ajaratv.ge N|purpleslinky.com M|goal.ge N|gmtv.ge N|isari.ge N|
liberali.ge N|akhalitaoba.ge N|queer.ge N|gasartobi.ge O|patriarchate.ge R|myvideo.ge F|forbeswoman.ge N|spnews.io N|
sarbieli.com N|agora.ge N|pregnancytoddler.com M|popmusic.ge O|mediachecker.ge N|transparency.ge O|ucoz.net B|expressnews.ge N|
stylishblog.net O|lelo.ge N|okmagazine.ge N|leskanaris.com M|vidal.ge O|novate.ge O|nationalgeographic.ge N|
expressnews.com.ge N|top10supplements.com M|forzajuve.ge N|live.ge O|gruzinform.ge N|gemrielia.ge O"""
TYPE = {a: T[b] for a, b in (x.split() for x in TYPE.replace("\n", "").split("|"))}
EXTRA_TYPE = {"wikisource.org": "wiki", "wikibooks.org": "wiki", "fandom.com": "wiki", "scribd.com": "other",
              "reporter.ge": "news", "accreditation.ge": "other", "nplg.gov.ge": "government", "finedu.gov.ge": "government"}
for d in "soydemac.com meteorologiaenred.com economiafinanzas.com actualidadiphone.com actualidadviajes.com windowsnoticias.com decoora.com".split():
    EXTRA_TYPE[d] = "machine-translated content farm"

GOV = {  # body, for GOVERNMENT OFFICIAL TEXT
 "matsne.gov.ge": "Legislative Herald of Georgia (laws and other normative acts)",
 "constcourt.ge": "Constitutional Court of Georgia (decisions)",
 "parliament.ge": "Parliament of Georgia", "mes.gov.ge": "Ministry of Education and Science",
 "mfa.gov.ge": "Ministry of Foreign Affairs", "president.gov.ge": "President of Georgia", "president.ge": "President of Georgia",
 "tbilisi.gov.ge": "Tbilisi City Hall", "justice.gov.ge": "Ministry of Justice",
 "coi-mra.gov.ge": "government body (coi-mra.gov.ge; not identified, site does not answer)",
 "mod.gov.ge": "Ministry of Defence", "abkhazia.gov.ge": "Government of the Autonomous Republic of Abkhazia",
 "kvemokartli.gov.ge": "State Representative's administration, Kvemo Kartli", "nbg.gov.ge": "National Bank of Georgia",
 "msy.gov.ge": "Ministry of Sport and Youth Affairs", "imereti.gov.ge": "State Representative's administration, Imereti"}
MT = "machine-translated content farm"
ADDR = "Judged from the addresses in the crawl (Georgian text under English-titled addresses on a 'ka.' language copy of a foreign site), not from a statement"
VOA = "https://www.voanews.com/p/5338.html"
MANUAL = {  # domain: (verdict, statement, url)
 "wikipedia.org": ("OPEN LICENCE FROM PUBLISHER", "Text is available under the Creative Commons Attribution-ShareAlike licence (CC BY-SA 4.0); additional terms may apply [footer of ka.wikipedia.org, Georgian wording]", "https://ka.wikipedia.org/"),
 "wikisource.org": ("OPEN LICENCE FROM PUBLISHER", "Text is available under the Creative Commons Attribution-ShareAlike License; additional terms may apply (CC BY-SA 4.0)", "https://wikisource.org/wiki/Wikisource:Main_Page"),
 "wikibooks.org": ("OPEN LICENCE FROM PUBLISHER", "Text is available under the Creative Commons Attribution-ShareAlike licence (CC BY-SA 4.0); additional terms may apply [footer of ka.wikibooks.org, Georgian wording]", "https://ka.wikibooks.org/"),
 "fandom.com": ("OPEN LICENCE FROM PUBLISHER", "Community content is available under CC-BY-SA unless otherwise noted. [Fan wiki (starwars.fandom.com); whether the Georgian pages are translations of the English wiki was not checked]", "https://starwars.fandom.com/wiki/Main_Page"),
 "amerikiskhma.com": ("OPEN LICENCE FROM PUBLISHER", "All text, audio and video material produced exclusively by the Voice of America is in the public domain. [VOA terms page, linked from the footer of amerikiskhma.com; AP, AFP and Reuters material is excluded: 'All three agencies' material is copyrighted'. The page names voanews.com and does not say in words that it covers the language sites. amerikiskhma.com itself shows no copyright line. Share of items translated from English not checked]", VOA),
 "accreditation.ge": ("OPEN LICENCE FROM PUBLISHER", "PHIG's own text, data and graphics are licensed under CC BY 4.0 with attribution; third-party material remains with its owners and is credited. [Public Health Institute of Georgia. The page also says 'Automated services operate under published rules with human editorial accountability'; whether texts are machine-written or translated was not checked]", "https://accreditation.ge/legal-notice/"),
 "netgazeti.ge": ("ALL RIGHTS RESERVED", "ნეტგაზეთზე გამოქვეყნებული ყველა მასალის სხვა ვებ გვერდებზე, თუ ბეჭდურ გამოცემებში სრულად გამოქვეყნება აკრძალულია რედაქციიდან წერილობითი თანხმობის გარეშე. [full republication forbidden without written consent]", "https://netgazeti.ge/terms/"),
 "news.ge": ("ALL RIGHTS RESERVED", "ჩვენი წერილობითი თანხმობის გარეშე აკრძალულია შინაარსის სისტემური კოპირება, ავტომატური შეგროვება (scraping) [systematic copying forbidden without written consent; the terms also say the site carries AI-made summaries and translations]", "https://news.ge/terms"),
 "reporter.ge": ("NON-COMMERCIAL or ND", "ვებგვერდის ფორმა და შინაარსი დაცულია Creative Commons-ის არაკომერციული 4.0 საერთაშორისო ლიცენზიის ფარგლებში [link: creativecommons.org/licenses/by-nc-nd/4.0/]", "https://reporter.ge/"),
 "chernovetskyifund.ge": ("ALL RIGHTS RESERVED", "© 2012–2026 Chernovetskyi Charity Fund. Non-profit Organization. All rights reserved. Materials from this website may be shared or reproduced with proper credit to the source. [reuse with credit allowed, but no named licence and no word on changes]", "https://chernovetskyifund.ge/terms/"),
 "agrokavkaz.ge": ("ALL RIGHTS RESERVED", "Copyright © 2014 | აგროკავკასია | ყველა უფლება დაცულია | ინფორმაციის გამოყენებისას აუცილებელია ღია ჰიპერბმულის მითითება.", "https://agrokavkaz.ge/"),
 "worldsport.ge": ("ALL RIGHTS RESERVED", "© 2008 January «World Sport» Use of information and images without the consent of the editors website - WORLDSPORT.GE prohibited!", "https://www.worldsport.ge/en/"),
 "mythdetector.ge": ("ALL RIGHTS RESERVED", "© სტატია მომზადებულია და გამოქვეყნებულია მითების დეტექტორის მიერ და წარმოადგენს აღნიშნული ორგანიზაციის საკუთრებას [article is the property of the organisation; text cut where the scan cut it]", "https://mythdetector.com/ka/"),
 "ncp.ge": ("NO STATEMENT", "© 2014 Some Rights Reserved. [no licence named]", "https://ncp.ge/"),
 "scribd.com": ("NO STATEMENT", "Document hosting platform; the licence is set per document by the uploader; not checked document by document", "https://www.scribd.com/"),
 "issuu.com": ("NO STATEMENT", "Document hosting platform; rights stay with each uploader; not checked document by document", "https://issuu.com/"),
 "airbnb.com": ("TRANSLATED CONTENT", "Accommodation listings shown in automatic translation; judged from the kind of site, not from a statement. No licence statement on the home page", "https://www.airbnb.com/"),
 "jw.org": ("TRANSLATED CONTENT", "Watch Tower Bible and Tract Society of Pennsylvania, Inc. ყველა უფლება დაცულია. [religious publications translated from English; also all rights reserved]", "https://www.jw.org/ka/"),
 "4love.ge": ("SOCIAL-FORUM", "© 4LOVE.GE [the site describes itself as a site for poems, stories and sketches by 'beginner writers' with a mini-chat; texts are sent in by users; no licence statement]", "https://4love.ge/"),
 "qwelly.com": ("SOCIAL-FORUM", "The site describes itself as a 'Georgian educational social network' (groups, blogs, forums)", "https://qwelly.com/"),
 "georgianforum.com": ("SOCIAL-FORUM", "Free forum hosting (phpBB forums)", "http://armuri.georgianforum.com/"),
 "myvideo.ge": ("SOCIAL-FORUM", "© 2026 სს სილქნეტი, ყველა უფლება დაცულია. [video sharing platform; also all rights reserved]", "https://www.myvideo.ge/"),
 "face.ge": ("SITE DEAD", "Domain is parked: 'Buy this domain.'", "http://face.ge/"),
 "moonwashedrose.com": ("SITE DEAD", "Address now forwards to an unrelated site (glast.org)", "https://moonwashedrose.com/"),
 "blackmilkmag.com": ("TRANSLATED CONTENT", ADDR + ". The address now shows a gambling page", "https://ka.blackmilkmag.com/"),
 "nplg.gov.ge": ("ALL RIGHTS RESERVED", "© 2026 nplg.gov.ge ყველა უფლება დაცულია [National Parliamentary Library: library holdings, not official documents]", "https://www.nplg.gov.ge/"),
 "finedu.gov.ge": ("ALL RIGHTS RESERVED", "© 2019 - 2026 საქართველოს ეროვნული ბანკი - ყველა უფლება დაცულია [National Bank's financial education portal: teaching articles, not official documents]", "https://finedu.gov.ge/"),
 "tdi.ge": None, "shariasource.blog": None,   # false hits (bytes of a PDF; a photo credit): fall back to the rules
}
for d in "wordpress.com blogspot.com ucoz.com ucoz.net do.am my1.ru".split():
    MANUAL[d] = ("NO STATEMENT", "Hosting platform for many separate blogs or sites; any licence is given per blog by its author; not checked blog by blog", "")
for d in "actualidadgadget.com soydemac.com meteorologiaenred.com economiafinanzas.com actualidadiphone.com actualidadviajes.com windowsnoticias.com decoora.com".split():
    MANUAL[d] = ("TRANSLATED CONTENT", "Spanish blog network (Actualidad Blog) with machine-translated language copies; its licence link is creativecommons.org/licenses/by-nc-sa/2.5 (non-commercial)", "https://www." + d + "/")

def clean(s): return re.sub(r"\s+", " ", re.sub(r"\[[^\]]*\]", " ", s)).strip()

def quote_closed(ctx):
    c = clean(ctx); m = CLOSED.search(c)
    return c[max(0, m.start() - 60):m.end() + 40].strip() if m else c[:160]

def rule(r, dom):
    s = r["status"]
    if s != "ok":
        if "HTTPError 40" in s: return "REFUSED AUTOMATED ACCESS", "not read (" + re.sub(r"[<>']", "", s)[:40].strip() + ")", ""
        if "gaierror" in s: return "SITE DEAD", "host name does not resolve (tried twice)", ""
        return "NOT REACHED", "no answer in two tries (" + re.sub(r"[<>']", "", s)[:50].strip() + ")", ""
    if r["closed"]: return "ALL RIGHTS RESERVED", quote_closed(r["closed"]["context"]), r["closed"]["page"]
    if r["copy"]:
        c = clean(r["copy"][-1]["context"]); m = re.search(r"©|\(c\)|copyright|საავტორო", c, re.I)
        q = c[max(0, m.start() - 30):m.start() + 110] if m else c[:140]
        return "NO STATEMENT", "copyright line only: " + q, r["copy"][-1]["page"]
    return "NO STATEMENT", f"none found on the {len(r['pages'])} page(s) read", r["final_url"]

def main(d):
    scan = json.load(open(d + "/licence_scan.json"))
    words = {l.split("\t")[0]: int(l.split("\t")[2]) for l in open(d + "/sites_to_check.tsv")}
    rows = []
    for r in scan:
        dom = r["domain"]; w = words[dom]
        typ = TYPE.get(dom) or EXTRA_TYPE.get(dom) or ("government" if dom in GOV else "not classified")
        v, q, u = rule(r, dom)
        if dom in GOV:
            foot = "" if v in ("SITE DEAD", "REFUSED AUTOMATED ACCESS", "NOT REACHED") else ("; footer: " + q if v == "ALL RIGHTS RESERVED" else "; no licence statement on the pages read")
            reach = {"SITE DEAD": "; host name does not resolve today", "REFUSED AUTOMATED ACCESS": "; site refused automated access, not read", "NOT REACHED": "; site did not answer"}.get(v, "")
            v, q = "GOVERNMENT OFFICIAL TEXT", GOV[dom] + foot + reach
            u = u or "https://" + r["host"] + "/"
        elif MANUAL.get(dom):
            v, q, u = MANUAL[dom]
        elif typ == MT:
            q = ADDR + {"SITE DEAD": ". Host name does not resolve today", "REFUSED AUTOMATED ACCESS": ". Site refused automated access",
                        "NOT REACHED": ". Site did not answer"}.get(v, ". Site statement: " + q)
            v = "TRANSLATED CONTENT"
        rows.append((dom, w, typ, v, q.replace("\t", " "), u or (r["final_url"] or "https://" + r["host"] + "/")))
    with open(d + "/licence_check.tsv", "w") as o:
        o.write("domain\twords_in_fineweb2\ttype\tverdict\tstatement\turl_of_statement\n")
        for x in rows: o.write("\t".join(map(str, x)) + "\n")
    for name, sel in (("at least 1,000,000 words", [x for x in rows if x[1] >= 1_000_000]), ("at least 200,000 words (all checked)", rows)):
        c, cw = Counter(), defaultdict(int)
        for x in sel: c[x[3]] += 1; cw[x[3]] += x[1]
        print(f"\n{name}: {len(sel)} domains, {sum(x[1] for x in sel):,} words")
        for k, n in c.most_common(): print(f"  {k}\t{n}\t{cw[k]:,}")
        if name.startswith("at least 1"):
            t = Counter(x[2] for x in sel); print("  types:", dict(t.most_common()))
    print()
    for x in rows:
        if x[3] in ("OPEN LICENCE FROM PUBLISHER", "GOVERNMENT OFFICIAL TEXT", "NON-COMMERCIAL or ND"): print(x[0], x[1], x[3], "|", x[4][:90])

if __name__ == "__main__":
    main(sys.argv[1])
