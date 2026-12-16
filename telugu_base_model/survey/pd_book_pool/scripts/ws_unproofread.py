"""Size the not-yet-proofread (quality 1) te.wikisource scan pages by Index file. Usage: ws_unproofread.py datadir ws_results_dir ws_data_dir out.tsv"""
import json, sys, re, os, collections
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
d, wsr, wsd, outp = sys.argv[1:5]
src = open(here + "/match_items.py", encoding="utf8").read().split("items = json.load")[0]
sys.argv = ["x", d]; exec(src)          # brings in P, lookup, pstate, parse_creator, keys ...
from genre import kclass
TE = re.compile(r"[ఀ-౿]+")
q1w = collections.Counter(); q1n = collections.Counter(); q1short = collections.Counter(); q1lines = collections.Counter()
for l in open(wsd + "/pages.jsonl", encoding="utf8"):
    j = json.loads(l)
    if j["q"] != 1: continue
    t = j["title"].split(":", 1)[1]
    if "/" not in t: continue
    name = t.rsplit("/", 1)[0]
    body = re.sub(r"<noinclude>.*?</noinclude>", "", j["text"], flags=re.S)
    q1n[name] += 1; q1w[name] += len(TE.findall(body))
    for ln in body.split("\n"):
        w = len(TE.findall(ln))
        if w >= 2: q1lines[name] += 1; q1short[name] += w <= 5
hdr = None; rows = []
band = lambda y: "unknown" if not y else "pre-1900" if y < 1900 else "1900-29" if y < 1930 else "1930-49" if y < 1950 else "1950-65" if y <= 1965 else "post-1965"
for l in open(wsr + "/index_survey.tsv", encoding="utf8"):
    f = l.rstrip("\n").split("\t")
    if hdr is None: hdr = f; continue
    r = dict(zip(hdr, f)); n = r["index"]
    if not q1n[n]: continue
    y = int(r["year"] or 0)
    ppl = [a.strip() for a in re.split(r"[,;/]| మరియు ", re.sub(r"\(.*?\)", "", r["author"])) if a.strip()]
    res = []
    for a in ppl:
        c = [x for x in lookup(a) if x[2] != "initials" and not (y and P[x[0]]["by"] and P[x[0]]["by"] > y - 12)]
        dys = [P[x[0]]["dy"] for x in c if P[x[0]]["dy"]]; st = {pstate(x[0])[:2] for x in c}
        res.append((a, max(dys) if dys else None, "pd" if st and st <= {"pd", "no"} and "pd" in st else "copy" if "co" in st else "nodate" if c else "unmatched", c[0][1] if c else ""))
    if not res: status = "no-author" + ("(<=1965)" if y and y <= 1965 else "")
    elif any(s == "copy" for _, _, s, _ in res): status = "in-copyright (free licence or author release on Wikisource?)"
    elif all(s == "pd" for _, _, s, _ in res): status = "PD-confident" if all(c == "high" for *_, c in res) else "PD-probable"
    elif y and y <= 1900: status = "PD-probable"
    else: status = "unknown-author"
    k = kclass(r["title"] or n)
    if re.search(r"Grandhalaya|Grihalaxmi|Gruhalakshmi|Bharati|Ammanudi|patrika|sanchika|Vol\.", n, re.I): k = "periodical"
    sh = q1short[n] / q1lines[n] if q1lines[n] >= 30 else None
    m = re.search(r"(?<!\d)(2015|2020|2030|2040|2990)\.(\d{5,6})(?!\d)", n)
    q = [int(r[f"q{i}"]) for i in range(5)]
    rows.append([n, r["title"], r["author"], y or "", band(y), status, "; ".join(f"{a}:{dy or '?'}" for a, dy, _, _ in res), k, "" if sh is None else round(sh, 2),
                 q1n[n], q1w[n], round(q1w[n] / q1n[n]), sum(q), q[3] + q[4], r["poem_share_q4"], m.group(0) if m else ""])
rows.sort(key=lambda r: -r[10])
with open(outp, "w", encoding="utf8") as o:
    o.write("index\ttitle\tauthor\tyear\tera\tauthor_pd_status\tauthors_death_years\tkeyword_class\tshort_line_share_q1\tq1_pages\tq1_ocr_words\twords_per_q1_page\tindex_pages_total\tproofread_pages\tpoem_share_proofread\tdli_id_in_filename\n")
    for r in rows: o.write("\t".join(str(x) for x in r) + "\n")
print("indexes with q1 pages", len(rows), "q1 pages", sum(r[9] for r in rows), "q1 words", sum(r[10] for r in rows))
for col, nm in ((5, "status"), (4, "era"), (7, "kclass")):
    T = collections.defaultdict(lambda: [0, 0, 0])
    for r in rows: T[r[col]][0] += 1; T[r[col]][1] += r[9]; T[r[col]][2] += r[10]
    print(nm); [print("  %-60s %5d idx %7d pages %10d words" % (k, *v)) for k, v in sorted(T.items(), key=lambda kv: -kv[1][2])]
