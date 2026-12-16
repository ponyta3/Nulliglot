"""Final assembly: sizes, calibrated genre, tables, bottom line. Usage: assemble2.py datadir resultsdir ws_unproofread.tsv"""
import json, sys, os, re, glob, collections, statistics, math
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
from textfeat import feats
d, R, wsf = sys.argv[1:4]
I = json.load(open(d + "/items1.json", encoding="utf8")); byid = {o["id"]: o for o in I}
S = json.load(open(d + "/sample_ids.json"))
P = json.load(open(d + "/people_all.json", encoding="utf8"))
out = []; pr = lambda *a: (out.append(" ".join(str(x) for x in a)), print(*a))
band = lambda y: "unknown" if not y else "pre-1900" if y < 1900 else "1900-29" if y < 1930 else "1930-49" if y < 1950 else "1950-65" if y <= 1965 else "post-1965"
BANDS = ["pre-1900", "1900-29", "1930-49", "1950-65", "post-1965", "unknown"]
RET = {"pre-1900": 0.67, "1900-29": 0.67, "1930-49": 0.67, "1950-65": 0.77, "post-1965": 0.77, "unknown": 0.67}
M = lambda w: "%.2f" % (w / 1e6)
# ---------- sample sizes -> words per page ----------
smp = {}
for f in glob.glob(d + "/sample/*.json"):
    j = json.load(open(f, encoding="utf8")); i = j["id"]; t = j["files"].get("_djvu.txt"); o = byid[i]
    mp = f"{d}/sample/{i}.mid.txt"
    if not t or not os.path.exists(mp): continue
    ft, _ = feats(open(mp, "rb").read())
    bpw = ft["bytes_per_word"] if ft["words"] >= 800 and ft["bytes_per_word"] else 20.5
    smp[i] = dict(size=t[1], bpw=min(26, max(15, bpw)), feats=ft); smp[i]["words"] = smp[i]["size"] / smp[i]["bpw"]
rows = [(byid[i]["kclass"], byid[i]["pages"], v["words"]) for i, v in smp.items() if byid[i]["pages"]]
pooled = sum(r[2] for r in rows) / sum(r[1] for r in rows)
WPP = {}
for k in {r[0] for r in rows}:
    v = [r for r in rows if r[0] == k]
    WPP[k] = sum(r[2] for r in v) / sum(r[1] for r in v) if len(v) >= 15 else pooled
WPP["periodical"] = sum(r[2] for r in rows if r[0] == "periodical") / max(1, sum(r[1] for r in rows if r[0] == "periodical")) or pooled
pp = [o["pages"] for o in I if o["pages"]]; medp = statistics.median(pp)
for o in I:
    o["era"] = band(o["year"]); o["pages_est"] = o["pages"] or medp
    o["words"] = smp[o["id"]]["words"] if o["id"] in smp else o["pages_est"] * WPP.get(o["kclass"], pooled)
