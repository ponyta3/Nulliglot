"""Font inventory of a PDF: per font name, type, encoding, subset flag, ToUnicode presence, embedded font file kind.
Usage: python -I fontinfo.py [--json] file.pdf ...   (pages sampled: all up to 400)"""
import sys, re, json, warnings
warnings.filterwarnings("ignore")
import pymupdf
pymupdf.TOOLS.mupdf_display_errors(False)

def info(path, maxpages=400):
    doc = pymupdf.open(path); seen = {}
    n = len(doc); step = max(1, n // maxpages)
    for i in range(0, n, step):
        for xref, ext, typ, name, ref, enc in doc[i].get_fonts(full=False):
            if xref in seen: seen[xref]["pages"] += 1; continue
            obj = doc.xref_object(xref, compressed=True) if xref else ""
            tou = "/ToUnicode" in obj
            encobj = ""
            m = re.search(r"/Encoding\s*(\d+) 0 R", obj)
            if m: encobj = doc.xref_object(int(m.group(1)), compressed=True)[:4000]
            elif re.search(r"/Encoding\s*/(\w+)", obj): encobj = re.search(r"/Encoding\s*/(\w+)", obj).group(1)
            elif "/Encoding<<" in obj.replace(" ", ""): encobj = obj
            seen[xref] = dict(name=name, subset=bool(re.match(r"[A-Z]{6}\+", name)), base=re.sub(r"^[A-Z]{6}\+", "", name), type=typ, ext=ext,
                              enc=enc, tounicode=tou, differences="/Differences" in encobj, encobj=encobj[:300], pages=1)
    return dict(pages=n, producer=(doc.metadata or {}).get("producer"), creator=(doc.metadata or {}).get("creator"), fonts=list(seen.values()))

if __name__ == "__main__":
    js = "--json" in sys.argv; out = {}
    for p in [a for a in sys.argv[1:] if a != "--json"]:
        try: r = info(p)
        except Exception as e: print(p, "ERR", e); continue
        out[p] = r
        if js: continue
        print(f"== {p.split('/')[-1]}  pages={r['pages']} producer={r['producer']} creator={r['creator']}")
        agg = {}
        for f in r["fonts"]:
            k = (f["base"], f["type"], f["ext"], f["subset"], f["tounicode"], f["enc"], f["differences"])
            agg[k] = agg.get(k, 0) + f["pages"]
        for k, v in sorted(agg.items(), key=lambda x: -x[1])[:14]:
            print(f"   {k[0]:34} {k[1]:9} ext={k[2]:4} subset={k[3]!s:5} ToUni={k[4]!s:5} enc={k[5]} diff={k[6]} pages={v}")
    if js: json.dump(out, sys.stdout, ensure_ascii=False)
