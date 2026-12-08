#!/usr/bin/env python3
"""Clean the Hindi Samay works of the selected (public-domain, Hindi) writers.

  python clean_hindisamay.py <raw_dir>/hindisamay <out_dir> <flags.tsv>

Reads   <in>/writers.tsv, <in>/works.tsv, <in>/works/<work>_<part>.html (download_hindisamay.py)
Writes  <out_dir>/hs_<work>.txt (one paragraph per line, a blank line between paragraphs)
        <out_dir>/clean_stats.tsv

What is taken: the text block of each part of a work, parts in order. Left out: the menu,
the table of contents, the writer's profile (text of the site, in copyright).
A work is dropped as a translation when its page has a translator line or names a translator ("अनुवाद :",
"अनुवादक", "रूपांतर"): the writer's page gives Hindi as the language, but a few works under
a Hindi writer are that writer's translations of others (condition 4).
The heading of the page is read too ("रतननाथ सरशार, अनुवाद - प्रेमचंद").
Hand list <flags.tsv> (survey/exclusions/hindisamay_flags.tsv): translations the page does
not mark, volumes damaged by a font conversion, and editors' introductions (in copyright):
  drop = leave the work out; skip_part = leave one part out; start = take the text from
  the first paragraph that matches.
A work with more than 0.3% of words with an impossible letter sequence is dropped as
damaged (condition 5; the rest of the corpus has 0.02%).
A work whose page shows another author name than the selected writer is dropped too
(collections and criticism filed under a writer). Paragraph rule: textutil.is_hindi
(90% Devanagari words and Hindi function words), so verse in Braj or Awadhi and Sanskrit
quotations fall out. A work needs 100 Hindi words and 25% function words.
"""
import csv
import html
import os
import re
import sys
from collections import Counter

from textutil import badshape_share, hindi_share, html_paragraphs, is_hindi, nwords

BLOCK = re.compile(r'(?s)id="ContentPlaceHolder1_lblContentText"[^>]*>(.*?)<span id="ContentPlaceHolder1_lblEndMarker"')
LABEL = re.compile(r'(?s)id="ContentPlaceHolder1_lbl(ContentType|Title|Author|Translator)"[^>]*>(.*?)</span>')
TRANSLATED = re.compile(r"अनुवादक|अनुवाद\s*[:ः-]|रूपांतर(?:कार)?\s*[:ः-]|भाषांतर|अनूदित|से अनुवाद")
TAG = re.compile(r"<[^>]+>")


def labels(markup):
    return {k: " ".join(html.unescape(TAG.sub(" ", v)).split())[:120] for k, v in LABEL.findall(markup)}


def same_person(a, b):
    """Writer names match when they share two name parts (spelling of quotes and dots varies)."""
    wa, wb = (set(re.findall(r"[ऀ-ॿ]{2,}", x)) for x in (a, b))
    return len(wa & wb) >= min(2, len(wa), len(wb)) and bool(wa & wb)


def main():
    src, out = sys.argv[1], sys.argv[2]
    flags = {}
    for r in csv.DictReader(open(sys.argv[3], encoding="utf-8"), delimiter="\t"):
        flags.setdefault(r["work"], []).append((r["action"], r["value"]))
    os.makedirs(out, exist_ok=True)
    for f in os.listdir(out):
        if f.startswith("hs_") and f.endswith(".txt"):
            os.remove(os.path.join(out, f))
    writers = {r["id"]: r for r in csv.DictReader(open(f"{src}/writers.tsv", encoding="utf-8"), delimiter="\t")}
    parts = {}
    for f in os.listdir(f"{src}/works"):
        m = re.fullmatch(r"(\d+)_(\d+)\.html", f)
        if m:
            parts.setdefault(m.group(1), []).append(int(m.group(2)))
    tot, seen = Counter(), set()
    with open(f"{src}/works.tsv", encoding="utf-8") as f, \
            open(f"{out}/clean_stats.tsv", "w", encoding="utf-8") as rep:
        rep.write("id\tstatus\twriter\tdied\ttitle\tgenre\tparts\tparas\twords\tfunction_word_share\twords_dropped_not_hindi\n")
        for r in csv.DictReader(f, delimiter="\t"):
            wid = r["work"]
            if wid in seen:
                continue
            seen.add(wid)
            w = writers[r["writer"]]
            if wid not in parts:
                tot["not downloaded"] += 1; continue
            keep, dropped, translated, lab = [], 0, False, {}
            fl = flags.get(wid, [])
            start = next((re.compile(v) for a, v in fl if a == "start"), None)
            for p in sorted(parts[wid]):
                if ("skip_part", str(p)) in fl:
                    continue
                markup = open(f"{src}/works/{wid}_{p}.html", encoding="utf-8", errors="replace").read()
                if p == 1:
                    lab = labels(markup)
                    i, j = markup.find("ContentPlaceHolder1_lblContentType"), markup.find("ContentPlaceHolder1_lblToc")
                    head = " ".join(html.unescape(TAG.sub(" ", markup[i:j])).split()) if 0 < i < j else ""
                    translated = "अनुवाद" in head or "रूपांतर" in head
                m = BLOCK.search(markup)
                for par in html_paragraphs(m.group(1) if m else ""):
                    if start is not None:
                        if not start.search(par):
                            continue
                        start = None
                    if p == 1 and not keep and dropped < 60 and len(par) < 200 and TRANSLATED.search(par):   # a credit line at the top
                        translated = True
                    if is_hindi(par):
                        keep.append(par)
                    else:
                        dropped += nwords(par)
            text = "\n\n".join(keep)
            words, share = nwords(text), hindi_share(text)
            author = lab.get("Author", "")
            if ("drop", "") in fl:
                status = "dropped: hand list (survey/exclusions/hindisamay_flags.tsv)"
            elif "Error on Page" in markup[:3000]:
                tot["page with a site error"] += 1; continue
            elif translated or lab.get("Translator") or TRANSLATED.search(lab.get("Title", "")) \
                    or "अनुवाद" in lab.get("ContentType", ""):
                status = "dropped: translation (translator named)"
            elif author and not same_person(author, w["name"]):
                status = "dropped: page shows another author"
            elif words < 100:
                status = "dropped: under 100 Hindi words"
            elif share < 0.25:
                status = "dropped: not Hindi prose (function words)"
            elif badshape_share(text) > 0.003:
                status = "dropped: damaged text (impossible letter sequences)"
            else:
                status = "kept"
                with open(f"{out}/hs_{wid}.txt", "w", encoding="utf-8") as o:
                    o.write(text + "\n")
            tot[status] += 1; tot["words " + status] += words
            rep.write(f"hs_{wid}\t{status}\t{w['name']}\t{w['died']}\t{r['title']}\t{lab.get('ContentType', '')}\t"
                      f"{len(parts[wid])}\t{len(keep)}\t{words}\t{share:.3f}\t{dropped}\n")
    for k, v in sorted(tot.items()):
        print(f"{k}\t{v}")


if __name__ == "__main__":
    main()
