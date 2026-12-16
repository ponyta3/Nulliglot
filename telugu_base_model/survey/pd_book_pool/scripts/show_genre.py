"""Print compact genre cards (features + two short excerpts) for the genre sample. Usage: show_genre.py datadir start end"""
import json, sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from textfeat import feats
d, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
I = {x["id"]: x for x in json.load(open(d + "/items1.json", encoding="utf8"))}
S = json.load(open(d + "/sample_ids.json"))
ids = sorted([i for i, t in S.items() if "genre" in t], key=lambda i: (I[i]["kclass"], i))[a:b]
for n, i in enumerate(ids, a):
    o = I[i]; p = f"{d}/sample/{i}.mid.txt"
    if not os.path.exists(p): print(n, i, o["kclass"], "NO TEXT"); continue
    f, t = feats(open(p, "rb").read())
    cl = lambda s: re.sub(r"\s*\n\s*", " / ", re.sub(r"[ \t]+", " ", s))
    L = len(t)
    print(f"#{n} {i.split('.')[-1]} [{o['kclass']}] {o['title'][:45]} | {str(o['creator'])[:30]} | y{o['year']} p{o['pages']}\n   wpl={f['med_wpl']} short={f['short']} danda={f['danda']} metre={f['metre']} spk={f['speaker']} skt={f['skt']} vir={f['virama_end']} te={f['te_share']} lat={f['lat_share']}")
    print("   A:", cl(t[L // 3: L // 3 + 150])); print("   B:", cl(t[2 * L // 3: 2 * L // 3 + 100]))
