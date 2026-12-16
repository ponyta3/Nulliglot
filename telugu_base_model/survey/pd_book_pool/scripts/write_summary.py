"""Write summary.txt (narrative + tables) and the PD prose candidate list. Usage: write_summary.py datadir resultsdir"""
import json, sys, csv
d, R = sys.argv[1:3]
B = json.load(open(d + "/bottomline.json")); lo, ce, hi = B["lo"], B["ce"], B["hi"]
m = lambda x: "%.1f" % (x / 1e6)
rows = list(csv.DictReader(open(R + "/dli_items_status.tsv", encoding="utf8"), delimiter="\t", quoting=csv.QUOTE_NONE))
nc = [r for r in rows if r["status"] == "no-creator" and r["year"] and int(r["year"]) <= 1965 and int(r["year"]) != 1905]
ncw = sum(int(r["est_raw_words"]) for r in nc)
cand = [r for r in rows if r["status"].startswith("PD") and r["keyword_class"] != "periodical" and not r["duplicate_role"].startswith("surplus") and not r["on_wikisource"] and r["genre_assigned"] in ("prose", "prose?")]
cand.sort(key=lambda r: (r["status"], -float(r["calibrated_prose_share"]), -int(r["est_raw_words"])))
with open(R + "/pd_prose_candidates.tsv", "w", encoding="utf8") as f:
    cols = ["identifier", "title", "creator", "year", "era", "status", "match_confidence", "matched_people(role|matched name|death year|method)", "keyword_class", "calibrated_prose_share", "pages", "est_raw_words"]
    f.write("\t".join(cols) + "\n")
    for r in cand: f.write("\t".join(r[c] for c in cols) + "\n")
cw = sum(int(r["est_raw_words"]) for r in cand)
T = f"""TELUGU PUBLIC-DOMAIN SCAN POOL (Digital Library of India on archive.org + Telugu Wikisource) - SIZING, 2026-11-29
====================================================================================================================
Rule applied: public domain in India in 2026 = every named author/editor/translator/commentator died in or before 1965,
or an anonymous/organisational/government work published in or before 1965.

BOTTOM LINE (million words; low / central / high)
-------------------------------------------------
Original Telugu prose that survives the two-OCR agreement filter:
  a) DLI scans whose named people are all matched and died <=1965 (this candidate list)   {m(lo['prose_ret'])} / {m(ce['prose_ret'])} / {m(hi['prose_ret'])}
     - same, leaving out post-1965 reprints of PD authors (possible new editorial matter)   {m(lo['prose_ret_pre66'])} / {m(ce['prose_ret_pre66'])} / {m(hi['prose_ret_pre66'])}
     - same as (a) but prose + mixed (prose carrying verse or Sanskrit quotations)         {m(lo['prosemixed_ret'])} / {m(ce['prosemixed_ret'])} / {m(hi['prosemixed_ret'])}
  b) Wikisource scan pages not yet proofread (9.0 M raw words measured)                     {m(B['ws_ret']*0.7)} / {m(B['ws_ret'])} / {m(B['ws_ret']*1.3)}
  c) DLI items with no creator, dated <=1965 ({len(nc)} items, {m(ncw)} M raw words; 40 hand-checked:
     62% usable without an author check, but only 8-18% is original Telugu prose)           0.8 / 1.5 / 2.5   (rough)
  REALISTIC ADDITION FROM THIS ROUTE NOW (a + b + c):                                       about {m(lo['prose_ret'] + B['ws_ret']*0.7 + 0.8e6)} / {m(ce['prose_ret'] + B['ws_ret'] + 1.5e6)} / {m(hi['prose_ret'] + B['ws_ret']*1.3 + 2.5e6)}
  d) UPSIDE, NOT YET USABLE: DLI items whose authors are not in Wikidata/Wikisource
     ({m(B['un_prose'])} M raw prose words expected to be PD, inferred from print era)             {m(B['un_prose_ret']*0.6)} / {m(B['un_prose_ret'])} / {m(B['un_prose_ret']*1.3)}
     Needs a death year for each of roughly 7,000 distinct names (5,200 of them with a single book).
If verse were included: PD verse left after the same cuts is {m(lo['verse'])} / {m(ce['verse'])} / {m(hi['verse'])} M raw words; with the prose
retention rates that would be at most {m(lo['verse_ret'])} / {m(ce['verse_ret'])} / {m(hi['verse_ret'])} M, and realistically well under that because verse OCR agrees
less often (not measured here; perhaps 3-6 M). Drama: {m(ce['drama'])} M raw (central) before retention.
Excluded throughout: translations into Telugu, Sanskrit in Telugu script, dictionaries/grammars ({m(ce['transl'])} M raw, central),
and periodical issues (editor's death does not clear the contributors).

Main uncertainty at each step
  1 raw pool        words = pages x measured words/page (271 items measured, rest extrapolated); DLI page counts include blanks/plates. +-15%.
  2 PD precision    27-29 checked items per class, so +-10 points; Wikidata death years are occasionally wrong; unnamed editors of
                    reprints and posthumous first publication are not detectable from metadata.
  3 duplicates      same normalised title + first author; different-size copies may be other volumes (kept in 'high').
  4 Wikisource      title/author matching (720 items); a few unrelated works with the same title may be removed wrongly.
  5 genre           the weakest step: title keywords give the right genre for only 60-65% of items; totals use the calibrated shares
                    from 182 hand-labelled OCR samples, so the prose total carries roughly +-15%, more for small cells.
  6 retention       0.67 / 0.77 taken from the earlier measurement; applied unchanged to reprints and undated items.

Candidate list: pd_prose_candidates.tsv = {len(cand)} PD items assigned to prose (keyword or no keyword), deduplicated, not on Wikisource,
{m(cw)} M raw words before the genre calibration. All 18,221 items with every field: dli_items_status.tsv.

Method in brief
  - Author table: 44,072 people from Wikidata (Telugu labels + all Telugu aliases; te.wikipedia / te.wikisource sitelinks, Telugu
    as native/spoken/writing language, Indian writers with Telugu labels) plus 1,197 te.wikisource author pages; 13,069 have a
    death year, 3,948 died <=1965. A small manual table (classical authors, joint poets, a few corrections) overrides it.
  - Creator strings split into people with roles; names normalised (honorifics, nasal/anusvara, vowel length, aspiration,
    gemination, endings, surname order); matching exact -> spelling variant -> one-edit fuzzy. Initials-only matches are not used.
  - Status: PD-confident = all people matched exactly with death <=1965; PD-probable = variant/fuzzy/manual match, born <=1865,
    or published <=1900; in-copyright = any person died after 1965 (or born 1906+ with no death year); else unknown-author.
  - Year 1905 is a DLI placeholder (201 items against ~25 in neighbouring years) and dli.ministry.* dates are unreliable; both ignored.
  - Sizes: totalpages from the DLI description field (one bulk scrape call per 5,000 items); OCR text size from one metadata
    call for each of 280 sampled items only.

"""
open(R + "/summary.txt", "w", encoding="utf8").write(T + "TABLES\n======\n" + open(R + "/summary_tables.txt", encoding="utf8").read())
print(T)
