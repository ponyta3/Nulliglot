"""Whole-file bytes-per-word recheck on 10 sampled items (full _djvu.txt download). Usage: full10.py datadir"""
import json, sys, os, re, random, time, urllib.request, urllib.parse, glob
d = sys.argv[1]; random.seed(7); TE = re.compile(r"[ఀ-౿]+")
c = []
for f in glob.glob(d + "/sample/*.json"):
    if f.endswith((".head.txt", ".mid.txt")): continue
    j = json.load(open(f, encoding="utf8")); t = j["files"].get("_djvu.txt")
    if t and 150000 < t[1] < 1500000 and j["id"].startswith("in.ernet"): c.append((j["id"], t[0], t[1]))
c.sort(); pick = random.sample(c, 10); os.makedirs(d + "/full10", exist_ok=True); out = []
for i, n, sz in pick:
    p = f"{d}/full10/{i}.txt"
    if not os.path.exists(p):
        b = urllib.request.urlopen(urllib.request.Request("https://archive.org/download/%s/%s" % (i, urllib.parse.quote(n)), headers={"User-Agent": "corpus-survey/1.0"}), timeout=180).read()
        open(p, "wb").write(b); time.sleep(1)
    b = open(p, "rb").read(); t = b.decode("utf8", "ignore"); w = len(TE.findall(t)); w2 = len([x for x in TE.findall(t) if len(x) >= 2])
    m = open(f"{d}/sample/{i}.mid.txt", "rb").read(); mw = len(TE.findall(m.decode("utf8", "ignore")))
    out.append(dict(id=i, bytes=len(b), te_words=w, te_words_len2=w2, bytes_per_word=round(len(b) / w, 1), mid_bytes_per_word=round(len(m) / mw, 1)))
    print(out[-1], flush=True)
json.dump(out, open(d + "/full10.json", "w"))
print("total bytes/word", round(sum(o["bytes"] for o in out) / sum(o["te_words"] for o in out), 2), "median", sorted(o["bytes_per_word"] for o in out)[5])
