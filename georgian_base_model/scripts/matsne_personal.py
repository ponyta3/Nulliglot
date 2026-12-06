"""List the Legislative Herald documents that hold an 11-digit number (the form of a Georgian
personal number), so that corpus_dedup.py leaves them out whole.

    python matsne_personal.py <clean_matsne_dir> <out.tsv>

Official acts are public, but a few name private persons with their personal numbers (land
grants, expropriation decrees, social-aid lists). The whole document is dropped; nothing is
masked. Text damaged at the source is dropped too: a paragraph that holds the replacement
character U+FFFD (a letter lost on the official page), and the whole document when more than a
tenth of its paragraphs do. The source name written is the corpus source of the document's type (GROUP below, the
same names as in corpus_sources.tsv).
"""
import csv, re, sys
from textutil import KAW

GROUP = {"constitution": "laws", "constitutional law": "laws", "organic law": "laws", "code": "laws", "law": "laws",
         "parliament resolution": "acts_government", "presidential decree": "acts_government", "presidential order": "acts_government",
         "government resolution": "acts_government", "government ordinance": "acts_government",
         "ministerial order": "acts_ministers", "national bank act": "acts_ministers", "election commission act": "acts_ministers",
         "regulatory commission act": "acts_ministers", "act of another state body": "acts_ministers",
         "constitutional court act": "acts_concourt", "municipal act": "acts_municipal", "autonomous republic act": "acts_municipal"}
PN = re.compile(r"(?<!\d)\d{11}(?!\d)")

def main():
    d, out = sys.argv[1], sys.argv[2]
    n = w = nb = wb = npar = wpar = 0
    with open(out, "w", encoding="utf-8") as o:
        o.write("source\tdoc\tparagraph\twords\treason\ttitle\n")
        for r in csv.DictReader(open(f"{d}/clean_stats.tsv", encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE):
            if r["status"] != "kept": continue
            t = open(f"{d}/{r['id']}.txt", encoding="utf-8").read()
            paras = [p.strip("\n") for p in t.split("\n\n") if p.strip()]         # as corpus_dedup.py reads them
            pw = [len(KAW.findall(p)) for p in paras]; src = GROUP[r["type"]]
            k = len(PN.findall(t)); bad = [i for i, p in enumerate(paras) if "\ufffd" in p]
            if k:
                o.write(f"{src}\t{r['id']}\t*\t{sum(pw)}\t{k} number(s) of 11 digits (form of a personal number)\t{r['title']}\n")
                n += 1; w += sum(pw)
            elif len(bad) * 10 > len(paras):
                o.write(f"{src}\t{r['id']}\t*\t{sum(pw)}\tdamaged text: {len(bad)} of {len(paras)} paragraphs hold a replacement character\t{r['title']}\n")
                nb += 1; wb += sum(pw)
            else:
                for i in bad:
                    o.write(f"{src}\t{r['id']}\t{i}\t{pw[i]}\tdamaged text: paragraph holds a replacement character\t{r['title']}\n")
                    npar += 1; wpar += pw[i]
    print(f"documents with an 11-digit number: {n}, Georgian words {w}")
    print(f"damaged text (replacement character U+FFFD): {nb} documents dropped whole, {wb} words; {npar} paragraphs dropped in other documents, {wpar} words")

if __name__ == "__main__":
    main()
