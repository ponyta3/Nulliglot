"""Decision for every Universal Library item (sequential funnel), output tables and funnel counts.
Usage: ul_write.py workdir surveydir   -> pd_book_pool/ul_items_status.tsv, ocr_pool/universal_library.tsv, workdir/ul_funnel.txt"""
import json, sys, os, csv, collections
W, S = sys.argv[1:3]
out = json.load(open(W + "/ul_items.json", encoding="utf8"))
P = json.load(open(W + "/people_all.json", encoding="utf8"))
DROP = set()
if os.path.exists(S + "/pd_book_pool/ul_left_out_by_hand.tsv"):
    DROP = {r["identifier"]: r["reason"] for r in csv.DictReader(open(S + "/pd_book_pool/ul_left_out_by_hand.tsv", encoding="utf8"), delimiter="\t")}
def eligible_pd(o): return o["status"] == "PD-confident" or (o["status"] == "PD-probable" and (o["conf"] in ("high", "medium") or "printed before 1900" in o["basis"]))
GEN = {"periodical": "periodical issue", "reference": "reference work (dictionary, grammar, catalogue)", "translation": "translation into Telugu (role, title keyword or well-known translated work/author)",
       "verse": "verse (title or subject keyword)", "sanskrit": "Sanskrit work / commentary / ritual text in Telugu script", "uncertain": "genre class unreliable in the 29 Nov hand check (no keyword, charitra, sastra-type)"}
def first_reason(o):
    if o["script"] and o["script"] != "Telugu": return "not-telugu", "archive.org detected script: " + o["script"]
    if o["genre"] == "not-telugu": return "not-telugu", "English-word title or another language named in title/subject"
    if o["status"] == "no-creator": return "no-author", o["basis"] or "no creator"
    if o["genre"] in GEN: return "genre:" + o["genre"], GEN[o["genre"]] + " [" + o["kclass"] + "]"
    if o["classical"]: return "genre:classical", "classical author (died before 1800): verse or a later editor's retelling"
    if o["dli_dup"]: return "dup-dli", "same work as DLI item " + o["dli_dup"] + " (" + o["dli_basis"] + ")" + ("; already in the pool/corpus lists" if o["dli_used"] else "")
    if o["onws"]: return "on-wikisource", "Telugu Wikisource has it (" + o["onws"] + ")"
    return None
for o in out: o["step"] = first_reason(o)
grp = collections.defaultdict(list)
for o in out:
    if o["step"]: continue
    kt = o["tkey"].split("|")[0]
    if len(kt) < 4: continue
    grp[o["tkey"] if len(kt) >= 8 else o["tkey"] + "#" + "".join(sorted(t for t in o["atoks"] if len(t) >= 5)[:2])].append(o)
rank = {"PD-confident": 0, "PD-probable": 1, "unknown-author": 2, "no-creator": 3, "in-copyright": 4}; gi = 0
for k, g in sorted(grp.items()):
    if len(g) < 2: continue
    gi += 1; blocked = any(x["status"] == "in-copyright" for x in g)
    g.sort(key=lambda o: (not eligible_pd(o), rank[o["status"]], not o["has_pdf"], -(o["pages"] or 0), o["id"]))
    for j, o in enumerate(g):
        o["dup_group"] = "ulg%04d" % gi; o["dup_role"] = "keep" if j == 0 else "surplus"
        if j > 0: o["step"] = ("dup-inside", "surplus copy of " + g[0]["id"])
        elif blocked and o["status"] != "in-copyright": o["step"] = ("in-copyright", "another copy of the same work names a person in copyright")
for o in out:
    if o["step"]: continue
    if o["status"] == "in-copyright": o["step"] = ("in-copyright", o["basis"])
    elif o["status"] == "unknown-author": o["step"] = ("fuzzy-only", o["basis"]) if o["basis"].startswith("fuzzy") else ("unknown-author", o["basis"])
    elif not eligible_pd(o): o["step"] = ("fuzzy-only", "PD-probable but match confidence low")
    elif o["id"] in DROP: o["step"] = ("left-out-by-hand", DROP[o["id"]])
    elif not o["pages"]: o["step"] = ("no-page-images", "archive.org gives no page count (item not derived); cannot be sized or read")
    else: o["step"] = ("LIST", o["basis"])
def ppl(o):
    L = []
    for r in o["people"]:
        nm = ""
        if r["pids"]:
            v = P.get(r["pids"][0]) or {}; nm = (v.get("names") or [v.get("en") or ""])[0] + " [" + r["pids"][0] + "]"
        L.append("|".join([r["name"], r["role"], nm, str(r["dy"] or ""), r["method"] or r["state"]]))
    return "; ".join(L)
s = lambda x: "" if x is None else (" / ".join(map(str, x)) if isinstance(x, list) else str(x)).replace("\t", " ").replace("\n", " ")
H = ["identifier", "title", "creator", "year", "era", "matched_people(name|role|matched name [id]|death year|method)", "status", "status_basis", "match_confidence", "keyword_class", "genre_assigned",
     "pages", "est_raw_words", "dli_duplicate_of", "dli_duplicate_basis", "on_wikisource", "duplicate_group", "duplicate_role", "detected_script", "has_pdf", "subject", "publisher", "record_type", "year_note", "decision", "reason"]
