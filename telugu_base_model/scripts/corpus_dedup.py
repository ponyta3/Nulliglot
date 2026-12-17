"""Assemble the cleaned Telugu sources into data/final and remove text that appears more than once.

    python corpus_dedup.py <clean_dir> <final_dir> <corpus_sources.tsv> <exclusions_dir> [--min-share 0.5]

The Hindi corpus_dedup.py (from the Georgian and Tamil ones) with Telugu word counting (a word is
a run of Telugu letters, textutil.TEW, as in count_words.py) and the Telugu virama in the
invisible-character filter. The Hindi repairs (corpus_fixes.py) are not used. The method is
unchanged.

Selection
  corpus_sources.tsv names the folders, the document lists and the drop lists (documents or
  paragraphs left out for a stated reason). Rows with use = out are only counted.

Which copy is kept
  Sources have a fixed priority (column rank). When two documents hold the same text, the
  copy in the source with the lower rank is kept: typed text before OCR (as for Tamil), and
  proofread Wikisource first. Inside one source the document that sorts first by name is kept
  (numbers compared as numbers), so of two scans of one novel the first is kept.

Method
  0. Exact copies of a whole document (the same sequence of Telugu words) are removed first.
  1. Each document is cut into units: runs of paragraphs of at least 60 words. A unit is
     described by its set of 5-word sequences.
  2. An index of all sequences finds the pairs of documents that share at least MIN_SHARED
     sequences; sequences found in more than 40 documents are formula text and make no pair.
  3. A unit is dropped when at least --min-share of its sequences occur in higher-ranked
     documents that share text with its document, or earlier in the same document. Units with
     fewer than 20 sequences are never dropped by this step.
  4. Post-filters, each listed in POSTFILTERS with its reason and counted in
     postfilter_stats.tsv: invisible characters, NFC, three repairs of old print and old fonts
     (౯ for the final n, 0 for the anusvara, four letter sequences), and condition 11 (a paragraph
     is kept only when 90% of its words are Telugu).
Output
  <final_dir>/<source>/<doc>.txt   one file per document, paragraphs separated by an empty line
  <final_dir>/dedup_stats.tsv      per source: documents and words before, removed, after
  <final_dir>/dedup_docs.tsv       one row per document that lost text
  <final_dir>/dedup_removed.tsv    every removed document or passage, with the document it repeats
  <final_dir>/selection.tsv        what was selected, dropped by a drop list, and left out
  <final_dir>/postfilter_stats.tsv
Deterministic: files are read in sorted order and no Python hash() of a string is used.
"""
import argparse, collections, csv, glob, hashlib, os, re, sys, unicodedata
import numpy as np
from textutil import TEW as KAW, is_telugu

K, MIN_SHARED, MIN_SEQ, UNIT_WORDS, MAX_DOCS = 5, 10, 20, 60, 40
EMPTY = np.zeros(0, np.uint64)
P1, P2 = np.uint64(0x9E3779B97F4A7C15), np.uint64(0xBF58476D1CE4E5B9)

# ---------------------------------------------------------------- post-filters (step 4)
# (name, sources or None for all, function(paragraph, count) -> new paragraph or "" to drop, reason)
# count is a Counter for the filter's own detail lines in postfilter_stats.tsv.
_SUSPECT = re.compile("[\x00-\x09\x0b-\x1f\x7f-\x9f\u00a0\u00ad\u061c\u180e\u2000-\u200f\u2028-\u202f\u205f-\u206f"
                      "\u3000\ue000-\uf8ff\ufeff\ufff9-\ufffb\U000f0000-\U0010ffff]")
def invisible_characters(p, count):
    """Characters that are not text.
      private-use characters, control characters, unusual spaces, zero-width space -> a space
      other format characters (soft hyphen, direction marks, byte-order mark) -> removed
    A zero-width non-joiner or joiner straight after the Telugu virama is spelling (it stops a
    conjunct, as in textutil.tidy) and is kept; anywhere else it is removed. Brackets left empty in such a paragraph are removed,
    runs of spaces are collapsed; a paragraph left without a letter or digit is dropped."""
    if not _SUSPECT.search(p): return p
    out = []
    for i, ch in enumerate(p):
        if ch == "\n" or not _SUSPECT.match(ch): out.append(ch); continue
        if ch in "\u200c\u200d" and i and p[i - 1] == "\u0c4d": out.append(ch); continue
        c = unicodedata.category(ch)
        if c == "Co": count["private-use characters -> space"] += 1; out.append(" ")
        elif c == "Cc": count["control characters -> space"] += 1; out.append(" ")
        elif c.startswith("Z"): count["unusual spaces -> space"] += 1; out.append(" ")
        elif ch == "\u200b": count["zero-width spaces -> space"] += 1; out.append(" ")
        else: count["format characters removed (soft hyphen, direction marks, stray joiners)"] += 1
    q = "".join(out)
    n = len(re.findall(r"\(\s*\)|\[\s*\]", q))            # brackets that held only such characters
    if n: count["brackets left empty, removed"] += n; q = re.sub(r" ?(?:\(\s*\)|\[\s*\])", "", q)
    q = "\n".join(l for l in (re.sub(" {2,}", " ", l).strip() for l in q.split("\n")) if l)
    return q if re.search(r"\w", q) else ""

