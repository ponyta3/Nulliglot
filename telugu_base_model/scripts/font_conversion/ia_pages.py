"""Cut the Internet Archive OCR text (item *_djvu.xml, one OBJECT per page) for the test pages.
Usage: python -I ia_pages.py <test_dir>   -> <key>/pNNNN.ia.txt (one OCR line per text line), plus the OCR engine named in the file"""
import json, os, sys, re
import xml.etree.ElementTree as ET
tdir = sys.argv[1]; ts = json.load(open(f"{tdir}/testset.json"))
for key, m in sorted(ts.items()):
    dj = m.get("djvu")
    if not dj or not os.path.exists(dj) or not m["pages"]: continue
    want = set(m["pages"]); pno = -1; got = 0; lines = []; npages = 0
    try:
        for ev, el in ET.iterparse(dj, events=("start", "end")):
            if ev == "start" and el.tag == "OBJECT": pno += 1; lines = []
            elif ev == "end" and el.tag == "LINE":
                if pno in want: lines.append(" ".join((w.text or "") for w in el.iter("WORD")))
                el.clear()
            elif ev == "end" and el.tag == "OBJECT":
                if pno in want:
                    open(f"{tdir}/{key}/p{pno:04d}.ia.txt", "w", encoding="utf8").write("\n".join(lines) + "\n"); got += 1
                el.clear()
    except ET.ParseError as e: print(key, "parse error", e)
    print(key, "IA pages in xml", pno + 1, "pdf pages", m["npages"], "written", got, flush=True)
