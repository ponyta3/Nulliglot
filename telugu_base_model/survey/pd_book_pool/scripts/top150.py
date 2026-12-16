"""Top 150 unmatched creator strings with any death year found. Usage: top150.py datadir out.tsv"""
import json, sys, collections, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from names import keys
d, outp = sys.argv[1:3]
o = json.load(open(d + "/items1.json", encoding="utf8"))
c = collections.Counter(); info = collections.defaultdict(lambda: dict(names=collections.Counter(), years=[], roles=collections.Counter(), state=collections.Counter(), pages=0, per=0, pd_part=0))
for x in o:
    for r in x["people"]:
        if r["state"] in ("unmatched", "nodate", "weak", "homonym-rejected", "ambiguous"):
            k = sorted(keys(r["name"])[1] or {r["name"]})[0]
            c[k] += 1; i = info[k]; i["names"][r["name"]] += 1; i["roles"][r["role"]] += 1; i["state"][r["state"]] += 1; i["pages"] += x["pages"] or 0; i["per"] += x["kclass"] == "periodical"
            if x["year"]: i["years"].append(x["year"])
# death years the assistant could supply (from memory; NOT verified online - two web searches for the top book authors returned nothing)
KNOWN = {
 "డి గోపాలాచార్యులు": ("1920", "recall, medium confidence", "Ayurveda writer Pandit D. (Divi) Gopalacharlu of Madras, 1872-1920; later dates are reprints"),
 "అవసరాల సూర్యారావు": ("1963", "recall, medium confidence", "editor of Gurajada's works, 1923-1963; two namesakes in Wikidata, hence 'ambiguous'"),
 "ఎస్ కుప్పుస్వామిశాస్త్రి": ("1943", "recall, high confidence", "Sanskrit scholar S. Kuppuswami Sastri 1880-1943; edits Sanskrit texts (excluded genre)"),
 "జమ్ములమడక మాధవరామశర్మ": ("after 1965", "recall, low confidence", "believed 1907-1988; in copyright"),
 "రామానుజ": ("1137", "recall", "if the medieval Ramanuja; single name, not applied automatically"),
 "పురాణం సూర్యనారాయణతీర్థ": ("", "", "first dated print 1891 -> died <=1965 almost certainly; no year found"),
 "వెంకటాచార్యులు": ("", "", "bare name, several people; cannot be resolved"),
 "కృష్ణకవి": ("", "", "bare name, several people; cannot be resolved"),
 "మల్లాది": ("", "", "surname only; cannot be resolved"), "జంపన": ("", "", "pen-name of Jampana Chandrasekhara Rao; no year found"),
 "శ్రీరామకృష్ణ": ("", "", "bare name; cannot be resolved"), "రామమోహన్": ("", "", "bare name; cannot be resolved"), "దుర్గాప్రసాద్": ("", "", "bare name; cannot be resolved"),
}
with open(outp, "w", encoding="utf8") as f:
    f.write("rank\tcreator_string\tspelling_variants\titems\tof_which_periodical_issues\tpages\troles\tfirst_year\tlast_year\tmatch_state\tdeath_year_found\tsource\tnote\tactivity_inference\n")
    for n, (k, cnt) in enumerate(c.most_common(150), 1):
        i = info[k]; nm = i["names"].most_common(1)[0][0]; y0, y1 = (min(i["years"]), max(i["years"])) if i["years"] else ("", "")
        dy, src, note = KNOWN.get(nm, ("", "", ""))
        inf = ""
        if y0 and y0 <= 1895: inf = "active by 1895: PD almost certain"
        elif y0 and y0 >= 1950 and y1 >= 1985: inf = "first item 1950+, still publishing 1985+: almost certainly in copyright"
        elif y0 and y0 >= 1966: inf = "only post-1965 items: in copyright unless reprints"
        elif i["per"] >= 0.8 * cnt: inf = "periodical editor: contributors decide, not the editor"
        f.write("\t".join(str(x) for x in [n, nm, len(i["names"]), cnt, i["per"], i["pages"], "/".join("%s:%d" % kv for kv in i["roles"].most_common()), y0, y1, "/".join(i["state"]), dy, src, note, inf]) + "\n")
t = c.most_common(150)
print("unmatched/undated name keys", len(c), "mentions", sum(c.values()), "top150 mentions", sum(n for _, n in t), "of which periodical", sum(info[k]["per"] for k, _ in t))
print("names with 1 item", sum(1 for v in c.values() if v == 1), "2-4", sum(1 for v in c.values() if 2 <= v <= 4), "5+", sum(1 for v in c.values() if v >= 5))
