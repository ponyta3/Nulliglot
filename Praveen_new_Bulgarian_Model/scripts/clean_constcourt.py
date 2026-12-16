"""Clean the Constitutional Court act pages (from download_constcourt.py).

    python clean_constcourt.py <raw_dir> <out_dir>

Writes <out_dir>/pages.jsonl, one act per line: id, title (kind and date of the act), text.
The act text is the block with id "document-content"; every <p> is one paragraph. Paragraphs
pass the shared 90% filter (bgtext.is_bulgarian). Some pages hold the whole act as one block
with no paragraph breaks (sentences run together: "...поддържам.2. Разглеждането..."); an act
is dropped as run-on text (condition 12) when less than 90% of its words stand in <p> paragraphs.
An act left with fewer than 30 Bulgarian words is dropped. This text is for the extra court-acts TEST set only, never for training.
"""
import glob, html, json, os, re, sys

from bgtext import is_bulgarian, nwords, tidy

RAW, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
INFO = re.compile(r'case-detail-small-info">\s*(.*?)\s*</div>\s*<div class="case-detail-big-info">\s*(.*?)\s*</div>', re.S)
PAR = re.compile(r"<p\b[^>]*>(.*?)</p>", re.S)


def text_of(h):
    h = re.sub(r"<br\s*/?>", " ", h)
    return tidy(re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", h))))


n_in = n_out = words = dropped_par = no_body = run_on = run_on_words = short = 0
with open(os.path.join(OUT, "pages.jsonl"), "w", encoding="utf-8") as out:
    for f in sorted(glob.glob(os.path.join(RAW, "act-*.html")), key=lambda p: int(re.search(r"act-(\d+)", p).group(1))):
        n_in += 1
        t = open(f, encoding="utf-8", errors="replace").read()
        i = t.find('id="document-content"')
        if i < 0: no_body += 1; continue
        body = t[i:]
        for end in ("</section>", "<footer"):
            j = body.find(end)
            if j > 0: body = body[:j]
        body = re.sub(r"<script.*?</script>|<style.*?</style>", "", body, flags=re.S)
        info = {text_of(k): text_of(v) for k, v in INFO.findall(t[:i])}
        whole = nwords(text_of(body[body.find(">") + 1:]))
        if nwords(" ".join(text_of(p) for p in PAR.findall(body))) < 0.9 * whole:
            run_on += 1; run_on_words += whole; continue
        paras = []
        for p in PAR.findall(body):
            p = text_of(p)
            if not p: continue
            if is_bulgarian(p): paras.append(p)
            else: dropped_par += 1
        text = "\n\n".join(paras)
        w = nwords(text)
        if w < 30: short += 1; continue
        aid = re.search(r"act-(\d+)", f).group(1)
        title = " ".join(x for x in (info.get("Вид на акта", ""), info.get("Дата", "")) if x)
        out.write(json.dumps({"id": aid, "title": title, "text": text}, ensure_ascii=False) + "\n")
        n_out += 1; words += w
print(f"pages read {n_in}, without act text {no_body}, run-on acts dropped {run_on} ({run_on_words} words), "
      f"under 30 words {short}, acts kept {n_out}, Bulgarian words {words}, "
      f"paragraphs dropped by the 90% filter {dropped_par}")
