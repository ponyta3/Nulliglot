#!/usr/bin/env python3
"""Alutiiq church books in Cyrillic (asna.ca digital typesetting) -> one text file per book.

Input : data/raw/asna/*.pdf   (typed PDFs, no OCR; downloaded 7 Dec 2026 from asna.ca/alaskan-texts)
Output: data/clean/asna/<book>.txt   title line, then paragraphs separated by one empty line
        data/clean/asna.log          counts per book and every character that was not decoded

Two kinds of file:
  * Tyzhnov 1847-1848 (Gospel of Matthew, catechism, primer): the Alutiiq text is set in a Church
    Slavonic font at 18 pt, with the "HIP" key layout (digits are accents, Latin letters are old
    letters). The Church Slavonic parallel text is the same font at 12 pt and is not taken.
  * Larionov 1855-1867 (primer and prayer book): typed in Unicode in two columns, Alutiiq on the
    left, Russian on the right. Only the left column at 14 pt is taken.

Decoding (checked against page images):
  stress and breathing marks (1 2 4 5 ~ @ $ and 3 # after a vowel) are removed;
  y Y -> у,  z s S љ -> я,  h -> ы,  Ѓ Ґ -> А,  i -> і,  { -> ў;
  к + small raised mark -> ҟ,   ¬ -> ҥ,   у + breve -> ў;
  3 or # after л х г (Tyzhnov) and ] after л х г (Larionov) -> ӆ ҳ ӷ  (one letter for both books);
  6 after г -> г + U+0311 (kept as printed);
  verse and item numbers (Slavonic numerals with a titlo) and footnote stars are removed.
No model is used anywhere (condition 2).
"""
import collections
import pathlib
import re
import sys

import pymupdf

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "data/raw/asna"
OUT = ROOT / "data/clean/asna"

BOOKS = [  # file, kind, title
    ("matthew_1848", "hip", "Holy Gospel according to St. Matthew, Ilya Tyzhnov, St. Petersburg 1848"),
    ("catechism_1847", "hip", "Sacred History and Christian Catechism, Ilya Tyzhnov, St. Petersburg 1847"),
    ("primer_1848", "hip", "Aleut-Kodiak Primer, Ilya Tyzhnov, St. Petersburg 1848"),
    ("larionov_primer_1855", "uni", "Primer and Prayerbook, Constantine Larionov, manuscript 1855-1867"),
]

CYR = "Ѐ-ҁҊ-ԯ"
WORD = re.compile(f"[{CYR}̑]+")
VOWELS = "аеиоуыэюяіАЕИОУЫЭЮЯІўЎ"
HOOK = {"л": "ӆ", "х": "ҳ", "г": "ӷ", "Л": "Ӆ", "Х": "Ҳ", "Г": "Ӷ"}
SIMPLE = {"y": "у", "Y": "у", "z": "я", "Z": "Я", "s": "я", "S": "я", "љ": "я", "Љ": "Я", "h": "ы",
          "Ѓ": "А", "i": "і", "1": "", "2": "", "4": "", "5": "", "~": "", "@": "", "$": "", "^": "",
          "*": "", "o": "о", "{": "ў", "Ґ": "А"}
# a Slavonic numeral: letters with a titlo (7) or one of the ready-made titlo letters, then a full stop
NUMERAL = re.compile(r"(?<!\S)(?:[а-яА-Яіiєѕfl]{0,2}[7№G}‹l][7а-яіiєѕf]{0,3}|[взєѕf])\.(?=\s|$)")
ENDS = ".!?"


