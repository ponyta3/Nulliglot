"""Compare the crawl copy and the cleaned text of matsne documents with pages fetched from the
official site (matsne_live_fetch.py).

    python matsne_fidelity.py <raw_dir> <live_dir> <clean_dir> <out.tsv>

For every page in <live_dir> (<id>.html):
  1. crawl against live, piece by piece. The document part of the live page (div#maindoc) is
     cut into its pieces of text exactly as the crawl did (one piece per text node); the two
     lists are compared. Reported: Georgian words of the live page, those in pieces also in
     the crawl, those missing from the crawl, and crawl words not on the live page.
  2. cleaned text against live, word by word. The live page gives the true text of every
     paragraph (which pieces are joined with a space, which without, where a paragraph ends).
     Every cleaned paragraph is looked up in that text as a run of consecutive words (words are
     the pieces between spaces, so a wrongly joined or wrongly split word counts). Reported:
     cleaned words in paragraphs found word for word, words in paragraphs with a difference,
     the number of differing words (difflib), and how the paragraphs sit on the live ones
     (exactly one live paragraph, several whole live paragraphs joined, or cut inside one).
  3. the type and year given by clean_matsne.py against the "document type" and "date of
     adoption" printed on the live page, and whether the page shows the newest consolidated
     publication.
Differences are printed; <out.tsv> has one line per page.
"""
import difflib, glob, os, re, sys
from html.parser import HTMLParser
import pyarrow.parquet as pq
import matsne_text as mt
from textutil import KAW, nwords, tidy

BLOCK = {"p", "div", "br", "li", "ul", "ol", "h1", "h2", "h3", "h4", "h5", "h6", "blockquote", "tr", "td", "th", "table", "tbody",
         "thead", "section", "article", "hr", "dd", "dt", "dl", "center", "pre", "caption"}
VOID = {"br", "hr", "img", "meta", "link", "input", "col", "area", "base", "wbr"}

