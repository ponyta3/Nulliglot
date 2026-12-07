"""Record how every Belarusian Wikipedia article was made.

    python wikipedia_origin.py <wikimedia_dir> <out.tsv>

<wikimedia_dir> holds the dump files of the wiki named as third argument (bewiki or be_x_oldwiki) of 1 December 2026 fetched by download_sources.py.
Reads
  pages-articles.xml.bz2            the articles: main namespace, not a redirect
  stub-meta-history.xml.gz          every revision without text: who made the first one, when
  change_tag.sql.gz, change_tag_def revisions made with the Content Translation tool
  user_groups.sql.gz                accounts that hold the bot flag now
  page_props.sql.gz                 disambiguation pages
  categorylinks.sql.gz, linktarget  categories of every article
Writes one row per article, in page-id order. Nothing is decided here; clean_wikipedia.py
applies the exclusions. Columns:
  page_id, title
  creator, creator_id   account (or address) of the oldest revision; id 0 for an address
  created               date of the oldest revision
  revisions             number of revisions in the history
  bot                   "flag" if the creator holds the bot flag now, "name" if only its name
                        says so (ends in bot / бот: former bots), else empty
  translation_tags      Content Translation tags found on any revision of the page:
                        contenttranslation, contenttranslation-v2, sectiontranslation,
                        contenttranslation-high-unmodified-mt-text,
                        campaign-external-machine-translation
  other_tags            editcheck-llm-paste, editcheck-llm-paste-shown (text pasted from a
                        language model, as judged by the editing software), if any
  disambiguation        1 if page_props marks the page as a disambiguation page
  categories            all categories of the page, separated by |
"""
import collections, gzip, re, sys
import xml.etree.ElementTree as ET
import wikitext

D, OUT = sys.argv[1], sys.argv[2]
WIKI = sys.argv[3] if len(sys.argv) > 3 else "bewiki"
PRE = f"{D}/{WIKI}-20261201-"
TUP = re.compile(rb"\(((?:[^()']|'(?:[^'\\]|\\.)*')*)\)[,;]")
FLD = re.compile(rb"'((?:[^'\\]|\\.)*)'|([^,']+)")
BOTNAME = re.compile(r"(?:bot|бот)\b|бот$|^bot", re.I)
LLM = {"editcheck-llm-paste", "editcheck-llm-paste-shown"}

def rows(name):
    """Rows of a MediaWiki SQL dump as lists of byte strings."""
    for line in gzip.open(f"{PRE}{name}.sql.gz", "rb"):
        if line.startswith((b"INSERT INTO", b"(")):
            for m in TUP.finditer(line):
                yield [a or b for a, b in FLD.findall(m.group(1))]

def unesc(b):
    return re.sub(rb"\\(.)", rb"\1", b).decode("utf-8", "replace")

def main():
    articles = {}
    for pid, title, ns, text, red in wikitext.dump_pages(f"{PRE}pages-articles.xml.bz2"):
        if ns == 0 and not red: articles[int(pid)] = title
    print("articles (main namespace, not redirects):", len(articles))

    tags = {int(r[0]): r[1].decode() for r in rows("change_tag_def")}
    tool = {i for i, n in tags.items() if "translation" in n}
    watch = tool | {i for i, n in tags.items() if n in LLM}
    print("translation tags:", sorted(tags[i] for i in tool))
    revtags = collections.defaultdict(set)              # revision id -> tag names
    for r in rows("change_tag"):
        if r[3] != b"NULL" and int(r[5]) in watch: revtags[int(r[3])].add(tags[int(r[5])])

    botflag = {int(r[0]) for r in rows("user_groups") if r[1] == b"bot"}
    disambig = {int(r[0]) for r in rows("page_props") if r[1] == b"disambiguation"}

    first, nrev, tagged = {}, {}, collections.defaultdict(set)
    for _, el in ET.iterparse(gzip.open(f"{PRE}stub-meta-history.xml.gz", "rb")):
        if not el.tag.endswith("}page"): continue
        pid = int(el.find("./{*}id").text)
        if pid in articles:
            best = None; n = 0
            for r in el.iterfind("./{*}revision"):
                n += 1
                rid = int(r.find("./{*}id").text)
                if rid in revtags: tagged[pid] |= revtags[rid]
                ts = r.find("./{*}timestamp").text
                if best is None or (ts, rid) < best[:2]:
                    c = r.find("./{*}contributor")
                    u = c.find("./{*}username") if c is not None else None
                    ip = c.find("./{*}ip") if c is not None else None
                    uid = c.find("./{*}id") if c is not None else None
                    name = u.text if u is not None else ip.text if ip is not None else ""
                    best = (ts, rid, name or "", int(uid.text) if uid is not None and uid.text else 0)
            first[pid] = best; nrev[pid] = n
        el.clear()

    target = {int(r[0]): unesc(r[2]) for r in rows("linktarget") if r[1] == b"14"}
    cats = collections.defaultdict(set)
    for r in rows("categorylinks"):
        if int(r[0]) in articles and int(r[-1]) in target: cats[int(r[0])].add(target[int(r[-1])])

    tot = collections.Counter()
    with open(OUT, "w", encoding="utf-8") as o:
        o.write("page_id\ttitle\tcreator\tcreator_id\tcreated\trevisions\tbot\ttranslation_tags\tother_tags\t"
                "disambiguation\tcategories\n")
        for pid in sorted(articles):
            ts, rid, who, uid = first.get(pid, ("", 0, "", 0))
            bot = "flag" if uid in botflag else "name" if BOTNAME.search(who) else ""
            tg = tagged.get(pid, set())
            tr = sorted(t for t in tg if t not in LLM); ot = sorted(t for t in tg if t in LLM)
            dis = "1" if pid in disambig else ""
            tot["articles"] += 1; tot["no history found"] += pid not in first
            tot["creator has the bot flag"] += bot == "flag"; tot["creator is a bot by name only"] += bot == "name"
            tot["with a translation tag"] += bool(tr); tot["with a language-model paste tag"] += bool(ot)
            tot["disambiguation"] += bool(dis)
            for t in tr + ot: tot["tag " + t] += 1
            o.write(f"{pid}\t{articles[pid]}\t{who}\t{uid}\t{ts[:10]}\t{nrev.get(pid, 0)}\t{bot}\t{','.join(tr)}\t"
                    f"{','.join(ot)}\t{dis}\t{'|'.join(sorted(cats.get(pid, ())))}\n")
    for k, v in tot.items(): print(k, v)

if __name__ == "__main__":
    main()
