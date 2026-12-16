"""Draw the hand-check sample and fetch the matched people from Wikidata (one wbgetentities call per 45 ids, plus one for occupation labels).
All books of the final list, filled up to 30 with random other items whose status would qualify (PD-confident, or PD-probable high/medium / pre-1900).
Usage: ul_handcheck_draw.py workdir   -> workdir/ul_handcheck_raw.json"""
import json, sys, random, urllib.request, urllib.parse, time
W = sys.argv[1]; UA = {"User-Agent": "research-downloader/1.0"}
out = json.load(open(W + "/ul_items.json", encoding="utf8")); P = json.load(open(W + "/people_all.json", encoding="utf8"))
import csv, os
S = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
for l in list(open(S + "/pd_book_pool/manual_people.tsv", encoding="utf8"))[1:]:
    nm, dy, note = l.rstrip("\n").split("\t"); P["M:" + nm.split("|")[0]] = dict(names=nm.split("|"), by=None, dy=int(dy), src=["manual: " + note], en=None)
dec = {r["identifier"]: r for r in csv.DictReader(open(S + "/pd_book_pool/ul_items_status.tsv", encoding="utf8"), delimiter="\t")}
def elig(o): return o["status"] == "PD-confident" or (o["status"] == "PD-probable" and (o["conf"] in ("high", "medium") or "printed before 1900" in o["basis"]))
L = [o for o in out if dec[o["id"]]["decision"] == "in"]
rest = [o for o in out if elig(o) and dec[o["id"]]["decision"] == "out"]
random.seed(20261207); random.shuffle(rest)
seen = {(o["tkey"]) for o in L}; add = []
for o in rest:                       # one copy per work
    if o["tkey"] in seen: continue
    seen.add(o["tkey"]); add.append(o)
    if len(L) + len(add) >= 30: break
smp = [dict(o, group="final list") for o in L] + [dict(o, group="other PD-status item") for o in add]
qs = sorted({p for o in smp for r in o["people"] for p in r["pids"] if p.startswith("Q")})
def api(ids, props):
    u = "https://www.wikidata.org/w/api.php?" + urllib.parse.urlencode({"action": "wbgetentities", "ids": "|".join(ids), "props": props, "languages": "en|te", "sitefilter": "tewiki|enwiki|tewikisource", "format": "json"})
    return json.loads(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60).read())["entities"]
E = {}
for i in range(0, len(qs), 45): E.update(api(qs[i:i + 45], "labels|descriptions|claims|sitelinks")); time.sleep(3)
def yrs(e, p): return sorted({int(c["mainsnak"]["datavalue"]["value"]["time"][1:5]) for c in e.get("claims", {}).get(p, []) if c["mainsnak"].get("datavalue")})
occ = sorted({c["mainsnak"]["datavalue"]["value"]["id"] for e in E.values() for c in e.get("claims", {}).get("P106", []) if c["mainsnak"].get("datavalue")})
OL = {}
for i in range(0, len(occ), 45):
    for k, v in api(occ[i:i + 45], "labels").items(): OL[k] = v.get("labels", {}).get("en", {}).get("value", k)
    time.sleep(3)
info = {}
for q, e in E.items():
    info[q] = dict(en=e.get("labels", {}).get("en", {}).get("value"), te=e.get("labels", {}).get("te", {}).get("value"), desc=e.get("descriptions", {}).get("en", {}).get("value"), born=yrs(e, "P569"), died=yrs(e, "P570"),
                   occ=[OL.get(c["mainsnak"]["datavalue"]["value"]["id"]) for c in e.get("claims", {}).get("P106", []) if c["mainsnak"].get("datavalue")], sites=sorted(e.get("sitelinks", {}).keys()))
json.dump(dict(sample=smp, wd=info, table={p: P[p] for o in smp for r in o["people"] for p in r["pids"]}), open(W + "/ul_handcheck_raw.json", "w", encoding="utf8"), ensure_ascii=False)
for o in smp:
    print("#", o["group"], "|", o["id"], "|", o["title"], "|", o["creator"], "|", o["year_raw"], "|", o["status"], o["conf"], "|", o["kclass"], "|", dec[o["id"]]["reason"][:45])
    for r in o["people"]:
        for p in r["pids"]:
            t = P[p]; w = info.get(p, {})
            print("     ", r["name"], "->", p, r["method"], "| table:", t["names"][:2], t.get("en"), "b", t["by"], "d", t["dy"], "| WD:", w.get("en"), "|", w.get("desc"), "| b", w.get("born"), "d", w.get("died"), "|", w.get("occ"), "|", w.get("sites"))
        if not r["pids"]: print("     ", r["name"], "-> no match (", r["state"], ")")
