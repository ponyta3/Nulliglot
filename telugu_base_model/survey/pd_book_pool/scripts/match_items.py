"""Match DLI creators to the author table and assign a copyright status. Usage: match_items.py datadir"""
import json, sys, re, os, collections, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from names import *
d = sys.argv[1]; CUT = 1965
P = json.load(open(d + "/people_all.json", encoding="utf8"))
K1 = collections.defaultdict(set); K2 = collections.defaultdict(set); DEL = collections.defaultdict(set); LAST = collections.defaultdict(set); EN = collections.defaultdict(set)
def fold(s):
    s = "".join(c for c in unicodedata.normalize("NFD", s.lower()) if c.isalpha() or c == " ")
    for a, b in (("aa", "a"), ("ee", "i"), ("oo", "u"), ("sh", "s"), ("th", "t"), ("dh", "d"), ("bh", "b"), ("kh", "k"), ("gh", "g"), ("ch", "c"), ("w", "v"), ("ii", "i"), ("uu", "u")): s = s.replace(a, b)
    return "".join(sorted(x for x in s.split() if x not in ("dr", "sri", "prof", "pandit", "sir", "acarya", "srimati")))
def dels(k): return {k[:i] + k[i + 1:] for i in range(len(k))} | {k}
MAN = {}
for l in list(open(d + "/manual_people.tsv", encoding="utf8"))[1:]:
    nm, dy, note = l.rstrip("\n").split("\t"); pid = "M:" + nm.split("|")[0]
    P[pid] = dict(names=nm.split("|"), by=None, dy=int(dy), src=["manual"], en=None)
    for n in nm.split("|"):
        for k in (keys(n)[1] if TEL.search(n) else {fold(n)}): MAN[k] = pid
PT = {}; KEY0 = {}
for pid, v in P.items():
    if pid.startswith("M:"): continue
    for n in v["names"]:
        if not TEL.search(n): continue
        k1, k2, t = keys(n)
        for k in k1: K1[k].add(pid)
        for k in k2:
            K2[k].add(pid)
        k0 = l2("".join(t))
        if len(k0) >= 9:
            for x in dels(k0): DEL[x].add((pid, k0))
        if len(t) >= 2: LAST[l2(t[-1])].add((pid, tuple(t)))
    if v.get("en"): EN[fold(v["en"])].add(pid)
def lookup(name):
    """-> list of (pid, conf, method)"""
    if not TEL.search(name):
        f = fold(name)
        if f in MAN: return [(MAN[f], "manual", "manual")]
        return [(p, "medium", "latin-label") for p in EN.get(f, ())] if len(f) >= 8 else []
    k1, k2, t = keys(name)
    if not t: return []
    for k in k2:
        if k in MAN: return [(MAN[k], "manual", "manual")]
    base1 = l1("".join(t)); hit = set()
    if base1 in K1: return [(p, "high", "exact") for p in K1[base1]]
    for k in k1: hit |= K1.get(k, set())
    if hit: return [(p, "high" if len(t) > 1 else "medium", "exact-reordered") for p in hit]
    for k in k2:
        if len(k) >= 7: hit |= K2.get(k, set())
    if hit: return [(p, "medium", "spelling-variant") for p in hit]
    sp = initials_split(t)
    if sp:
        ini, rest = sp; r2 = l2("".join(rest)); c = []
        for n in range(1, len(rest) + 1):
            tail = l2("".join(rest[-n:]))
            for pid, pt in LAST.get(l2(rest[-1]), ()) if n == 1 else ():
                pass
        for pid, pt in {x for k in {l2(rest[-1])} for x in LAST.get(k, ())}:
            # person tokens: [w1..wk] + tail tokens that concatenate to rest
            for cut in range(1, len(pt)):
                if l2("".join(pt[cut:])) == r2 and len(pt[:cut]) == len(ini) and all(pt[i][0] in INIT[ini[i]] for i in range(len(ini))):
                    c.append(pid)
        if c: return [(p, "low", "initials") for p in set(c)]
    k0 = l2("".join(t))
    if len(k0) >= 11 and not sp:
        c = set()
        for x in dels(k0): c |= {p for p, kk in DEL.get(x, set()) if kk[:3] == k0[:3] and kk[-2:] == k0[-2:]}
        if c: return [(p, "low", "fuzzy-1") for p in c]
    return []
def pstate(p):
    v = P[p]
    if v["dy"]: return "pd" if v["dy"] <= CUT else "copy"
    if v["by"]: return "pd-age" if v["by"] <= 1865 else ("copy-age" if v["by"] >= 1906 else "nodate")
    return "nodate"
items = json.load(open(d + "/dli_tel.json", encoding="utf8"))
cache = {}; out = []; ST = collections.Counter()
EARLY = {}
for it in items:
    y = it.get("year")
    if not y or y == 1905 or y < 1700 or it["identifier"].startswith("dli.ministry"): continue
    for name, role in parse_creator(it.get("creator")):
        if role == "author":
            k = sorted(keys(name)[1] or {name})[0]
            if len(k) >= 10: EARLY[k] = min(EARLY.get(k, 9999), y)
