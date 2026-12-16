"""Rebuild the author table: runs build_people.py on the work folder (the old people.json no longer exists -> empty),
adds English labels/aliases (en_*.json) as 'en_names', and saves the table in the work folder and in survey/pd_book_pool/.
Usage: ul_build_people.py workdir"""
import json, sys, os, glob, subprocess, shutil
here = os.path.dirname(os.path.abspath(__file__)); d = sys.argv[1]
if not os.path.exists(d + "/people.json"): json.dump({}, open(d + "/people.json", "w"))
print(subprocess.run([sys.executable, os.path.join(here, "build_people.py"), d], capture_output=True, text=True).stdout)
P = json.load(open(d + "/people_all.json", encoding="utf8"))
n = 0
for f in sorted(glob.glob(d + "/en_*.json")):
    for x in json.load(open(f, encoding="utf8")):
        pid = x["p"]["value"].split("/")[-1]; a = x["a"]["value"].strip()
        if pid in P and a:
            L = P[pid].setdefault("en_names", [])
            if a not in L: L.append(a); n += 1
print("English names added", n, "people with any English name", sum(1 for v in P.values() if v.get("en") or v.get("en_names")))
json.dump(P, open(d + "/people_all.json", "w", encoding="utf8"), ensure_ascii=False)
shutil.copy(d + "/people_all.json", os.path.join(here, "..", "people_all.json"))
print("people", len(P), "with death year", sum(1 for v in P.values() if v["dy"]), "died<=1965", sum(1 for v in P.values() if v["dy"] and v["dy"] <= 1965))
