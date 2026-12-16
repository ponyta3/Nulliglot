"""Lighter replacements for the two wd_people.py queries that time out (tewiki_dead, tewiki_writer):
te.wikipedia people with a death date, fetched as separate thin queries (dates / te labels / te aliases / en labels),
and te.wikipedia writers without death date are already covered by wd_people3.py. Output files use the wd2_* layout
read by build_people.py; English labels go to en_*.json (read by ul_build_people.py). Usage: ul_wd_retry.py outdir"""
import json, sys, time, urllib.request, urllib.parse, os
out = sys.argv[1]
UA = {"User-Agent": "research-downloader/1.0", "Accept": "application/sparql-results+json"}
B = "?s schema:about ?p ; schema:isPartOf <https://te.wikipedia.org/> . ?p wdt:P31 wd:Q5 ; wdt:P570 ?d . "
Q = {"wd2_tewiki_dead_dates": "SELECT ?p (MAX(YEAR(?d)) AS ?dy) (MIN(YEAR(?b)) AS ?by) WHERE { " + B + "OPTIONAL { ?p wdt:P569 ?b } } GROUP BY ?p",
     "wd2_tewiki_dead_lab": "SELECT DISTINCT ?p ?lab WHERE { " + B + '?p rdfs:label ?lab FILTER(LANG(?lab)="te") }',
     "wd2_tewiki_dead_alias": "SELECT DISTINCT ?p ?a WHERE { " + B + '?p skos:altLabel ?a FILTER(LANG(?a)="te") }',
     "en_tewiki_dead_lab": "SELECT DISTINCT ?p ?a WHERE { " + B + '?p rdfs:label ?a FILTER(LANG(?a)="en") }',
     "en_tewikisource_lab": 'SELECT DISTINCT ?p ?a WHERE { ?s schema:about ?p ; schema:isPartOf <https://te.wikisource.org/> . ?p wdt:P31 wd:Q5 . ?p rdfs:label ?a FILTER(LANG(?a)="en") }',
     "en_tewiki_alive_lab": 'SELECT DISTINCT ?p ?a WHERE { ?s schema:about ?p ; schema:isPartOf <https://te.wikipedia.org/> . ?p wdt:P31 wd:Q5 . FILTER NOT EXISTS { ?p wdt:P570 ?d } ?p rdfs:label ?a FILTER(LANG(?a)="en") }'}
for k, q in Q.items():
    f = f"{out}/{k}.json"
    if os.path.exists(f): continue
    for a in range(3):
        t = time.time()
        try:
            req = urllib.request.Request("https://query.wikidata.org/sparql", data=urllib.parse.urlencode({"query": q}).encode(), headers=UA)
            b = json.loads(urllib.request.urlopen(req, timeout=120).read())["results"]["bindings"]
            json.dump(b, open(f, "w", encoding="utf8"), ensure_ascii=False); print(k, len(b), round(time.time() - t), "s", flush=True); break
        except Exception as e:
            code = getattr(e, "code", None); print(k, "ERR", code, repr(e)[:100], flush=True)
            time.sleep(120 if code == 429 else 30)
    time.sleep(10)