def hip_line(spans, unknown):
    """Alutiiq text of one line of a Tyzhnov book, still with numerals; '' if the line has none."""
    out, end = [], None
    for s in spans:
        font, size, text = s["font"], s["size"], s["text"]
        if font.endswith("50A280t00"):                       # breve glyph, follows у
            if out and out[-1] in "уУ":
                out[-1] = "ў" if out[-1] == "у" else "Ў"
                end = max(end or 0, s["bbox"][2])
            continue
        if font.endswith("44E448t00"):
            if "¬" in text:
                if end is not None and s["bbox"][0] - end > 2 and out and out[-1] != " ":
                    out.append(" ")
                out.extend("ҥ" for ch in text if ch == "¬")
                end = s["bbox"][2]
            continue
        if not font.endswith("484830t00"):
            continue
        if size < 12.5:                                      # the small raised mark on к (or a star)
            if out and 10 <= size and "2" in text and out[-1] in "кК":
                out[-1] = "ҟ" if out[-1] == "к" else "Ҟ"
                end = max(end or 0, s["bbox"][2])
            continue                                         # 12 pt and below: Church Slavonic
        if not 16.5 <= size <= 19.5:
            continue                                         # headings, letter tables
        if end is not None and s["bbox"][0] - end > 2 and out and out[-1] != " " and text[:1] != " ":
            out.append(" ")                                  # words set as separate pieces
        out.extend(text)
        end = s["bbox"][2]
    return "".join(out)


def hip_decode(raw, unknown):
    raw = NUMERAL.sub(" ", raw)
    out = []
    for ch in raw:
        prev = out[-1] if out else ""
        if ch in "3#":
            if prev in HOOK:
                out[-1] = HOOK[prev]
        elif ch == "6":
            if prev in "гГ":
                out.append("̑")
        elif ch in SIMPLE:
            out.append(SIMPLE[ch])
        else:
            if not (re.match(f"[{CYR}]", ch) or ch in " .,;:!?()-–…„\u00a0"):
                unknown[ch] += 1
                continue
            out.append(ch)
    return re.sub(r"\s+", " ", "".join(out)).strip()


def join_lines(lines):
    """Lines of one block -> one string. A hyphen at a line end is a word wrap, unless it follows ъ
    (ъ ends a word, so that hyphen joins two words and stays)."""
    text = ""
    for ln in lines:
        ln = ln.strip()
        if not ln:
            continue
        if text.endswith("-") and not text.endswith(("ъ-", "ь-")):
            text = text[:-1] + ln
        elif text.endswith("-"):
            text += ln
        else:
            text += (" " if text else "") + ln
    return text


def hip_book(pdf, unknown):
    pars, cur = [], ""
    for page in pdf:
        for b in page.get_text("dict")["blocks"]:
            raw = join_lines([hip_line(l["spans"], unknown) for l in b.get("lines", [])])
            if not raw.strip():
                continue
            starts_item = bool(NUMERAL.match(raw.strip()))
            if cur and (starts_item or cur.rstrip()[-1:] in ENDS):
                pars.append(cur)
                cur = ""
            if cur.endswith("-") and not cur.endswith(("ъ-", "ь-")):
                cur = cur[:-1] + raw.strip()
            else:
                cur += (" " if cur else "") + raw.strip()
    if cur:
        pars.append(cur)
    pars = [hip_decode(p, unknown) for p in pars]
    # the imprint line and the ornaments of the title page
    return [re.sub(r"(?<!\S)ҥ(?!\S)", " ", p.replace("С. ПЕТЕРБУРГЪ", " ")).strip() for p in pars]


def uni_book(pdf, unknown):
    pars, cur = [], ""
    for page in pdf:
        edge = page.rect.width / 2 + 22                   # the left column ends at 325 of 612 pt
        for b in page.get_text("dict")["blocks"]:
            lines = []
            for l in b.get("lines", []):
                t, end = "", None
                for s in l["spans"]:
                    if not (13.5 <= s["size"] <= 14.5 and s["bbox"][0] < edge):
                        continue
                    if end is not None and s["bbox"][0] - end > 2 and t[-1:] != " ":
                        t += " "                              # words set as separate pieces
                    t += s["text"]
                    end = s["bbox"][2]
                lines.append(t)
            raw = join_lines(lines)
            if not raw.strip() or re.search("[A-Za-z]{2}", raw):
                continue
            if cur and cur.rstrip()[-1:] in ENDS + ":":
                pars.append(cur)
                cur = ""
            if cur.endswith("-"):
                cur = cur[:-1] + raw.strip()
            else:
                cur += (" " if cur else "") + raw.strip()
    if cur:
        pars.append(cur)
    out = []
    for p in pars:
        p = re.sub(r"([лхгЛХГ])\]", lambda m: HOOK[m.group(1)], p)
        p = p.replace("ҝ", "ҟ")
        p = re.sub(r"\S*\[\.\.\.\]\S*", " ", p)               # a word with a gap in the manuscript
        p = re.sub(r"\(\d+\)", " ", p)                         # page numbers
        p = re.sub(r"^\s*\d+\.\s*", "", p)                    # item numbers
        p = re.sub("[\x90-\x93]", "", p)
        for ch in set(re.findall(f"[^{CYR}\\s.,;:!?()–-]", p)):
            unknown[ch] += p.count(ch)
        out.append(re.sub(r"\s+", " ", p).strip())
    return out


