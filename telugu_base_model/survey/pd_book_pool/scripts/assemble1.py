"""Join match results with scrape fields; keyword genre; duplicate groups; Wikisource overlap. Writes data/items1.json. Usage: assemble1.py datadir ws_dir"""
import json, sys, re, os, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from names import *; from genre import kclass
d, ws = sys.argv[1:3]
M = json.load(open(d + "/items_match.json", encoding="utf8"))
S = {}
for l in open(d + "/scrape.jsonl", encoding="utf8"):
    x = json.loads(l); ds = x.get("description", ""); ds = " ".join(ds) if isinstance(ds, list) else ds
    g = lambda k: [v.strip() for v in re.findall(k.replace(".", r"\.") + r": ?(.*?)(?= dc\.[a-z.]+:|$)", ds)]
    tp = [int(v) for v in g("dc.description.totalpages") if v.isdigit()]
    S[x["identifier"]] = dict(pages=max(tp) if tp else (x.get("imagecount") or None), rights=(g("dc.rights") or [""])[0], pub=(g("dc.publisher") or [x.get("publisher") or ""])[0] if True else "",
                              cls=(g("dc.subject.classification") or [""])[0], rom_author="; ".join(g("dc.contributor.author")), cite=(g("dc.date.citation") or [""])[0], item_size=x.get("item_size"),
                              has_txt="DjVuTXT" in (x.get("format") or []))
def tkey(t):
    t = unicodedata.normalize("NFC", t or "").replace("‌", "").replace("‍", "")
    t = re.sub(r"^(శ్రీమద్|శ్రీమత్|శ్రీ)\s*", "", t.strip())
    t = re.sub(r"[^ఀ-౿A-Za-z0-9]", "", t)
    return l2(t).lower()
def akey(o):
    a = [r for r in o["people"] if r["role"] in ("author", "source_author")] or o["people"]
    if not a: return ""
    return a[0]["pids"][0] if a[0]["pids"] else sorted(keys(a[0]["name"])[1] or {a[0]["name"]})[0]
# Wikisource indexes
WS = []; hdr = None
for l in open(ws + "/index_survey.tsv", encoding="utf8"):
    f = l.rstrip("\n").split("\t")
    if hdr is None: hdr = f; continue
    r = dict(zip(hdr, f)); WS.append(r)
ws_by_dli = {}; ws_by_title = collections.defaultdict(list)
for r in WS:
    for m in re.findall(r"(?<!\d)(2015|2020|2030|2040|2990)\.(\d{5,6})(?!\d)", r["index"]): ws_by_dli[m[0] + "." + m[1]] = r
    k = tkey(re.sub(r"\(.*?\)", "", r["title"]))
    if len(k) >= 5: ws_by_title[k].append(r)
G = collections.defaultdict(list); out = []
for o in M:
    s = S.get(o["id"], {})
    roles = {r["role"] for r in o["people"]}; mp = [p for r in o["people"] for p in r["pids"] if p.startswith("M:")]
    o.update(pages=s.get("pages"), dli_rights=s.get("rights", ""), publisher=s.get("pub", ""), dli_class=s.get("cls", ""), rom_author=s.get("rom_author", ""), item_size=s.get("item_size"), has_txt=s.get("has_txt"))
    o["kclass"] = kclass(o["title"], roles, mp)
    if o["dli_class"] == "Journals" : o["kclass"] = "periodical"
    tk = tkey(re.sub(r"\(.*?\)", "", o["title"] or "")) ; ak = akey(o)
    o["dupkey"] = (tk + "|" + ak) if len(tk) >= 4 else ""
    if o["dupkey"] and o["kclass"] != "periodical": G[o["dupkey"]].append(o)
    # Wikisource overlap
    m = re.search(r"(2015|2020|2030|2040|2990)\.(\d{5,6})$", o["id"]); w = ws_by_dli.get(m.group(1) + "." + m.group(2)) if m else None; how = "dli-id" if w else ""
    if not w and len(tk) >= 5 and tk in ws_by_title:
        names = {k for r in o["people"] for k in keys(r["name"])[1]} if o["people"] else set()
        for r in ws_by_title[tk]:
            wk = set()
            for a in re.split(r"[,;/]", r["author"]): wk |= keys(a)[1]
            if (names & wk) or (not names and not wk) or (len(tk) >= 12 and (not names or not wk)): w = r; how = "title+author" if names & wk else "title-only"; break
    if w:
        q = [int(w[f"q{i}"]) for i in range(5)]; tot = sum(q) or 1
        o["ws_index"] = w["index"]; o["ws_how"] = how; o["ws_proofread_share"] = round((q[3] + q[4]) / tot, 2); o["ws_q1"] = q[1]; o["ws_pages"] = tot
        o["ws_flag"] = "proofread" if (q[3] + q[4]) / tot >= 0.5 else "partly-proofread" if (q[3] + q[4]) / tot >= 0.1 else "index-not-proofread"
    else: o["ws_flag"] = ""
    out.append(o)
gid = 0
for k, g in G.items():
    if len(g) < 2: continue
    gid += 1
    g.sort(key=lambda o: (-(o["pages"] or 0), o["id"]))
    for i, o in enumerate(g):
        o["dup_group"] = gid; o["dup_n"] = len(g)
        if i == 0: o["dup_role"] = "keep"
        else:
            near = any(a["pages"] and o["pages"] and abs(a["pages"] - o["pages"]) <= 0.15 * a["pages"] for a in g[:i])
            o["dup_role"] = "duplicate-same-size" if near else "duplicate-different-size"
json.dump(out, open(d + "/items1.json", "w", encoding="utf8"), ensure_ascii=False)
c = collections.Counter
print("pages known", sum(1 for o in out if o["pages"]), "of", len(out))
print("kclass", c(o["kclass"] for o in out).most_common())
print("kclass PD", c(o["kclass"] for o in out if o["status"].startswith("PD")).most_common())
print("dup", c(o.get("dup_role", "") for o in out), "PD:", c(o.get("dup_role", "") for o in out if o["status"].startswith("PD")))
print("ws", c((o["ws_flag"], o.get("ws_how", "")) for o in out))
print("dli rights x status", c((o["status"], o["dli_rights"][:16]) for o in out if o["dli_rights"]).most_common(20))