def nfc(p, count):
    """Unicode NFC. Found by corpus_validate.py of 16 Dec 2026 in 111 documents (order of the marks only)."""
    q = unicodedata.normalize("NFC", p)
    if q != p: count["paragraphs normalised"] += 1
    return q

# Old Telugu type writes the final n (nakara pollu) with a sign that looks like the digit nine; OCR,
# and typists of old books, entered it as ౯ (సౌతాంప్ట౯ = సౌతాంప్టన్, కనురాగమున౯ = కనురాగమునన్).
# Changed only straight after a Telugu letter or sign and when no digit follows (౧౯౫౦ is left alone).
# A zero-width non-joiner is put in before a consonant, so that no conjunct is formed (నెపోలియన్‌యొక్క).
_NINE = re.compile("(?<=[\u0c00-\u0c63])\u0c6f(?![\u0c66-\u0c6f0-9])")
def final_n(p, count):
    def sub(m):
        count["౯ -> న్"] += 1
        nxt = p[m.end():m.end() + 1]
        return "న్\u200c" if nxt and "\u0c15" <= nxt <= "\u0c39" else "న్"
    return _NINE.sub(sub, p)

# The Telugu zero ౦ or the digit 0 typed for the anusvara ం (స౦ఘ౦ = సంఘం, పోతో0ది = పోతోంది).
# Changed only straight after a Telugu letter or sign and when no digit, hyphen, slash or decimal
# point follows (money written రు0-6-0 is left alone).
_ZERO = re.compile("(?<=[\u0c00-\u0c63])[0\u0c66](?![\u0c66-\u0c6f0-9/-]|\\.[0-9\u0c66-\u0c6f])")
def zero_anusvara(p, count):
    q, n = _ZERO.subn("ం", p)
    if n: count["0 or ౦ -> ం"] += n
    return q

# Letter sequences of old fonts that Telugu does not allow, where the meant letter is certain
# (corpus_validate.py of 16 Dec 2026): విూద = మీద, మిూరు = మీరు, యెుక్క = యొక్క, హెూటలు = హోటలు.
_FONT = (("విూ", "మీ"), ("ిూ", "ీ"), ("ెూ", "ో"), ("ెు", "ొ"))
def font_repairs(p, count):
    for a, b in _FONT:
        if a in p: count[f"{a} -> {b}"] += p.count(a); p = p.replace(a, b)
    return p

def condition_11(p, count):
    """Condition 11: a paragraph is kept only when at least 90% of its words are in Telugu script
    (textutil.is_telugu, which also drops number tables). The cleaners had used 80%."""
    if is_telugu(p, 0.9): return p
    count["paragraphs under 90% Telugu words, dropped"] += 1
    return ""

POSTFILTERS = [
    ("invisible and private-use characters", None, invisible_characters,
     "not text; fixed once here for every source"),
    ("Unicode NFC", None, nfc, "order of marks; one spelling of each letter for the tokenizer"),
    ("old-print final n", None, final_n, "౯ after a letter is the old sign for the final n, not a digit"),
    ("zero for anusvara", None, zero_anusvara, "0 or ౦ typed for ం"),
    ("old-font letter sequences", None, font_repairs, "sequences Telugu does not allow; the meant letter is certain"),
    ("condition 11 (90% Telugu words)", None, condition_11, "paragraph filter of the corpus conditions"),
]

_wid = {}
def word_ids(words):
    """A fixed 64-bit number per word (BLAKE2, not Python's hash())."""
    out = np.empty(len(words), np.uint64)
    for i, w in enumerate(words):
        v = _wid.get(w)
        if v is None:
            v = _wid[w] = int.from_bytes(hashlib.blake2b(w.encode("utf-8"), digest_size=8).digest(), "little")
        out[i] = v
    return out

def hashes(ids):
    """One number per sequence of K words."""
    n = len(ids) - K + 1
    if n <= 0: return EMPTY
    h = ids[:n].copy()
    with np.errstate(over="ignore"):
        for j in range(1, K): h = h * P1 + ids[j:j + n]
        h ^= h >> np.uint64(31); h *= P2; h ^= h >> np.uint64(29)
    return h

