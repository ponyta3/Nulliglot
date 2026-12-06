"""Voice of America Georgian: read the article pages saved by download_voa_site.py and write
what each page says, one JSON line per page.

    python voa_page.py <raw_dir> <out.jsonl.gz> [--jobs N]

<raw_dir> is data/raw (pages in <raw_dir>/voa/site/<article number>.html.gz). Nothing is judged
here; voa_origin.py and clean_voa.py read the output. No model is used.

Where things are on a page of amerikiskhma.com (one page template for every year):
  section       <div class="category js-category"><a href="/z/NNNN">
  headline      <h1 class="title pg-title">
  byline        <div class="publishing-details"> ... <a class="links__item-link" href="/author/...">
                and the author cards under the text (<ul class="authors-highlights">)
  date          <time pubdate datetime="...">
  teaser        <div class="intro">
  text          <div id="article-content"> <div class="wsw"> ... </div>
  topic labels  <nav class="article-categories"> under the text

The text is taken whole: words inside links, bold, italics, lists, subheadings and quotation
boxes are kept, and so is text that stands directly in the text block without a <p> around it
(the MOT archive lost all of these). A block element or a <br> ends a paragraph; a line break
in the page source is a space, except in the teaser, where the site shows it as a line break
(a reporter's name line often stands there on a line of its own).

Left out of the text, because it is not the article's own running text:
  - everything in an embed (<div class="wsw__embed">): pictures with captions, video and audio
    players, social-media posts, infographics;
  - "read also" boxes (class also-read / media-block): headlines of other articles;
  - the name line under a quotation box (c-blockquote__foot);
  - scripts, styles, forms, frames, figures.
Tables are kept cell by cell (the cleaner drops what is not Georgian prose).

Fields of one line:
  id, title, section, section_link, authors (list), author_links (list), date, teaser (list),
  dateline, paras (list of [kind, text]; kind is p, quote, head or li), links (list of
  [where, address, link text]; where is "text" for a link inside the running text and "box" for
  one inside an embed or a "read also" box), labels (list), ld (section, authors, date and
  keywords as given in the page's machine-readable block), body (true when the page has a text
  block at all).
"""
import argparse, glob, gzip, json, multiprocessing, os, re
from html.parser import HTMLParser

VOID = {"br", "hr", "img", "meta", "link", "input", "source", "wbr", "col", "area", "embed", "param", "track"}
BLOCK = {"p", "div", "li", "ul", "ol", "h1", "h2", "h3", "h4", "h5", "h6", "blockquote", "tr", "td", "th", "table",
         "section", "article", "dd", "dt", "dl", "center", "pre"}
SKIP_TAGS = {"script", "style", "figure", "figcaption", "noscript", "iframe", "form", "video", "audio", "svg", "button", "select"}
SKIP_CLASSES = {"wsw__embed", "also-read", "media-block", "c-blockquote__foot", "media-pholder", "infgraphicsAttach"}
ZW = re.compile("[​-‍⁠­﻿]")
WS = re.compile(r"[ \t\r\n\f  - 　]+")

def clean(s):
    return WS.sub(" ", ZW.sub("", s)).strip()

