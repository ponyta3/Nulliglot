"""Download candidate test PDFs (+ Internet Archive OCR page text) into data/pdf/<key>/.
Usage: python -I fetch_testset.py <data_dir>
Polite: one request at a time, 1.5 s pause, back-off on 429/503. Generic User-Agent, no personal data."""
import json, os, sys, time, urllib.request, urllib.parse, urllib.error
UA = "corpus-survey/1.0"
D = sys.argv[1]

def get(url, dst=None, tries=5):
    for k in range(tries):
        try:
            r = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=180)
            data = r.read()
            if dst:
                with open(dst, "wb") as f: f.write(data)
            time.sleep(1.5); return data
        except urllib.error.HTTPError as e:
            if e.code in (429, 503): time.sleep(30 * (k + 1)); continue
            print("  HTTP", e.code, url); return None
        except Exception as e:
            print("  ERR", e, url); time.sleep(10)
    return None

# key, source label, year, kind, identifier, pdf-name filter (substring) or None
IA = [
 ("amm2015", "Ammanudi", 2015, "ammanudi-telugu-magazine", "2015_vol-1_issue-06.pdf"),
 ("amm2017", "Ammanudi", 2017, "ammanudi-telugu-magazine", "2017_vol-3_issue-09.pdf"),
 ("amm2019", "Ammanudi", 2019, "ammanudi-telugu-magazine", "2019_vol-5_issue-08.pdf"),
 ("amm2021", "Ammanudi", 2021, "ammanudi-telugu-magazine", "2021_vol-7_issue-06.pdf"),
 ("amm2023", "Ammanudi", 2023, "ammanudi-telugu-magazine", "2023_vol-9_issue-6.pdf"),
 ("vk2003", "Veekshanam", 2003, "VeekshaNam017_October_01-15_2003", None),
 ("vk2007", "Veekshanam", 2007, "VeekshaNam067_February.2007", None),
 ("vk2011", "Veekshanam", 2011, "VeekshaNam118_May.2011", None),
 ("vk2015", "Veekshanam", 2015, "VeekshaNam169_August.2015.pdf", None),
 ("vk2019", "Veekshanam", 2019, "VeekshaNam220_November.2019.pdf", None),
 ("ap2000", "AP Assembly", 2000, "aplegislature.assembly.24.08.2000AssemblyDebate", None),
 ("ap2001", "AP Assembly", 2001, "aplegislature.assembly.011_04_20010220", None),
 ("ap2003", "AP Assembly", 2003, "aplegislature.assembly.011_10_20030222", None),
 ("ap2005", "AP Assembly", 2005, "aplegislature.assembly.012_03_20050317", None),
 ("ap2007", "AP Assembly", 2007, "aplegislature.assembly.012_09_20070308", None),
 ("ap2009", "AP Assembly", 2009, "aplegislature.assembly.013_01_20090610", None),
 ("ap2011", "AP Assembly", 2011, "aplegislature.assembly.013_07_20110218", None),
 ("ap2012", "AP Assembly", 2012, "aplegislature.assembly.013.02.03.27.02.2012", None),
 ("ap2014", "AP Assembly", 2014, "aplegislature.assembly.03.01.2014", None),
 ("ap2015", "AP Assembly", 2015, "aplegislature.assembly.14.05.03.02.09.2015", None),
 ("ap2017", "AP Assembly", 2017, "aplegislature.assembly.31.3.2017", None),
 ("ap2018", "AP Assembly", 2018, "aplegislature.assembly.1192018AssemblyDebate", None),
 ("ap2023", "AP Assembly", 2023, "aplegislature.assembly.16.3.2023", None),
 ("ts2014", "TS Assembly", 2014, "telanganalegislature.assembly.1_10_06_2014_1", None),
 ("ts2015", "TS Assembly", 2015, "telanganalegislature.assembly.1_14_03_2015_1", None),
 ("ts2016", "TS Assembly", 2016, "telanganalegislature.assembly.1_28_03_2016_3", None),
 ("ts2019", "TS Assembly", 2019, "telanganalegislature.assembly.1_15_09_2019_1", None),
 ("ts2020", "TS Assembly", 2020, "telanganalegislature.assembly.1_08_09_2020_1", None),
 ("ts2021", "TS Assembly", 2021, "telanganalegislature.assembly.1_05_10_2021_1", None),
 ("ts2022", "TS Assembly", 2022, "telanganalegislature.assembly.1_12_03_2022_1", None),
]
COMMONS = [
 ("tsc_batukamma", "TS Lang&Culture Dept", None, "బతుకమ్మ పాటలు.pdf"),
 ("tsc_ruchulu", "TS Lang&Culture Dept", None, "తెలంగాణ రుచులు.pdf"),
 ("tsc_alugu", "TS Lang&Culture Dept", None, "అలుగు దుంకిన అక్షరం.pdf"),
 ("tsc_akupacha", "TS Lang&Culture Dept", None, "ఆకుపచ్చని పొద్దు పొడుపు.pdf"),
 ("nas_1857", "Syed Naseer Ahamed", None, "1857 ముస్లింలు.pdf"),
 ("nas_chira", "Syed Naseer Ahamed", None, "చిరస్మరణీయులు, మొదటి భాగం.pdf"),
 ("nas_tipu", "Syed Naseer Ahamed", None, "మైసూరు పులి టిపూ సుల్తాన్.pdf"),
]
man = {}
mf = f"{D}/manifest.json"
if os.path.exists(mf): man = json.load(open(mf))
for key, src, year, ident, want in IA:
    if key in man and os.path.exists(man[key]["pdf"]): continue
    d = f"{D}/pdf/{key}"; os.makedirs(d, exist_ok=True)
    m = get(f"https://archive.org/metadata/{ident}")
    if not m: continue
    m = json.loads(m); fs = m.get("files", [])
    pdfs = [f for f in fs if f["name"].lower().endswith(".pdf") and f.get("source") == "original" and (want is None or f["name"] == want)]
    if not pdfs: print(key, "no original pdf"); continue
    pdfs.sort(key=lambda f: -int(f.get("size") or 0)); f = pdfs[0]
    if int(f["size"]) > 260e6: print(key, "too large", f["size"]); continue
    stem = f["name"][:-4]
    dj = [g["name"] for g in fs if g.get("format") == "Djvu XML" and g["name"].startswith(stem)]
    base = f"https://archive.org/download/{ident}/"
    ok = get(base + urllib.parse.quote(f["name"]), f"{d}/doc.pdf")
    if ok is None: continue
    if dj: get(base + urllib.parse.quote(dj[0]), f"{d}/ia_djvu.xml")
    man[key] = dict(source=src, year=year, host="archive.org", item=ident, file=f["name"], format=f.get("format"), size=int(f["size"]),
                    licence=m["metadata"].get("licenseurl"), pdf=f"{d}/doc.pdf", djvu=f"{d}/ia_djvu.xml" if dj else None)
    print(key, f["name"], f.get("format"), f["size"], "djvu" if dj else "no-djvu", flush=True)
    json.dump(man, open(mf, "w"), ensure_ascii=False, indent=1)
for key, src, year, title in COMMONS:
    if key in man and os.path.exists(man[key]["pdf"]): continue
    d = f"{D}/pdf/{key}"; os.makedirs(d, exist_ok=True)
    ok = get("https://commons.wikimedia.org/wiki/Special:FilePath/" + urllib.parse.quote(title), f"{d}/doc.pdf")
    if ok is None: continue
    man[key] = dict(source=src, year=year, host="commons.wikimedia.org", item="File:" + title, file=title, size=len(ok), pdf=f"{d}/doc.pdf", djvu=None)
    print(key, title, len(ok), flush=True)
    json.dump(man, open(mf, "w"), ensure_ascii=False, indent=1)
