"""Draw random Hindi lines from the Parliament scans for a test set that a person checks by hand.

    python sample_parliament_lines.py <parliament_dir> <tessdata_dir> <out_dir> [--pages 600] [--per-page 3]
                                      [--lines 320] [--workers 8] [--seed 11]

<parliament_dir> holds pdf/<year>/*.pdf. --pages random pages are drawn (a random file, then a random page
of it), rendered at 300 dots per inch and cut into lines by cut_lines.py. Most lines are English. A line
counts as Hindi when Tesseract's stock Hindi model reads it with a mean word confidence of 50 or more
(English lines get under 50, Hindi lines mostly over 60; the limit is loose on purpose so that badly
printed Hindi lines are not kept out of the test) and its reading has at least 4 letters, 6 in 10 of them
Devanagari (this keeps out page numbers and short English words, which get a high confidence too). From every page at most --per-page Hindi lines are
taken at random, and --lines of them are kept.
Strict rule (17 Dec 2026, after English and two-column lines were found in the first draw): a line is also
kept only when (1) its page was cut as two columns and the line is at most half the page wide (a wider line
runs across both columns, and a page cut as one column is where Hindi and English stand side by side in one
picture), (2) its reading has no Latin letter, no digit 0-9 and no character outside Devanagari, spaces and
plain punctuation, and (3) no word mixes letters with digits other than Devanagari digits followed by a suffix
(२८वीं). The reading of an English line by the Hindi model is junk such as "8€0प्रिंण। (4) 0०*", which (2) and
(3) catch. Lines with numbers in 0-9 are lost to this rule; the test is stricter than it needs to be.
Word rule (17 Dec 2026, second redraw, after English print read by the Hindi model as Hindi-looking junk such
as "एणांटए." was still found): with --vocab (a word list of the Hindi corpus, word<TAB>count, words seen 5
times or more are used), a line is kept only when its reading has 3 words or more, at least half of its words
are corpus words, and at least 70% are when Tesseract's confidence is under 62. A word list, not a model
(condition 2). Some badly printed Hindi lines are lost to it too.
The page is in Hindi, for the person who checks it.
Writes
  <out_dir>/candidates.parquet   image (PNG, height 64), file, page, line, conf, draft (Tesseract's reading)
  <out_dir>/check.html           one page to check the lines by hand: each line picture with its draft in a
                                 box to correct, a "skip" tick for lines that are not one clean Hindi line
                                 (English, two columns in one picture, cut letters), and a button that
                                 saves the result as test_lines_checked.tsv
  <out_dir>/sample.tsv           the pages drawn, with their line counts
build_test_set.py turns the saved tsv into the test file the training script reads.
The draft is only a typing aid. The text of a test line is what the person leaves in the box.
"""
import argparse, base64, collections, glob, html, io, json, os, random, subprocess, sys, tempfile
import numpy as np
import pyarrow as pa, pyarrow.parquet as pq
import pymupdf
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cut_lines import cut_page
import regex
from ocr_common import norm_label

def hindi_draft(t):
    L = regex.findall(r"\p{L}", t); return len(L) >= 4 and sum(bool(regex.match(r"\p{Devanagari}", x)) for x in L) >= 0.6 * len(L)

PUNCT = set(" .,;:!?()-–—'\"‘’“”।॥")

def strict_hindi(t):
    """True when the reading is Devanagari, spaces and plain punctuation only, and no word mixes digits and letters."""
    for ch in t:
        if not (regex.match(r"\p{Devanagari}", ch) or ch in PUNCT): return False
    for w in t.split():
        dig = regex.findall(r"[०-९]", w); let = regex.findall(r"[^\W\d_]|\p{M}", w)
        if dig and let and not regex.fullmatch(r"[०-९]+[^\W\d_\p{P}][\p{L}\p{M}]*\p{P}*", w): return False
    return True

