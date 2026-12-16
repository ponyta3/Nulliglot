"""Merge Wikidata query results + old people.json + te.wikisource author pages into one author table. Usage: build_people.py datadir"""
import json, sys, re, glob, os, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from names import TEL
d = sys.argv[1]
P = {}
def add(pid, names=(), by=None, dy=None, src="", en=None):
    r = P.setdefault(pid, dict(names=[], by=None, dy=None, src=[], en=None))
    for n in names:
        n = (n or "").strip()
        if n and n not in r["names"]: r["names"].append(n)
    if by and (r["by"] is None or by < r["by"]): r["by"] = by
    if dy and (r["dy"] is None or dy > r["dy"]): r["dy"] = dy
    if src not in r["src"]: r["src"].append(src)
    if en and not r["en"]: r["en"] = en
iv = lambda x, k: int(x[k]["value"]) if k in x and re.fullmatch(r"-?\d+", x[k]["value"]) else None
for f in sorted(glob.glob(d + "/wd_*.json")):
    s = os.path.basename(f)[3:-5]
    for x in json.load(open(f, encoding="utf8")):
        pid = x["p"]["value"].split("/")[-1]
        add(pid, [x.get("lab", {}).get("value")] + x.get("al", {}).get("value", "").split("|"), iv(x, "by"), iv(x, "dy"), "wd:" + s, x.get("en", {}).get("value"))
for f in sorted(glob.glob(d + "/wd2_*.json")):
    s = os.path.basename(f)[4:-5]
    for x in json.load(open(f, encoding="utf8")):
        pid = x["p"]["value"].split("/")[-1]
        add(pid, [x.get("lab", {}).get("value"), x.get("a", {}).get("value")], iv(x, "by"), iv(x, "dy"), "wd:" + s)
for pid, v in json.load(open(d + "/people.json", encoding="utf8")).items(): add(pid, v["names"], None, v["dy"], "wd:old")
# te.wikisource author pages
def yr(s):
    s = s or ""
    m = re.search(r"(?<!\d)(\d{3,4})(?!\d)", s)
    if m: return int(m.group(1))
    m = re.search(r"(\d{1,2})\s*వ?\s*శతాబ్ద", s)
    if m: return int(m.group(1)) * 100
    return None
raw = [json.loads(l) for l in open(d + "/ws_authors_raw.jsonl", encoding="utf8")]
red = collections.defaultdict(list)
for x in raw:
    if x["redirect"]: red[x["redirect"]].append(x["title"].split(":", 1)[1])
nws = 0
for x in raw:
    if x["redirect"]: continue
    t = x["title"].split(":", 1)[1]; tx = x["text"]
    f = dict((k.strip(), v.strip()) for k, v in re.findall(r"^\s*\|\s*([^=|\n]+?)\s*=[ \t]*(.*)$", tx, flags=re.M))
    nm = [t] + red.get(x["title"], [])
    sn, gn = f.get("ఇంటిపేరు", ""), f.get("అసలుపేరు", "")
    if gn and TEL.search(gn): nm.append((re.sub(r"\(.*?\)", "", sn) + " " + gn).strip())
    wp = f.get("వికీపీడియా_లంకె", "")
    if wp and TEL.search(wp): nm.append(re.sub(r"\(.*?\)", "", wp).strip())
    by, dy = yr(f.get("పుట్టిన_యేడు")), yr(f.get("గిట్టిన_యేడు"))
    if not dy:
        m = re.search(r"వర్గం:(\d{4}) మరణాలు", tx); dy = int(m.group(1)) if m else None
    lic = "|".join(re.findall(r"\[\[వర్గం:(రచయిత[^\]]*)\]\]", tx))
    add("WS:" + t, [re.sub(r"\s*\(.*?\)\s*$", "", n) for n in nm], by, dy, "wikisource"); P["WS:" + t]["ws_cat"] = lic; nws += 1
P = {k: v for k, v in P.items() if any(TEL.search(n) for n in v["names"]) or v["en"]}
json.dump(P, open(d + "/people_all.json", "w", encoding="utf8"), ensure_ascii=False)
n = len(P); wd = sum(1 for k in P if k.startswith("Q"))
print("people", n, "wikidata", wd, "wikisource", nws)
print("with death year", sum(1 for v in P.values() if v["dy"]), "died<=1965", sum(1 for v in P.values() if v["dy"] and v["dy"] <= 1965),
      "no death, born<=1865", sum(1 for v in P.values() if not v["dy"] and v["by"] and v["by"] <= 1865), "no death, born>1865", sum(1 for v in P.values() if not v["dy"] and v["by"] and v["by"] > 1865),
      "no dates", sum(1 for v in P.values() if not v["dy"] and not v["by"]))
print("te names", sum(len([x for x in v["names"] if TEL.search(x)]) for v in P.values()))
