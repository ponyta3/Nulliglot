"""Fetch wikitext of every Index: page (ns 106). Output JSONL {title, text}."""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wsapi import api
cont = {}; n = 0
with open(sys.argv[1], "w", encoding="utf8") as f:
    while True:
        r = api(action="query", generator="allpages", gapnamespace=106, gaplimit=50, gapfilterredir="nonredirects",
                prop="revisions", rvprop="content", rvslots="main", **cont)
        for p in r.get("query", {}).get("pages", []):
            if "revisions" in p:
                f.write(json.dumps({"title": p["title"], "text": p["revisions"][0]["slots"]["main"]["content"]}, ensure_ascii=False) + "\n"); n += 1
        if "continue" not in r: break
        cont = r["continue"]; time.sleep(0.2)
print("indexes", n)