pr("== A. Size calibration (MEASURED on %d sampled items with one metadata call each; all other items EXTRAPOLATED from page counts) ==" % len(rows))
pr("pooled raw OCR words per page: %.0f ; by keyword class: %s" % (pooled, ", ".join("%s %.0f" % (k, v) for k, v in sorted(WPP.items()))))
bw = [v["bpw"] for v in smp.values() if v["feats"]["words"] >= 800]
pr("bytes of OCR text per Telugu word (middle 48 KB of each sampled file, n=%d): median %.1f, IQR %.1f-%.1f" % (len(bw), statistics.median(bw), sorted(bw)[len(bw) // 4], sorted(bw)[3 * len(bw) // 4]))
f10 = json.load(open(d + "/full10.json"))
pr("whole-file recheck on 10 items: pooled %.1f bytes/word (median %.1f, range %.1f-%.1f); counting only words of 2+ characters: %.1f" % (
    sum(x["bytes"] for x in f10) / sum(x["te_words"] for x in f10), statistics.median(x["bytes_per_word"] for x in f10), min(x["bytes_per_word"] for x in f10), max(x["bytes_per_word"] for x in f10),
    sum(x["bytes"] for x in f10) / sum(x["te_words_len2"] for x in f10)))
pr("pages: DLI 'totalpages' field known for %d of %d items (median %d); missing ones given the median" % (len(pp), len(I), medp))
# ---------- genre calibration ----------
lab = dict(l.strip().split("\t") for l in open(d + "/labels/genre_labels.tsv", encoding="utf8") if l.strip())
G = ["prose", "mixed", "verse", "drama", "translation", "reference"]
PRED = {"prose": "prose", "prose2": "prose", "charitra": "prose", "verse": "verse", "drama": "drama", "transl-role": "translation", "transl-title": "translation", "reference": "reference", "unclassified": "prose", "latin-title": "drama", "periodical": "periodical"}
gs = []
for i, t in S.items():
    if "genre" not in t: continue
    l = lab.get(i.split(".")[-1])
    if not l or l == "unusable": continue
    gs.append((i, byid[i]["kclass"], l, byid[i]["words"]))
KC = sorted({k for _, k, _, _ in gs})
CM = {k: collections.Counter() for k in KC}; CMW = {k: collections.Counter() for k in KC}
for i, k, l, w in gs: CM[k][l] += 1; CMW[k][l] += w
pr("\n== B. Genre: keyword class vs. judgement from the item's own OCR text (HAND-LABELLED sample, n=%d usable of %d drawn; items = rows) ==" % (len(gs), sum(1 for t in S.values() if "genre" in t)))
pr("%-13s %4s " % ("keyword class", "n") + " ".join("%11s" % g for g in G) + "   -> assigned genre")
for k in KC: pr("%-13s %4d " % (k, sum(CM[k].values())) + " ".join("%11d" % CM[k][g] for g in G) + "   -> " + PRED[k])
hit = sum(1 for _, k, l, _ in gs if PRED[k] == l); hit2 = sum(1 for _, k, l, _ in gs if PRED[k] == l or (PRED[k] == "prose" and l == "mixed"))
hc = [(k, l) for _, k, l, _ in gs if k != "unclassified" and k != "latin-title"]
pr("accuracy of assigned genre, all sampled items: %d/%d = %.0f%% (counting mixed as prose: %.0f%%)" % (hit, len(gs), 100 * hit / len(gs), 100 * hit2 / len(gs)))
pr("accuracy where a keyword fired (excluding 'unclassified' and Latin titles): %d/%d = %.0f%%" % (sum(1 for k, l in hc if PRED[k] == l), len(hc), 100 * sum(1 for k, l in hc if PRED[k] == l) / len(hc)))
pp_ = [(k, l) for _, k, l, _ in gs if PRED[k] == "prose"]
pr("precision of 'prose' assignment: %d/%d = %.0f%% ; recall of true prose: %d/%d" % (sum(1 for k, l in pp_ if l == "prose"), len(pp_), 100 * sum(1 for k, l in pp_ if l == "prose") / len(pp_),
   sum(1 for _, k, l, _ in gs if l == "prose" and PRED[k] == "prose"), sum(1 for _, k, l, _ in gs if l == "prose")))
# calibrated shares (word-weighted and count-weighted averaged, with light smoothing)
SH = {}
for k in KC:
    n = sum(CM[k].values()); w = sum(CMW[k].values())
    SH[k] = {g: 0.5 * (CM[k][g] + 0.2) / (n + 0.2 * len(G)) + 0.5 * (CMW[k][g] + 0.2 * w / max(n, 1)) / (w + 0.2 * len(G) * w / max(n, 1)) for g in G}
SH["periodical"] = {g: 0 for g in G}
pr("calibrated share of words that is truly original Telugu prose, by keyword class: " + ", ".join("%s %.0f%%" % (k, 100 * SH[k]["prose"]) for k in KC))
for o in I:
    o["genre"] = PRED.get(o["kclass"], "prose") + ("?" if o["kclass"] in ("unclassified", "latin-title") else "")
    o["gshare"] = SH.get(o["kclass"], SH["unclassified"])
# ---------- hand-check precision ----------
pr("\n== C. Hand check of PD status (60 items drawn at random BEFORE the last rule fixes; judged from archive.org metadata + first pages of OCR text) ==")
for l in open(d + "/labels/pd_check_summary.txt", encoding="utf8"): pr(l.rstrip())
PREC = {"PD-confident": (0.90, 0.96, 0.99), "PD-probable": (0.75, 0.86, 0.93)}
# ---------- status tables ----------
pr("\n== D. All 18,221 DLI Telugu items by status and print era (items) ==")
ST = ["PD-confident", "PD-probable", "in-copyright", "unknown-author", "no-creator"]
T = collections.defaultdict(collections.Counter)
for o in I: T[o["status"]][o["era"]] += 1
pr("%-15s " % "status" + " ".join("%9s" % b for b in BANDS) + "     total")
for s in ST: pr("%-15s " % s + " ".join("%9d" % T[s][b] for b in BANDS) + " %9d" % sum(T[s].values()))
pr("basis of status:")
for (s, b), n in sorted(collections.Counter((o["status"], o["basis"]) for o in I).items(), key=lambda kv: (ST.index(kv[0][0]), -kv[1])): pr("   %-15s %5d  %s" % (s, n, b or "-"))
na = len({tuple(r["pids"][:1]) for o in I if o["status"].startswith("PD") for r in o["people"] if r["pids"]})
pr("distinct matched authors/editors behind PD items: %d ; author table: %d people (%d with death year, %d died <=1965)" % (na, len(P), sum(1 for v in P.values() if v["dy"]), sum(1 for v in P.values() if v["dy"] and v["dy"] <= 1965)))
PD = [o for o in I if o["status"].startswith("PD")]
pr("\n== E. PD items: status x assigned genre x era  (items / pages / million raw OCR words; words EXTRAPOLATED = pages x words-per-page) ==")
GG = ["prose", "prose?", "verse", "drama", "drama?", "translation", "reference", "periodical"]
for s in ("PD-confident", "PD-probable"):
    pr(s); pr("  %-12s " % "genre" + " ".join("%17s" % b for b in BANDS) + "              total")
    for g in GG:
        cells = []
        for b in BANDS + [None]:
            v = [o for o in PD if o["status"] == s and o["genre"] == g and (b is None or o["era"] == b)]
            cells.append("%4d/%6d/%5s" % (len(v), sum(o["pages_est"] for o in v), M(sum(o["words"] for o in v))))
        pr("  %-12s " % g + " ".join(cells))
    v = [o for o in PD if o["status"] == s]
    pr("  %-12s " % "all" + " ".join("%4d/%6d/%5s" % (len(x), sum(o["pages_est"] for o in x), M(sum(o["words"] for o in x))) for x in [[o for o in v if o["era"] == b] for b in BANDS] + [v]))
pr("  ('prose?' = no title keyword: calibrated %.0f%% prose, %.0f%% verse, %.0f%% drama, %.0f%% translation/Sanskrit, %.0f%% mixed)" % tuple(100 * SH["unclassified"][g] for g in ("prose", "verse", "drama", "translation", "mixed")))
pr("\nPD items (both classes), CALIBRATED true-genre split of raw words by era (million words; periodicals excluded):")
pr("  %-12s " % "true genre" + " ".join("%9s" % b for b in BANDS) + "     total")
for g in G:
    pr("  %-12s " % g + " ".join("%9s" % M(sum(o["words"] * o["gshare"][g] for o in PD if o["era"] == b)) for b in BANDS) + " %9s" % M(sum(o["words"] * o["gshare"][g] for o in PD)))
pr("  %-12s " % "periodical" + " ".join("%9s" % M(sum(o["words"] for o in PD if o["era"] == b and o["kclass"] == "periodical")) for b in BANDS) + " %9s" % M(sum(o["words"] for o in PD if o["kclass"] == "periodical")))
# ---------- duplicates / WS ----------
pr("\n== F. Duplicates and Wikisource overlap ==")
pr("all items: %d in duplicate groups (same normalised title + first author); %d are surplus copies (%d with page count within 15%% of another copy, %d differing = other edition or partial volume)" % (
    sum(1 for o in I if o.get("dup_group")), sum(1 for o in I if o.get("dup_role", "").startswith("dup")), sum(1 for o in I if o.get("dup_role") == "duplicate-same-size"), sum(1 for o in I if o.get("dup_role") == "duplicate-different-size")))
# PD-aware dedup: keep the largest PD member per group
grp = collections.defaultdict(list)
for o in PD:
    if o.get("dup_group") and o["kclass"] != "periodical": grp[o["dup_group"]].append(o)
for o in PD: o["pd_dup"] = ""
for g, v in grp.items():
    v.sort(key=lambda o: (-o["pages_est"], o["id"]))
    for i, o in enumerate(v[1:], 1):
        near = any(abs(a["pages_est"] - o["pages_est"]) <= 0.15 * a["pages_est"] for a in v[:i]); o["pd_dup"] = "same-size" if near else "diff-size"
PDb = [o for o in PD if o["kclass"] != "periodical"]
pr("PD items excl. periodicals: %d items, %s M words; surplus duplicate copies among them: %d items / %s M words (same-size %d / %s M; different-size %d / %s M)" % (
    len(PDb), M(sum(o["words"] for o in PDb)), sum(1 for o in PDb if o["pd_dup"]), M(sum(o["words"] for o in PDb if o["pd_dup"])),
    sum(1 for o in PDb if o["pd_dup"] == "same-size"), M(sum(o["words"] for o in PDb if o["pd_dup"] == "same-size")), sum(1 for o in PDb if o["pd_dup"] == "diff-size"), M(sum(o["words"] for o in PDb if o["pd_dup"] == "diff-size"))))
c = collections.Counter((o["ws_flag"], o.get("ws_how", "")) for o in I if o["ws_flag"])
pr("DLI items that match a Wikisource Index (all statuses): %d  [by DLI id in file name %d, title+author %d, long title only %d]" % (sum(c.values()), sum(n for (f, h), n in c.items() if h == "dli-id"), sum(n for (f, h), n in c.items() if h == "title+author"), sum(n for (f, h), n in c.items() if h == "title-only")))
for fl in ("proofread", "partly-proofread", "index-not-proofread"):
    v = [o for o in PDb if o["ws_flag"] == fl and not o["pd_dup"]]
    pr("   PD (deduplicated) & Wikisource '%s': %d items, %s M raw words" % (fl, len(v), M(sum(o["words"] for o in v))))
# ---------- latent pool ----------
pp_era = collections.defaultdict(lambda: [0, 0])
for o in I:
    for r in o["people"]:
        if r["state"] in ("pd", "copy") and r["method"] in ("exact", "spelling-variant", "exact-reordered") and r["dy"] and r["dy"] > 1700: pp_era[o["era"]][r["state"] == "pd"] += 1
PPD = {b: (v[1] / sum(v)) for b, v in pp_era.items()}
pr("\n== G. INFERENCE: how much of the unmatched material is likely PD ==")
pr("share of matched people (death year known, died after 1700) who died <=1965, by print era of the item: " + ", ".join("%s %.0f%% (n=%d)" % (b, 100 * PPD[b], sum(pp_era[b])) for b in BANDS if b in PPD))
UN = [o for o in I if o["status"] == "unknown-author" and o["kclass"] != "periodical"]
for o in I: o["p_pd"] = ""
for o in UN:
    n = sum(1 for r in o["people"] if r["state"] not in ("pd", "pd-age", "org")); o["p_pd"] = round(PPD.get(o["era"], 0.4) ** max(1, n), 3)
pr("unknown-author items excl. periodicals: %d items, %s M raw words; expected PD (per-person share ^ number of unresolved people): %.0f items, %s M words" % (len(UN), M(sum(o["words"] for o in UN)), sum(o["p_pd"] for o in UN), M(sum(o["words"] * o["p_pd"] for o in UN))))
pr("  %-10s %7s %9s %12s %14s %16s" % ("era", "items", "M words", "exp.PD items", "exp.PD M words", "exp.PD prose M"))
for b in BANDS:
    v = [o for o in UN if o["era"] == b]
    pr("  %-10s %7d %9s %12.0f %14s %16s" % (b, len(v), M(sum(o["words"] for o in v)), sum(o["p_pd"] for o in v), M(sum(o["words"] * o["p_pd"] for o in v)), M(sum(o["words"] * o["p_pd"] * o["gshare"]["prose"] for o in v))))
# ---------- no creator ----------
NC = [o for o in I if o["status"] == "no-creator" and o["year"] and o["year"] <= 1965]
pr("\n== H. Items with no personal creator, dated <=1965: %d items, %d pages, %s M raw words (of all %d no-creator items) ==" % (len(NC), sum(o["pages_est"] for o in NC), M(sum(o["words"] for o in NC)), sum(1 for o in I if o["status"] == "no-creator")))
for l in open(d + "/labels/nocreator_summary.txt", encoding="utf8"): pr(l.rstrip())
# ---------- Wikisource unproofread ----------
W = []; hdr = None
for l in open(wsf, encoding="utf8"):
    f = l.rstrip("\n").split("\t")
    if hdr is None: hdr = f; continue
    W.append(dict(zip(hdr, f)))
for w in W:
    w["words"] = int(w["q1_ocr_words"]); w["pages"] = int(w["q1_pages"]); k = w["keyword_class"]; w["gs"] = SH.get(k, SH["unclassified"]); w["st"] = w["author_pd_status"].split(" ")[0]
pr("\n== I. Wikisource scan pages not yet proofread (quality 1), MEASURED from the dump: %d Index files, %d pages, %s M raw OCR words ==" % (len(W), sum(w["pages"] for w in W), M(sum(w["words"] for w in W))))
pr("  %-16s " % "author status" + " ".join("%15s" % b for b in BANDS) + "           total   (index files / pages / M words)")
for s in ["PD-confident", "PD-probable", "in-copyright", "unknown-author", "no-author", "no-author(<=1965)"]:
    pr("  %-16s " % s[:16] + " ".join("%3d/%6d/%4s" % (len(v), sum(w["pages"] for w in v), M(sum(w["words"] for w in v))) for v in [[w for w in W if w["st"] == s and (b is None or w["era"] == b)] for b in BANDS + [None]]))
pr("  by keyword class (index files / pages / M words): " + "; ".join("%s %d/%d/%s" % (k, len(v), sum(w["pages"] for w in v), M(sum(w["words"] for w in v))) for k, v in sorted(((k, [w for w in W if w["keyword_class"] == k]) for k in {w["keyword_class"] for w in W}), key=lambda kv: -sum(w["words"] for w in kv[1]))))
ws_prose = sum(w["words"] * w["gs"]["prose"] for w in W); ws_mixed = sum(w["words"] * w["gs"]["mixed"] for w in W); ws_verse = sum(w["words"] * (w["gs"]["verse"] + w["gs"]["drama"]) for w in W)
ws_ret = sum(w["words"] * w["gs"]["prose"] * RET[w["era"]] for w in W)
pr("  calibrated split of the %s M words: prose %s, mixed %s, verse+drama %s, translation/Sanskrit/reference %s" % (M(sum(w["words"] for w in W)), M(ws_prose), M(ws_mixed), M(ws_verse), M(sum(w["words"] * (w["gs"]["translation"] + w["gs"]["reference"]) for w in W))))
wsdl = {w["dli_id_in_filename"] for w in W if w["dli_id_in_filename"]}
pr("  of these Index files, %d carry a DLI identifier in the file name; DLI-list items matched to a not-yet-proofread Index: %d" % (len(wsdl), sum(1 for o in I if o["ws_flag"] in ("index-not-proofread", "partly-proofread"))))
# ---------- bottom line ----------
pr("\n== J. BOTTOM LINE: yield after each successive cut (million words) ==")
def chain(items, prec, dup_mode, wpp_f, prose_f):
    v = [o for o in items if o["kclass"] != "periodical"]
    raw = sum(o["words"] * wpp_f for o in v)
    v1 = [(o, prec[o["status"]]) for o in v]
    after_prec = sum(o["words"] * wpp_f * p for o, p in v1)
    keep = [(o, p) for o, p in v1 if not (o["pd_dup"] if dup_mode == "all" else o["pd_dup"] == "same-size")]
    after_dup = sum(o["words"] * wpp_f * p for o, p in keep)
    keep2 = [(o, p) for o, p in keep if not o["ws_flag"]]
    after_ws = sum(o["words"] * wpp_f * p for o, p in keep2)
    g = lambda gg, ret=False: sum(o["words"] * wpp_f * p * sum(o["gshare"][x] for x in gg) * (RET[o["era"]] if ret else 1) * prose_f for o, p in keep2)
    return dict(raw=raw, prec=after_prec, dup=after_dup, ws=after_ws, prose=g(["prose"]), prosemixed=g(["prose", "mixed"]), verse=g(["verse"]) / prose_f, drama=g(["drama"]) / prose_f, transl=g(["translation", "reference"]) / prose_f,
                prose_ret=g(["prose"], True), prosemixed_ret=g(["prose", "mixed"], True), verse_ret=g(["verse"], True) / prose_f, drama_ret=g(["drama"], True) / prose_f,
                prose_ret_pre66=sum(o["words"] * wpp_f * p * o["gshare"]["prose"] * RET[o["era"]] * prose_f for o, p in keep2 if o["era"] != "post-1965"))
lo = chain([o for o in PD if o["status"] == "PD-confident"], {k: v[0] for k, v in PREC.items()}, "all", 0.85, 0.85)
ce = chain(PD, {k: v[1] for k, v in PREC.items()}, "all", 1.0, 1.0)
hi = chain(PD, {k: v[2] for k, v in PREC.items()}, "same", 1.15, 1.12)
rowsB = [("1 raw pool, items marked PD (excl. periodicals)", "raw"), ("2 x precision of the PD marking (hand check)", "prec"), ("3 minus duplicate scans/editions", "dup"), ("4 minus works with a Wikisource Index (proofread or not)", "ws"),
         ("5a original Telugu prose only", "prose"), ("5b prose + mixed (prose with verse/Sanskrit quotations)", "prosemixed"), ("6a prose x OCR-agreement retention", "prose_ret"), ("6b prose+mixed x retention", "prosemixed_ret"),
         ("   (6a without post-1965 reprints)", "prose_ret_pre66"), ("-- for reference: verse after step 4", "verse"), ("-- verse x retention (optimistic: verse OCRs badly)", "verse_ret"), ("-- drama after step 4", "drama"), ("-- translation/Sanskrit/reference after step 4 (excluded)", "transl")]
pr("DLI scans identified as PD on this list:"); pr("  %-62s %8s %8s %8s" % ("step", "low", "central", "high"))
for nm, k in rowsB: pr("  %-62s %8s %8s %8s" % (nm, M(lo[k]), M(ce[k]), M(hi[k])))
pr("  low = PD-confident only, precision 0.90, all same-title copies dropped, words/page -15%, prose share -15%;")
pr("  central = confident (0.96) + probable (0.86); high = precisions 0.99/0.93, only same-size copies dropped, words/page +15%, prose share +12%.")
pr("  retention used: 0.67 for print before 1950 and undated, 0.77 for 1950-65 and for post-1965 reprints (assumed, not measured for reprints).")
un_prose = sum(o["words"] * o["p_pd"] * o["gshare"]["prose"] for o in UN if not o.get("dup_role", "").startswith("dup") and not o["ws_flag"])
un_prose_ret = sum(o["words"] * o["p_pd"] * o["gshare"]["prose"] * RET[o["era"]] for o in UN if not o.get("dup_role", "").startswith("dup") and not o["ws_flag"])
un_prose_ret66 = sum(o["words"] * o["p_pd"] * o["gshare"]["prose"] * RET[o["era"]] for o in UN if not o.get("dup_role", "").startswith("dup") and not o["ws_flag"] and o["era"] not in ("post-1965",))
un_verse_ret = sum(o["words"] * o["p_pd"] * o["gshare"]["verse"] * RET[o["era"]] for o in UN if not o.get("dup_role", "").startswith("dup") and not o["ws_flag"])
pr("Additional pools (not in the table above):")
pr("  Wikisource unproofread pages (measured %s M raw): calibrated prose %s M -> x retention %s M (low %s / high %s; genre split is the uncertainty)" % (M(sum(w["words"] for w in W)), M(ws_prose), M(ws_ret), M(ws_ret * 0.7), M(ws_ret * 1.3)))
pr("  Unknown-author DLI items, INFERRED PD share, deduplicated, not on Wikisource: prose %s M raw -> x retention %s M (of which pre-1966 print %s M); verse x retention %s M." % (M(un_prose), M(un_prose_ret), M(un_prose_ret66), M(un_verse_ret)))
pr("     These cannot be used until each author's death year is established; treat as upside, range roughly x0.6 to x1.3.")
json.dump(dict(lo=lo, ce=ce, hi=hi, ws_prose=ws_prose, ws_ret=ws_ret, un_prose=un_prose, un_prose_ret=un_prose_ret, un_prose_ret66=un_prose_ret66, un_verse_ret=un_verse_ret, WPP=WPP, SH=SH, PPD=PPD), open(d + "/bottomline.json", "w"), indent=1)
# ---------- deliverable TSV ----------
with open(R + "/dli_items_status.tsv", "w", encoding="utf8") as f:
    f.write("\t".join(["identifier", "title", "creator", "year", "era", "matched_people(role|matched name|death year|method)", "status", "status_basis", "match_confidence", "keyword_class", "genre_assigned", "calibrated_prose_share",
                       "pages", "est_raw_words", "words_measured", "duplicate_group", "duplicate_role", "on_wikisource", "wikisource_index", "wikisource_proofread_share", "expected_pd_probability_if_unknown", "dli_rights_field", "publisher"]) + "\n")
    for o in I:
        ppl = "; ".join("%s|%s|%s|%s|%s" % (r["name"], r["role"], (P[r["pids"][0]]["names"][0] if r["pids"] and r["pids"][0] in P else (r["pids"][0][2:] if r["pids"] else "")), r["dy"] if r["dy"] else ("b.%s" % r["by"] if r.get("by") else ("first-print %s" % r["early"] if r.get("early") else "")), r["method"] or r["state"]) for r in o["people"])
        confs = [r["conf"] for r in o["people"] if r["state"] != "org"]
        conf = "" if not confs else "high" if all(c == "high" for c in confs) else "none" if all(not c for c in confs) else "low" if any(c in ("low", "") for c in confs) else "medium"
        cr = o["creator"]; cr = "; ".join(cr) if isinstance(cr, list) else (cr or "")
        dupr = o.get("pd_dup") and ("surplus-" + o["pd_dup"]) or o.get("dup_role", "")
        f.write("\t".join(str(x).replace("\t", " ").replace("\n", " ") for x in [o["id"], o["title"], cr, o["year_raw"] if o.get("year_raw") else "", o["era"], ppl, o["status"], o["basis"], conf, o["kclass"], o["genre"], "%.2f" % o["gshare"]["prose"],
                 o["pages"] or "", round(o["words"]), "yes" if o["id"] in smp else "", o.get("dup_group", ""), dupr, o["ws_flag"], o.get("ws_index", ""), o.get("ws_proofread_share", ""), o["p_pd"], o["dli_rights"], o["publisher"]]) + "\n")
# genre sample sheet
with open(R + "/handcheck_genre_sample.tsv", "w", encoding="utf8") as f:
    f.write("identifier\ttitle\tcreator\tyear\tkeyword_class\tassigned_genre\thand_label_from_ocr_text\tmedian_words_per_line\tshort_line_share\tdanda_per_1000_words\tmetre_marker_lines_pct\tspeaker_lines_pct\tsanskrit_ending_share\ttelugu_char_share\tbytes_per_word\tocr_txt_bytes\tpages\n")
    for i, t in S.items():
        if "genre" not in t or i not in smp: continue
        o = byid[i]; ft = smp[i]["feats"]
        f.write("\t".join(str(x) for x in [i, o["title"], o["creator"], o["year_raw"], o["kclass"], PRED[o["kclass"]], lab.get(i.split(".")[-1], ""), ft["med_wpl"], ft["short"], ft["danda"], ft["metre"], ft["speaker"], ft["skt"], ft["te_share"], ft["bytes_per_word"], smp[i]["size"], o["pages"] or ""]) + "\n")
open(R + "/summary_tables.txt", "w", encoding="utf8").write("\n".join(out) + "\n")
