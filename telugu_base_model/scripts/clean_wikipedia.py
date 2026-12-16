"""Clean Telugu Wikipedia (and Wikibooks, Wikiquote): one plain text file per page that is kept.

    python clean_wikipedia.py <...-pages-articles.xml.bz2> <out_dir> <wikipedia_origin.tsv | none>
                              [--min-telugu 0.8] [--min-words 50] [--no-title]

Main-namespace pages that are not redirects. Articles marked in <wikipedia_origin.tsv> (written by wikipedia_origin.py) are left out:
disambiguation pages, bot-created articles, articles made with the translation tool or
flagged as machine translation, and village articles filled from census text. Wikibooks and
Wikiquote have no such table ("none"); --no-title leaves out the page title, which on Wikibooks
is a path of chapter names.
For the others: wiki markup, templates, references, tables, code and images are removed
(wikitext.py); the sections that only list sources, references and links are cut; paragraphs
that are not mostly Telugu are dropped; articles left with under --min-words Telugu words
are dropped (stubs of one or two sentences; 30 is used for the two small wikis).
Writes <out_dir>/<page id>.txt, <out_dir>/clean_stats.tsv and <out_dir>/dropped_templates.tsv.
"""
import argparse, collections, os, re
import wikitext
from textutil import is_telugu, nwords, tidy

STOP = {"మూలాలు", "మూలములు", "మూలాల జాబితా", "ఇతర మూలాలు", "మూలాలు/ఆధారాలు", "మూలాలు, వనరులు", "వనరులు", "ఆధారాలు",
        "ఆధార గ్రంథాలు", "గ్రంథ పట్టిక", "సూచనలు", "సూచికలు", "ప్రస్తావనలు", "రిఫరెన్సులు", "గమనికలు", "వివరణలు",
        "ఇవి కూడా చూడండి", "ఇవికూడా చూడండి", "ఇవీ చూడండి", "మరింత చదవడానికి", "మరింత చదవండి", "చిత్రమాలిక",
        "మూసలు , వర్గాలు", "references", "external links", "see also", "notes", "further reading", "sources"}
LINKS = ("లింకు", "లంకె")                 # any heading about links (బయటి లింకులు, వెలుపలి లంకెలు, ...)
HEAD = re.compile(r"^(={2,6})\s*(.*?)\s*\1\s*$", re.M)

def cut_sections(text):
    """Remove the sections whose heading is in STOP (up to the next heading of the same or a higher level)."""
    out, pos, skip = [], 0, 0
    for m in HEAD.finditer(text):
        if not skip: out.append(text[pos:m.start()])
        lvl = len(m.group(1)); name = re.sub(r"[\[\]']", "", m.group(2)).strip().lower()
        if skip and lvl <= skip: skip = 0
        if not skip and (name in STOP or any(w in name for w in LINKS)): skip = lvl
        if not skip: out.append(m.group(0))
        pos = m.end()
    if not skip: out.append(text[pos:])
    return "".join(out)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dump"); ap.add_argument("out"); ap.add_argument("origin")
    ap.add_argument("--min-telugu", type=float, default=0.8)
    ap.add_argument("--min-words", type=int, default=50)
    ap.add_argument("--no-title", action="store_true")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    exclude = None
    if a.origin != "none":
        exclude = {}
        for l in open(a.origin, encoding="utf-8"):
            p = l.rstrip("\n").split("\t")
            if p[0].isdigit(): exclude[p[0]] = p[5]
    tot = collections.Counter(); lost = collections.Counter()
    with open(f"{a.out}/clean_stats.tsv", "w", encoding="utf-8") as rep:
        rep.write("id\tstatus\tparas\twords\ttitle\n")
        for pid, title, ns, text, red in wikitext.dump_pages(a.dump):
            if ns != 0 or red: continue
            why = exclude.get(pid, "not in the origin table") if exclude is not None else ""
            if why:
                tot["dropped: " + why] += 1
                rep.write(f"{pid}\tdropped: {why}\t0\t0\t{title}\n"); continue
            paras = ["\n".join(x for x in (tidy(l) for l in p.split("\n")) if x)
                     for p in wikitext.strip(cut_sections(text), lost)]
            kept = [p for p in paras if p and is_telugu(p, a.min_telugu)]
            while kept and nwords(kept[-1]) <= 3 and not re.search(r"[.!?:]", kept[-1]): kept.pop()   # heading with nothing under it
            words = nwords("\n".join(kept))
            status = "kept" if words >= a.min_words else f"dropped: under {a.min_words} Telugu words"
            if status == "kept":
                head = [title] if is_telugu(title, a.min_telugu) and not a.no_title else []
                open(f"{a.out}/{pid}.txt", "w", encoding="utf-8").write("\n\n".join(head + kept) + "\n")
            tot[status] += 1; tot["words " + status] += words
            rep.write(f"{pid}\t{status}\t{len(kept)}\t{words}\t{title}\n")
    with open(f"{a.out}/dropped_templates.tsv", "w", encoding="utf-8") as o:
        for k, v in lost.most_common(): o.write(f"{v}\t{k}\n")
    for k, v in sorted(tot.items()): print(k, v)
    print("Telugu words inside dropped templates:", sum(lost.values()), lost.most_common(30))

if __name__ == "__main__":
    main()
