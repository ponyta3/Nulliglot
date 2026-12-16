"""Build the benchmark: for the chosen books fetch 5 validated body pages as page images and save the ground truth.

Page images are Wikimedia page thumbnails of the scan (PDF page N = Page:<file>/N) at 3840 px width, the largest
size Wikimedia serves to unidentified clients (original-file downloads were refused with HTTP 429, see report).
Resumable: books already in <benchdir>/bench.json are kept.
Usage: build_bench.py <candidates.json> <wsdir> <benchdir>"""
import json, sys, os, re, time, hashlib, urllib.parse, urllib.request, urllib.error
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from textnorm import clean_wiki, toks
cf, wsdir, bdir = sys.argv[1:4]
os.makedirs(bdir, exist_ok=True)
C = json.load(open(cf)); meta = C["meta"]
UA = {"User-Agent": "corpus-survey/1.0"}; WIDTH = 3840

def fetch(u, dest):
    """200 -> True, 404/400 -> False. Sleeps as told on 429."""
    for a in range(12):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=180) as r:
                data = r.read()
            open(dest, "wb").write(data); return True
        except urllib.error.HTTPError as e:
            if e.code in (400, 403, 404): return False
            w = int(e.headers.get("Retry-After") or 30); print("  wait", e.code, w, flush=True); time.sleep(min(w, 900) + 5)
        except Exception as e:
            time.sleep(20)
    return False

def thumb(name, page, dest):
    n = name.replace(" ", "_"); h = hashlib.md5(n.encode()).hexdigest(); q = urllib.parse.quote(n)
    for repo in ("commons", "wikisource/te"):
        u = f"https://upload.wikimedia.org/wikipedia/{repo}/thumb/{h[0]}/{h[:2]}/{q}/page{page}-{WIDTH}px-{q}.jpg"
        time.sleep(3)
        if fetch(u, dest): return repo
    return None

pages = {}
for l in open(f"{wsdir}/pages.jsonl", encoding="utf8"):
    j = json.loads(l)
    if j["q"] != 4: continue
    name, pg = j["title"].split(":", 1)[1].rsplit("/", 1)
    if name in meta and pg.isdigit(): pages.setdefault(name, {})[int(pg)] = j["text"]

bench = json.load(open(f"{bdir}/bench.json")) if os.path.exists(f"{bdir}/bench.json") else {}
done = {v["index"]: k for k, v in bench.items()}
log = []; bid = len(bench)
def take(name, s):
    global bid
    m = meta[name]
    if name in done: return True
    if m["year_flag"]: log.append((name, "skipped: " + m["year_flag"] + f" vs index year {m['year']}")); return False
    el = m["eligible"]; pick = [el[round((i + 0.5) * len(el) / 5 - 0.5)] for i in range(5)]
    b = f"b{bid + 1:02d}"; os.makedirs(f"{bdir}/{b}", exist_ok=True); pg = {}; repo = None
    for f in os.listdir(f"{bdir}/{b}"): os.remove(f"{bdir}/{b}/{f}")
    for p in pick:
        repo = thumb(name, p, f"{bdir}/{b}/{p:04d}.jpg")
        if not repo:
            log.append((name, f"skipped: no thumbnail for page {p}"))
            for f in os.listdir(f"{bdir}/{b}"): os.remove(f"{bdir}/{b}/{f}")
            return False
        im = Image.open(f"{bdir}/{b}/{p:04d}.jpg")
        gt = clean_wiki(pages[name][p])
        open(f"{bdir}/{b}/{p:04d}.gt.txt", "w", encoding="utf8").write(gt)
        open(f"{bdir}/{b}/{p:04d}.wiki.txt", "w", encoding="utf8").write(pages[name][p])
        pg[f"{p:04d}"] = dict(w=im.width, h=im.height, colour=im.mode, gt_words=len(toks(gt)))
    bid += 1
    bench[b] = dict(index=name, title=m["title"], author=m["author"], year=m["year"], year_raw=m["year_raw"], stratum=s,
                    held_out=m["held_out"], hf_train_overlap=m["hf_train_overlap_median"], genre_auto=m["genre"],
                    poem_word_share=m["poem_word_share"], q3=m["q3"], q4=m["q4"], repo=repo, pages=pg)
    done[name] = b
    print(b, s, m["year"], m["genre"], "held-out" if m["held_out"] else "seen", name, [(v["w"], v["h"], v["colour"]) for v in pg.values()][:1], flush=True)
    json.dump(bench, open(f"{bdir}/bench.json", "w"), ensure_ascii=False, indent=1)
    return True

# Slots per era: books whose pages are in the HF model's training lines ("seen") and books that are not ("held",
# median page overlap with its training text under 5%), prose first. Order within an era is the seeded shuffle.
SLOTS = [("seen", "prose")] * 3 + [("seen", "verse"), ("held", "prose"), ("held", "prose"), ("held", "any")]
SLOTS2 = [("seen", "prose")] * 2 + [("held", "prose")] * 2 + [("any", "nonprose")]
def fits(name, held, genre):
    m = meta[name]; g = m["genre"]
    return (held == "any" or (held == "held") == m["held_out"]) and (genre == "any" or (genre == "nonprose" and g != "prose") or genre == g)
for s in ("pre-1930", "1930s", "1940s", "1950s", "1960s", "1970-89", "1990+"):
    order = C["order"][s]; chosen = [n for n in order if n in done]; slots = list(SLOTS2 if s in ("1970-89", "1990+") else SLOTS)
    for n in chosen:                                        # books fetched before the held-out rule count against a slot
        k = next((i for i, sl in enumerate(slots) if fits(n, *sl)), None)
        if k is not None: slots.pop(k)
    if s == "pre-1930": slots = [sl for sl in slots if sl[0] == "held"]      # this era was fetched first: only top up held-out books
    for held, genre in slots:
        for relax in ((held, genre), (held, "any"), ("any", genre), ("any", "any")):
            ok = False
            for name in order:
                if name in chosen or not fits(name, *relax): continue
                if take(name, s): chosen.append(name); ok = True; break
            if ok: break
json.dump(log, open(f"{bdir}/selection_log.json", "w"), ensure_ascii=False, indent=1)
print("books", len(bench), "skips", len(log))
