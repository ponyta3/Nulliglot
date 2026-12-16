"""Rebuild the Wikidata part of the author table for the Universal Library job.
Runs the three original query scripts (wd_people.py, wd_people2.py, wd_people3.py) unchanged except for the
User-Agent (research-downloader/1.0), then two extra queries for English aliases of dead people (Latin-letter matching).
Usage: ul_wd_people.py outdir"""
import sys, os, json, time, urllib.request, urllib.parse
here = os.path.dirname(os.path.abspath(__file__)); out = sys.argv[1]
for s in ("wd_people.py", "wd_people2.py", "wd_people3.py"):
    src = open(os.path.join(here, s), encoding="utf8").read().replace("corpus-survey/1.0", "research-downloader/1.0")
    print("==", s, flush=True)
    exec(compile(src, s, "exec"), {"__name__": "__main__"})
    time.sleep(10)
UA = {"User-Agent": "research-downloader/1.0", "Accept": "application/sparql-results+json"}
Q = {"enalias_tewiki_dead": "?s schema:about ?p ; schema:isPartOf <https://te.wikipedia.org/> . ?p wdt:P570 ?dd .",
     "enalias_tewikisource": "?s schema:about ?p ; schema:isPartOf <https://te.wikisource.org/> ."}
for k, h in Q.items():
    f = f"{out}/en_{k}.json"
    if os.path.exists(f): continue
    q = "SELECT ?p ?a WHERE { %s ?p wdt:P31 wd:Q5 . ?p skos:altLabel ?a FILTER(LANG(?a)=\"en\") }" % h
    for a in range(3):
        try:
            req = urllib.request.Request("https://query.wikidata.org/sparql", data=urllib.parse.urlencode({"query": q}).encode(), headers=UA)
            b = json.loads(urllib.request.urlopen(req, timeout=120).read())["results"]["bindings"]
            json.dump(b, open(f, "w", encoding="utf8"), ensure_ascii=False); print(k, len(b), flush=True); break
        except Exception as e:
            print(k, "ERR", getattr(e, "code", None), repr(e)[:100], flush=True); time.sleep(90 * (a + 1))
    time.sleep(10)
