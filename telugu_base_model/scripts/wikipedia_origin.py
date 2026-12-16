"""Record how every Telugu Wikipedia article was made, and which ones are left out.

    python wikipedia_origin.py <wikimedia_dir> <out.tsv>

<wikimedia_dir> holds the tewiki dump files fetched by download_sources.py. Reads
  stub-meta-history.xml.gz              first revision of every article: who created it, when
  change_tag.sql.gz, change_tag_def     revisions made with the Content Translation tool
  categorylinks.sql.gz, linktarget      categories of every article
  pages-articles.xml.bz2                section headings (census sections of village articles)
Writes one row per article (main namespace, not a redirect):
  page id, title, creator, created, translation tags, exclude
`exclude` is empty for an article that is kept, otherwise the first reason that applies:
  disambiguation      a page that only lists other articles
  bot-created         the first revision was made by an account with "bot" in its name
  translation tool    any revision carries a Content Translation or Section Translation tag
                      (machine translation offered to the editor, often kept unedited)
  translation flagged a maintenance category for machine-translated or untranslated pages
  village             a village category, or three or more of the section headings of the
                      text generated from the 2011 census
"""
import collections, gzip, re, sys
import xml.etree.ElementTree as ET
import wikitext

D, OUT = sys.argv[1], sys.argv[2]
TUP = re.compile(rb"\(((?:[^()']|'(?:[^'\\]|\\.)*')*)\)[,;]")
FLD = re.compile(rb"'((?:[^'\\]|\\.)*)'|([^,']+)")
FLAGGED = {"గూగుల్_అనువాద_వ్యాసాలు", "గూగుల్_అనువాద_వ్యాసాల_శుద్ధి_ప్రతిపాదనలు", "శుద్ధి_చేసిన_యాంత్రిక_అనువాద_వ్యాసాలు",
           "అనువాదం_తరువాత_శుద్ధిచేయవలసిన_వికీపీడియా_వ్యాసాలు", "సమీక్షించని_అనువాదాలున్న_పేజీలు", "అనువదించ_వలసిన_పేజీలు",
           "తెలియని_భాష_నుండి_అనువాదం_చేసిన_తరువాత_శుద్ధి_చేయవలసిన_వికీపీడియా_వ్యాసాలు"}
DISAMBIG = "అయోమయ_నివృత్తి"
VILLAGE = "గ్రామాలు"                       # "villages", in the names of the village categories
CENSUS = {"విద్యా సౌకర్యాలు", "భూమి వినియోగం", "విద్యుత్తు", "పారిశుధ్యం", "మార్కెటింగు, బ్యాంకింగు", "తాగు నీరు",
          "ఆరోగ్యం, పోషణ, వినోద సౌకర్యాలు", "సమాచార, రవాణా సౌకర్యాలు", "వైద్య సౌకర్యం", "నీటిపారుదల సౌకర్యాలు", "ఉత్పత్తి"}
HEAD = re.compile(r"^==\s*([^=].*?)\s*==\s*$", re.M)

def rows(name):
    """Rows of a MediaWiki SQL dump as lists of byte strings."""
    for line in gzip.open(f"{D}/tewiki-latest-{name}.sql.gz", "rb"):
        if line.startswith((b"INSERT INTO", b"(")):
            for m in TUP.finditer(line):
                yield [a or b for a, b in FLD.findall(m.group(1))]

first, revpage = {}, {}
for _, el in ET.iterparse(gzip.open(f"{D}/tewiki-latest-stub-meta-history.xml.gz", "rb")):
    if not el.tag.endswith("}page"): continue
    if el.find("./{*}ns").text == "0" and el.find("./{*}redirect") is None:
        pid = int(el.find("./{*}id").text); best = None
        for r in el.iterfind("./{*}revision"):
            c = r.find("./{*}contributor"); u = c.find("./{*}username"); ip = c.find("./{*}ip")
            name = u.text if u is not None else ip.text if ip is not None else ""
            ts = r.find("./{*}timestamp").text
            revpage[int(r.find("./{*}id").text)] = pid
            if best is None or ts < best[0]: best = (ts, name or "")
        first[pid] = (el.find("./{*}title").text,) + best
    el.clear()

tags = {int(r[0]): r[1].decode() for r in rows("change_tag_def")}
tool = {i for i, n in tags.items() if "translation" in n}
tagged = collections.defaultdict(set)
for r in rows("change_tag"):
    if r[3] != b"NULL" and int(r[-1]) in tool and int(r[3]) in revpage:
        tagged[revpage[int(r[3])]].add(tags[int(r[-1])])

target = {int(r[0]): r[2].decode("utf-8", "replace") for r in rows("linktarget") if r[1] == b"14"}
cats = collections.defaultdict(set)
for r in rows("categorylinks"):
    if int(r[0]) in first and int(r[-1]) in target: cats[int(r[0])].add(target[int(r[-1])])

census = set()
for pid, title, ns, text, red in wikitext.dump_pages(f"{D}/tewiki-latest-pages-articles.xml.bz2"):
    if ns == 0 and not red and len(CENSUS & {re.sub(r"[\[\]']", "", h).strip() for h in HEAD.findall(text)}) >= 3:
        census.add(int(pid))

tot = collections.Counter()
with open(OUT, "w", encoding="utf-8") as o:
    o.write("page_id\ttitle\tcreator\tcreated\ttranslation_tags\texclude\n")
    for pid, (title, ts, who) in sorted(first.items()):
        c = cats.get(pid, ())
        why = ("disambiguation" if DISAMBIG in c else
               "bot-created" if "bot" in who.lower() else
               "translation tool" if pid in tagged else
               "translation flagged" if FLAGGED & set(c) else
               "village" if pid in census or any(VILLAGE in x for x in c) else "")
        tot[why or "kept"] += 1
        o.write(f"{pid}\t{title}\t{who}\t{ts[:10]}\t{','.join(sorted(tagged.get(pid, ())))}\t{why}\n")
for k, v in tot.most_common(): print(k, v)