class Doc(HTMLParser):
    """Text nodes of div#maindoc, each with what separates it from the node before:
    'block' (a block element starts or ends between them), 'space' or 'glue'."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.inside = False; self.depth = 0; self.nodes = []; self.sep = "block"; self.stack = []
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if not self.inside:
            if tag == "div" and a.get("id") == "maindoc": self.inside = True; self.depth = 1
            return
        if tag in VOID:
            if tag in BLOCK: self.sep = "block"
            return
        if tag == "div": self.depth += 1
        self.stack.append((tag, tag == "a" and a.get("name") == "DOCUMENT"))
        if tag in BLOCK: self.sep = "block"
    def handle_endtag(self, tag):
        if not self.inside or tag in VOID: return
        if not any(t == tag for t, _ in self.stack):
            if tag == "div":
                self.depth -= 1
                if self.depth <= 0: self.inside = False
            return
        while self.stack:
            t, _ = self.stack.pop()
            if t == "div": self.depth -= 1
            if t == tag: break
        if tag in BLOCK: self.sep = "block"
        if self.depth <= 0: self.inside = False
    def handle_data(self, d):
        if not self.inside: return
        s = d.strip()
        if not s:
            if d and self.sep == "glue": self.sep = "space"
            return
        tags = [t for t, _ in self.stack]
        kind = "style" if "style" in tags or "script" in tags else "title" if any(h for _, h in self.stack) else "text"
        sep = "space" if self.sep == "glue" and d[0].isspace() else self.sep
        self.nodes.append({"t": s, "sep": sep, "kind": kind, "sup": "sup" in tags})
        self.sep = "space" if d[-1].isspace() else "glue"

def live_doc(html):
    """(pieces as the crawl cut them, true paragraphs, metadata)."""
    p = Doc(); p.feed(html); p.close()
    pieces, paras = [], []
    for x in p.nodes:
        if x["kind"] == "style":
            pieces += [l for l in x["t"].split("\n")]; continue
        pieces += x["t"].split("\n")
        if x["kind"] == "title": continue
        t = tidy(x["t"].replace("\n", " "))
        if not t or t == "#": continue
        if x["sup"] and re.fullmatch(r"\d{1,2}", t): t = t.translate(mt.SUP)
        if x["sep"] == "block" or not paras: paras.append(t)
        else: paras[-1] += (" " if x["sep"] == "space" else "") + t
    meta = {k.strip(): re.sub(r"<[^>]+>|\s+", " ", v).strip() for k, v in re.findall(r"<td>([^<]{3,60})</td>\s*<td>(.*?)</td>", html, re.S)}
    g = re.search(r'"publicationId":(\d+)', html); meta["publication"] = g.group(1) if g else ""
    own = re.search(r'"documentId":(\d+)', html)
    pubs = [int(x) for x in re.findall(r"/document/view/%s\?publication=(\d+)" % (own.group(1) if own else "0"), html)]
    meta["newest"] = str(max(pubs)) if pubs else ""
    return pieces, [tidy(x) for x in paras], meta

def norm(lines):
    return [x for x in (tidy(l) for l in lines) if x and not mt.CSS.search(x)]

def main():
    raw, live, clean, out = sys.argv[1:5]
    want = {os.path.basename(f)[:-5]: f for f in sorted(glob.glob(f"{live}/*.html"))}
    crawl = {}
    for f in sorted(glob.glob(f"{raw}/*.parquet")):
        t = pq.read_table(f, columns=["url", "text"])
        for url, text in zip(t.column("url").to_pylist(), t.column("text").to_pylist()):
            m = re.search(r"/view/(\d+)$", url)
            if m and m.group(1) in want: crawl[m.group(1)] = text or ""
    stats = {}
    for l in open(f"{clean}/clean_stats.tsv", encoding="utf-8").read().splitlines()[1:]:
        r = l.split("\t"); stats[r[0]] = r
    tot = [0] * 12; rows = []
    for did, f in sorted(want.items(), key=lambda t: int(t[0])):
        pieces, truth, meta = live_doc(open(f, encoding="utf-8").read())
        a, b = norm(pieces), norm(crawl[did].split("\n"))
        sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
        lw = sum(nwords(x) for x in a); cw = sum(nwords(x) for x in b)
        same = sum(nwords(x) for blk in sm.get_matching_blocks() for x in a[blk.a:blk.a + blk.size])
        st = stats[did]; kept = st[8] == "kept"
        res = [did, meta.get("დოკუმენტის ტიპი", ""), st[3], meta.get("მიღების თარიღი", ""), st[5], meta["publication"], meta["newest"],
               st[8], lw, cw, same, lw - same, cw - same]
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if tag != "equal": print(f"[crawl/live] {did} {tag}: live {a[i1:i2][:2]!r:.150} | crawl {b[j1:j2][:2]!r:.150}")
        if kept:
            T = [w for p in truth for w in p.split()]
            starts = set(); n = 0
            for p in truth:
                starts.add(n); n += len(p.split())
            starts.add(n)
            joinedT = "\x00" + "\x00".join(T) + "\x00"
            off = [0] * (len(T) + 1); pos = 1
            for i, w in enumerate(T):
                off[i] = pos; pos += len(w) + 1
            import bisect
            paras = open(f"{clean}/{did}.txt", encoding="utf-8").read().strip().split("\n\n")
            if paras and paras[0] == st[2]: paras = paras[1:]                 # the title line
            ptr = 0; ok = bad = diff = one = multi = cut = 0; kw = 0
            for p in paras:
                w = p.split(); kw += nwords(p)
                key = "\x00" + "\x00".join(w) + "\x00"
                at = joinedT.find(key, off[ptr] - 1 if ptr < len(T) else len(joinedT))
                if at < 0: at = joinedT.find(key)
                if at >= 0:
                    i = bisect.bisect_left(off, at + 1); j = i + len(w)
                    ok += nwords(p); ptr = j
                    if i in starts and j in starts:
                        if sum(1 for s in starts if i < s < j): multi += 1
                        else: one += 1
                    else: cut += 1
                else:
                    bad += nwords(p)
                    win = T[max(0, ptr - 50):ptr + 3 * len(w) + 200]
                    s2 = difflib.SequenceMatcher(None, w, win, autojunk=False)
                    m = sum(blk.size for blk in s2.get_matching_blocks()); diff += len(w) - m
                    for tag, i1, i2, j1, j2 in s2.get_opcodes():
                        if tag != "equal" and 0 < i1 and i2 < len(w):
                            print(f"[clean/live] {did}: cleaned {' '.join(w[max(0, i1 - 2):i2 + 2])!r:.120} | live {' '.join(win[max(0, j1 - 2):j2 + 2])!r:.120}")
                        elif tag != "equal" and i2 > i1:
                            print(f"[clean/live] {did}: cleaned edge {' '.join(w[i1:i2][:8])!r:.120}")
            live_prose = sum(nwords(p) for p in truth)
            res += [kw, ok, bad, diff, one, multi, cut, live_prose]
        else:
            res += [""] * 8
        rows.append(res)
    head = ["id", "live_type", "our_type", "live_date_of_adoption", "our_year", "publication_shown", "newest_publication_linked", "status",
            "live_words", "crawl_words", "words_in_identical_pieces", "live_words_missing_in_crawl", "crawl_words_not_on_live",
            "cleaned_words", "cleaned_words_in_paragraphs_found_word_for_word", "cleaned_words_in_paragraphs_with_a_difference",
            "differing_words", "paragraphs_equal_to_one_live_paragraph", "paragraphs_joining_several_live_paragraphs",
            "paragraphs_cut_inside_a_live_paragraph", "live_words_in_document_part"]
    with open(out, "w", encoding="utf-8") as o:
        o.write("\t".join(head) + "\n")
        for r in rows: o.write("\t".join(str(x) for x in r) + "\n")
    s = lambda i: sum(r[i] for r in rows if r[i] != "")
    print(f"pages {len(rows)}; live words {s(8)}; crawl words {s(9)}; in identical pieces {s(10)} ({s(10) / s(8):.4%}); "
          f"missing in crawl {s(11)}; crawl words not on live {s(12)}")
    k = [r for r in rows if r[7] == "kept"]
    print(f"kept pages {len(k)}; cleaned words {s(13)}; found word for word {s(14)} ({s(14) / s(13):.4%}); in paragraphs with a difference {s(15)}; "
          f"differing words {s(16)}; paragraphs: one live paragraph {s(17)}, several joined {s(18)}, cut inside {s(19)}; "
          f"share of live words kept {s(13) / sum(r[20] for r in k):.2%}")
    for r in rows: print("\t".join(str(x) for x in r[:8]))

if __name__ == "__main__":
    main()
