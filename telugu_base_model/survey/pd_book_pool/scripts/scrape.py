"""Bulk fields for Telugu DLI items via the archive.org scrape API (few large calls). Usage: scrape.py out.jsonl"""
import json, sys, time, urllib.request, urllib.parse
UA = {"User-Agent": "corpus-survey/1.0"}
q = "collection:digitallibraryindia AND language:(tel OR Telugu OR telugu)"
cur = None; n = 0
with open(sys.argv[1], "w", encoding="utf8") as o:
    while True:
        p = {"q": q, "fields": "identifier,item_size,imagecount,description,publisher,format,language,ocr,downloads", "count": 5000}
        if cur: p["cursor"] = cur
        for a in range(5):
            try:
                j = json.loads(urllib.request.urlopen(urllib.request.Request("https://archive.org/services/search/v1/scrape?" + urllib.parse.urlencode(p), headers=UA), timeout=300).read()); break
            except Exception as e:
                print("ERR", repr(e)[:100], flush=True); time.sleep(30 * (a + 1))
        for it in j["items"]: o.write(json.dumps(it, ensure_ascii=False) + "\n"); n += 1
        print(n, j.get("total"), flush=True)
        cur = j.get("cursor")
        if not cur: break
        time.sleep(3)
