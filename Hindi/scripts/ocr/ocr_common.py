"""Shared by the OCR scripts: label text, output units, line images, error counts.

The readers are Hindi-only. A line is used only if, after normalising, every character is a
Devanagari letter or sign, a digit, a space or punctuation. Lines with Latin letters or any other
script are left out of training, and at reading time such lines cannot be written at all.
"""
import hashlib, io, re, unicodedata
import numpy as np
import regex
from PIL import Image

HEIGHT = 64                 # every line image is scaled to this height
MAX_WIDTH = 2048            # wider lines are not read
_MAP = str.maketrans({"‘": "'", "’": "'", "“": '"', "”": '"', "–": "-", "—": "-", "―": "-", " ": " ", "…": "...",
                      "‌": None, "‍": None, "​": None, "﻿": None, "­": None})
_OTHER = regex.compile(r"[^\p{Devanagari}\p{Common}\p{Inherited}]")
_DEVA = regex.compile(r"\p{Devanagari}")
_WS = re.compile(r"\s+")
_WORDS = regex.compile(r"[\p{Devanagari}\p{M}]+")

def norm_label(t):
    """Text as the readers write it: composed form, plain quotes and dashes, no invisible joiners."""
    return _WS.sub(" ", unicodedata.normalize("NFC", t).translate(_MAP)).strip()

def hindi_only(t):
    return bool(_DEVA.search(t)) and not _OTHER.search(t)

def units(t, kind):
    """Split a label into output units: single characters, or aksharas (written syllables)."""
    return list(t) if kind == "char" else regex.findall(r"\X", t)

def shingles(t):
    w = _WORDS.findall(t)
    return [hash((w[i], w[i + 1], w[i + 2])) for i in range(len(w) - 2)]

def is_val_book(source_file):
    """About one book in twenty is kept out of training to measure the readers on unseen books."""
    return int(hashlib.md5(str(source_file).encode("utf-8")).hexdigest(), 16) % 20 == 0

def load_vocab(path):
    """Index 0 is the CTC blank."""
    return ["<blank>"] + [l.rstrip("\n").split("\t")[0] for l in open(path, encoding="utf-8") if l.rstrip("\n")]

def load_line(data):
    """Bytes or PIL image -> grey PIL image of height HEIGHT (dark text on light paper), or None if too wide."""
    im = data if isinstance(data, Image.Image) else Image.open(io.BytesIO(data))
    im = im.convert("L")
    if im.height != HEIGHT:
        im = im.resize((max(8, round(im.width * HEIGHT / im.height)), HEIGHT), Image.BILINEAR)
    return im if im.width <= MAX_WIDTH else None

def to_array(im):
    """PIL grey image -> float array, 0 for paper and 1 for ink, so padding with 0 is blank paper."""
    return 1.0 - np.asarray(im, dtype=np.float32) / 255.0

def edits(a, b):
    """Levenshtein distance between two sequences."""
    if len(a) < len(b): a, b = b, a
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        cur = [i]
        for j, y in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (x != y)))
        prev = cur
    return prev[-1]
