"""Step 5: validated + proofread pages per print era (Index-page year) = aligned training lines that could be cut.
Usage: step5_training_data.py <index_survey.tsv> [<hf_train_sources.json>]"""
import sys, collections, json, re
rows = [l.rstrip("\n").split("\t") for l in open(sys.argv[1], encoding="utf8")][1:]
era = lambda y: "year unknown" if not y else "before 1900" if y < 1900 else "1900-1929" if y < 1930 else f"{y//10*10}s" if y < 1970 else "1970-1989" if y < 1990 else "1990 on"
T = collections.defaultdict(collections.Counter)
for r in rows:
    y, q1, q3, q4 = int(r[1]), int(r[8]), int(r[10]), int(r[11]); k = era(y)
    T[k]["indexes"] += 1; T[k]["with"] += (q3 + q4) > 0; T[k]["q4"] += q4; T[k]["q3"] += q3; T[k]["q1"] += q1
    T[k]["verse_pages"] += round((q3 + q4) * float(r[12] or 0)) if q4 else 0
    T[k]["djvu"] += (q3 + q4) if r[0].lower().endswith(".djvu") else 0
order = ["before 1900", "1900-1929", "1930s", "1940s", "1950s", "1960s", "1970-1989", "1990 on", "year unknown"]
print("| Print era (Index year) | Index files | with proofread pages | Validated (q4) | Proofread (q3) | q3+q4 pages | est. lines at 25/page | Not proofread (q1) |")
print("|---|---|---|---|---|---|---|---|")
tot = collections.Counter()
for k in order:
    c = T[k]; tot.update(c)
    print(f"| {k} | {c['indexes']} | {c['with']} | {c['q4']:,} | {c['q3']:,} | {c['q3']+c['q4']:,} | {25*(c['q3']+c['q4']):,} | {c['q1']:,} |")
c = tot
print(f"| Total | {c['indexes']} | {c['with']} | {c['q4']:,} | {c['q3']:,} | {c['q3']+c['q4']:,} | {25*(c['q3']+c['q4']):,} | {c['q1']:,} |")
