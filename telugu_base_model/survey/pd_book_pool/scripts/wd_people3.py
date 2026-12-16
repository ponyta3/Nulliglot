"""Third round: te.wikipedia humans without death date, in slices (by last digit of the Q-id). Usage: wd_people3.py outdir"""
import json, sys, time, urllib.request, urllib.parse, os
out = sys.argv[1]
UA = {"User-Agent": "corpus-survey/1.0", "Accept": "application/sparql-results+json"}
for dg in ["01", "23", "45", "67", "89"]:
    f = f"{out}/wd2_tewiki_alive_lab{dg}.json"
    if os.path.exists(f): continue
    q = """SELECT ?p ?lab (YEAR(?b) AS ?by) WHERE { ?s schema:about ?p ; schema:isPartOf <https://te.wikipedia.org/> . FILTER(REGEX(STR(?p), "[%s]$")) ?p wdt:P31 wd:Q5 . FILTER NOT EXISTS { ?p wdt:P570 ?d } ?p rdfs:label ?lab FILTER(LANG(?lab)="te") OPTIONAL { ?p wdt:P569 ?b } }""" % dg
    t = time.time()
    try:
        req = urllib.request.Request("https://query.wikidata.org/sparql", data=urllib.parse.urlencode({"query": q}).encode(), headers=UA)
        b = json.loads(urllib.request.urlopen(req, timeout=120).read())["results"]["bindings"]
        json.dump(b, open(f, "w", encoding="utf8"), ensure_ascii=False); print(dg, len(b), round(time.time() - t), flush=True)
    except Exception as e:
        print(dg, "ERR", getattr(e, "code", None), repr(e)[:100], flush=True)
        if getattr(e, "code", None) == 429: time.sleep(120)
    time.sleep(12)
