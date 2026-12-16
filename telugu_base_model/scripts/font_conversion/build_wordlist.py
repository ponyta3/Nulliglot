"""Clean Telugu word list from Telugu Wikisource pages marked validated (<pagequality level="4").
Usage: python -I build_wordlist.py <tewikisource-pages-articles.xml.bz2> <pilot_scripts_dir> <out.json>
Wikitext cleaning = the OCR pilot's textnorm.clean_wiki. Output: {"pages": n, "tokens": n, "words": {word: count}} plus a held-out
sample of validated pages (every 10th) as plain text for the reference statistic of clean Unicode text."""
import bz2, json, re, sys, collections
sys.path.insert(0, sys.argv[2])
from textnorm import clean_wiki, toks, TE
src, out = sys.argv[1], sys.argv[3]
cnt = collections.Counter(); held = collections.Counter(); n = 0; ntok = 0; heldtok = []; buf = []; inpage = False
for line in bz2.open(src, "rt", encoding="utf8", errors="replace"):
    if "<page>" in line: inpage = True; buf = []
    if inpage: buf.append(line)
    if "</page>" in line and inpage:
        inpage = False; page = "".join(buf)
        if not re.search(r'pagequality level=(?:&quot;|")4', page): continue
        m = re.search(r"<text[^>]*>(.*?)</text>", page, re.S)
        if not m: continue
        import html
        t = clean_wiki(html.unescape(m.group(1))); ws = [w for w in toks(t) if TE.search(w)]
        n += 1
        if n % 10 == 0: heldtok.append(ws)
        else: cnt.update(ws); ntok += len(ws)
json.dump(dict(pages=n, tokens=ntok, words=dict(cnt), held=heldtok), open(out, "w"), ensure_ascii=False)
print("validated pages", n, "tokens", ntok, "types", len(cnt), "held-out pages", len(heldtok))
