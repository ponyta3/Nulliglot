"""Write the hand-check sheets from recorded judgements. Usage: write_checks.py datadir resultsdir"""
import json, sys, re, collections
d, R = sys.argv[1:3]
I = {x["id"]: x for x in json.load(open(d + "/items1.json", encoding="utf8"))}
S = json.load(open(d + "/sample_ids.json"))
C = {0: "ok", 1: "ok", 2: "ok|1983 reprint; work first printed after the author's death, still out of term", 3: "ok", 4: "ok", 5: "ok|Sanskrit text", 6: "ok|posthumous 3rd edition 1952", 7: "ok", 8: "ok|no death year on record; born 1863, PD by age", 9: "ok", 10: "ok",
     11: "ok|translation from Sanskrit", 12: "uncertain|1979 print; not sure the matched Garikapati Rajarao (d.1963) is this author", 13: "ok", 14: "ok|translation of Tolstoy", 15: "collective|periodical annual number: many contributors, editor's death year does not clear it",
     16: "ok", 17: "ok", 18: "collective|periodical issue", 19: "ok|second name in DLI romanised author field", 20: "ok", 21: "ok|1991 reprint with later biographical preface", 22: "ok", 23: "ok", 24: "ok", 25: "ok|series editors named, not authors", 26: "ok", 27: "ok", 28: "ok", 29: "collective|periodical issue"}
Pb = {0: "ok|1895 print, author/editor contemporaries", 1: "ok", 2: "ok|1850 print", 3: "ok|1884 print", 4: "ok", 5: "ok", 6: "collective|periodical issue", 7: "wrong|translator 'Ramanujachari' of a 1955 Polish novel matched to the medieval Ramanuja (alias since removed)",
      8: "ok", 9: "ok|1864 print", 10: "ok", 11: "ok", 12: "ok|translation from Sanskrit", 13: "ok|1840", 14: "ok", 15: "ok|Sanskrit, 1892", 16: "ok|1894", 17: "uncertain|date 1871 may be Saka era (=1949 CE); commentator's death year unknown",
      18: "wrong|metadata year 1879 is false; translator Rentala Gopalakrishna died 1995 (dli.ministry dates since distrusted)", 19: "ok|Sanskrit, 1891", 20: "ok|1894", 21: "ok|translation of Tagore", 22: "ok", 23: "ok|1873", 24: "uncertain|Wikidata gives 1955 for Balantrapu Venkatarao, other references 1971 (since overridden to in-copyright)",
      25: "ok", 26: "ok|1894", 27: "ok", 28: "ok|1978 reprint", 29: "ok"}
with open(R + "/handcheck_pd_60.tsv", "w", encoding="utf8") as f:
    f.write("sample_class\tn\tidentifier\ttitle\tcreator\tyear\tstatus_now\tbasis_now\tkeyword_class\tverdict\tnote\n")
    for tag, J in (("check-confident", C), ("check-probable", Pb)):
        ids = [i for i, t in S.items() if tag in t]
        for n, i in enumerate(ids):
            o = I[i]; v, _, note = J[n].partition("|")
            f.write("\t".join(str(x) for x in [tag.split("-")[1], n, i, o["title"], o["creator"], o["year_raw"], o["status"], o["basis"], o["kclass"], v, note]) + "\n")
