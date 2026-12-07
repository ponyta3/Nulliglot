"""Shared helpers for cleaning the Bulgarian sources (rule 11: the paragraph filter)."""
import re

CYR = re.compile(r"[Ѐ-ӿ]")
WORD = re.compile(r"[^\W\d_]+")                      # a run of letters of any script
# Cyrillic letters that Bulgarian does not use: Russian, Ukrainian, Belarusian, Serbian, Macedonian
# and the Turkic and Caucasian extensions. The letters of the pre-1945 Bulgarian spelling
# (ѣ, ѫ, ѭ, ѧ, ѩ, і before 1921) are allowed, because Wikisource keeps old editions as printed.
FOREIGN = re.compile(r"[ыэёЫЭЁєїґЄЇҐўЎјљњћђџќѓЈЉЊЋЂЏЌЃҐ-ӿ]")


def is_bg_word(w):
    return bool(CYR.search(w)) and not FOREIGN.search(w) and all("Ѐ" <= c <= "ӿ" for c in w)


def nwords(s):
    return sum(1 for w in WORD.findall(s) if is_bg_word(w))


def tidy(s):
    s = s.replace("‌", "").replace("‍", "").replace("­", "").replace("﻿", "")
    s = s.replace("‎", "").replace("‏", "")
    s = re.sub(r"[ \t  -​　]+", " ", s)
    s = re.sub(r"\(\s*[,;:–—-]*\s*\)", "", s)              # brackets emptied by a dropped template
    s = re.sub(r"\(\s*[,;]\s*", "(", s)
    s = re.sub(r"\s+([,.;:!?)])", r"\1", s)
    return re.sub(r" {2,}", " ", s).strip()


def is_bulgarian(par, share=0.9):
    """True when the paragraph is Bulgarian text: at least `share` of its words are written in
    the Bulgarian alphabet (so a few Latin names are allowed), it has at least 3 Cyrillic
    letters, and Cyrillic letters are at least half of all non-space characters (this drops
    tables of numbers and formulae)."""
    words = WORD.findall(par)
    bg = sum(1 for w in words if is_bg_word(w))
    letters = len(CYR.findall(par))
    return (letters >= 3 and bool(words) and bg >= share * len(words)
            and letters >= 0.5 * len(re.sub(r"\s", "", par)))
