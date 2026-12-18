"""Cut the fetched Hindi Wikisource pages into lines and give every line its typed text.

    python make_lines.py <pages_dir> <tessdata_dir> <out_dir> [--workers N] [--books ws_00007,ws_00008] [--max-cer X]

<pages_dir> is the folder written by fetch_wikisource_pages.py (img/<book>/<page>.jpg and
text/<book>/<page>.wiki). One file <out_dir>/<book>.parquet is written per book, one row per line cut from
its pages: image (PNG, height 64), text (the typed text of the line, or "" if none was found), accepted,
source_file (the book), slug (<book>/<page>), line, ocr_text, cer, reason. A book whose file already holds
all the pages fetched so far is skipped, so the script can be run again while pictures are still arriving.

How a line gets its text
  1. The page is cut into lines by cut_lines.py (image arithmetic only).
  2. The typed page is turned into plain text (typed_text below). Where something was removed that may
     stand for ink on the page (a footnote, a picture, a table, an unknown template), a mark is left.
  3. Every line image is read by Tesseract with its stock Hindi model. This reading is used only as a
     guide to find the place of the line in the typed text; it never becomes the text of a line.
  4. The readings of all lines of the page, in order, are aligned with the typed text letter by letter.
     The text of a line is the run of typed words its reading is aligned with.
  5. A line is accepted for training only when all of this holds:
       - the typed text between it and the lines before and after it is used up completely (no typed
         word is left over between two neighbouring lines, none is claimed by both), so a word that the
         guide reading lost at the end of a line cannot be missing from the text; a word printed in
         two halves at a line end and typed as one word is claimed by both lines, so both are left out;
       - no mark of step 2 lies in the line or beside it;
       - the guide reading differs from the typed text in at most --max-cer of the letters (default 0.15).
         On a hand check of sample lines, the lines between 0.15 and 0.25 held the wrongly typed ones;
         many of them are correct, though (the guide reader misreads old letter shapes), and they stay in
         the file with their cer, to be judged again by our own readers once these exist;
       - the text is Hindi only (Devanagari, digits, punctuation) and has at least 2 letters.
The file <out_dir>/make_lines.tsv has one row per book with the counts.
"""
import argparse, collections, glob, html, io, os, re, subprocess, sys, tempfile
import numpy as np
import pyarrow as pa, pyarrow.parquet as pq
from PIL import Image
from rapidfuzz.distance import Levenshtein
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cut_lines import cut_page
from ocr_common import hindi_only, norm_label

MARK = "￼"                       # stands for something removed from the typed page
_SPACE_TPL = {"gap", "nop", "clear", "-", "em", "dhr", "rule", "bar", "custom rule", "smallrefs", "reflist", "pagebreak",
              "page break", "multicol", "multicol-break", "multicol-end", "multicol-section", "poem begin", "poem end",
              "block center/s", "block center/e", "center block/s", "center block/e", "***"}     # white space or ornament only
_MARK_TPL = {"ditto", "ref", "note", "brace", "brace2", "mathform2", "css image crop", "raw image", "ts"}
_LENGTH = re.compile(r"^\s*-?[\d.]+\s*(em|en|px|pt|%|rem)?\s*$")
_TPL = re.compile(r"\{\{([^{}]*)\}\}")
_LINK = re.compile(r"\[\[([^\[\]]*)\]\]")
_FILE = re.compile(r"^\s*(file|image|चित्र|श्रेणी|category|media)\s*:", re.I)

def _tpl(m):
    parts = m.group(1).split("|"); name = parts[0].strip().lower()
    if name in _SPACE_TPL: return " "
    if name in _MARK_TPL: return MARK
    pos = [p for p in parts[1:] if not re.match(r"^\s*[\w\- ]+\s*=", p)]
    pos = [p for p in pos if p.strip() and not _LENGTH.match(p)]          # sizes such as 2em are not text
    return " " + " ".join(pos) + " " if pos else MARK

def _link(m):
    s = m.group(1)
    if _FILE.match(s): return "" if re.match(r"^\s*(श्रेणी|category)\s*:", s, re.I) else MARK
    return s.split("|")[-1]

