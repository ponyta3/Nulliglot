"""List all Page: titles at quality 3 and 4 via the quality categories. Output data/ws/pages_q{3,4}.txt"""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wsapi import api
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
m = api(action="query", meta="allmessages", ammessages="proofreadpage_quality3_category|proofreadpage_quality4_category")
cats = {x["name"][-10]: x["content"] for x in m["query"]["allmessages"]}
print(cats, flush=True)
for q, cat in cats.items():
    cont = {}; n = 0
    with open(f"{out}/pages_q{q}.txt", "w", encoding="utf8") as f:
        while True:
            r = api(action="query", list="categorymembers", cmtitle="వర్గం:" + cat, cmnamespace=104, cmlimit=500, cmprop="title", **cont)
            for x in r["query"]["categorymembers"]:
                f.write(x["title"] + "\n"); n += 1
            if "continue" not in r: break
            cont = r["continue"]; time.sleep(0.3)
    print(q, n, flush=True)