def read_conf(images, tess):
    """Tesseract's Hindi reading of every line image: (mean word confidence, text)."""
    if not images: return []
    with tempfile.TemporaryDirectory() as d:
        names = []
        for k, im in enumerate(images):
            pad = Image.new("L", (im.width + 40, im.height + 24), 255); pad.paste(im, (20, 12))
            names.append(f"{d}/{k:04d}.png"); pad.save(names[-1])
        open(f"{d}/list.txt", "w").write("\n".join(names) + "\n")
        r = subprocess.run(["tesseract", f"{d}/list.txt", "stdout", "--tessdata-dir", tess, "-l", "hin", "--psm", "7",
                            "-c", "tessedit_create_tsv=1"], capture_output=True, env={**os.environ, "OMP_THREAD_LIMIT": "1"})
    words = [[] for _ in images]
    for l in r.stdout.decode("utf-8", "replace").splitlines()[1:]:
        c = l.split("\t")
        if len(c) >= 12 and c[0] == "5" and c[11].strip() and 1 <= int(c[1]) <= len(images):
            words[int(c[1]) - 1].append((float(c[10]), c[11]))
    return [(float(np.mean([c for c, _ in w])) if w else -1.0, norm_label(" ".join(t for _, t in w))) for w in words]

VOCAB = set()
def corpus_words(t, conf):
    w = [x for x in regex.findall(r"\p{Devanagari}+", t) if not regex.fullmatch(r"[०-९।॥]+", x)]
    if len(w) < 3: return False
    sh = sum(x in VOCAB for x in w) / len(w)
    return sh >= 0.5 and (conf >= 62 or sh >= 0.7)

def init(vocab):
    global VOCAB
    if vocab: VOCAB = {l.split("\t")[0] for l in open(vocab, encoding="utf-8") if int(l.rstrip().split("\t")[1]) >= 5}

def do_page(job):
    f, pn, tess = job
    try:
        pix = pymupdf.open(f)[pn].get_pixmap(dpi=300, colorspace=pymupdf.csGRAY)
        lines, info = cut_page(np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width))
        res = read_conf([L["image"] for L in lines], tess)
    except Exception as e:
        print("page failed", f, pn, repr(e)[:150], flush=True); return f, pn, -1, []
    rows = []
    for k, (L, (conf, text)) in enumerate(zip(lines, res)):
        if conf < 50 or not hindi_draft(text) or not strict_hindi(text): continue
        if VOCAB and not corpus_words(text, conf): continue
        if info["columns"] != 2 or (L["box"][2] - L["box"][0]) / pix.width > 0.5: continue
        buf = io.BytesIO(); L["image"].save(buf, "PNG")
        rows.append(dict(image=buf.getvalue(), file=f, page=pn, line=k, conf=conf, draft=text,
                         width_share=(L["box"][2] - L["box"][0]) / pix.width, columns=info["columns"]))
    return f, pn, len(lines), rows

