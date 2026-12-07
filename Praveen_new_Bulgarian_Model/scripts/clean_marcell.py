"""Clean the State Gazette legislation (MARCELL Bulgarian corpus, IfGPT_MARCELL.tar.gz).

    python clean_marcell.py <IfGPT_MARCELL.tar.gz> <out_dir>

Only the comment lines of each .conllup file are read: the document metadata (title, type,
date, url) and the "# text =" line of every sentence. The annotation columns are not used.
The sentences of one "# newpar" are joined into one paragraph. The first paragraph is dropped
when it only repeats the title. Documents that are translations are dropped (rule 4):
international treaties, agreements, conventions, protocols and memoranda, found by the
document type or the title. A paragraph is kept when at least 90% of its words are in the
Bulgarian alphabet (rule 11). Documents with fewer than 50 Bulgarian words, and documents
whose text repeats an earlier one, are dropped.

Writes <out_dir>/pages.jsonl ({"id", "date", "type", "title", "text"}), clean_stats.tsv and
types.tsv (documents and words per document type, kept and dropped).
"""
import collections, hashlib, json, os, re, sys, tarfile
from bgtext import is_bulgarian, nwords, tidy

SRC, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
TREATY_TYPE = re.compile(r"еждународ|[Дд]оговор|[Сс]поразумен|[Кк]онвенци|[Сс]погодб|[Мм]еморандум", re.U)
TREATY_TITLE = re.compile(r"^\W*(Споразумение|Спогодба|Конвенция|Протокол|Меморандум|Договор|Устав|Харта|"
                          r"Рамково споразумение|Финансов договор|Заемно споразумение|Допълнителен протокол|"
                          r"Изменени\w+ (на|към) (Споразумение|Спогодба|Конвенция|Протокол|Договор)|"
                          r"Регламент|Директива|Резолюция|Правила на|Международ\w+|Европейск\w+ (конвенция|спогодба|харта)|"
                          r"Анекс|Приложение към (Споразумение|Конвенция))", re.I | re.U)
tot, seen = collections.Counter(), set()
types = collections.defaultdict(collections.Counter)
with tarfile.open(SRC) as tar, open(f"{OUT}/pages.jsonl", "w", encoding="utf-8") as o, \
     open(f"{OUT}/clean_stats.tsv", "w", encoding="utf-8") as rep:
    rep.write("id\tdate\ttype\tstatus\tparagraphs\twords\ttitle\n")
    for m in tar:
        if not (m.isfile() and m.name.endswith(".conllup")): continue
        meta, pars = {}, []
        for l in tar.extractfile(m):
            if not l.startswith(b"#"): continue
            l = l.decode("utf-8", "replace").rstrip("\n")
            if l.startswith("# newpar"): pars.append([])
            elif l.startswith("# text = "):
                if not pars: pars.append([])
                pars[-1].append(l[9:].strip())
            elif " = " in l and not l.startswith("# sent_id"):
                k, v = l[2:].split(" = ", 1); meta.setdefault(k.strip(), v.strip())
        did = meta.get("newdoc id") or os.path.basename(m.name)[:-8]
        title, typ, date = meta.get("title", ""), meta.get("type", ""), meta.get("date", "")
        texts = [tidy(" ".join(s for s in p if s)) for p in pars]
        texts = [t for t in texts if t]
        if texts and tidy(title) and texts[0].lower() == tidy(title).lower(): texts = texts[1:]
        paras = []
        for p in texts:
            if is_bulgarian(p): paras.append(p)
            else: tot["paragraphs dropped by the 90% rule"] += 1
        body = "\n\n".join(paras); words = nwords(body)
        h = hashlib.sha1(body.encode()).hexdigest()
        if TREATY_TYPE.search(typ) or TREATY_TITLE.search(title): status = "dropped: treaty or other translated act"
        elif words < 50: status = "dropped: under 50 Bulgarian words"
        elif h in seen: status = "dropped: same text as an earlier document"
        else:
            status = "kept"; seen.add(h)
            tot["words kept"] += words; tot["paragraphs kept"] += len(paras)
            o.write(json.dumps({"id": did, "date": date, "type": typ, "title": title, "text": body},
                               ensure_ascii=False) + "\n")
        tot[status] += 1
        types[typ]["docs " + status.split(":")[0]] += 1; types[typ]["words " + status.split(":")[0]] += words
        rep.write(f"{did}\t{date}\t{typ}\t{status}\t{len(paras)}\t{words}\t{title[:150]}\n")
with open(f"{OUT}/types.tsv", "w", encoding="utf-8") as t:
    t.write("type\tdocs kept\twords kept\tdocs dropped\twords dropped\n")
    for typ, c in sorted(types.items(), key=lambda kv: -kv[1]["words kept"]):
        row = f"{typ}\t{c['docs kept']}\t{c['words kept']}\t{c['docs dropped']}\t{c['words dropped']}"
        t.write(row + "\n"); print(row)
for k, v in sorted(tot.items()): print(f"{v:>10}  {k}")
