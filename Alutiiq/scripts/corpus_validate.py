#!/usr/bin/env python3
"""Checks on the cleaned Alutiiq books and the final corpus -> survey/validation.md.

Per book: paragraphs, words, word types, paragraph lengths, the share of paragraphs that pass the
script rule (condition 11: at least 90% of the words in Cyrillic), every character that is not a
basic Cyrillic letter, leftover Latin letters and digits, the commonest words and three sample
paragraphs. No model is used.
"""
import collections
import pathlib
import re
import unicodedata

ROOT = pathlib.Path(__file__).resolve().parent.parent
CYR = "Ѐ-ҁҊ-ԯ"
MARKS = "̄̈̑̓"
WORD = re.compile(f"[{CYR}{MARKS}]+")
ANYWORD = re.compile(r"[^\W\d_]+")
BASIC = re.compile("[а-яА-Я\\s]")


def name(ch):
    return f"{ch} (U+{ord(ch):04X} {unicodedata.name(ch, '?').lower()})"


def report(title, pars):
    words = [w for p in pars for w in WORD.findall(p)]
    lens = sorted(len(WORD.findall(p)) for p in pars)
    passing = sum(len(WORD.findall(p)) >= 0.9 * max(1, len(ANYWORD.findall(p.replace("̓", "").replace("̑", "").replace("̄", "")))) for p in pars)
    chars = collections.Counter(ch for p in pars for ch in p if not BASIC.match(ch))
    latin = sum(len(re.findall("[A-Za-z]", p)) for p in pars)
    digits = [p for p in pars if re.search(r"\d", p)]
    top = collections.Counter(w.lower() for w in words).most_common(15)
    out = [f"## {title}", "",
           f"- paragraphs {len(pars):,}; words {len(words):,}; word types {len(set(w.lower() for w in words)):,}",
           f"- words in a paragraph: median {lens[len(lens) // 2]}, 90% under {lens[int(len(lens) * 0.9)]}, longest {lens[-1]}",
           f"- paragraphs passing the 90% Cyrillic rule: {passing:,} of {len(pars):,}",
           f"- Latin letters left: {latin}; paragraphs with a digit: {len(digits)}",
           "- characters other than the basic Cyrillic letters: " + "; ".join(f"{name(c)} {n:,}" for c, n in chars.most_common()),
           "- commonest words: " + ", ".join(f"{w} {n}" for w, n in top), "", "Samples:", ""]
    step = max(1, len(pars) // 3)
    out += [f"> {p}\n" for p in pars[step // 2::step][:3]]
    return out


def main():
    lines = ["# Alutiiq corpus: validation report", "",
             "Written by `scripts/corpus_validate.py` from `data/clean/asna/` and `data/final/`.", ""]
    for f in sorted((ROOT / "data/clean/asna").glob("*.txt")):
        title, *pars = [p.strip() for p in f.read_text(encoding="utf-8").split("\n\n") if p.strip()]
        lines += report(title, pars)
    final = [p.strip() for p in (ROOT / "data/final/alutiiq_corpus.txt").read_text(encoding="utf-8").split("\n\n") if p.strip()]
    lines += report("Final corpus (after removal of repeated paragraphs)", final)
    (ROOT / "survey/validation.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(l for l in lines if l.startswith(("## ", "- paragraphs", "- Latin", "- characters"))))


if __name__ == "__main__":
    main()
