"""Second round: te.wikipedia humans WITHOUT a death date (label, birth; aliases separately). Usage: wd_people2.py outdir"""
import json, sys, time, urllib.request, urllib.parse, os
out = sys.argv[1]
UA = {"User-Agent": "corpus-survey/1.0", "Accept": "application/sparql-results+json"}
def sparql(q):
    try:
        req = urllib.request.Request("https://query.wikidata.org/sparql", data=urllib.parse.urlencode({"query": q}).encode(), headers=UA)
        return json.loads(urllib.request.urlopen(req, timeout=120).read())["results"]["bindings"]
    except Exception as e:
        print("  ERR", getattr(e, "code", None), repr(e)[:100], flush=True); return None
Q = {
 "tewiki_alive_lab": """SELECT ?p ?lab (YEAR(?b) AS ?by) WHERE { ?s schema:about ?p ; schema:isPartOf <https://te.wikipedia.org/> . ?p wdt:P31 wd:Q5 . FILTER NOT EXISTS { ?p wdt:P570 ?d } ?p rdfs:label ?lab FILTER(LANG(?lab)="te") OPTIONAL { ?p wdt:P569 ?b } }""",
 "tewiki_alive_alias": """SELECT ?p ?a WHERE { ?s schema:about ?p ; schema:isPartOf <https://te.wikipedia.org/> . ?p wdt:P31 wd:Q5 . FILTER NOT EXISTS { ?p wdt:P570 ?d } ?p skos:altLabel ?a FILTER(LANG(?a)="te") }""",
 "telabel_writer_india_dead": """SELECT ?p ?lab (YEAR(?d) AS ?dy) (YEAR(?b) AS ?by) WHERE { VALUES ?o { wd:Q36180 wd:Q49757 wd:Q6625963 wd:Q214917 wd:Q4853732 wd:Q1930187 wd:Q333634 wd:Q1622272 wd:Q11774202 } ?p wdt:P106 ?o ; wdt:P27 wd:Q668 ; wdt:P570 ?d . ?p rdfs:label ?lab FILTER(LANG(?lab)="te") OPTIONAL { ?p wdt:P569 ?b } }""",
}
for k, q in Q.items():
    f = f"{out}/wd2_{k}.json"
    if os.path.exists(f): continue
    t = time.time(); b = sparql(q)
    print(k, None if b is None else len(b), round(time.time() - t), "s", flush=True)
    if b is not None: json.dump(b, open(f, "w", encoding="utf8"), ensure_ascii=False)
    time.sleep(10)
