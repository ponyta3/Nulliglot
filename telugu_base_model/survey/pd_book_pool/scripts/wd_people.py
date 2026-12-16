"""Enlarged Wikidata people table (te label + all te aliases + birth/death years). Few large SPARQL queries. Usage: wd_people.py outdir"""
import json, sys, time, urllib.request, urllib.parse, os
out = sys.argv[1]
UA = {"User-Agent": "corpus-survey/1.0", "Accept": "application/sparql-results+json"}
def sparql(q):
    for a in range(4):
        try:
            req = urllib.request.Request("https://query.wikidata.org/sparql", data=urllib.parse.urlencode({"query": q}).encode(), headers=UA)
            return json.loads(urllib.request.urlopen(req, timeout=120).read())["results"]["bindings"]
        except Exception as e:
            code = getattr(e, "code", None); print("  ERR", code, repr(e)[:120], flush=True)
            if code == 429: time.sleep(90 * (a + 1))
            elif code in (500, 502, 503, 504) or "timed out" in repr(e).lower(): return None
            else: time.sleep(20)
    return None
SEL = """SELECT ?p (SAMPLE(?l) AS ?lab) (GROUP_CONCAT(DISTINCT ?a; separator="|") AS ?al) (MIN(YEAR(?b)) AS ?by) (MAX(YEAR(?d)) AS ?dy) (SAMPLE(?len) AS ?en) WHERE { %s ?p wdt:P31 wd:Q5 .
 OPTIONAL { ?p wdt:P570 ?d } OPTIONAL { ?p wdt:P569 ?b } OPTIONAL { ?p rdfs:label ?l FILTER(LANG(?l)="te") } OPTIONAL { ?p skos:altLabel ?a FILTER(LANG(?a)="te") } OPTIONAL { ?p rdfs:label ?len FILTER(LANG(?len)="en") } } GROUP BY ?p"""
OCC = "wd:Q36180 wd:Q49757 wd:Q6625963 wd:Q214917 wd:Q4853732 wd:Q1930187 wd:Q333634 wd:Q201788 wd:Q1622272 wd:Q4263842 wd:Q11774202 wd:Q482980 wd:Q4964182 wd:Q1607826 wd:Q14467526 wd:Q18814623 wd:Q15949613 wd:Q12144794 wd:Q822146 wd:Q13570226 wd:Q20826540 wd:Q2306091 wd:Q1234713 wd:Q250867 wd:Q42973"
Q = {
 "tewikisource": "?s schema:about ?p ; schema:isPartOf <https://te.wikisource.org/> .",
 "lang_spoken": "?p wdt:P1412 wd:Q8097 .", "native": "?p wdt:P103 wd:Q8097 .", "writing_lang": "?p wdt:P6886 wd:Q8097 .",
 "tewiki_dead": "?s schema:about ?p ; schema:isPartOf <https://te.wikipedia.org/> . ?p wdt:P570 ?dd .",
 "tewiki_writer": "VALUES ?o { %s } ?p wdt:P106 ?o . ?s schema:about ?p ; schema:isPartOf <https://te.wikipedia.org/> ." % OCC,
 "telabel_writer_india": "VALUES ?o { %s } ?p wdt:P106 ?o . VALUES ?c { wd:Q668 wd:Q129286 wd:Q1775277 wd:Q1061 } ?p wdt:P27 ?c . ?p rdfs:label ?tl FILTER(LANG(?tl)=\"te\") ." % OCC,
 "born_ap_ts_dead": "?p wdt:P19 ?bp . ?bp wdt:P131* ?st . VALUES ?st { wd:Q1159 wd:Q677037 } ?p wdt:P570 ?dd .",
}
for k, h in Q.items():
    f = f"{out}/wd_{k}.json"
    if os.path.exists(f): continue
    t = time.time(); b = sparql(SEL % h)
    print(k, None if b is None else len(b), round(time.time() - t), "s", flush=True)
    if b is not None: json.dump(b, open(f, "w", encoding="utf8"), ensure_ascii=False)
    time.sleep(8)
