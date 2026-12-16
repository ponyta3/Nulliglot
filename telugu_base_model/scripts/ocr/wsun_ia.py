"""Get the Wikisource scans from the Internet Archive where the same scan is kept there.

    python wsun_ia.py <files.tsv> <pages_wanted.tsv> <books root> <match.tsv>

Wikimedia refuses bulk downloads of the scan files (HTTP 429), so wsun_fetch.py got only a
few. Many of the files were copied to Wikimedia from an Internet Archive item, and the item
is still there. For every book of <files.tsv> (from wsun_list.py) that is not yet saved as
<books root>/<set>/pdf/<identifier>.pdf:
  1. The archive item is looked for in the file name and in the source and description lines
     of the file page (asked from the Wikisource API, ten files per request):
       - an archive.org address (details, download or stream);
       - a Digital Library of India number (2015.123456 gives in.ernet.dli.2015.123456);
       - a Universal Library name (letters, six digits, "mbp").
  2. Each PDF of the item is downloaded, smallest first, until one has exactly the number of
     pages that the Wikisource file has (file_pages). Only then are the page numbers of the
     list valid for it. A DjVu file at Wikisource is matched to the item's PDF the same way.
  3. A PDF holding only the wanted pages, in scan order, is saved, as wsun_fetch.py does.
One book at a time, a pause between requests, up to six tries, User-Agent
research-downloader/1.0. The job can be run again: saved books are skipped.
Writes <match.tsv>: identifier, set, archive item, where the item name was found, result,
pages; and adds a row to <books root>/<set>/pdf/fetch_log.tsv for every book saved.
"""
import csv, json, os, re, sys, time, urllib.parse, urllib.request
import pymupdf

UA = {"User-Agent": "research-downloader/1.0"}
ADDR = re.compile(r"archive\.org/(?:details|download|stream)/([A-Za-z0-9][A-Za-z0-9._-]+)")
DLI = re.compile(r"(?<!\d)(20[12]\d)[._ ](\d{5,6})(?!\d)")
MBP = re.compile(r"([A-Za-z][A-Za-z0-9]*\d{6}mbp)", re.I)

def get(url, timeout, tries=6, data=None):
    for attempt in range(tries):
        try: return urllib.request.urlopen(urllib.request.Request(url, data=data, headers=UA), timeout=timeout).read()
        except Exception as e:
            if getattr(e, "code", 0) == 404: return None
            print("retry", url[:110], e, flush=True); time.sleep(30 * (attempt + 1))
    return None

def source_lines(names):
    """File name -> text of the source, description and author lines of its file page."""
    out = {}
    for i in range(0, len(names), 10):
        part = names[i:i + 10]
        q = urllib.parse.urlencode(dict(action="query", prop="imageinfo", titles="|".join("File:" + n for n in part),
                                        iiprop="extmetadata", iiextmetadatafilter="Credit|ImageDescription|Artist",
                                        format="json", formatversion="2")).encode()
        raw = get("https://te.wikisource.org/w/api.php", 120, tries=3, data=q)
        if not raw: print("no answer for", len(part), "file pages", flush=True); continue
        r = json.loads(raw).get("query", {}); back = {"File:" + n: n for n in part}
        for m in r.get("normalized", []): back[m["to"]] = back.get(m["from"], m["from"].split(":", 1)[-1])
        for p in r.get("pages", []):
            meta = (p.get("imageinfo") or [{}])[0].get("extmetadata", {})
            if not isinstance(meta, dict): meta = {}
            name = back.get(p.get("title", ""))
            if name: out[name] = " ".join(str(v.get("value", "")) for v in meta.values() if isinstance(v, dict))
        time.sleep(3)
    return out

def candidates(name, text):
    """(archive item, where found), most direct first, no repeats."""
    seen, out = set(), []
    def add(i, where):
        i = i.rstrip(".")
        if i.lower() not in seen: seen.add(i.lower()); out.append((i, where))
    for m in ADDR.finditer(text): add(m.group(1), "address on the file page")
    for src, where in ((name, "file name"), (text, "file page")):
        for m in DLI.finditer(src): add(f"in.ernet.dli.{m.group(1)}.{m.group(2)}", f"library number in the {where}")
        for m in MBP.finditer(src): add(m.group(1), f"library name in the {where}"); add(m.group(1).lower(), f"library name in the {where}")
    return out

def main():
    files, wanted, root, match = sys.argv[1:5]
    pymupdf.TOOLS.mupdf_display_errors(False)
    want = {}
    for r in csv.DictReader(open(wanted, encoding="utf-8"), delimiter="\t"):
        want.setdefault(r["identifier"], []).append((int(r["page_in_pdf"]), int(r["page_in_scan"])))
    books = [r for r in csv.DictReader(open(files, encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE)
             if want.get(r["identifier"]) and not os.path.exists(f"{root}/{r['set']}/pdf/{r['identifier']}.pdf")]
    print(len(books), "books to look for", flush=True)
    names = {b["identifier"]: urllib.parse.unquote(b["file"]).replace("_", " ") for b in books}
    lines = source_lines(sorted(set(names.values())))
    print("file pages answered:", len(lines), flush=True)
    with open(match, "w", encoding="utf-8") as rep:
        rep.write("identifier\tset\tarchive_item\tfound_in\tresult\tpages\n")
        for b in books:
            i = b["identifier"]; out = f"{root}/{b['set']}/pdf"; pdf = f"{out}/{i}.pdf"; n_want = int(b["file_pages"])
            pages = [p for _, p in sorted(want[i])]
            text = urllib.parse.unquote(lines.get(names[i], ""))
            cand = candidates(names[i], text); result = "no archive item named"; item = where = ""
            for item, where in cand:
                m = get(f"https://archive.org/metadata/{item}/files", 120, tries=3)
                fl = [f for f in json.loads(m).get("result", []) if f["name"].lower().endswith(".pdf")] if m else []
                if not fl: result = "item not found or without PDF"; continue
                result = "no PDF with the same number of pages"
                for f in sorted(fl, key=lambda f: int(f.get("size", 0) or 0)):
                    data = get(f"https://archive.org/download/{item}/" + urllib.parse.quote(f["name"]), 1800)
                    time.sleep(5)
                    if not data or data[:4] != b"%PDF": result = "download failed"; continue
                    try:
                        doc = pymupdf.open(stream=data, filetype="pdf")
                        if len(doc) != n_want or pages[-1] > len(doc): result = f"no PDF with the same number of pages ({len(doc)} against {n_want})"; continue
                        doc.select([p - 1 for p in pages]); os.makedirs(out, exist_ok=True)
                        doc.save(pdf + ".part", garbage=3, deflate=False)
                        if len(pymupdf.open(pdf + ".part")) != len(pages): os.remove(pdf + ".part"); result = "cut file has the wrong number of pages"; continue
                    except Exception as e:
                        result = f"cannot cut: {type(e).__name__} {str(e)[:60]}"; continue
                    os.replace(pdf + ".part", pdf); result = "ok"
                    open(f"{out}/fetch_log.tsv", "a", encoding="utf-8").write(f"{i}\tok (archive {item})\t{f['name']}\t{len(data)}\t{n_want}\t{len(pages)}\n")
                    break
                if result == "ok": break
            rep.write(f"{i}\t{b['set']}\t{item}\t{where}\t{result}\t{len(pages) if result == 'ok' else 0}\n"); rep.flush()
            print(i, item, result, flush=True)

if __name__ == "__main__":
    main()
