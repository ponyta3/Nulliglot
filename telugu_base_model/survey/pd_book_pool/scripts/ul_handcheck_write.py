"""Write the hand-check table: sample drawn by ul_handcheck_draw.py (before the last two rule fixes) + verdicts entered here by hand
after reading the Wikidata entries (label, description, occupations, birth/death years) of the matched people.
Usage: ul_handcheck_write.py workdir surveydir"""
import json, sys, csv, collections
W, S = sys.argv[1:3]
R = json.load(open(W + "/ul_handcheck_raw.json", encoding="utf8"))
now = {r["identifier"]: r for r in csv.DictReader(open(S + "/pd_book_pool/ul_items_status.tsv", encoding="utf8"), delimiter="\t")}
V = {  # identifier: (verdict, note)
 "vyasavalivol201venksher": ("correct", "Rayasam Venkata Sivudu 1870-1953, Telugu writer; printed 1925 in his lifetime"),
 "lankadahananatak00srinsher": ("correct", "Kolachalam Srinivasa Rao 1854-1919, playwright; printed 1924, five years after his death"),
 "andhranatakamila00ramasher": ("correct", "Dharmavaram Ramakrishnamacharyulu 1853-1912, playwright (Wikidata also carries a second death value 1930); printed 1906"),
 "kusalavanatakamu00srinsher": ("correct", "Kolachalam Srinivasa Rao 1854-1919, playwright; printed 1920"),
 "sriramavanavasan00shessher": ("correct", "Janamanchi Seshadri Sarma 1882-1950, poet and writer; printed 1925"),
 "harischandramaha00virasher": ("cannot tell", "no person matched ('Virasvami'); rests on the print year 1898 of the British Library / SVK record only"),
 "niticandrikasand00viresher": ("correct", "Kandukuri Viresalingam 1848-1919; Sandhi is his work"),
 "vemanapadyamulu00vemasher": ("correct", "Vemana, 17th-18th century"),
 "amma025797mbp": ("cannot tell", "Maxim Gorky 1868-1936 is the right person, but the Telugu translator is not named (rule fault, fixed afterwards)"),
 "10615janmaadyadh034155mbp": ("cannot tell", "no person matched; print year 1892 only"),
 "10601shriigaurii034142mbp": ("cannot tell", "no person matched; print year 1895 only"),
 "andhrulacaritram01verasher": ("correct", "Chilukuri Veerabhadra Rao 1872-1939, historian; printed 1910"),
 "apavadatarangini00ramasher": ("correct", "Kocherlakota Ramachandra Venkata Krishna Rao 1871-1919; printed 1911"),
 "prabandaratnaval022263mbp": ("correct", "Veturi Prabhakara Sastri 1888-1950; reprint of 2000"),
 "gurunaatheishvar036469mbp": ("correct", "Doma Venkataswamy Gupta 1899-1962, writer; distinctive name"),
 "panchatantramu022054mbp": ("wrong", "'Narayanakavi' matched to Narayana Bhattathiri / Narayana Pandita (mathematicians): single-name variant match (rule fault, fixed afterwards)"),
 "10294janmabhuumi033849mbp": ("correct", "Kopalle Hanumantha Rao 1880-1922 (death year from the Wikisource author page; the Wikidata entry has birth 1888 and no death year); printed 1912"),
 "balanandabommlaa018390mbp": ("wrong", "Charles Dickens 1812-1870 is the right person, but this is a children's adaptation of 2000 with an unnamed Telugu adapter (rule fault, fixed afterwards)"),
 "SriVijayendraVijayamu": ("correct", "Adipudi Somanatha Rao 1867-1941; printed 1911"),
 "SriBramanandhamu": ("correct", "Sripada Krishnamurti Sastri 1866-1960; printed 1941"),
 "MandhapaalaCharithramu": ("cannot tell", "Chennapragada Bhanumurti, born 1863, no death year recorded (age inference only); printed 1907"),
 "10032shriibhaara033597mbp": ("cannot tell", "no person matched; print year 1896 only"),
 "vanavasi00narasher": ("correct", "Kuchi Narasimham 1866-1940; printed 1918"),
 "geetanjali019826mbp": ("correct", "Adipudi Somanatha Rao 1867-1941, translator of Gitanjali (Tagore d. 1941); printed 1913"),
 "shatavadhanasara022969mbp": ("correct", "Tirupati Venkata Kavulu (d. 1920 and 1950, manual table); printed 1908"),
 "vismruthayatriku026131mbp": ("cannot tell", "Rahul Sankrityayan 1893-1963 is the right person, but the Telugu translator is not named (rule fault, fixed afterwards)"),
 "tatvaprabodhamug024287mbp": ("correct", "Umar Alisha 1885-1945"),
 "padmini00lakssher": ("correct", "Panuganti Lakshmi Narasimha Rao 1865-1940; printed 1929"),
 "10568mangalagiri034110mbp": ("correct", "Malladi Achyutarama Sastri 1872-1943; printed 1913"),
 "13166shriirangas036065mbp": ("cannot tell", "'Narayana Dasu' matched to Adibhatla Narayana Dasu 1864-1945 through a two-word alias; a common name, authorship of this sataka not confirmed"),
}
rows = []
for o in R["sample"]:
    ppl = []
    for r in o["people"]:
        for p in r["pids"][:2]:
            t = R["table"][p]; w = R["wd"].get(p, {})
            ppl.append("%s -> %s %s (table: b %s d %s; Wikidata: %s, b %s d %s, %s) [%s]" % (r["name"], p, (t["names"] or [""])[0], t["by"], t["dy"], w.get("en"), w.get("born"), w.get("died"), "/".join(x for x in (w.get("occ") or []) if x)[:60], r["method"]))
        if not r["pids"]: ppl.append("%s -> no match" % r["name"])
    v, note = V[o["id"]]; n = now[o["id"]]
    rows.append([o["id"], o["group"], o["title"], o["creator"] if isinstance(o["creator"], str) else " / ".join(o["creator"] or []), o["year_raw"] or "", o["status"], o["conf"], "printed before 1900" if "printed before" in o["basis"] else "name match",
                 "; ".join(ppl), v, note, n["status"], n["match_confidence"], n["decision"], n["reason"]])
with open(S + "/pd_book_pool/ul_handcheck.tsv", "w", encoding="utf8") as f:
    f.write("\t".join(["identifier", "sample_group", "title", "creator", "year", "status_when_drawn", "confidence_when_drawn", "basis", "matched_people_and_lookup", "verdict", "note", "status_final", "confidence_final", "decision_final", "reason_final"]) + "\n")
    for r in rows: f.write("\t".join(str(x).replace("\t", " ") for x in r) + "\n")
C = collections.Counter((r[1], r[5], r[9]) for r in rows)
for k in sorted(C): print(k, C[k])
print("still PD-status after the fixes:", collections.Counter((r[9], r[11]) for r in rows))
