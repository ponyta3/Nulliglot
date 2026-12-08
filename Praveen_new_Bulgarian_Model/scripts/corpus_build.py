"""Assemble the cleaned Bulgarian sources into data/final and remove text that appears twice.

    python corpus_build.py <final_dir> <source>=<pages.jsonl> [<source>=<pages.jsonl> ...]

Sources are given in order of priority: when two sources hold the same text, the copy in the
source named first is kept. A source whose file is missing is reported and skipped.

Before anything else every document is polished (see polish() below): leftover HTML entities,
control and private-use characters, letter-spaced headings, the literature library's emphasis marks, editorial "see the PDF" notes and,
in the State Gazette, table rows whose cells ran together.

Steps (text is compared as its sequence of Bulgarian words in lower case, so spacing and
punctuation do not matter):
  1. A document that is word for word the same as an earlier one is dropped.
  2. A document is dropped when at least half of its words stand in paragraphs (of 4 words or
     more) that an earlier source already holds, e.g. a poem that is in two libraries.
  3. A paragraph of 20 words or more that was already kept anywhere is dropped, e.g. a bill
     read out in a sitting that is also in the State Gazette. Shorter paragraphs are left
     alone: set phrases of a sitting ("Моля, гласувайте.") repeat by nature.
  4. A document left with fewer than 30 Bulgarian words is dropped.

Writes <final_dir>/<source>.jsonl (same fields as the input), polish_stats.tsv, dedup_stats.tsv (per source) and
dedup_removed.tsv (every dropped document, with the reason, and words lost per trimmed one).
Deterministic: input order is kept and hashes are SHA-1, not Python's hash().
"""
import collections, hashlib, html, json, os, re, sys, unicodedata
from bgtext import WORD, is_bg_word, is_bulgarian

# ---- polish ------------------------------------------------------------------------------
ENT = re.compile(r"&#(\d{1,6});")
CTRL = re.compile(r"[\x00-\x09\x0b-\x1f\x7f-\x9f\ufffd\ue000-\uf8ff]")
# Symbol-font characters stored in the private-use area, and Word's control characters.
CTRL_MAP = {"\x1e": "-", "\x1f": "", "\x15": "§", "\uf02d": "-", "\uf02b": "+", "\uf026": "&",
            "\uf0b0": "°", "\uf06f": "°", "\uf0e5": "∑", "\uf00f": "", "\uf009": "", "\uf008": ""}
ACCENT = {"à": "а", "á": "а", "ò": "о", "ó": "о", "î": "о", "ờ": "о", "ù": "ѝ"}
ACC_RE = re.compile(r"(?<=[А-Яа-я])[àáòóîờù]|[àáòóîờù](?=[А-Яа-я])|(?<=[А-Яа-я] )ù(?= [А-Яа-я])")
SPACED = re.compile(r"(?<![^\W\d_])(?:[А-ЯA-Z] ){3,}[А-Я](?![^\W\d_])")
ORD = ("ПЪРВА|ВТОРА|ТРЕТА|ЧЕТВЪРТА|ПЕТА|ШЕСТА|СЕДМА|ОСМА|ДЕВЕТА|ДЕСЕТА|"
       "ПЪРВИ|ВТОРИ|ТРЕТИ|ЧЕТВЪРТИ|ПЕТИ|ШЕСТИ|СЕДМИ|ОСМИ|ДЕВЕТИ|ДЕСЕТИ")
SPLIT = re.compile(rf"^(ЧАСТ|ДЯЛ|ГЛАВА|РАЗДЕЛ)({ORD})$|^(РЕПУБЛИКА)(БЪЛГАРИЯ)$|^(СЛУЖЕБНА)(БЕЛЕЖКА)$|"
                   r"^(ЗДРАВЕН)(СЕРТИФИКАТ)$|^(КОНСТАТИВЕН)(ПРОТОКОЛ)$|^(ЕВРОПЕЙСКА)(ОБЩНОСТ)$|"
                   r"^(КОНТРОЛНА)(КАРТА)$|^(ДНЕВЕН)(РЕД)$|^(СОЦИАЛЕН)(ДОКЛАД)$|^(ГОДИШЕН)(ОТЧЕТ)$|"
                   r"^(ПОЛЕТЕН)(ЛИСТ)$|^(БИЗНЕС)(ПЛАН)$")
PDF_NOTE = re.compile(r"Забележка на редакцията: виж[^.§\n]{0,80}?PDF-а на броя\.?")
GLUED = re.compile(r"[А-Яа-я]{36,}")
# The library's own text marks: _emphasis_, a stress mark typed after the vowel (на`, алма´) and two
# legacy codes for a stressed vowel (ґ = а, µ = о).
LIT_MARK = re.compile(r"_|(?<=[А-Яа-я])[`´]|\\(?=\*)")
LIT_LEGACY = re.compile(r"(?<=[А-Яа-я])[ґµ]|[ґµ](?=[А-Яа-я])")
pstats = collections.Counter()

def _ent(m, cyr):
    n = int(m.group(1))
    if cyr and 192 <= n <= 255: return chr(n + 0x350)      # a windows-1251 letter written as a Latin-1 entity
    return chr(n) if n < 0x110000 else ""

def _close(m):
    w = m.group().replace(" ", "")
    if len(set(w)) < 3: return m.group()                     # Х Х Х Х placeholders
    s = SPLIT.match(w)
    return " ".join(g for g in s.groups() if g) if s else w

