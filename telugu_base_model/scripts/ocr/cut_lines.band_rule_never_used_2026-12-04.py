# NOT USED. Laptop draft of 4 Dec 2026, 12:02, with the "one band height" rule (BAND). It was
# written one minute after cut_lines.py was put on Hopper, never copied there and never tested.
# Every OCR run used cut_lines.py (Hopper version, no BAND rule). Kept only as a record.
"""Cut a scanned book page into text lines. No trained model is used: only image arithmetic.

    python cut_lines.py <page image or folder of images> <out_dir> [--debug]

As a module:  lines, info = cut_page(grey)      grey: 2-D uint8 array, dark text on light paper
  lines: reading order; each is dict(image=<PIL "L", height 64>, box=(x0, y0, x1, y1) in the
         straightened page, col=<column number>)
  info:  angle (degrees the page was turned), char (typical letter height in pixels), pitch,
         columns, and what was thrown away (borders, rules, pictures, specks).

Steps
  1. Very large scans are reduced so the longer side is at most 3600 pixels.
  2. Ink is separated from paper with a local threshold (Sauvola), which follows uneven paper.
  3. Connected ink blobs are measured. Thrown away: blobs touching the scan edge that are long
     (black borders, the shadow of the book gutter), blobs much larger than a letter
     (pictures with everything inside them; frames and table rulings alone), long thin rules.
  4. Skew is found by turning the ink and keeping the angle at which the rows are sharpest
     (-5 to +5 degrees), then the page is turned and steps 2 and 3 are repeated.
  5. Two columns are accepted only when a white gutter (or a vertical rule) runs down the
     middle AND the left part ends flush against it, as justified prose does. Verse printed
     in two half-lines has a ragged left half and stays one column, so half-lines are not
     read out of order.
  6. In each column the rows are added up. Every text line gives a peak; a peak closer to a
     stronger peak than 1.25 letter heights, or than 0.62 of the usual distance between
     lines, is the vowel signs above or the subscript consonants below that line, not a line.
  7. Every blob is given to one line: a letter to the line whose band it lies in, a small
     blob between two lines (subscript consonant, vowel sign, comma) to the line above,
     because Telugu hangs its subscripts below the line, unless it sits right on top of
     the line below. A blob that joins two lines (touching letters) is cut at the emptiest row
     between them.
  8. A line image is the rectangle around the line's own band (the rows that hold the body
     of the letters) plus fixed margins above and below, in which all ink that belongs to
     other lines is painted out. Lines in the page's ordinary type all get the same band
     height, so that they reach the readers at one size. The paper is made white and the
     image is reduced to height 64. Band and margins follow the line images the readers
     were trained on (band about 26 of 64 rows, 0.65 band heights above, 0.85 below).
"""
import argparse, glob, json, os
import cv2
import numpy as np
from PIL import Image

HEIGHT = 64
MAX_SIDE = 3600
SAUVOLA_K = 0.2
TOP, BOTTOM = 0.65, 0.85          # margins above and below a line's band, in band heights
SIDE_L, SIDE_R = 0.05, 0.10       # margins left and right, in crop heights
MASK, WHITEN = True, True         # paint out the ink of other lines; make the paper white
BAND = True                       # one band height for the ordinary type of a page


def binarise(g, win):
    f = g.astype(np.float32)
    m = cv2.boxFilter(f, -1, (win, win), borderType=cv2.BORDER_REFLECT)
    v = cv2.boxFilter(f * f, -1, (win, win), borderType=cv2.BORDER_REFLECT) - m * m
    s = np.sqrt(np.maximum(v, 0))
    bw = (f < m * (1 + SAUVOLA_K * (s / 128 - 1))) & (s > 6)          # flat paper has no ink
    return bw.astype(np.uint8)


