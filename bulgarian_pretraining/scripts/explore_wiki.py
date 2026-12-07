"""Count what is inside a Bulgarian Wikimedia dump before a cleaner is written. Nothing is cleaned.

    python explore_wiki.py <dump.xml.bz2> <out_dir>

Writes to <out_dir>:
  summary.txt       pages by namespace, redirects, main-namespace size classes
  templates.tsv     every template name: pages that use it, total uses
  headings.tsv      every section heading: pages that have it
  translated.tsv    main-namespace pages that carry a translation-credit template
  samples.txt       the raw wikitext of 40 main-namespace pages spread over the dump
"""
import bz2, collections, os, re, sys
import xml.etree.ElementTree as ET

DUMP, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
TPL = re.compile(r"\{\{\s*([^|{}<>\n#]+?)\s*(?:\||\}\})")
HEAD = re.compile(r"^(={2,6})\s*(.*?)\s*\1\s*$", re.M)
CYRW = re.compile(r"[А-Яа-яЀ-ӿ]+")
TRANS = re.compile(r"\{\{\s*(превод от|преведена статия|translated|превод)\b[^{}]*\}\}", re.I)

ns_count = collections.Counter(); redirects = 0
tpl_pages = collections.Counter(); tpl_uses = collections.Counter(); head_pages = collections.Counter()
size = collections.Counter(); words_total = 0; n_main = 0
trans = open(f"{OUT}/translated.tsv", "w", encoding="utf-8")
samples = open(f"{OUT}/samples.txt", "w", encoding="utf-8")

for _, el in ET.iterparse(bz2.open(DUMP, "rb")):
    if not el.tag.endswith("}page"): continue
    ns = int(el.find("./{*}ns").text); ns_count[ns] += 1
    red = el.find("./{*}redirect") is not None
    tx = el.find("./{*}revision/{*}text"); text = (tx.text or "") if tx is not None else ""
    title = el.find("./{*}title").text; pid = el.find("./{*}id").text
    el.clear()
    if red: redirects += 1; continue
    if ns != 0: continue
    n_main += 1
    w = len(CYRW.findall(text)); words_total += w
    size["under 50" if w < 50 else "50-199" if w < 200 else "200-999" if w < 1000 else "1000+"] += 1
    names = [re.sub(r"[\s_]+", " ", n).strip().lower() for n in TPL.findall(text)]
    for n in set(names): tpl_pages[n] += 1
    for n in names: tpl_uses[n] += 1
    for h in {re.sub(r"[\[\]']", "", m.group(2)).strip().lower() for m in HEAD.finditer(text)}:
        head_pages[h] += 1
    m = TRANS.search(text)
    if m: trans.write(f"{pid}\t{w}\t{title}\t{m.group(0)[:150]}\n")
    if n_main % 7500 == 1 and n_main < 300000:
        samples.write(f"\n\n######## {pid}  {title}  ({w} Cyrillic words)\n{text[:6000]}\n")

with open(f"{OUT}/summary.txt", "w", encoding="utf-8") as o:
    o.write(f"pages by namespace: {sorted(ns_count.items())}\nredirects: {redirects}\n"
            f"main-namespace pages (not redirects): {n_main}\n"
            f"Cyrillic words in their raw wikitext: {words_total}\nsize classes: {dict(size)}\n")
for name, c in (("templates", tpl_pages), ("headings", head_pages)):
    with open(f"{OUT}/{name}.tsv", "w", encoding="utf-8") as o:
        for k, v in c.most_common(4000):
            o.write(f"{v}\t{tpl_uses[k] if name == 'templates' else ''}\t{k}\n")
print(open(f"{OUT}/summary.txt").read())