PAGE = """<!doctype html><meta charset="utf-8"><title>संसद की पंक्तियों की जाँच</title>
<style>body{font:16px sans-serif;max-width:1500px;margin:20px auto}div.l{margin:18px 0;padding:8px;border:1px solid #bbb}
img{display:block;height:64px;max-width:100%%;image-rendering:auto}input[type=text]{width:98%%;font-size:22px;margin-top:6px}
.done{background:#e9f7e9}button{font-size:18px;padding:8px 16px}#bar{position:sticky;top:0;background:#fff;padding:8px;border-bottom:1px solid #999}</style>
<div id="bar"><b>%d पंक्तियाँ।</b> हर चित्र के नीचे के खाने में वही लिखिए जो चित्र में छपा है: वही वर्तनी, वही चिह्न, छपाई में
भूल हो तो भी वैसा ही। किसी यंत्र या ऐप से पढ़वाइए नहीं, स्वयं टाइप कीजिए। अगर चित्र में एक साफ़ हिंदी पंक्ति नहीं है (कटी हुई,
दो पंक्तियाँ, दूसरी भाषा, खाली) तो <i>छोड़ें</i> पर निशान लगाइए। पंक्ति पूरी होने पर <i>जाँच हो गई</i> पर निशान लगाइए। आपका काम
इसी ब्राउज़र में सहेजा रहता है। <button onclick="save()">फ़ाइल सहेजें</button> <span id="n"></span></div>
%s
<script>
const K="hi_parl_test_v3"; let st=JSON.parse(localStorage.getItem(K)||"{}");
document.querySelectorAll("div.l").forEach(d=>{const id=d.dataset.id,t=d.querySelector("input[type=text]"),[s,c]=d.querySelectorAll("input[type=checkbox]");
 if(st[id]){t.value=st[id].t;s.checked=st[id].s;c.checked=st[id].c} const up=()=>{st[id]={t:t.value,s:s.checked,c:c.checked};
 localStorage.setItem(K,JSON.stringify(st));d.classList.toggle("done",c.checked||s.checked);count()}; t.oninput=up;s.onchange=up;c.onchange=up;
 d.classList.toggle("done",c.checked||s.checked)});
function count(){document.getElementById("n").textContent=document.querySelectorAll("div.l.done").length+" पूरी"} count();
function save(){let o="id\\tstatus\\ttext\\n";document.querySelectorAll("div.l").forEach(d=>{const t=d.querySelector("input[type=text]"),[s,c]=d.querySelectorAll("input[type=checkbox]");
 o+=d.dataset.id+"\\t"+(s.checked?"skip":c.checked?"checked":"open")+"\\t"+t.value.replace(/\\s+/g," ").trim()+"\\n"});
 const a=document.createElement("a");a.href=URL.createObjectURL(new Blob([o],{type:"text/tab-separated-values"}));a.download="test_lines_checked.tsv";a.click()}
</script>"""

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("tessdata"); ap.add_argument("out")
    ap.add_argument("--pages", type=int, default=600); ap.add_argument("--per-page", type=int, default=3)
    ap.add_argument("--lines", type=int, default=320); ap.add_argument("--workers", type=int, default=8); ap.add_argument("--seed", type=int, default=11)
    ap.add_argument("--vocab", default="")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True); rng = random.Random(a.seed)
    files = sorted(glob.glob(f"{a.src}/pdf/*/*.pdf")); jobs = []
    for f in rng.sample(files, min(a.pages, len(files))):
        try: jobs.append((f, rng.randrange(len(pymupdf.open(f))), a.tessdata))
        except Exception: pass
    import multiprocessing as mp
    with mp.Pool(a.workers, initializer=init, initargs=(a.vocab,)) as pool: res = pool.map(do_page, jobs, chunksize=4)
    picked = []; c = collections.Counter()
    with open(f"{a.out}/sample.tsv", "w", encoding="utf-8") as o:
        o.write("file\tpage\tlines\thindi_lines\n")
        for f, pn, n, rows in res:
            o.write(f"{os.path.relpath(f, a.src)}\t{pn}\t{n}\t{len(rows)}\n")
            c["pages"] += 1; c["lines"] += max(n, 0); c["hindi lines"] += len(rows); c["pages with hindi lines"] += bool(rows)
            picked += rng.sample(rows, min(a.per_page, len(rows)))
    allrows = [r for _, _, _, rows in res for r in rows]
    c["hindi lines wider than 0.6 of the page"] = sum(r["width_share"] > 0.6 for r in allrows)
    c["hindi lines on pages cut as one column"] = sum(r["columns"] == 1 for r in allrows)
    rng.shuffle(picked)
    seen = set(); uniq = []          # the archive holds some pages twice, under two records: one copy of a line
    for r in picked:
        if r["draft"] not in seen: seen.add(r["draft"]); uniq.append(r)
    c["repeated lines left out"] = len(picked) - len(uniq); picked = uniq[:a.lines]
    for i, r in enumerate(picked): r["id"] = f"t{i:04d}"; r["file"] = os.path.relpath(r["file"], a.src)
    pq.write_table(pa.Table.from_pylist(picked), f"{a.out}/candidates.parquet")
    body = "\n".join(f'<div class="l" data-id="{r["id"]}"><img src="data:image/png;base64,{base64.b64encode(r["image"]).decode()}">'
                     f'<input type="text" value="{html.escape(r["draft"], quote=True)}"> <label><input type="checkbox"> छोड़ें</label> '
                     f'<label><input type="checkbox"> जाँच हो गई</label> <small>{r["id"]} · {html.escape(r["file"][4:8])}</small></div>' for r in picked)
    open(f"{a.out}/check.html", "w", encoding="utf-8").write(PAGE % (len(picked), body))
    c["lines picked"] = len(picked); c["pages the picked lines come from"] = len({(r["file"], r["page"]) for r in picked})
    print(json.dumps(c), flush=True); print("years:", sorted(collections.Counter(r["file"][4:8] for r in picked).items()), flush=True)

if __name__ == "__main__":
    main()