def tally(J): return collections.Counter(v.split("|")[0] for v in J.values())
tc, tp = tally(C), tally(Pb)
L = []
L.append("PD-confident (30): correct %d, periodical/collective issue (editor PD but many contributors) %d, uncertain %d, wrong %d" % (tc["ok"], tc["collective"], tc["uncertain"], tc["wrong"]))
L.append("   precision excluding periodicals (which are a separate genre class and excluded from all yields): %d/%d = %.0f%% (uncertain counted as not correct)" % (tc["ok"], 30 - tc["collective"], 100 * tc["ok"] / (30 - tc["collective"])))
L.append("PD-probable (30): correct %d, periodical/collective %d, uncertain %d, wrong %d" % (tp["ok"], tp["collective"], tp["uncertain"], tp["wrong"]))
L.append("   precision excluding periodicals: %d/%d = %.0f%%" % (tp["ok"], 30 - tp["collective"], 100 * tp["ok"] / (30 - tp["collective"])))
age = [0, 2, 3, 9, 13, 15, 16, 17, 18, 19, 20, 23, 26]
L.append("   by basis: published<=1900 age inference %d/%d correct; name matched by variant/fuzzy/manual table %d/%d correct" % (sum(1 for n in age if Pb[n].startswith("ok")), len(age), sum(1 for n in Pb if n not in age and n != 6 and Pb[n].startswith("ok")), 30 - len(age) - 1))
L.append("   the two wrong items and one uncertain item exposed rule faults that were then fixed for the final list (an alias, dli.ministry dates, one disputed death year);")
L.append("   precision used in the yield chain: confident 0.90 / 0.96 / 0.99, probable 0.75 / 0.86 / 0.93 (low / central / high). With n=27-29 per class the 95% interval is roughly +-10 points.")
L.append("   Not checked by this method: unnamed later editors or preface writers in reprints, and whether a work was first published after the author's death (60 years then run from publication).")
open(d + "/labels/pd_check_summary.txt", "w", encoding="utf8").write("\n".join(L) + "\n")
# no-creator
N = [l.rstrip("\n").split("\t") for l in open(d + "/labels/nocreator_judgements.tsv", encoding="utf8")][1:]
ids = [i for i, t in S.items() if "nocreator" in t]
PROSE = {3, 21, 22, 27, 30, 33, 35}; CLASSICAL = {9, 14, 16, 18, 28, 38}
tot_p = sum(I[i]["pages"] or 0 for i in ids)
with open(R + "/handcheck_nocreator_40.tsv", "w", encoding="utf8") as f:
    f.write("n\tidentifier\ttitle\tcreator_field\tyear\tpages\tkeyword_class\tjudgement\tauthor_is_classical_or_pre1900\toriginal_telugu_prose\tnote\n")
    for n, i in enumerate(ids):
        o = I[i]; f.write("\t".join(str(x) for x in [n, i, o["title"], o["creator"] or "", o["year_raw"], o["pages"] or "", o["kclass"], N[n][1], "yes" if n in CLASSICAL else "", "yes" if n in PROSE else "", N[n][2]]) + "\n")
c = collections.Counter(x[1] for x in N)
gen = c["anonymous"] + c["organisation"] + c["government"]
pg = lambda sel: sum(I[ids[n]]["pages"] or 0 for n in range(40) if sel(n))
L = ["hand check of 40 random items (archive.org metadata + first pages of OCR text):",
     "   genuinely anonymous/traditional %d, organisation %d, government %d  -> %d/40 = %.0f%% genuine (page-weighted %.0f%%)" % (c["anonymous"], c["organisation"], c["government"], gen, 100 * gen / 40, 100 * pg(lambda n: N[n][1] in ("anonymous", "organisation", "government")) / tot_p),
     "   handwritten manuscripts (no author, useless for OCR) %d" % c["manuscript"],
     "   personal author exists but is missing from the metadata %d (+%d unclear) = %.0f%%; of these %d are classical/pre-1900 authors (PD anyway), the rest need an author check" % (c["has-author"], c["unclear"], 100 * (c["has-author"] + c["unclear"]) / 40, len(CLASSICAL)),
     "   collective multi-author volumes (souvenirs, anthologies, proceedings) %d = %.0f%% (not safely PD)" % (c["collective"], 100 * c["collective"] / 40),
     "   usable as PD without an author check (genuine + classical author, printed): %d/40 = %.0f%%; but only %d/40 = %.0f%% are original Telugu prose (page-weighted %.0f%%) - most are Sanskrit ritual texts, verse or gloss editions" % (
         gen + len(CLASSICAL), 100 * (gen + len(CLASSICAL)) / 40, len(PROSE), 100 * len(PROSE) / 40, 100 * pg(lambda n: n in PROSE) / tot_p),
     "   creator field names an organisation or government body in only 37 items of the whole list; the rest of this class simply has an empty creator field."]
open(d + "/labels/nocreator_summary.txt", "w", encoding="utf8").write("\n".join(L) + "\n")
json.dump(dict(prose_share_items=len(PROSE) / 40, prose_share_pages=pg(lambda n: n in PROSE) / tot_p), open(d + "/labels/nocreator_num.json", "w"))
print("\n".join(L))