for it in items:
    yr = it.get("year") or None
    if yr == 1905 or (yr and (yr < 1700 or yr > 2026)) or it["identifier"].startswith("dli.ministry"): yr = None   # dli.ministry.* dates proved wrong in the hand check        # 1905 is a DLI placeholder year (201 items against ~25 for neighbouring years)
    ppl = parse_creator(it.get("creator")); res = []
    for name, role in ppl:
        if role in ("publisher", "other"): continue
        if role == "organisation":
            res.append(dict(name=name, role=role, state="org", conf="", method="", pids=[], dy=None, by=None, ncand=0)); continue
        if name not in cache: cache[name] = lookup(name)
        c = cache[name]
        # plausibility against publication year: must be born at least 12 years before
        c2 = [x for x in c if not (yr and P[x[0]]["by"] and P[x[0]]["by"] > yr - 12)] if c else []
        rejected = bool(c) and not c2
        states = {pstate(x[0]) for x in c2}
        grp = {"pd" if s.startswith("pd") else "copy" if s.startswith("copy") else "nodate" for s in states}
        if not c2:
            st = "homonym-rejected" if rejected else "unmatched"
            if EARLY.get(sorted(keys(name)[1] or {name})[0], 9999) <= 1895 and role == "author": st = "pd-age"; 
        elif c2[0][2] == "initials": st = "weak"
        elif grp == {"pd"}: st = "pd" if "pd" in states else "pd-age"
        elif grp == {"copy"}: st = "copy"
        elif grp <= {"pd", "nodate"} and "pd" in grp: st = "pd" if "pd" in states else "pd-age"      # same person listed twice (Wikidata + Wikisource), one entry without dates
        elif grp <= {"copy", "nodate"} and "copy" in grp: st = "copy"
        elif grp == {"nodate"}: st = "nodate"
        else: st = "ambiguous"
        best = sorted(c2, key=lambda x: (pstate(x[0]) == "nodate", not x[0].startswith("Q")))[:3]
        dys = [P[x[0]]["dy"] for x in c2 if P[x[0]]["dy"]]
        res.append(dict(name=name, role=role, state=st, conf=c2[0][1] if c2 else "", method=c2[0][2] if c2 else "", pids=[x[0] for x in best],
                        dy=(max(dys) if dys else None), early=EARLY.get(sorted(keys(name)[1] or {name})[0]) if st == "pd-age" and not c2 else None, by=min([P[x[0]]["by"] for x in c2 if P[x[0]]["by"]] or [None]), ncand=len({x[0] for x in c2})))
    if not it.get("creator"): status, basis = "no-creator", ""
    elif not res: status, basis = "no-creator", "creator string has no personal name"
    else:
        sts = [r["state"] for r in res]
        if all(s == "org" for s in sts):
            ST["no-creator"] += 1
            out.append(dict(id=it["identifier"], title=it.get("title"), creator=it.get("creator"), year=yr, year_raw=it.get("year"), people=res, status="no-creator", basis="organisation as creator")); continue
        res_p = [r for r in res if r["state"] != "org"]; sts = [r["state"] for r in res_p]
        if any(s == "copy" for s in sts): status, basis = "in-copyright", "matched person died after 1965 or born 1890+ with no death date"
        elif all(s in ("pd", "pd-age") for s in sts):
            hi = all(r["conf"] == "high" and r["state"] == "pd" for r in res_p)
            status, basis = ("PD-confident", "all named people matched exactly, died <=1965") if hi else ("PD-probable", "all named people matched (spelling variant / fuzzy / manual table / age-inferred), died <=1965")
        elif yr and yr <= 1900: status, basis = "PD-probable", "published <=1900, author unmatched (age inference)"
        else: status, basis = "unknown-author", ("partly matched PD" if any(s in ("pd", "pd-age") for s in sts) else "matched, no death date" if any(s == "nodate" for s in sts) else "unmatched")
    if status == "no-creator" and yr and yr <= 1900: basis = "no creator, published <=1900"
    ST[status] += 1
    out.append(dict(id=it["identifier"], title=it.get("title"), creator=it.get("creator"), year=yr, year_raw=it.get("year"), people=res, status=status, basis=basis))
json.dump(out, open(d + "/items_match.json", "w", encoding="utf8"), ensure_ascii=False)
json.dump({k: v for k, v in cache.items()}, open(d + "/name_cache.json", "w", encoding="utf8"), ensure_ascii=False)
print(ST)
print("methods", collections.Counter(r["method"] for o in out for r in o["people"]))
print("states", collections.Counter(r["state"] for o in out for r in o["people"]))
print("PD authors (distinct pid sets)", len({tuple(r["pids"]) for o in out if o["status"].startswith("PD") for r in o["people"] if r["pids"]}))
