"""Print compact review cards for sampled items. Usage: show_check.py datadir tag start end"""
import json, sys, os, re
d, tag, a, b = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
I = {x["id"]: x for x in json.load(open(d + "/items1.json", encoding="utf8"))}
P = json.load(open(d + "/people_all.json", encoding="utf8"))
S = json.load(open(d + "/sample_ids.json"))
ids = [i for i, t in S.items() if tag in t][a:b]
for n, i in enumerate(ids, a):
    o = I[i]; f = f"{d}/sample/{i}.json"
    if not os.path.exists(f): print(n, i, "NOT FETCHED"); continue
    m = json.load(open(f, encoding="utf8")); ds = m.get("description") or ""; ds = " ".join(ds) if isinstance(ds, list) else ds
    g = lambda k: "; ".join(re.findall(k + r": ?(.*?)(?:<br|$)", ds))
    ppl = "; ".join("%s[%s]=%s d.%s b.%s (%s/%s)" % (r["name"], r["role"][:3], (P.get(r["pids"][0], {}).get("names") or ["?"])[0] if r["pids"] and not r["pids"][0].startswith("M:") else (r["pids"][0] if r["pids"] else "-"), r["dy"], r.get("by"), r["method"], r["state"]) for r in o["people"])
    print(f"#{n} {i} | {o['status']} | y={o['year_raw']} | {o['title']} | cr={o['creator']}\n   match: {ppl}\n   dli: author={g('dc.contributor.author')} | pub={g('dc.publisher')} | cite={g('dc.date.citation')} | pages={o['pages']} | k={o['kclass']}")
    hp = f"{d}/sample/{i}.head.txt"
    if os.path.exists(hp):
        t = open(hp, "rb").read().decode("utf8", "ignore"); t = re.sub(r"[ \t]+", " ", t); t = re.sub(r"\n\s*\n+", " // ", t).replace("\n", " / ")
        print("   head:", t[:int(sys.argv[5]) if len(sys.argv) > 5 else 700])