def typed_text(w):
    """Wikitext of one page -> plain text, words separated by single spaces, MARK where something was removed."""
    t = re.sub(r"<!--.*?-->", "", w, flags=re.S)
    t = re.sub(r"<noinclude>.*?</noinclude>", " ", t, flags=re.S | re.I)          # running head, page foot
    t = re.sub(r"<ref[^<>]*/>", MARK, t, flags=re.I)
    t = re.sub(r"<ref\b[^<>]*>.*?</ref>", MARK, t, flags=re.S | re.I)             # footnotes stand at the page foot
    t = re.sub(r"<(math|score|gallery|timeline|syntaxhighlight|hiero)\b.*?</\1>", MARK, t, flags=re.S | re.I)
    t = re.sub(r"<br\s*/?>", " ", t, flags=re.I)
    for _ in range(8):
        t, n = _LINK.subn(_link, t)
        if not n: break
    for _ in range(12):
        t, n = _TPL.subn(_tpl, t)
        if not n: break
    t = re.sub(r"\{\|.*?\|\}", MARK, t, flags=re.S)                               # tables
    t = re.sub(r"^\s*(\{\||\|\}|\|-|[|!]).*$", MARK, t, flags=re.M)               # table rows cut by the page end
    t = re.sub(r"\[https?://\S+\s*([^\]]*)\]", r"\1", t)
    t = re.sub(r"</?[a-zA-Z][^<>]*>", " ", t)
    t = html.unescape(t)
    t = re.sub(r"'{2,5}", "", t)
    t = re.sub(r"^\s*(=+)\s*(.*?)\s*\1\s*$", r"\2", t, flags=re.M)                # headings
    t = re.sub(r"^\s*-{4,}\s*$", " ", t, flags=re.M)
    t = re.sub(r"^[*#:;]+", " ", t, flags=re.M)
    t = re.sub(r"__[A-Zऀ-ॿ_]+__", "", t)
    t = re.sub(r"\{\{|\}\}|\[\[|\]\]", MARK, t)                                   # unbalanced leftovers
    return norm_label(t)

def read_lines(images, tessdata):
    """Guide reading of line images by Tesseract's Hindi model, one call for the whole page."""
    if not images: return []
    with tempfile.TemporaryDirectory() as d:
        names = []
        for k, im in enumerate(images):
            pad = Image.new("L", (im.width + 40, im.height + 24), 255); pad.paste(im, (20, 12))
            names.append(f"{d}/{k:04d}.png"); pad.save(names[-1])
        open(f"{d}/list.txt", "w").write("\n".join(names) + "\n")
        r = subprocess.run(["tesseract", f"{d}/list.txt", "stdout", "--tessdata-dir", tessdata, "-l", "hin", "--psm", "7"],
                           capture_output=True, env={**os.environ, "OMP_THREAD_LIMIT": "1"})
    out = r.stdout.decode("utf-8", "replace").split("\f")
    out = [norm_label(x) for x in out[:len(images)]]
    return out + [""] * (len(images) - len(out))

def pair(ocr, T, max_cer):
    """Typed text for each read line. Returns a list of (text, accepted, cer, reason)."""
    n = len(ocr); res = [("", False, 1.0, "no reading")] * n
    if not T.strip(MARK + " "): return [("", False, 1.0, "page has no typed text")] * n
    starts = []; S = ""
    for o in ocr:
        starts.append(len(S)); S += o + " "
    to = np.full(len(S), -1, np.int64)                        # typed position of every read letter
    for tag, a0, a1, b0, b1 in Levenshtein.opcodes(S, T):
        if tag in ("equal", "replace"): to[a0:a1] = np.arange(b0, b1)
    spans = [None] * n
    for k, o in enumerate(ocr):
        if not o: continue
        a, b = starts[k], starts[k] + len(o)
        hit = [i for i in range(a, b) if to[i] >= 0 and T[to[i]] != " " and S[i] != " "]
        if len(hit) < 0.3 * len(o.replace(" ", "")): res[k] = ("", False, 1.0, "not found in the typed text"); continue
        s, e = int(to[hit[0]]), int(to[hit[-1]]) + 1
        while s > 0 and T[s - 1] not in " -": s -= 1          # whole words; a line may also end at a hyphen
        while e < len(T) and T[e] != " " and T[e - 1] != "-": e += 1
        spans[k] = (s, e)
    have = [k for k in range(n) if spans[k]]
    clean = {}                                                # boundary before line have[j] (and after the last one)
    for j in range(len(have) + 1):
        lo = spans[have[j - 1]][1] if j > 0 else 0
        hi = spans[have[j]][0] if j < len(have) else len(T)
        clean[j] = lo <= hi and not T[lo:hi].strip()
    for j, k in enumerate(have):
        s, e = spans[k]; text = T[s:e]; cer = Levenshtein.distance(ocr[k], text) / max(1, len(text))
        if MARK in text: why = "mark in the line"
        elif not (clean[j] and clean[j + 1]): why = "typed text beside the line not used up"
        elif cer > max_cer: why = "reading too far from the typed text"
        elif not hindi_only(text): why = "not Hindi only"
        elif len(text.replace(" ", "")) < 2: why = "too short"
        else: why = ""
        res[k] = (text, not why, round(cer, 4), why or "accepted")
    return res

