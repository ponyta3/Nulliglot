"""Download the transcripts of the National Assembly from parliament.bg. Nothing is cleaned here.

    python download_parliament.py <out_dir> plenary|committee [first_id [last_id]]

The site serves each record as JSON:
  plenary    https://www.parliament.bg/api/v1/pl-sten/<id>        (text in Pl_Sten_body)
  committee  https://www.parliament.bg/api/v1/com-steno/bg/<id>   (text in A_Cm_St_text)
Records before 1944 hold only a scanned PDF and an empty body; they are saved as they are and
left out at the cleaning step. Ids are tried from first_id upwards; with no last_id the run
stops after 400 ids in a row with no record. One request at a time, with a pause.

Writes <out_dir>/<kind>.jsonl (one record per line, with "_id" added) and <kind>_ids.tsv
(id, status, date, characters). Ids already listed in the .tsv are skipped, so the script can
be run again after a failure.
"""
import json, os, sys, time, urllib.error, urllib.request

UA = "research-downloader/1.0"
OUT, KIND = sys.argv[1], sys.argv[2]
FIRST = int(sys.argv[3]) if len(sys.argv) > 3 else 1
LAST = int(sys.argv[4]) if len(sys.argv) > 4 else None
URL, BODY, DATE = {"plenary": ("https://www.parliament.bg/api/v1/pl-sten/%d", "Pl_Sten_body", "Pl_Sten_date"),
                   "committee": ("https://www.parliament.bg/api/v1/com-steno/bg/%d", "A_Cm_St_text", "A_Cm_St_date")}[KIND]
PAUSE, GAP = 0.6, 400

def log(*a): print(time.strftime("%H:%M:%S"), *a, flush=True)

def get(i):
    """Returns (status, record). status: ok, none (no such record) or failed."""
    for t in range(4):
        try:
            req = urllib.request.Request(URL % i, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=90) as r:
                raw = r.read().decode("utf-8", "replace")
            try: d = json.loads(raw)
            except ValueError: return "none", None            # an HTML page: no such record
            if isinstance(d, dict) and (BODY in d): return "ok", d
            return "none", None
        except urllib.error.HTTPError as e:
            if e.code in (404, 500): return "none", None      # the site answers 500 for a missing id
            log("HTTP", e.code, i)
        except Exception as e:
            log("error", repr(e)[:100], i)
        time.sleep(15 * (t + 1))
    return "failed", None

os.makedirs(OUT, exist_ok=True)
ids_path = f"{OUT}/{KIND}_ids.tsv"
done = {}
if os.path.exists(ids_path):
    for l in open(ids_path):
        p = l.split("\t")
        if p[1] != "failed": done[int(p[0])] = p[1]
i, miss, n = FIRST, 0, 0
with open(f"{OUT}/{KIND}.jsonl", "a", encoding="utf-8") as o, open(ids_path, "a") as ids:
    while LAST is None or i <= LAST:
        if i in done:
            miss = 0 if done[i] == "ok" else miss + 1
        else:
            st, d = get(i)
            if st == "ok":
                d["_id"] = i
                o.write(json.dumps(d, ensure_ascii=False) + "\n"); o.flush()
                ids.write(f"{i}\tok\t{d.get(DATE)}\t{len(d.get(BODY) or '')}\n"); miss = 0
            else:
                ids.write(f"{i}\t{st}\t\t0\n"); miss += 1
            ids.flush(); n += 1
            if n % 200 == 0: log(KIND, "id", i, "requests", n)
            time.sleep(PAUSE)
        if LAST is None and miss >= GAP: break
        i += 1
log(KIND, "finished at id", i, "requests", n)
