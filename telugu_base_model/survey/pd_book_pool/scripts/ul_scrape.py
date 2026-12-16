"""Extra fields for Telugu items of the Internet Archive collection 'universallibrary' (scrape API, few large calls).
Usage: ul_scrape.py out.jsonl"""
import json, sys, time, urllib.request, urllib.parse
UA = {"User-Agent": "research-downloader/1.0"}
q = "collection:universallibrary AND language:(tel OR Telugu OR telugu)"
cur = None; n = 0
with open(sys.argv[1], "w", encoding="utf8") as o:
    while True:
        p = {"q": q, "fields": "identifier,title,creator,imagecount,description,publisher,language,subject,date,year,ocr,contributor,source", "count": 5000}
        if cur: p["cursor"] = cur
        j = None
        for a in range(4):
            try:
                j = json.loads(urllib.request.urlopen(urllib.request.Request("https://archive.org/services/search/v1/scrape?" + urllib.parse.urlencode(p), headers=UA), timeout=300).read()); break
            except Exception as e:
                print("ERR", getattr(e, "code", None), repr(e)[:100], flush=True); time.sleep(30 * (a + 1))
        if j is None: sys.exit("refused, stopping")
        for it in j["items"]: o.write(json.dumps(it, ensure_ascii=False) + "\n"); n += 1
        print(n, j.get("total"), flush=True)
        cur = j.get("cursor")
        if not cur: break
        time.sleep(5)