def blobs(bw):
    """Label the ink, measure the letter height, and mark what is not text.
    Returns labels, stats, keep (bool per label), char height, counts of dropped things, vertical rules."""
    H, W = bw.shape
    n, lab, st, _ = cv2.connectedComponentsWithStats(bw, connectivity=8)
    x, y, w, h, area = st[:, 0], st[:, 1], st[:, 2], st[:, 3], st[:, 4]
    ok = (area >= 10) & (h >= 6) & (w >= 4) & (h < H / 8) & (w < W / 4); ok[0] = False
    if ok.sum() < 5:
        return lab, st, np.zeros(n, bool), 0, {}, []
    big = np.sort(area[ok])[len(area[ok]) // 2]
    c = float(np.median(h[ok & (area >= big)]))                       # typical letter height
    keep = np.ones(n, bool); keep[0] = False
    edge = (x <= 1) | (y <= 1) | (x + w >= W - 1) | (y + h >= H - 1)
    border = edge & ((w > 0.25 * W) | (h > 0.25 * H)); border[0] = False
    hrule = (w > 10 * c) & (h < 0.45 * c)
    vrule = (h > 6 * c) & (w < 0.6 * c)
    huge = ((h > 5 * c) | ((w > 14 * c) & (h > 1.6 * c) & (area > 0.5 * w * h))) & ~hrule & ~vrule
    dust = area < max(4, 0.006 * c * c); dust[0] = False
    for m in (border, hrule, vrule, huge, dust): keep &= ~m
    keep[0] = False
    # everything inside a picture or frame goes with it
    for i in np.nonzero((huge | border) & ~hrule & ~vrule)[0]:
        if i == 0 or w[i] < 3 * c or h[i] < 3 * c: continue
        if area[i] < 0.25 * w[i] * h[i]: continue                     # a frame or ruled table, not a picture: the text inside stays
        cx, cy = x + w / 2, y + h / 2
        keep &= ~((cx > x[i]) & (cx < x[i] + w[i]) & (cy > y[i]) & (cy < y[i] + h[i]))
    dropped = dict(borders=int(border.sum()), rules=int((hrule | vrule).sum()), pictures=int((huge & ~border).sum()),
                   specks=int(dust.sum()))
    vr = [(int(x[i] + w[i] // 2), int(y[i]), int(y[i] + h[i])) for i in np.nonzero(vrule)[0]]
    return lab, st, keep, c, dropped, vr


def skew(bw):
    """Angle (degrees, counter-clockwise positive) by which to turn the page so that the lines are level."""
    H, W = bw.shape
    s = 900.0 / max(H, W)
    small = cv2.resize(bw * 255, None, fx=s, fy=s, interpolation=cv2.INTER_AREA) if s < 1 else bw * 255
    h, w = small.shape; centre = (w / 2, h / 2)
    def sharp(a):
        r = cv2.warpAffine(small, cv2.getRotationMatrix2D(centre, a, 1.0), (w, h), flags=cv2.INTER_LINEAR)
        p = r.sum(1, dtype=np.float64)
        return float(((p[1:] - p[:-1]) ** 2).sum())
    best = 0.0
    for lo, hi, step in ((-5, 5, 0.5), (-0.5, 0.5, 0.1), (-0.1, 0.1, 0.02)):
        cand = np.arange(best + lo, best + hi + 1e-9, step)
        sc = [sharp(a) for a in cand]
        best = float(cand[int(np.argmax(sc))])
    return best if abs(best) >= 0.05 else 0.0


def smooth(p, k):
    k = max(3, int(k)) | 1
    return np.convolve(p, np.ones(k) / k, mode="same")


def bands(prof, c):
    """Text lines of one column from its row profile: list of (band top, band bottom, peak row), top to bottom,
    and the cut rows between neighbouring lines."""
    sm = smooth(prof, c / 3)
    floor = 0.4 * c
    cand = [i for i in range(1, len(sm) - 1) if sm[i] >= floor and sm[i] >= sm[i - 1] and sm[i] > sm[i + 1]]
    cand.sort(key=lambda i: -sm[i])
    def pick(radius):
        peaks = []
        for i in cand:
            if all(abs(i - j) >= radius for j in peaks): peaks.append(i)
        return sorted(peaks)
    peaks = pick(1.25 * c)
    pitch = float(np.median(np.diff(peaks))) if len(peaks) > 2 else 2.3 * c      # usual distance between lines
    peaks = pick(max(1.25 * c, 0.62 * pitch))                                    # second pass: the rows of subscripts are no lines
    if len(peaks) > 2: pitch = float(np.median(np.diff(peaks)))
    # where the lines stand wider apart than usual (large type), a faint peak between two close strong ones is still subscripts
    weak = [p for a, p, b in zip(peaks, peaks[1:], peaks[2:]) if b - a < 1.6 * pitch and sm[p] < 0.5 * min(sm[a], sm[b])]
    peaks = [p for p in peaks if p not in weak]
    cuts = []
    for a, b in zip(peaks, peaks[1:]):
        seg = sm[a:b + 1]; lowest = np.nonzero(seg <= seg.min() + 1e-6)[0]
        cuts.append(a + int(lowest[len(lowest) // 2]))
    out = []
    for k, p in enumerate(peaks):
        lo = cuts[k - 1] if k else max(0, int(p - 0.6 * pitch)); hi = cuts[k] if k < len(cuts) else min(len(sm) - 1, int(p + 0.6 * pitch))
        t = p
        while t > lo and sm[t - 1] >= 0.4 * sm[p]: t -= 1
        b = p
        while b < hi and sm[b + 1] >= 0.4 * sm[p]: b += 1
        out.append((t, b + 1, p))
    return out, cuts, pitch


def columns(clean, c, vrules):
    """Rectangles (x0, y0, x1, y1) in reading order: one, or four when the page has two columns
    (part above the columns, left column, right column, part below)."""
    H, W = clean.shape
    rows = np.nonzero(clean.sum(1))[0]; cols = np.nonzero(clean.sum(0))[0]
    if not len(rows) or not len(cols): return []
    y0, y1, x0, x1 = rows[0], rows[-1] + 1, cols[0], cols[-1] + 1
    whole = [(0, 0, W, H)]
    if x1 - x0 < 24 * c or y1 - y0 < 12 * c: return whole
    mid = clean[y0 + (y1 - y0) // 5:y1 - (y1 - y0) // 5, :]
    empty = mid.sum(0) <= 0.004 * mid.shape[0]
    best = None; i = x0
    while i < x1:
        if empty[i]:
            j = i
            while j < x1 and empty[j]: j += 1
            centre = (i + j) / 2
            if j - i >= 1.2 * c and x0 + 0.3 * (x1 - x0) < centre < x0 + 0.7 * (x1 - x0):
                if best is None or j - i > best[1] - best[0]: best = (i, j)
            i = j
        else: i += 1
    ruled = False
    for rx, ry0, ry1 in vrules:
        if x0 + 0.3 * (x1 - x0) < rx < x0 + 0.7 * (x1 - x0) and ry1 - ry0 > 0.4 * (y1 - y0):
            best = (max(x0, rx - int(c / 2)), min(x1, rx + int(c / 2))); ruled = True
    if best is None: return whole
    g0, g1 = best
    gut = clean[:, g0 + (g1 - g0) // 4:g1 - (g1 - g0) // 4 or g1].sum(1) > 0     # rows with ink inside the gutter
    centre_row = (y0 + y1) // 2; t = centre_row
    while t > y0 and not gut[t - 1]: t -= 1
    b = centre_row
    while b < y1 and not gut[b]: b += 1
    if ruled: t, b = max(y0, min(ry0 for rx, ry0, ry1 in vrules if g0 <= rx <= g1)), min(y1, max(ry1 for rx, ry0, ry1 in vrules if g0 <= rx <= g1))
    if b - t < 14 * c: return whole
    if not ruled:
        # justified prose ends flush at the gutter; the first halves of verse lines do not
        left = clean[t:b, x0:g0]; lb, _, _ = bands(left.sum(1).astype(np.float64), c)
        ends = []
        for bt, bb, _ in lb:
            xs = np.nonzero(left[bt:bb].sum(0))[0]
            if len(xs): ends.append(xs[-1])
        if len(ends) < 8: return whole
        ends = np.array(ends); edge = np.percentile(ends, 90)
        if (ends >= edge - 1.0 * c).mean() < 0.6: return whole
    cut = (g0 + g1) // 2
    out = []
    if t > y0: out.append((0, 0, W, t))
    out += [(0, t, cut, b), (cut, t, W, b)]
    if b < y1: out.append((0, b, W, H))
    return out


def own_mask(sub, top, near, shared):
    """Pixels of one line in a piece of the label image that starts at row `top`. `near` are the line's blobs;
    of a blob shared with a neighbouring line (touching letters) only the rows r0..r1 are the line's."""
    m = np.isin(sub, near)
    for i, (r0, r1) in shared:
        part = sub == i; part[max(0, r0 - top):max(0, r1 - top)] = False
        m &= ~part
    return m


def cut_page(grey, debug=False):
    g = grey
    if g.ndim == 3: g = cv2.cvtColor(g, cv2.COLOR_RGB2GRAY)
    if max(g.shape) > MAX_SIDE:
        s = MAX_SIDE / max(g.shape); g = cv2.resize(g, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    if (g < 128).mean() > 0.5: g = 255 - g                             # white text on black
    info = dict(angle=0.0, char=0, pitch=0, columns=1, lines=0, size=list(g.shape[::-1]))
    win = max(25, (g.shape[1] // 60) | 1) | 1
    bw = binarise(g, win)
    lab, st, keep, c, dropped, vr = blobs(bw)
    if c == 0: return [], info
    a = skew((keep[lab] & (bw > 0)).astype(np.uint8))
    if a:
        H, W = g.shape; paper = int(np.percentile(g, 80))
        g = cv2.warpAffine(g, cv2.getRotationMatrix2D((W / 2, H / 2), a, 1.0), (W, H), flags=cv2.INTER_CUBIC, borderValue=paper)
        bw = binarise(g, win); lab, st, keep, c, dropped, vr = blobs(bw)
        if c == 0: return [], info
    info.update(angle=round(a, 2), char=round(c, 1), dropped=dropped)
    win2 = max(15, int(1.6 * c)) | 1                                   # a window fitted to the letters keeps thin strokes
    if abs(win2 - win) > 6:
        bw = binarise(g, win2); lab, st, keep, c, dropped, vr = blobs(bw)
        if c == 0: return [], info
        info.update(char=round(c, 1), dropped=dropped)
    H, W = g.shape
    clean = (keep[lab]).astype(np.uint8)
    X, Y, Wd, Ht, AR = st[:, 0], st[:, 1], st[:, 2], st[:, 3], st[:, 4]
    CX, CY = X + Wd / 2.0, Y + Ht / 2.0
    rects = columns(clean, c, vr)
    info["columns"] = 2 if len(rects) > 1 else 1
    owner = np.full(len(st), -1, np.int32)          # line number of each blob; -2 for a blob shared by several lines
    shared = {}                                      # blob -> [(line, first row, last row)]
    lines = []                                       # dict(rect, band, col, cuts)
    pitches = []
    for col, (rx0, ry0, rx1, ry1) in enumerate(rects):
        prof = clean[ry0:ry1, rx0:rx1].sum(1).astype(np.float64)
        bs, cuts, pitch = bands(prof, c)
        if not bs: continue
        pitches.append(pitch)
        base = len(lines)
        B0 = np.array([b[0] for b in bs]) + ry0; B1 = np.array([b[1] for b in bs]) + ry0
        cutrows = [ry0] + [k + ry0 for k in cuts] + [ry1]
        for k in range(len(bs)): lines.append(dict(col=col, band=(int(B0[k]), int(B1[k])), lo=cutrows[k], hi=cutrows[k + 1]))
        ids = np.nonzero(keep & (CX >= rx0) & (CX < rx1) & (CY >= ry0) & (CY < ry1))[0]
        for i in ids:
            t, b = Y[i], Y[i] + Ht[i]
            ov = np.minimum(b, B1) - np.maximum(t, B0)
            full = np.nonzero(ov >= 0.5 * (B1 - B0))[0]
            if len(full) >= 2:
                if Ht[i] > 3.2 * pitch: owner[i] = -1; continue            # a tall stroke through many lines is not text
                owner[i] = -2; shared[i] = [(base + k, cutrows[k], cutrows[k + 1]) for k in range(full[0], full[-1] + 1)]
            elif len(full) == 1: owner[i] = base + full[0]
            else:
                cy = CY[i]; inside = np.nonzero((cy >= B0) & (cy < B1))[0]
                if len(inside): owner[i] = base + inside[0]; continue
                k = int(np.searchsorted(B0, cy))                             # band k is the first below the blob
                up = max(0, t - B1[k - 1]) if k > 0 else 1e9; down = max(0, B0[k] - b) if k < len(bs) else 1e9   # white gap to each line
                if min(up, down) > 1.1 * pitch: continue                     # far from every line: noise
                # a subscript hangs close under its line; only a mark that sits right on top of the line below belongs there
                owner[i] = base + (k - 1 if up <= 1.6 * down + 0.15 * c else k)
    info["pitch"] = round(float(np.median(pitches)), 1) if pitches else 0
    out = []; found = []
    members = [[] for _ in lines]
    for i in np.nonzero(owner >= 0)[0]: members[owner[i]].append(i)
    for i, parts in shared.items():
        for ln, _, _ in parts: members[ln].append(i)
    for ln, L in enumerate(lines):
        ids = np.array(members[ln], dtype=np.int64)
        if not len(ids): continue
        solid = ids[(Ht[ids] >= 0.35 * c) & (AR[ids] >= 0.04 * c * c)]
        if not len(solid) or AR[ids].sum() < 0.15 * c * c: continue           # only dots and specks
        # specks out in the margin stay out: a group at either end with little ink and a wide gap to the rest
        order = ids[np.argsort(X[ids])]; lo, hi = 0, len(order)
        for _ in range(4):
            right = np.maximum.accumulate(X[order[lo:hi]] + Wd[order[lo:hi]])
            gaps = np.nonzero(X[order[lo + 1:hi]] - right[:-1] > 3 * c)[0]
            if not len(gaps): break
            first, last = lo + gaps[0] + 1, lo + gaps[-1] + 1
            if AR[order[lo:first]].sum() < 0.5 * c * c: lo = first
            elif AR[order[last:hi]].sum() < 0.5 * c * c: hi = last
            else: break
        near = order[lo:hi]
        if not len(near) or not ((Ht[near] >= 0.35 * c) & (AR[near] >= 0.04 * c * c)).any(): continue
        x0, x1 = int(X[near].min()), int((X[near] + Wd[near]).max())
        if x1 - x0 < 1.5 * c or AR[near].sum() < 0.6 * c * c: continue                # a stray mark, not a line of text
        # the line's own band, from its own ink only
        mine_shared = [(i, next((r0, r1) for l2, r0, r1 in parts if l2 == ln)) for i, parts in shared.items() if i in set(near.tolist())]
        y_lo, y_hi = max(0, L["lo"] - int(c)), min(H, L["hi"] + int(c))
        mine = own_mask(lab[y_lo:y_hi, x0:x1], y_lo, near, mine_shared)
        p = smooth(mine.sum(1).astype(np.float64), c / 3)
        if p.max() <= 0: continue
        pk = int(np.argmax(p)); t = pk
        while t > 0 and p[t - 1] >= 0.4 * p[pk]: t -= 1
        b = pk
        while b < len(p) - 1 and p[b + 1] >= 0.4 * p[pk]: b += 1
        tall = Ht[near][Ht[near] >= 0.5 * c]
        found.append(dict(col=L["col"], near=near, shared=mine_shared, x0=x0, x1=x1, prof=p, top=y_lo, t=t, b=b + 1,
                          normal=len(tall) > 0 and float(np.median(tall)) <= 1.3 * c))
    # One band height for the page's ordinary type. A line whose own band came out taller (many subscripts) or lower
    # (a few letters only) would otherwise be shown to the readers at a different size.
    usual = [f["b"] - f["t"] for f in found if f["normal"] and f["x1"] - f["x0"] > 8 * c]
    usual = float(np.median(usual)) if len(usual) >= 3 else 0.0
    for f in found:
        t, b, p = f["t"], f["b"], f["prof"]
        if BAND and usual and f["normal"] and abs((b - t) - usual) > 0.12 * usual:
            n = int(round(usual)); cs = np.concatenate([[0.0], np.cumsum(p)])
            lo, hi = (max(0, b - n), t) if b - t <= n else (t, b - n)          # the window holds the band, or lies inside it
            lo, hi = max(0, min(lo, len(p) - n)), max(0, min(hi, len(p) - n))
            if hi >= lo and len(p) >= n:
                k = lo + int(np.argmax(cs[lo + n:hi + n + 1] - cs[lo:hi + 1])); t, b = k, k + n
        bt, bb = f["top"] + t, f["top"] + b
        bh = max(bb - bt, int(0.6 * c)); x0, x1, near = f["x0"], f["x1"], f["near"]
        cy0, cy1 = max(0, int(round(bt - TOP * bh))), min(H, int(round(bb + BOTTOM * bh)))
        ch = cy1 - cy0
        cx0, cx1 = max(0, int(x0 - SIDE_L * ch)), min(W, int(x1 + SIDE_R * ch))
        crop = g[cy0:cy1, cx0:cx1].astype(np.float32)
        ink = bw[cy0:cy1, cx0:cx1] > 0
        own = own_mask(lab[cy0:cy1, cx0:cx1], cy0, near, f["shared"])
        other = ink & ~own
        if not MASK: other[:] = False
        if other.any():
            other = cv2.dilate(other.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
            other &= ~cv2.dilate(own.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
        paper = float(np.percentile(crop[~ink], 60)) if (~ink).any() else 255.0
        if WHITEN: crop = np.clip(crop * (255.0 / max(paper, 60.0)), 0, 255)
        crop[other] = 255
        im = Image.fromarray(crop.astype(np.uint8), "L")
        im = im.resize((max(8, round(im.width * HEIGHT / im.height)), HEIGHT), Image.BILINEAR)
        out.append(dict(image=im, box=(cx0, cy0, cx1, cy1), col=f["col"], band=(int(bt), int(bb))))
    info["lines"] = len(out)
    if debug:
        vis = cv2.cvtColor(g, cv2.COLOR_GRAY2BGR)
        for k, L in enumerate(out):
            x0, y0, x1, y1 = L["box"]; colr = [(0, 0, 255), (0, 160, 0), (255, 0, 0)][k % 3]
            cv2.rectangle(vis, (x0, y0), (x1 - 1, y1 - 1), colr, 2)
            cv2.line(vis, (x0, L["band"][0]), (x0 + 40, L["band"][0]), colr, 2); cv2.line(vis, (x0, L["band"][1]), (x0 + 40, L["band"][1]), colr, 2)
        info["debug"] = vis
    return out, info


def load_page(path):
    return np.asarray(Image.open(path).convert("L"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("out"); ap.add_argument("--debug", action="store_true")
    a = ap.parse_args()
    files = sorted(glob.glob(f"{a.src}/*")) if os.path.isdir(a.src) else [a.src]
    os.makedirs(a.out, exist_ok=True)
    for f in files:
        if not f.lower().endswith((".png", ".jpg", ".jpeg", ".tif", ".tiff", ".jp2", ".bmp")): continue
        name = os.path.splitext(os.path.basename(f))[0]
        lines, info = cut_page(load_page(f), debug=a.debug)
        vis = info.pop("debug", None)
        if vis is not None: cv2.imwrite(f"{a.out}/{name}_debug.jpg", vis)
        for k, L in enumerate(lines): L["image"].save(f"{a.out}/{name}_l{k:03d}.png")
        info["boxes"] = [dict(box=L["box"], col=L["col"]) for L in lines]
        json.dump(info, open(f"{a.out}/{name}.json", "w"))
        print(name, info["lines"], "lines", "angle", info["angle"], "char", info["char"], "columns", info["columns"], flush=True)


if __name__ == "__main__":
    main()
