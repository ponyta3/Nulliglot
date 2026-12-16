"""Per-index survey: year, pages by quality, verse share, words. Output data/ws/index_survey.tsv + template stats.
Usage: survey.py <wsdir>"""
import json, re, sys, collections
d = sys.argv[1]
TE = re.compile(r"[ఀ-౿]+")
idx = {}
for l in open(f"{d}/indexes.jsonl", encoding="utf8"):
    j = json.loads(l); t = j["text"]; name = j["title"].split(":", 1)[1]
    f = dict(re.findall(r"^\|\s*([^=|\n]+?)\s*=[ \t]*(.*)$", t, flags=re.M))
    ys = re.findall(r"(?<!\d)(1[6-9]\d\d|20[0-2]\d)(?!\d)", f.get("సంవత్సరం", ""))
    idx[name] = dict(year=int(ys[0]) if ys else 0, year_raw=f.get("సంవత్సరం", ""), title=re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]", r"\1", f.get("శీర్షిక", "")),
                     author=re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]", r"\1", f.get("రచయిత", "")), kind=f.get("రకం", ""), src=f.get("మూలం", ""),
                     q=collections.Counter(), poem4=0, words4=0, colon4=0)
tpl = collections.Counter(); tags = collections.Counter(); orphan = collections.Counter()
for l in open(f"{d}/pages.jsonl", encoding="utf8"):
    j = json.loads(l); t = j["title"].split(":", 1)[1]
    if "/" not in t: continue
    name, pg = t.rsplit("/", 1)
    if name not in idx: orphan[j["q"]] += 1; continue
    r = idx[name]; r["q"][j["q"]] += 1
    if j["q"] == 4:
        body = re.sub(r"<noinclude>.*?</noinclude>", "", j["text"], flags=re.S)
        r["poem4"] += "<poem" in body.lower(); r["words4"] += len(TE.findall(body))
        for m in re.findall(r"\{\{\s*([^|{}\n]+)", body): tpl[m.strip().lower()] += 1
        for m in re.findall(r"<([a-zA-Z]+)", body): tags[m.lower()] += 1
with open(f"{d}/index_survey.tsv", "w", encoding="utf8") as o:
    o.write("index\tyear\tyear_raw\tsrc\tkind\ttitle\tauthor\tq0\tq1\tq2\tq3\tq4\tpoem_share_q4\twords_per_q4_page\n")
    for n, r in sorted(idx.items()):
        q = r["q"]
        o.write("\t".join(map(str, [n, r["year"], r["year_raw"].replace("\t", " "), r["src"], r["kind"], r["title"], r["author"], q[0], q[1], q[2], q[3], q[4],
                 round(r["poem4"] / q[4], 2) if q[4] else "", round(r["words4"] / q[4]) if q[4] else ""])) + "\n")
print("indexes", len(idx), "orphan pages by q", dict(orphan))
print("templates:", tpl.most_common(70)); print("tags:", tags.most_common(30))
dec = lambda y: "unknown" if not y else "pre-1900" if y < 1900 else "1900-29" if y < 1930 else f"{y//10*10}s" if y < 1970 else "1970+"
T = collections.defaultdict(collections.Counter)
for n, r in idx.items():
    k = dec(r["year"]); T[k]["idx"] += 1; T[k]["q3"] += r["q"][3]; T[k]["q4"] += r["q"][4]; T[k]["q1"] += r["q"][1]; T[k]["b4"] += r["q"][4] >= 20
for k in sorted(T): print(k, dict(T[k]))
print(collections.Counter(n.rsplit(".", 1)[-1].lower() for n, r in idx.items() if r["q"][4] >= 20))
