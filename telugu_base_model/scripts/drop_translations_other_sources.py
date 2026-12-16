"""Move the books of survey/left_out_translations_other_sources.tsv (check of 12 Dec 2026) out of
data/clean/<source>/ into data/interim/held_out_of_clean/translations_2026-12-12/<source>/ and
write data/clean/<source>/left_out_2026-12-12.tsv with the reason. Nothing is deleted.
    python drop_other_sources.py <project root>"""
import csv, os, shutil, sys
R = sys.argv[1]; H = f"{R}/data/interim/held_out_of_clean/translations_2026-12-12"
rows = list(csv.DictReader(open(f"{R}/survey/left_out_translations_other_sources.tsv", encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE))
by = {}
for r in rows: by.setdefault(r["source"], []).append(r)
moved = words = 0
for src, rs in sorted(by.items()):
    os.makedirs(f"{H}/{src}", exist_ok=True)
    with open(f"{R}/data/clean/{src}/left_out_2026-12-12.tsv", "w", encoding="utf-8") as g:
        g.write("file\treason\twords\n")
        for r in rs:
            f = f"{R}/data/clean/{src}/{r['file']}.txt"
            if os.path.exists(f):
                words += len(open(f, encoding="utf-8").read().split()); shutil.move(f, f"{H}/{src}/{r['file']}.txt"); moved += 1
            g.write(f"{r['file']}\t{r['reason']}\t{r['words']}\n")
print("moved out of the corpus:", moved, "files,", words, "words")