RUSSIAN = re.compile("[ѣщцфѢЩЦФ]|ій\\b|ія\\b")
# Tyzhnov writes Alutiiq without these letters; a word that has one is Russian or Church Slavonic
NOT_TYZHNOV = re.compile("[осрбцщфёэѣџќєѕОСРБЦЩФЁЭѢ]")


def keep(par, kind="uni"):
    """Drops what is not running Alutiiq text: letter and syllable tables, Russian lines, fragments."""
    words = WORD.findall(par)
    if len(words) < 3:
        return "short"
    if sum(len(w) <= 3 for w in words) / len(words) > 0.6 and len(words) >= 8:
        return "syllable table"
    if len(re.findall("[,.]", par)) / len(words) > 0.5 and len(words) >= 8:
        return "word list"
    if len(RUSSIAN.findall(par)) / len(words) > 0.15:
        return "russian"
    if kind == "hip" and sum(bool(NOT_TYZHNOV.search(w)) for w in words) / len(words) > 0.15:
        return "russian"
    if len(re.findall("[A-Za-z0-9]", par)) > 0.1 * len(par):
        return "not decoded"
    return ""


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    log = []
    total = 0
    for name, kind, title in BOOKS:
        unknown = collections.Counter()
        pdf = pymupdf.open(RAW / f"{name}.pdf")
        pars = hip_book(pdf, unknown) if kind == "hip" else uni_book(pdf, unknown)
        dropped = collections.Counter()
        kept = []
        for p in pars:
            why = keep(p, kind)
            if why:
                dropped[why] += 1
                dropped[why + " (words)"] += len(WORD.findall(p))
            else:
                kept.append(p)
        words = sum(len(WORD.findall(p)) for p in kept)
        total += words
        (OUT / f"{name}.txt").write_text(title + "\n\n" + "\n\n".join(kept) + "\n", encoding="utf-8")
        log.append(f"{name}\tparagraphs {len(kept)}\twords {words}\tlongest {max(len(WORD.findall(p)) for p in kept)}"
                   f"\tdropped {dict(dropped)}\tnot decoded {dict(unknown)}")
    log.append(f"total words\t{total}")
    # final corpus: the four books in order, a paragraph that repeats word for word is kept once
    seen, final = set(), []
    for name, _, _ in BOOKS:
        for par in (OUT / f"{name}.txt").read_text(encoding="utf-8").split("\n\n")[1:]:
            key = " ".join(WORD.findall(par.lower()))
            if key and key not in seen:
                seen.add(key)
                final.append(par.strip())
    (ROOT / "data/final").mkdir(exist_ok=True)
    (ROOT / "data/final/alutiiq_corpus.txt").write_text("\n\n".join(final) + "\n", encoding="utf-8")
    words = sum(len(WORD.findall(par)) for par in final)
    log.append(f"final corpus\tparagraphs {len(final)}\twords {words}\taverage {words / len(final):.1f} words a paragraph")
    (ROOT / "data/clean/asna.log").write_text("\n".join(log) + "\n", encoding="utf-8")
    print("\n".join(log))


if __name__ == "__main__":
    sys.exit(main())
