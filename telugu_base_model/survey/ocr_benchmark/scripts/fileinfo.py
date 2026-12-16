"""imageinfo (url, size, page count) for all candidate scan files, 50 titles per request. Usage: fileinfo.py <candidates.json> <out.json>"""
import json, sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wsapi import api
c = json.load(open(sys.argv[1])); names = sorted(c["meta"]); res = {}
for i in range(0, len(names), 50):
    b = names[i:i + 50]
    r = api(action="query", titles="|".join("File:" + n for n in b), prop="imageinfo", iiprop="url|size|mime|sha1")
    back = {x["to"]: x["from"] for x in r["query"].get("normalized", [])}
    for p in r["query"]["pages"]:
        n = back.get(p["title"], p["title"]).split(":", 1)[1]
        if n not in c["meta"]: n = n.replace("_", " ")
        ii = (p.get("imageinfo") or [{}])[0]
        res[n] = dict(url=ii.get("url"), size=ii.get("size"), pagecount=ii.get("pagecount"), w=ii.get("width"), h=ii.get("height"), repo=p.get("imagerepository"), sha1=ii.get("sha1"))
    print(i, len(res), flush=True); time.sleep(3)
json.dump(res, open(sys.argv[2], "w"), ensure_ascii=False, indent=0)
print("missing", [n for n in names if n not in res or not res[n]["url"]][:10])
