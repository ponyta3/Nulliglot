"""Glyph shape signatures: identify a glyph by its outline (advance, ink box, contour count, area) so that
  * a table for one encoding can be re-keyed for another encoding of the same typeface (Anu 6 -> Anu 7), and
  * glyphs of subsets that lost both ToUnicode and glyph names can still be given their legacy code."""
def sig(g):
    """g = (name, adv, xmin, ymin, xmax, ymax, ncont, area)"""
    return tuple(g[1:8])

def close(a, b, tol=4, atol=0.035):
    if a[5] != b[5]: return False
    if any(abs(x - y) > tol for x, y in zip(a[:5], b[:5])): return False
    return abs(a[6] - b[6]) <= max(60, atol * max(a[6], b[6]))

class Library:
    """typeface -> list of (signature, code) learnt from fonts whose encoding is known."""
    def __init__(self): self.faces = {}
    def add(self, face, glyphs, code_of):
        L = self.faces.setdefault(face, {})
        for gid, g in glyphs.items():
            if g[2] == g[4] and g[3] == g[5]: continue           # no ink
            c = code_of(g)
            if c is not None: L.setdefault(sig(g), set()).add(c)
    def match(self, face, g):
        L = self.faces.get(face, {}); s = sig(g)
        if s in L: return L[s]
        out = set()
        for k, v in L.items():
            if close(k, s): out |= v
        return out
    def best_face(self, glyphs):
        best = (0, None)
        for face in self.faces:
            n = sum(1 for g in glyphs.values() if not (g[2] == g[4] and g[3] == g[5]) and len(self.match(face, g)) == 1)
            if n > best[0]: best = (n, face)
        return best