with open(S + "/pd_book_pool/ul_items_status.tsv", "w", encoding="utf8") as f:
    f.write("\t".join(H) + "\n")
    for o in out:
        f.write("\t".join(s(x) for x in [o["id"], o["title"], o["creator"], o["year"] or o["year_raw"], o["era"], ppl(o), o["status"], o["basis"], o["conf"], o["kclass"], o["genre"], o["pages"], (o["pages"] or 0) * 150 or "",
                                         o["dli_dup"], o["dli_basis"], o["onws"], o.get("dup_group"), o.get("dup_role"), o["script"], "yes" if o["has_pdf"] else "no", o["subject"], o["publisher"], o["rtype"], o["year_note"],
                                         "in" if o["step"][0] == "LIST" else "out", o["step"][0] + ": " + o["step"][1]]) + "\n")
L = [o for o in out if o["step"][0] == "LIST"]
L.sort(key=lambda o: (-o["pages"], o["id"])); tot = [0] * 4
for o in L:
    j = min(range(4), key=lambda i: (tot[i], i)); tot[j] += o["pages"]; o["set"] = "ul%d" % (j + 1)
L.sort(key=lambda o: (o["set"], o["id"]))
with open(S + "/ocr_pool/universal_library.tsv", "w", encoding="utf8") as f:
    f.write("identifier\ttitle\tcreator\tyear\tera\tstatus\tpages\test_raw_words\tmatch_confidence\tset\n")
    for o in L: f.write("\t".join(s(x) for x in [o["id"], o["title"], o["creator"], o["year"], o["era"], o["status"], o["pages"], o["pages"] * 150, o["conf"], o["set"]]) + "\n")
# funnel
T = []
def line(name, sel): T.append("%-62s %6d items %9d pages (%d without page count)" % (name, len(sel), sum(o["pages"] or 0 for o in sel), sum(1 for o in sel if not o["pages"])))
line("start", out); rest = len(out)
ORDER = [("not-telugu", "not Telugu (detected script or English/other-language title)"), ("no-author", "no author (none, '-', organisation)"), ("genre:periodical", "periodical"), ("genre:reference", "reference"),
         ("genre:translation", "translation"), ("genre:verse", "verse"), ("genre:sanskrit", "Sanskrit / commentary / ritual"), ("genre:uncertain", "uncertain genre class (no keyword, charitra, sastra-type)"),
         ("genre:classical", "classical author (d. before 1800)"), ("dup-dli", "duplicate of a DLI item"), ("on-wikisource", "on Telugu Wikisource"), ("dup-inside", "duplicate inside the set (surplus copies)"),
         ("in-copyright", "in copyright (a person died after 1965)"), ("unknown-author", "unknown author (unmatched / no death year / partly matched)"), ("fuzzy-only", "fuzzy, initials, single-name or non-Telugu-writer match only"),
         ("left-out-by-hand", "left out after the hand check"), ("no-page-images", "no page images/count on archive.org"), ("LIST", "FINAL LIST")]
for k, nm in ORDER:
    sel = [o for o in out if o["step"][0] == k]; rest -= len(sel); line(("  - " if k != "LIST" else "") + nm, sel)
assert rest == 0
T.append("")
eras = ["pre-1900", "1900-29", "1930-49", "1950-65", "post-1965", "unknown"]
T.append("final list by status and print era (items / pages)"); T.append("%-14s" % "status" + "".join("%14s" % e for e in eras) + "%14s" % "total")
for st in ("PD-confident", "PD-probable"):
    row = "%-14s" % st
    for e in eras + [None]:
        sel = [o for o in L if o["status"] == st and (e is None or o["era"] == e)]; row += "%14s" % ("%d/%d" % (len(sel), sum(o["pages"] for o in sel)))
    T.append(row)
T.append("final list by keyword class: " + str(collections.Counter(o["kclass"] for o in L).most_common()))
T.append("final list by basis: " + str(collections.Counter((o["status"], o["conf"], "pre-1900 only" if "printed before" in o["basis"] else "matched") for o in L).most_common()))
T.append("final list by match method: " + str(collections.Counter(r["method"] for o in L for r in o["people"]).most_common()))
T.append("sets (pages): " + str(tot) + "  est. raw words total: %d" % (sum(tot) * 150))
T.append("")
T.append("side counts over all 9,447 items (not sequential)")
T.append("  DLI duplicates, all items: %d ; by basis: " % sum(1 for o in out if o["dli_dup"]) + str(collections.Counter(o["dli_basis"].split(" (0")[0] for o in out if o["dli_dup"]).most_common()))
T.append("  DLI duplicates whose DLI item is already in the pool/corpus lists: %d" % sum(1 for o in out if o["dli_used"]))
T.append("  status of all items: " + str(collections.Counter(o["status"] for o in out).most_common()))
T.append("  PD (list-eligible status) items left out only for genre 'uncertain', not DLI duplicate, not on Wikisource: %s" % str(collections.Counter(o["kclass"] for o in out if o["step"][0] == "genre:uncertain" and eligible_pd(o) and not o["dli_dup"] and not o["onws"]).most_common()))
T.append("  detected script (archive.org OCR field): " + str(collections.Counter(o["script"] or "not given" for o in out).most_common()))
open(W + "/ul_funnel.txt", "w").write("\n".join(T) + "\n"); print("\n".join(T))