def do_book(job):
    book, pages, src, tess, out, max_cer = job
    rows = []; c = collections.Counter()
    for p in pages:
        try:
            lines, info = cut_page(np.asarray(Image.open(f"{src}/img/{book}/{p}.jpg").convert("L")))
            T = typed_text(open(f"{src}/text/{book}/{p}.wiki", encoding="utf-8").read())
            ocr = read_lines([L["image"] for L in lines], tess)
            res = pair(ocr, T, max_cer)
        except Exception as e:
            print("page failed", book, p, repr(e)[:200], flush=True); c["pages failed"] += 1; continue
        c["pages"] += 1
        for k, (L, o, (text, ok, cer, why)) in enumerate(zip(lines, ocr, res)):
            buf = io.BytesIO(); L["image"].save(buf, "PNG")
            rows.append(dict(image=buf.getvalue(), text=text, accepted=ok, source_file=book, slug=f"{book}/{p}", line=k,
                             ocr_text=o, cer=cer, reason=why))
            c["lines"] += 1; c[why] += 1
            if ok: c["letters accepted"] += len(text)
    schema = pa.schema([("image", pa.binary()), ("text", pa.string()), ("accepted", pa.bool_()), ("source_file", pa.string()),
                        ("slug", pa.string()), ("line", pa.int32()), ("ocr_text", pa.string()), ("cer", pa.float32()), ("reason", pa.string())])
    pq.write_table(pa.Table.from_pylist(rows, schema=schema).replace_schema_metadata({"pages": str(len(pages))}),
                   f"{out}/{book}.parquet.part", row_group_size=2000)
    os.replace(f"{out}/{book}.parquet.part", f"{out}/{book}.parquet")
    return book, c

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("tessdata"); ap.add_argument("out")
    ap.add_argument("--workers", type=int, default=8); ap.add_argument("--books"); ap.add_argument("--max-cer", type=float, default=0.15)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    jobs = []
    for d in sorted(glob.glob(f"{a.src}/img/*")):
        book = os.path.basename(d)
        if a.books and book not in a.books.split(","): continue
        pages = sorted(f[:-4] for f in os.listdir(d) if f.endswith(".jpg") and os.path.exists(f"{a.src}/text/{book}/{f[:-4]}.wiki"))
        if not pages: continue
        f = f"{a.out}/{book}.parquet"
        if os.path.exists(f) and (pq.read_schema(f).metadata or {}).get(b"pages") == str(len(pages)).encode(): continue
        jobs.append((book, pages, a.src, a.tessdata, a.out, a.max_cer))
    print("books to do", len(jobs), "pages", sum(len(j[1]) for j in jobs), flush=True)
    import multiprocessing as mp
    keys = ["pages", "pages failed", "lines", "accepted", "letters accepted"]
    with mp.Pool(a.workers) as pool, open(f"{a.out}/make_lines.tsv", "a", encoding="utf-8") as log:
        tot = collections.Counter()
        for i, (book, c) in enumerate(pool.imap_unordered(do_book, jobs), 1):
            tot.update(c)
            log.write(book + "\t" + "\t".join(str(c[k]) for k in keys) + "\t" +
                      "; ".join(f"{k}: {v}" for k, v in sorted(c.items()) if k not in keys) + "\n"); log.flush()
            if i % 10 == 0 or i == len(jobs): print(i, "books;", dict(tot), flush=True)

if __name__ == "__main__":
    main()