def polish(name, text):
    """Return the text of one document with leftover debris repaired or removed."""
    if "&" in text:
        cyr = sum(1 for m in ENT.finditer(text) if 192 <= int(m.group(1)) <= 255) >= 20
        new = html.unescape(ENT.sub(lambda m: _ent(m, cyr), text))
        if new != text: pstats[name, "documents with HTML entities decoded"] += 1
        text = new.replace("\u2011", "-").replace("\ufdd3", "-").replace("\u0301", "").replace("\xa0", " ")
        text = ACC_RE.sub(lambda m: ACCENT[m.group()], text)
    if CTRL.search(text):
        pstats[name, "documents with control or private-use characters removed"] += 1
        text = CTRL.sub(lambda m: CTRL_MAP.get(m.group(), " "), text)
    if name == "literature":
        new = LIT_LEGACY.sub(lambda m: "а" if m.group() == "ґ" else "о", LIT_MARK.sub("", text))
        if new != text: pstats[name, "documents with the library's emphasis and stress marks removed"] += 1
        text = new
    text = unicodedata.normalize("NFC", text)
    out = []
    for p in text.split("\n\n"):
        if name == "legislation":
            if "PDF-а на броя" in p:
                p = PDF_NOTE.sub(" ", p); pstats[name, "editorial 'see the PDF' notes removed"] += 1
            if GLUED.search(p):
                pstats[name, "paragraphs dropped: table cells run together"] += 1; continue
        if SPACED.search(p):
            p = SPACED.sub(_close, p); pstats[name, "paragraphs with letter-spaced words closed up"] += 1
        p = "\n".join(x for x in (re.sub(r"[ \t]+", " ", l).strip() for l in p.split("\n")) if x)
        if not p: continue
        if not is_bulgarian(p):
            pstats[name, "paragraphs dropped: under the 90% rule after the repairs"] += 1; continue
        out.append(p)
    return unicodedata.normalize("NFC", "\n\n".join(out))
# ------------------------------------------------------------------------------------------

FINAL, SRCS = sys.argv[1], [a.split("=", 1) for a in sys.argv[2:]]
os.makedirs(FINAL, exist_ok=True)

def key(text):
    w = [x.lower() for x in WORD.findall(text) if is_bg_word(x)]
    return len(w), int.from_bytes(hashlib.sha1(" ".join(w).encode()).digest()[:8], "big")

docs_seen, earlier, kept_long = set(), set(), set()
with open(f"{FINAL}/dedup_stats.tsv", "w") as stats, open(f"{FINAL}/dedup_removed.tsv", "w", encoding="utf-8") as rem:
    stats.write("source\tdocuments_in\twords_in\tdocuments_out\twords_out\tsame_document\tmostly_in_earlier_source\t"
                "too_short_after\trepeated_paragraphs\twords_in_repeated_paragraphs\n")
    rem.write("source\tid\twhat\twords\n")
    for name, path in SRCS:
        if not os.path.exists(path):
            print(f"{name}: MISSING {path} (skipped)", flush=True); continue
        c, mine = collections.Counter(), set()
        with open(path, encoding="utf-8") as src, open(f"{FINAL}/{name}.jsonl", "w", encoding="utf-8") as out:
            for line in src:
                d = json.loads(line)
                d["text"] = polish(name, d["text"])
                paras = [p for p in d["text"].split("\n\n") if p.strip()]
                keys = [key(p) for p in paras]
                n = sum(k[0] for k in keys)
                c["docs_in"] += 1; c["words_in"] += n
                dk = key(d["text"])[1]
                if dk in docs_seen:
                    c["same"] += 1; rem.write(f"{name}\t{d['id']}\tsame document\t{n}\n"); continue
                dup = sum(k[0] for k in keys if k[0] >= 4 and k[1] in earlier)
                if n and dup >= 0.5 * n:
                    c["earlier"] += 1; rem.write(f"{name}\t{d['id']}\tmostly in an earlier source\t{n}\n"); continue
                keep, lost = [], 0
                for p, k in zip(paras, keys):
                    if k[0] >= 20 and k[1] in kept_long:
                        lost += k[0]; c["rep_par"] += 1; continue
                    keep.append((p, k))
                left = n - lost
                if left < 30:
                    c["short"] += 1; c["rep_words"] += lost
                    rem.write(f"{name}\t{d['id']}\ttoo short after repeated paragraphs were removed\t{n}\n"); continue
                docs_seen.add(dk)
                for p, k in keep:
                    if k[0] >= 20: kept_long.add(k[1])
                    if k[0] >= 4: mine.add(k[1])
                if lost:
                    c["rep_words"] += lost; rem.write(f"{name}\t{d['id']}\trepeated paragraphs removed\t{lost}\n")
                d["text"] = "\n\n".join(p for p, _ in keep)
                out.write(json.dumps(d, ensure_ascii=False) + "\n")
                c["docs_out"] += 1; c["words_out"] += left
        earlier |= mine
        row = (f"{name}\t{c['docs_in']}\t{c['words_in']}\t{c['docs_out']}\t{c['words_out']}\t{c['same']}\t{c['earlier']}\t"
               f"{c['short']}\t{c['rep_par']}\t{c['rep_words']}")
        stats.write(row + "\n"); stats.flush(); print(row, flush=True)

with open(f"{FINAL}/polish_stats.tsv", "w", encoding="utf-8") as f:
    f.write("source\twhat\tcount\n")
    for (name, what), n in sorted(pstats.items()): f.write(f"{name}\t{what}\t{n}\n"); print(name, what, n, sep="\t")