class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []                 # (tag, set of marks)
        self.on = {}                    # mark -> depth count
        self.buf = []; self.kind = "p"
        self.r = {"title": "", "section": "", "section_link": "", "authors": [], "author_links": [], "date": "",
                  "teaser": [], "dateline": "", "paras": [], "links": [], "labels": [], "body": False}
        self.field = {}                 # text collected for title, section, author, label, dateline
        self.link = None

    # ---- paragraphs
    def flush(self):
        t = "".join(self.buf); self.buf = []
        if clean(t):
            if self.on.get("intro") and not self.on.get("body"):      # in the teaser a line break of the source is a real one
                self.r["teaser"] += [clean(x) for x in re.split(r"[\r\n]+", t) if clean(x)]
            else: self.r["paras"].append([self.kind, WS.sub(" ", ZW.sub("", t)).strip(" ")])
        self.kind = "quote" if self.on.get("quote") else "p"

    def handle_starttag(self, tag, attrs):
        a = dict(attrs); cls = set((a.get("class") or "").split()); marks = set()
        if tag in VOID:
            if tag == "br" and (self.on.get("body") or self.on.get("intro")) and not self.on.get("skip"): self.flush()
            return
        if a.get("id") == "article-content": marks.add("content")
        if tag == "div" and "wsw" in cls and self.on.get("content"): marks.add("body"); self.r["body"] = True
        if tag == "div" and "intro" in cls: marks.add("intro")
        if tag in SKIP_TAGS or cls & SKIP_CLASSES: marks.add("skip")
        if "c-blockquote__content" in cls: marks.add("quote")
        if tag == "h1" and "pg-title" in cls and not self.r["title"]: marks.add("title"); self.field["title"] = []
        if "js-category" in cls: marks.add("category")
        if tag == "a" and self.on.get("category") and not self.r["section"]:
            marks.add("section"); self.field["section"] = []; self.r["section_link"] = a.get("href") or ""
        if "publishing-details" in cls: marks.add("details")
        if "authors-highlights" in cls: marks.add("cards")
        if tag == "a" and ((self.on.get("details") and "links__item-link" in cls) or
                           (self.on.get("cards") and "/author/" in (a.get("href") or "") and "img-wrap" not in cls)):
            marks.add("author"); self.field["author"] = []; self.author_link = a.get("href") or ""
        if tag == "time" and a.get("datetime") and not self.r["date"]: self.r["date"] = a["datetime"]
        if "article-categories__text" in cls: marks.add("label"); self.field["label"] = []
        if tag == "span" and "dateline" in cls: marks.add("dateline"); self.field["dateline"] = []
        inbody = self.on.get("body") or "body" in marks
        if tag == "a" and inbody and a.get("href"):
            self.link = ["box" if (self.on.get("skip") or "skip" in marks) else "text", a["href"].strip(), []]
            marks.add("link")
        if (inbody or self.on.get("intro")) and not self.on.get("skip") and tag in BLOCK:
            self.flush()
            if tag in ("h2", "h3", "h4", "h5", "h6"): self.kind = "head"
            elif tag == "li": self.kind = "li"
        self.stack.append((tag, marks))
        for m in marks: self.on[m] = self.on.get(m, 0) + 1
        if "quote" in marks: self.flush(); self.kind = "quote"

    def handle_endtag(self, tag):
        if tag in VOID or not any(t == tag for t, _ in self.stack): return        # stray end tag
        while self.stack:
            t, marks = self.stack.pop()
            if (self.on.get("body") or self.on.get("intro")) and not self.on.get("skip") and (t in BLOCK or marks & {"quote", "body", "intro"}):
                self.flush()
            for m in marks:
                self.on[m] -= 1
                if m in ("title", "section", "dateline"): self.r[m] = clean("".join(self.field.pop(m)))
                elif m == "author":
                    n = clean("".join(self.field.pop(m)))
                    if n and n not in self.r["authors"]: self.r["authors"].append(n); self.r["author_links"].append(self.author_link)
                elif m == "label":
                    n = clean("".join(self.field.pop(m)))
                    if n and n not in self.r["labels"]: self.r["labels"].append(n)
                elif m == "link" and self.link:
                    self.r["links"].append([self.link[0], self.link[1], clean("".join(self.link[2]))[:200]]); self.link = None
            if t == tag: break

    def handle_data(self, d):
        for m in self.field:
            if self.on.get(m): self.field[m].append(d)
        if self.link is not None: self.link[2].append(d)
        if self.on.get("skip"): return
        if self.on.get("dateline"): return                  # kept in its own field
        if self.on.get("body") or self.on.get("intro"): self.buf.append(d)

LD = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.S)

def read_page(markup):
    a = markup.find("<main"); b = markup.find("</main", a)
    p = Page()
    try:
        p.feed(markup[max(a, 0):b if b > 0 else len(markup)]); p.close()
    except Exception:
        pass
    p.flush()
    r = p.r; r["ld"] = {}
    for m in LD.finditer(markup):
        try: j = json.loads(m.group(1))
        except Exception: continue
        if isinstance(j, dict) and j.get("@type") in ("NewsArticle", "Article"):
            au = j.get("author") or {}
            r["ld"] = {"section": j.get("articleSection") or "", "author": au.get("name", "") if isinstance(au, dict) else "",
                       "date": j.get("datePublished") or "", "keywords": j.get("keywords") or "", "headline": j.get("headline") or ""}
    return r

def load(path):
    """The output of this script as a dictionary: article number -> page record. Pages without a
    text block (the address now shows something else than an article) are left out."""
    pages = {}
    if path and os.path.exists(path):
        for line in gzip.open(path, "rt", encoding="utf-8"):
            r = json.loads(line)
            if r["body"] and r["paras"]: pages[r["id"]] = r
    return pages

def page_paragraphs(r):
    """Paragraphs of a page in reading order, as [kind, text]: the teaser, the dateline (written
    as on the page, "ვაშინგტონი —"), then the text."""
    out = [["teaser", t] for t in r["teaser"]]
    if r["dateline"]: out.append(["dateline", r["dateline"]])
    return out + r["paras"]

def one(path):
    r = read_page(gzip.open(path, "rt", encoding="utf-8", errors="replace").read())
    r["id"] = os.path.basename(path).split(".")[0]
    return json.dumps(r, ensure_ascii=False, sort_keys=True)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("raw"); ap.add_argument("out"); ap.add_argument("--jobs", type=int, default=4)
    a = ap.parse_args()
    files = sorted(glob.glob(f"{a.raw}/voa/site/*.html.gz"), key=lambda f: int(os.path.basename(f).split(".")[0]))
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    n = nobody = 0
    with open(a.out, "wb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as o, multiprocessing.Pool(a.jobs) as pool:
        for line in pool.imap(one, files, chunksize=50):
            o.write((line + "\n").encode("utf-8")); n += 1; nobody += '"body": false' in line
    print(f"pages read {n}, without a text block {nobody}")

if __name__ == "__main__":
    main()