def share(h, ref):
    if len(h) < MIN_SEQ or not len(ref): return 0.0
    i = np.searchsorted(ref, h); i[i == len(ref)] = 0
    return float((ref[i] == h).mean())

def natural(s):
    return [(0, int(x)) if x.isdigit() else (1, x) for x in re.findall(r"\d+|\D+", s)]

class Doc:
    __slots__ = ("src", "name", "rank", "paras", "units", "uh", "allh", "words", "key", "nw")

def read_config(path):
    rows = [l.rstrip("\n") for l in open(path, encoding="utf-8") if l.strip() and not l.startswith("#")]
    head = rows[0].split("\t")
    return [dict(zip(head, (r.split("\t") + [""] * len(head))[:len(head)])) for r in rows[1:]]

def select(clean, row):
    """[(document name, path)] of one config row, sorted."""
    out = []
    if "*" in row["folder"]:
        for d in sorted(glob.glob(f"{clean}/{row['folder']}/")):
            sub = os.path.basename(d.rstrip("/"))
            out += [(f"{sub}_{f[:-4]}", d + f) for f in os.listdir(d) if f.endswith(".txt")]
    elif row["list"]:
        cond = [c.split("=", 1) for c in row["where"].split(";") if c]
        for r in csv.DictReader(open(f"{clean}/{row['list']}", encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE):
            if all(r[c] in v.split("|") for c, v in cond):
                p = f"{clean}/{row['folder']}/{r[row['id']]}.txt"
                if not os.path.exists(p): sys.exit(f"{row['source']}: {p} is listed in {row['list']} but is not on disk (is the source being rebuilt?)")
                out.append((r[row["id"]], p))
    else:
        d = f"{clean}/{row['folder']}/"
        out = [(f[:-4], d + f) for f in os.listdir(d) if f.endswith(".txt")]
    return sorted(out, key=lambda x: natural(x[0]))

def paragraphs(path):
    return [p.strip("\n") for p in open(path, encoding="utf-8").read().split("\n\n") if p.strip()]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("clean"); ap.add_argument("out"); ap.add_argument("config"); ap.add_argument("excl")
    ap.add_argument("--min-share", type=float, default=0.5)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    cfg = read_config(a.config)

    # ---- selection and drop lists
    docs, sel = [], open(f"{a.out}/selection.tsv", "w", encoding="utf-8")
    sel.write("source\tuse\tdocuments\ttelugu_words\tdropped_documents\tdropped_paragraphs\tdropped_words\treason\n")
    before = collections.defaultdict(collections.Counter)
    for row in cfg:
        if row["use"] != "in" and not os.path.isdir(os.path.join(a.clean, row["folder"].rstrip("*/"))):
            sel.write(f"{row['source']}\tout\tnot on disk\t\t\t\t\t{row['reason']}\n"); continue
        files = select(a.clean, row)
        if row["use"] != "in":
            w = sum(len(KAW.findall(open(p, encoding="utf-8").read())) for _, p in files)
            sel.write(f"{row['source']}\tout\t{len(files)}\t{w}\t\t\t\t{row['reason']}\n"); continue
        drop = collections.defaultdict(dict)        # doc -> {paragraph index or "*": (words, reason)}
        for dl in [x for x in row["drops"].split(";") if x]:
            for r in csv.DictReader(open(f"{a.excl}/{dl}", encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE):
                if r["source"] == row["source"]: drop[r["doc"]][r["paragraph"]] = (int(r["words"]), r["reason"])
        names = {n for n, _ in files}
        for d in sorted(set(drop) - names): print(f"WARNING {row['source']}: drop list names {d}, which is not in the selection", flush=True)
        nd = npar = wd = wall = 0
        for name, path in files:
            paras = paragraphs(path); pw = [len(KAW.findall(p)) for p in paras]; wall += sum(pw)
            dl = drop.get(name, {})
            if "*" in dl:
                if dl["*"][0] != sum(pw): print(f"WARNING {row['source']}/{name}: drop list says {dl['*'][0]} words, the file has {sum(pw)} (stale list?)", flush=True)
                nd += 1; wd += sum(pw); continue
            if dl:
                for i, (w, _) in dl.items():
                    if int(i) >= len(paras) or pw[int(i)] != w: sys.exit(f"{row['source']}/{name}: paragraph {i} of the drop list does not match the file (rebuild the drop list)")
                npar += len(dl); wd += sum(pw[int(i)] for i in dl)
                paras = [p for i, p in enumerate(paras) if str(i) not in dl]
            if not paras: continue
            x = Doc(); x.src, x.name, x.paras = row["source"], name, paras
            x.rank = (int(row["rank"]), natural(name)); docs.append(x)
        sel.write(f"{row['source']}\tin\t{len(files)}\t{wall}\t{nd}\t{npar}\t{wd}\t{row['reason']}\n")
        print(f"{row['source']}: {len(files)} documents, {wall} words; drop lists take {nd} documents, {npar} paragraphs, {wd} words", flush=True)
    sel.close()
    names = collections.Counter((x.src, x.name) for x in docs)
    assert max(names.values()) == 1, "two documents with the same name in one source"

    # ---- units and sequences
    vocab = collections.Counter()
    for x in docs:
        pw = [KAW.findall(p) for p in x.paras]
        for w in pw: vocab.update(w)
        x.units, cur, n = [], [], 0
        for i, w in enumerate(pw):
            cur.append(i); n += len(w)
            if n >= UNIT_WORDS: x.units.append(cur); cur, n = [], 0
        if cur:
            if x.units: x.units[-1] += cur
            else: x.units.append(cur)
        x.uh = [hashes(word_ids([w for i in u for w in pw[i]])) for u in x.units]
        x.allh = np.unique(np.concatenate(x.uh)) if x.uh else EMPTY
        x.words = [sum(len(pw[i]) for i in u) for u in x.units]; x.nw = sum(x.words)
        x.key = hashlib.blake2b(" ".join(w for p in pw for w in p).encode("utf-8"), digest_size=16).digest()
        b = before[x.src]; b["docs"] += 1; b["words"] += x.nw
    _wid.clear()
    del vocab
    docs.sort(key=lambda x: x.rank)
    print("documents", len(docs), "words", sum(x.nw for x in docs), flush=True)

    # ---- step 0: exact copies of whole documents
    first, exact = {}, {}
    for n, x in enumerate(docs):
        if x.nw == 0: continue
        if x.key in first: exact[n] = first[x.key]
        else: first[x.key] = n
    print("exact copies of a whole document:", len(exact), flush=True)

    # ---- step 2: pairs of documents that share sequences (every sequence indexed)
    live = [n for n in range(len(docs)) if n not in exact]
    H = np.concatenate([docs[n].allh for n in live]); D = np.concatenate([np.full(len(docs[n].allh), n, np.int64) for n in live])
    o = np.argsort(H, kind="stable"); H, D = H[o], D[o]; del o           # stable: documents stay in rank order inside a group
    start = np.flatnonzero(np.r_[True, H[1:] != H[:-1]]); size = np.diff(np.r_[start, len(H)])
    ND = np.int64(len(docs)); keys = []
    for g in range(2, MAX_DOCS + 1):
        s = start[size == g]
        if not len(s): continue
        m = D[s[:, None] + np.arange(g)[None, :]]
        for i in range(g):
            for j in range(i + 1, g): keys.append(m[:, i] * ND + m[:, j])
    del H, D
    senior = collections.defaultdict(list)
    if keys:
        pk, cnt = np.unique(np.concatenate(keys), return_counts=True); pk = pk[cnt >= MIN_SHARED]
        for lo, hi in zip((pk // ND).tolist(), (pk % ND).tolist()): senior[hi].append(lo)
    del keys
    print("document pairs that share text:", sum(len(v) for v in senior.values()), flush=True)

    # ---- step 3: drop repeated units; write
    tot = collections.defaultdict(collections.Counter); cross = collections.Counter()
    for s in before: tot[s]["docs"], tot[s]["words"] = before[s]["docs"], before[s]["words"]
    pf = collections.Counter()
    rem = open(f"{a.out}/dedup_removed.tsv", "w", encoding="utf-8")
    rem.write("source\tdoc\tkind\tparagraphs\twords\tshare\trepeats\tstarts_with\n")
    rep = open(f"{a.out}/dedup_docs.tsv", "w", encoding="utf-8")
    rep.write("source\tdoc\tunits\tunits_dropped_other\tunits_dropped_same\twords\twords_kept\tmost_shared_with\n")
    def head(x, u): return re.sub(r"\s+", " ", x.paras[u[0]])[:70]
    for n, x in enumerate(docs):
        t = tot[x.src]
        if n in exact:
            y = docs[exact[n]]
            rem.write(f"{x.src}\t{x.name}\twhole document, exact copy\t1-{len(x.paras)}\t{x.nw}\t1.00\t{y.src}/{y.name}\t{head(x, [0])}\n")
            t["doc_exact"] += 1; t["w_exact"] += x.nw; cross[(x.src, y.src)] += x.nw
            continue
        sen = senior.get(n, [])
        ref = np.unique(np.concatenate([docs[s].allh for s in sen])) if sen else EMPTY
        seen = EMPTY; keep = []; lost = []; d_other = d_same = wkept = 0
        many = len(x.units) > 1
        for u, h, w in zip(x.units, x.uh, x.words):
            so = share(h, ref); ss = share(h, seen) if many else 0.0
            if so >= a.min_share:
                best = max(sen, key=lambda s: (int(np.isin(h, docs[s].allh).sum()), -s))
                lost.append((u, w, so, f"{docs[best].src}/{docs[best].name}", "other")); d_other += 1
                cross[(x.src, docs[best].src)] += w
            elif ss >= a.min_share:
                lost.append((u, w, ss, f"{x.src}/{x.name}", "same")); d_same += 1
            else:
                keep += u; wkept += w
            if many: seen = np.union1d(seen, h)
        whole = not keep
        for u, w, sh, where, kind in lost:
            k = "whole document, near copy" if whole else ("passage, repeated in the same document" if kind == "same" else "passage")
            rem.write(f"{x.src}\t{x.name}\t{k}\t{u[0] + 1}-{u[-1] + 1}\t{w}\t{sh:.2f}\t{where}\t{head(x, u)}\n")
        if whole: t["doc_near"] += 1; t["w_near"] += x.nw
        else:
            t["w_passage"] += sum(w for u, w, sh, wh, k in lost if k == "other")
            t["w_same"] += sum(w for u, w, sh, wh, k in lost if k == "same")
            t["docs_with_passage"] += bool(lost)
        if lost:
            top = collections.Counter()
            for u, w, sh, where, kind in lost: top[where] += w
            rep.write(f"{x.src}\t{x.name}\t{len(x.units)}\t{d_other}\t{d_same}\t{x.nw}\t{wkept}\t{max(sorted(top), key=lambda k: top[k])}\n")
        if keep:
            out = []
            for i in keep:
                p = x.paras[i]
                for name, srcs, fn, _ in POSTFILTERS:
                    if p and (srcs is None or x.src in srcs):
                        det = collections.Counter(); q = fn(p, det)
                        for k, v in det.items(): pf[(name, x.src, k)] += v
                        if q != p:
                            pf[(name, x.src, "paragraphs changed")] += 1; pf[(name, x.src, "paragraphs dropped")] += not q
                            pf[(name, x.src, "change in Telugu words")] += len(KAW.findall(q)) - len(KAW.findall(p)); p = q
                if p: out.append(p)
            w = sum(len(KAW.findall(p)) for p in out)
            if out and w:
                os.makedirs(f"{a.out}/{x.src}", exist_ok=True)
                with open(f"{a.out}/{x.src}/{x.name}.txt", "w", encoding="utf-8") as o:
                    o.write("\n\n".join(out) + "\n")
                t["docs_after"] += 1; t["words_after"] += w
            else: pf[("document left empty", x.src, "documents")] += 1
    rem.close(); rep.close()
    with open(f"{a.out}/dedup_stats.tsv", "w", encoding="utf-8") as o:
        cols = ["docs", "words", "doc_exact", "w_exact", "doc_near", "w_near", "docs_with_passage", "w_passage", "w_same", "docs_after", "words_after"]
        o.write("source\tdocuments_before\twords_before\tdocuments_removed_exact_copy\twords_removed_exact_copy\t"
                "documents_removed_near_copy\twords_removed_near_copy\tdocuments_with_removed_passages\t"
                "words_removed_passages_other_document\twords_removed_passages_same_document\tdocuments_after\twords_after\n")
        T = collections.Counter()
        for s in sorted(tot, key=lambda s: -tot[s]["words"]):
            o.write(s + "\t" + "\t".join(str(tot[s][c]) for c in cols) + "\n")
            for c in cols: T[c] += tot[s][c]
        o.write("TOTAL\t" + "\t".join(str(T[c]) for c in cols) + "\n")
    with open(f"{a.out}/postfilter_stats.tsv", "w", encoding="utf-8") as o:
        o.write("filter\tsource\tmeasure\tcount\n")
        for k in sorted(pf): o.write("\t".join(k) + f"\t{pf[k]}\n")
    print(open(f"{a.out}/dedup_stats.tsv", encoding="utf-8").read())
    print("words dropped, by (source of the dropped copy <- source of the kept copy):")
    for (s1, s2), w in sorted(cross.items(), key=lambda kv: (-kv[1], kv[0])): print(f"  {s1}\t<- {s2}\t{w}")

if __name__ == "__main__":
    main()
