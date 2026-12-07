"""Check the assembled Bulgarian corpus (data/final/*.jsonl) against the conditions that can
be tested on the text itself. It reads only the final text, not the cleaners' reports.

    python corpus_validate.py <final_dir> <report.md> <samples_dir>

Per source it reports:
  size        documents, paragraphs, Bulgarian words, words per document (median, 5%, 95%)
  rule 11     share of words not in the Bulgarian alphabet; paragraphs under the 90% rule (must be 0)
  rules 3, 6  Latin-script words (count and the 15 most frequent), Bulgarian typed in Latin letters
              is looked for with a list of common transliterated words
  rule 5      broken characters (U+FFFD, private use, control), letters of other Cyrillic
              alphabets, old-spelling letters (ѣ ѫ), words over 30 letters, letters spaced out,
              hyphenation debris, glued sentences (small letter + full stop + capital)
  markup      HTML tags and entities, wiki markup, URLs, e-mail addresses
  rule 12     paragraphs over 1,000 words (text running on), lines inside a paragraph
              (only verse should have them), documents that are one single paragraph
  repeats     the 12 most frequent paragraphs of 6 words or more
and writes 12 random documents per source (head, middle, tail) to <samples_dir>/<source>.txt
for reading by eye. Deterministic (fixed random seed).
"""
import collections, json, os, random, re, sys
from bgtext import CYR, FOREIGN, WORD, is_bg_word, is_bulgarian

FINAL, REPORT, SAMPLES = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(SAMPLES, exist_ok=True)
LAT = re.compile(r"^[A-Za-zÀ-ɏ]+$")
TRANSLIT = set("i na da se za ot che ne sa pri kato po sam si shte ima tova kak mnogo samo veche oshte "
               "sega tuk ili kogato zashto blagodarya molya dobre".split()) - {"i", "na", "da", "se", "po", "si", "sam"}
CHECKS = [
    ("broken character (U+FFFD, private use, control)", re.compile("[�-\x00-\x08\x0b-\x1f\x7f-\x9f]")),
    ("HTML tag", re.compile(r"</?[a-zA-Z][a-zA-Z0-9]*(?:\s[^<>]*)?>")),
    ("HTML entity", re.compile(r"&(?:[a-zA-Z]{2,8}|#\d{2,5});")),
    ("wiki markup", re.compile(r"\[\[|\]\]|\{\{|\}\}|'''|^==|<ref|\|\s*(?:thumb|мини)")),
    ("URL", re.compile(r"https?://|www\.[a-z]")),
    ("e-mail address", re.compile(r"[\w.-]+@[\w-]+\.[a-z]{2,}")),
    ("Bulgarian word over 30 letters", re.compile(r"[а-яА-Я]{31,}")),
    ("letters spaced out (П Р О Т О К О Л)", re.compile(r"(?:(?<=\s)|^)(?:[А-Я] ){4,}[А-Я](?=\s|$|[:.])")),
    ("hyphenation debris (сло- во)", re.compile(r"[а-я]{2,}- [а-я]{2,}")),
    ("glued sentences (край.Начало)", re.compile(r"[а-я]{3,}\.[А-Я][а-я]{2,}")),
    ("old-spelling letter (ѣ ѫ ѭ ѧ ѩ)", re.compile(r"[ѣѢѫѪѭѬѧѦѩѨ]")),
    ("letter of another Cyrillic alphabet", FOREIGN),
]

def pct(a, b): return f"{100 * a / b:.3f}%" if b else "-"

out = ["# Validation of the assembled Bulgarian corpus\n",
       "Read from the final text only. \"Words\" are words in the Bulgarian alphabet.\n"]
