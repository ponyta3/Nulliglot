"""Sort the Latin-letter words of the corpus into English words and names.

    python latin_words.py <english word list> <out.tsv> <clean_dir>/<source> [<clean_dir>/<source> ...]

User's decision of 11 Dec 2026 for pmindia, extended to every source on 17 Dec 2026: a paragraph with an
English word in Latin letters is left out of the corpus; brand names, country names and the like, and
numbers, may stay (condition 3). No model is used: a word is sorted by its form and by a plain
word list (the Webster list that ships with macOS, /usr/share/dict/web2; only its lower-case entries are used).
Writes <out.tsv> (survey/exclusions/latin_words.tsv): word, count, class, rule. corpus_fixes.py reads this
file, so the list can be read and corrected by hand; a word that is not in the file counts as English.

  name     one letter, or a fragment of one or two letters next to a hyphen or apostrophe in the source (e, s);
           written in capitals (GST, AIIMS, also MSMEs);
           begins with a capital, is not an English dictionary word, and its lower-case form is not used in the
           speeches (India, Bharat, Google, MyGov).
  english  everything else: lower-case words; dictionary words also when capitalised (Technology, Global, One);
           capitalised words whose lower-case form is also common in the speeches (3 times or more and at
           least a quarter as often: Women, Centre); a short list of modern words the dictionary lacks (EXTRA).
Names built from English words (Digital India, Start-up India, Mission Karmayogi) therefore count as English;
this is the strict reading the user asked for.
"""
import collections, glob, re, sys
from textutil import NUMERAL, OTHERW

words, out, srcs = sys.argv[1], sys.argv[2], sys.argv[3:]
low = {w for w in open(words, encoding="utf-8").read().split() if w.islower()}
def in_dict(l):
    c = [l]
    for suf, rep in (("ies", "y"), ("es", ""), ("s", ""), ("ed", ""), ("ed", "e"), ("ing", ""), ("ing", "e"), ("ly", "")):
        if l.endswith(suf): c.append(l[:len(l) - len(suf)] + rep)
    return any(len(x) > 1 and x in low for x in c)
cnt = collections.Counter()
for f in sorted(f for src in srcs for f in glob.glob(f"{src}/**/*.txt", recursive=True)):
    cnt.update(t for t in OTHERW.findall(NUMERAL.sub("", open(f, encoding="utf-8").read())) if re.search("[A-Za-z]", t))
# everyday words that the 1934 word list does not have, or has only with a capital
EXTRA = set("""app apps online startup startups healthcare lifestyle fintech internet selfie cyber hackathon lockdown mindset
cashless metro rooftop telecom hotspot expo terracotta sunday monday tuesday wednesday thursday friday saturday january
february march april may june july august september october november december email website smartphone software hardware
blockchain biotech nanotech drone drones semiconductor semiconductors podcast webinar helpline toolkit roadmap gameplan
upskilling reskilling skilling""".split())
def sort(t):
    if not re.fullmatch("[A-Za-z]+", t): return "english", "has letters outside A to Z"
    if len(t) == 1: return "name", "one letter"
    if len(t) == 2 and t.islower() and not in_dict(t): return "name", "fragment of two letters"
    if re.fullmatch("[A-Z]{2,}s?", t): return "name", "written in capitals"
    if t[0].islower(): return "english", "lower-case word"
    if in_dict(t.lower()): return "english", "dictionary word"
    if t.lower() in EXTRA: return "english", "modern word missing from the dictionary"
    if cnt[t.lower()] >= 3 and cnt[t.lower()] >= 0.25 * cnt[t]: return "english", "its lower-case form is used in the corpus"
    return "name", "capitalised, not a dictionary word"
with open(out, "w", encoding="utf-8") as o:
    o.write("word\tcount\tclass\trule\n")
    for t, c in sorted(cnt.items(), key=lambda x: (-x[1], x[0])):
        k, why = sort(t); o.write(f"{t}\t{c}\t{k}\t{why}\n")
tot = collections.Counter(); typ = collections.Counter()
for t, c in cnt.items(): k = sort(t)[0]; tot[k] += c; typ[k] += 1
print("words", dict(tot), "distinct", dict(typ))
