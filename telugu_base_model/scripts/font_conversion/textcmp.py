"""Token normalisation and split-tolerant word alignment. toks/dehyphen/region_cost follow the OCR pilot's textnorm.py / score.py
(same conventions, so numbers are comparable with the earlier OCR benchmark)."""
import re, unicodedata
from rapidfuzz.distance import Levenshtein as L
TE = re.compile(r"[ఀ-౿]"); PUA = re.compile(r"[-�]")
_ZW = re.compile(r"[​-‏⁠﻿­]")

def dehyphen(t): return re.sub(r"(?<=[ఀ-౿])[-‐‑­=]+[ \t]*\n[ \t]*(?=[ఀ-౿])", "", t)

def toks(t):
    """NFC, zero-width removed, punctuation -> space. Letters, marks, digits (and private-use = unmapped glyphs) kept."""
    t = _ZW.sub("", unicodedata.normalize("NFC", t))
    return "".join(c if (unicodedata.category(c)[0] in "LMN" or "" <= c <= "" or c == "�") else " " for c in t).split()

def region_cost(R, H):
    """Edit cost between word lists; a group of 1-3 words whose letters equal a group of 1-3 words on the other side is free."""
    n, m = len(R), len(H); INF = 10 ** 9
    D = [[INF] * (m + 1) for _ in range(n + 1)]; D[0][0] = 0
    for i in range(n + 1):
        for j in range(m + 1):
            d = D[i][j]
            if d >= INF: continue
            if i < n and D[i + 1][j] > d + 1: D[i + 1][j] = d + 1
            if j < m and D[i][j + 1] > d + 1: D[i][j + 1] = d + 1
            if i < n and j < m:
                c = d + (R[i] != H[j])
                if D[i + 1][j + 1] > c: D[i + 1][j + 1] = c
                for a in (1, 2, 3):
                    if i + a > n: break
                    ra = "".join(R[i:i + a])
                    for b in (1, 2, 3):
                        if j + b > m or (a == 1 and b == 1): continue
                        if ra == "".join(H[j:j + b]) and D[i + a][j + b] > d: D[i + a][j + b] = d
    return D[n][m]

def regions(ref, hyp):
    """Maximal non-equal regions of the word alignment: list of (i1, i2, j1, j2, cost)."""
    out = []; ops = L.opcodes(ref, hyp); k = 0; ops = [(o.tag, o.src_start, o.src_end, o.dest_start, o.dest_end) for o in ops]
    while k < len(ops):
        if ops[k][0] == "equal": k += 1; continue
        k2 = k
        while k2 < len(ops) and ops[k2][0] != "equal": k2 += 1
        i1, j1, i2, j2 = ops[k][1], ops[k][3], ops[k2 - 1][2], ops[k2 - 1][4]
        c = region_cost(ref[i1:i2], hyp[j1:j2]) if i2 - i1 <= 40 and j2 - j1 <= 40 else max(i2 - i1, j2 - j1)
        out.append((i1, i2, j1, j2, c)); k = k2
    return out
