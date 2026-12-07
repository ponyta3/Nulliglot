#!/usr/bin/env python3
"""Clean the Hindi speech pages of pmindia.gov.in.

  python clean_pmindia.py <raw_dir>/pmindia <out_dir>

Reads   <in>/index.tsv and <in>/pages/<file>.html (download_pmindia.py)
Writes  <out_dir>/pm_<file>.txt (one paragraph per line, a blank line between paragraphs)
        <out_dir>/clean_stats.tsv

What is taken: the text of the speech only, the block between the page heading and the
embedded social-media posts. The posts, the related-news list, the heading, the press
office sign-off ("***", initials) are left out (condition 6 for the posts).

The site does not say in which language a speech was given, and the Hindi text of a
speech given in English (summits, visits abroad) is a translation. So a speech is kept
only when it has a form of address used before a Hindi-speaking audience (साथियों,
भाइयों और बहनों, देशवासियों); the others are dropped as "original language not shown".
A speech is also dropped as a translation (condition 4) when the page says so: a note that the
speech was delivered in another language or that the text is a translation. A page with
such a note about Hindi being the original ("मूल भाषण हिंदी में") is kept and only the
note is removed. Paragraph rule: textutil.is_hindi (90% Devanagari words and Hindi
function words). A speech needs 100 Hindi words and 25% function words.
"""
import csv
import os
import re
import sys
from collections import Counter

from textutil import hindi_share, html_paragraphs, is_hindi, nwords

START = re.compile(r"""<div class=['"]news-bg['"]>""")
STOP = re.compile(r"""<div class=['"](?:tweet-container|news-block|single-tweet-align|comment)""")
# notes about the language of the speech
NOTE = re.compile(r"^\W*(?:डिस्क्लेमर|अस्वीकरण|DISCLAIMER)|भावानुवाद|अनुमानित अनुवाद|मूल\s*(?:भाषण|संबोधन|वक्तव्य)[^।]{0,40}भाषा", re.I)
TEXT_FOLLOWS = re.compile(r"मूल\s*-?\s*पाठ[^।]{0,40}(?:निम्न|इस प्रकार)")
# forms of address of a speech given in Hindi before an audience (transcripts keep them)
SPOKEN = re.compile(r"साथियों|साथियो|भाइयों|भाइयो|बहनों|बहनो|देशवासियों|देशवासियो")
ORIGINAL_HINDI = re.compile(r"(?:हिंदी|हिन्दी)\s*में\s*(?:दिया|था|है|दिए)|मूलतः\s*(?:हिंदी|हिन्दी)")
OTHER_LANG = re.compile(r"अंग्रेजी|अंग्रेज़ी|गुजराती|तमिल|बांग्ला|बंगला|मराठी|तेलुगु|कन्नड़|मलयालम|ओड़िया|"
                        r"उड़िया|असमिया|पंजाबी|संस्कृत|English|Gujarati", re.I)
SIGNOFF = re.compile(r"^[\s*#_\-–—]+$|^[A-Z]{1,5}(?:\s*/\s*[A-Z]{1,5}){1,6}[\s\-–—]*[0-9]*$")
TITLE_EN = re.compile(r"^[^ऀ-ॿ]+$")


def speech(markup):
    m = START.search(markup)
    if not m:
        return None
    e = STOP.search(markup, m.end())
    return markup[m.end():e.start() if e else len(markup)]


def main():
    src, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    for f in os.listdir(out):
        if f.startswith("pm_") and f.endswith(".txt"):
            os.remove(os.path.join(out, f))
    tot = Counter()
    with open(f"{src}/index.tsv", encoding="utf-8") as f, \
            open(f"{out}/clean_stats.tsv", "w", encoding="utf-8") as rep:
        rep.write("id\tstatus\tdate\tparas\twords\tfunction_word_share\twords_dropped_not_hindi\tspoken_address\tlatin_words\tnote\turl\n")
        for r in csv.DictReader(f, delimiter="\t"):
            fid = "pm_" + r["file"][:-5]
            path = f"{src}/pages/{r['file']}"
            if not os.path.exists(path):
                tot["page missing"] += 1; continue
            body = speech(open(path, encoding="utf-8", errors="replace").read())
            keep, dropped, note, translated = [], 0, "", False
            for p in html_paragraphs(body or ""):
                if SIGNOFF.match(p) or TITLE_EN.match(p) or (TEXT_FOLLOWS.search(p) and len(p) < 120):
                    continue
                if NOTE.search(p) and len(p) < 400:
                    note = note or p[:160]
                    if OTHER_LANG.search(p) or not ORIGINAL_HINDI.search(p):
                        translated = True              # all or part of the speech was in another language
                    continue
                if is_hindi(p):
                    keep.append(p)
                else:
                    dropped += nwords(p)
            text = "\n\n".join(keep)
            words, share = nwords(text), hindi_share(text)
            if body is None:
                status = "dropped: no speech block on the page"
            elif translated:
                status = "dropped: translation (note on the page)"
            elif words < 100:
                status = "dropped: under 100 Hindi words"
            elif share < 0.25:
                status = "dropped: not Hindi prose (function words)"
            elif not SPOKEN.search(text):
                status = "dropped: original language not shown (no spoken form of address)"
            else:
                status = "kept"
                with open(f"{out}/{fid}.txt", "w", encoding="utf-8") as o:
                    o.write(text + "\n")
            tot[status] += 1; tot["words " + status] += words
            spoken = len(SPOKEN.findall(text)); latin = len(re.findall("[A-Za-z]{3,}", text))
            if status == "kept":
                tot["kept, with a spoken form of address"] += spoken > 0
                tot["words kept, with a spoken form of address"] += words * (spoken > 0)
            rep.write(f"{fid}\t{status}\t{r['date']}\t{len(keep)}\t{words}\t{share:.3f}\t{dropped}\t{spoken}\t{latin}\t{note}\t{r['url']}\n")
    for k, v in sorted(tot.items()):
        print(f"{k}\t{v}")


if __name__ == "__main__":
    main()
