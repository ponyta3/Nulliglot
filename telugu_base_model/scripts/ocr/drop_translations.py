"""Leave out the books of left_out_translations.tsv (check of 12 Dec 2026): remove them from
files_allowed.tsv (old list kept beside it), move their text out of the cleaned page-picture text
into data/interim/held_out_of_clean/translations_2026-12-12/, and mark them in files_in_corpus.tsv.
    python apply_drop.py <project root>"""
import csv, os, shutil, sys
R = sys.argv[1]; S = f"{R}/survey/wikisource_unproofread"
drop = {r["identifier"]: r["reason"] for r in csv.DictReader(open(f"{S}/left_out_translations.tsv", encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE)}
old = f"{S}/files_allowed_before_translation_check_2026-12-12.tsv"
if not os.path.exists(old): shutil.copy2(f"{S}/files_allowed.tsv", old)
lines = open(old, encoding="utf-8").read().splitlines(True)
keep = [lines[0]] + [l for l in lines[1:] if l.split("\t")[0] not in drop]
open(f"{S}/files_allowed.tsv", "w", encoding="utf-8").writelines(keep)
print("allowed list:", len(lines) - 1, "->", len(keep) - 1)
C = f"{R}/data/clean/wikisource_unproofread_pictures"; H = f"{R}/data/interim/held_out_of_clean/translations_2026-12-12"
os.makedirs(H, exist_ok=True); moved = words = 0
for part in sorted(os.listdir(C)):
    t = f"{C}/{part}/files_in_corpus.tsv"
    if not os.path.exists(t): continue
    rows = list(csv.reader(open(t, encoding="utf-8"), delimiter="\t"))
    for r in rows[1:]:
        book = next((i for i in drop if r[0].startswith(i)), None)
        if book and r[1] == "in":
            src = f"{C}/{part}/{r[0]}.txt"
            if os.path.exists(src):
                words += len(open(src, encoding="utf-8").read().split()); shutil.move(src, f"{H}/{r[0]}.txt"); moved += 1
            r[1] = "out"; r[2] = "translation or Sanskrit work (check of 12 Dec 2026): " + drop[book]
    with open(t, "w", encoding="utf-8", newline="") as f: csv.writer(f, delimiter="\t", lineterminator="\n").writerows(rows)
print("moved out of the corpus:", moved, "files,", words, "words")