size = ["| Source | Documents | Paragraphs | Words | Words per document: 5% / median / 95% | Documents under 50 words |", "|---|---|---|---|---|---|"]
lang = ["| Source | Words not in the Bulgarian alphabet | of them Latin-script | Paragraphs under the 90% rule | Paragraphs with 3 or more transliterated words |", "|---|---|---|---|---|"]
gaps = ["| Source | Paragraphs over 1,000 words | Words in them | Paragraphs with line breaks inside | Documents of one paragraph (over 300 words) |", "|---|---|---|---|---|"]
chk = ["| Source | " + " | ".join(n for n, _ in CHECKS) + " |", "|---" * (len(CHECKS) + 1) + "|"]
detail, TOT = [], collections.Counter()
rnd = random.Random(795)
for f in sorted(os.listdir(FINAL)):
    if not f.endswith(".jsonl"): continue
    s = f[:-6]
    c, hits, ex = collections.Counter(), collections.Counter(), {}
    latin, reps, perdoc, sample = collections.Counter(), collections.Counter(), [], []
    for i, line in enumerate(open(f"{FINAL}/{f}", encoding="utf-8")):
        d = json.loads(line); t = d["text"]
        paras = t.split("\n\n"); dw = 0
        for p in paras:
            ws = WORD.findall(p); bg = sum(1 for w in ws if is_bg_word(w)); dw += bg
            c["paras"] += 1; c["words"] += bg; c["other"] += len(ws) - bg
            lat = [w for w in ws if LAT.match(w)]; c["latin"] += len(lat); latin.update(lat)
            if not is_bulgarian(p): c["under90"] += 1; ex.setdefault("under90", (d["id"], p[:160]))
            if sum(1 for w in lat if w.lower() in TRANSLIT) >= 3: c["translit"] += 1; ex.setdefault("translit", (d["id"], p[:160]))
            if bg > 1000: c["long"] += 1; c["longw"] += bg
            if "\n" in p: c["inner"] += 1
            if bg >= 6: reps[p if len(p) < 200 else p[:200]] += 1
            for n, r in CHECKS:
                m = r.search(p)
                if m: hits[n] += 1; ex.setdefault(n, (d["id"], p[max(0, m.start() - 60):m.end() + 60].replace("\n", " / ")))
        c["docs"] += 1; perdoc.append(dw)
        if dw < 50: c["under50"] += 1
        if len(paras) == 1 and dw > 300: c["onepar"] += 1
        if len(sample) < 12: sample.append(d)
        elif rnd.random() < 12 / (i + 1): sample[rnd.randrange(12)] = d
    if len(reps) > 3_000_000: reps = collections.Counter(dict(reps.most_common(1000)))
    perdoc.sort(); n = len(perdoc); q = lambda x: perdoc[min(n - 1, int(x * n))] if n else 0
    size.append(f"| {s} | {c['docs']:,} | {c['paras']:,} | {c['words']:,} | {q(.05):,} / {q(.5):,} / {q(.95):,} | {c['under50']:,} |")
    lang.append(f"| {s} | {c['other']:,} ({pct(c['other'], c['words'] + c['other'])}) | {c['latin']:,} | {c['under90']:,} | {c['translit']:,} |")
    gaps.append(f"| {s} | {c['long']:,} | {c['longw']:,} ({pct(c['longw'], c['words'])}) | {c['inner']:,} | {c['onepar']:,} |")
    chk.append(f"| {s} | " + " | ".join(f"{hits[n]:,} ({pct(hits[n], c['paras'])})" for n, _ in CHECKS) + " |")
    detail.append(f"\n### {s}\n\nMost frequent Latin-script words: " + ", ".join(f"{w} {k:,}" for w, k in latin.most_common(15)) + "\n")
    detail.append("Examples (document id, text):\n")
    for k, (did, txt) in ex.items(): detail.append(f"- {k}: `{did}` {txt!r}")
    detail.append("\nMost frequent paragraphs of 6 words or more:\n")
    for p, k in reps.most_common(12): detail.append(f"- {k:,} × {p[:150]!r}")
    for k in ("docs", "paras", "words", "other"): TOT[k] += c[k]
    with open(f"{SAMPLES}/{s}.txt", "w", encoding="utf-8") as o:
        for d in sample:
            t = d["text"]; m = len(t) // 2
            o.write(f"\n===== {d['id']}  {d.get('title', '')[:100]}  ({len(t):,} characters)\n--- head\n{t[:1200]}\n--- middle\n{t[m:m + 800]}\n--- tail\n{t[-800:]}\n")
    print(s, dict(c), flush=True)
size.append(f"| **Total** | {TOT['docs']:,} | {TOT['paras']:,} | {TOT['words']:,} | | |")
out += ["## Size\n"] + size + ["\n## Language and script (rules 3, 6, 11)\n"] + lang + \
       ["\n## Paragraph gaps (rule 12)\n"] + gaps + ["\n## Text quality and leftover markup (rule 5): paragraphs with a hit\n"] + chk + \
       ["\n## Details per source"] + detail
open(REPORT, "w", encoding="utf-8").write("\n".join(out) + "\n")
