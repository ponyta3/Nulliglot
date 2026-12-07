"""Clean a Bulgarian Wikimedia dump into one JSON line per page.

    python clean_wiki.py <dump.xml.bz2> <out_dir> <wikipedia|wikinews|wikisource> [--workers N] [--limit N]

Kept: main-namespace pages that are not redirects.
Whole pages dropped (rule 4, no translated text; rule 5, no broken text):
  - a translation credit ({{Превод от}}, {{Превод от 2}}, {{Превод}}, {{Машинен превод}}, ...)
  - marked as needing rewriting ({{Обработка}}), which on Bulgarian Wikipedia mostly flags raw translations
  - disambiguation pages
  - Wikisource: kept only when the page carries a public-domain notice (PD-old, PD-old-70,
    PD-BG-70) and its author is in BG_AUTHORS, a list of Bulgarian authors who wrote in standard
    Bulgarian and died more than 70 years ago. The author is read from the page's {{Творба}}
    header, or from the header of the work it is a part of. Translations, folk songs in dialect,
    decrees and works with no stated author are therefore left out (rules 4, 7 and 9).
Inside a page: markup, templates, references, tables and images are removed (bgwikitext.py);
the sections that only list sources, notes and links are cut; list items with fewer than 6
Bulgarian words are removed; a heading with no text under it is removed; a paragraph is kept
when at least 90% of its words are in the Bulgarian alphabet (rule 11). Pages left with fewer
than --min-words Bulgarian words are dropped.

Writes <out_dir>/pages.jsonl ({"id", "title", "text"}; paragraphs separated by a blank line),
clean_stats.tsv (every page and what was done) and dropped_templates.tsv.
"""
import argparse, collections, json, multiprocessing, os, re
import bgwikitext
from bgtext import is_bulgarian, nwords, tidy

TRANSLATED = re.compile(r"\{\{\s*(превод от ?2?|превод|преведена статия|машинен превод|"
                        r"транскрибиране и/или превод|translated page)\s*(\||\}\})", re.I)
REWRITE = re.compile(r"\{\{\s*обработка\s*(\||\}\})", re.I)
DISAMBIG = re.compile(r"\{\{\s*(пояснение|disambig|пояснителна страница|фамилно име|лично име)\s*(\||\}\})", re.I)
USGOV = re.compile(r"\{\{\s*pd-usgov", re.I)
HEADER = re.compile(r"\{\{\s*творба\b((?:(?!\{\{|\}\}).)*)\}\}", re.S | re.I)
PD = re.compile(r"\{\{\s*pd-(old|old-70|bg-70)\s*(\||\}\})", re.I)
PART_OF = re.compile(r"\{\{\s*:([^|{}\n]+?)/съдържание", re.I)
STOP = {"източници", "външни препратки", "бележки", "вижте също", "литература", "библиография", "галерия",
        "външни връзки", "източници и бележки", "бележки и източници", "използвана литература",
        "цитирана литература", "препратки", "виж също", "вижте още", "допълнителна литература", "източник",
        "за допълнително четене", "вътрешни препратки", "филмография", "дискография", "избрана филмография",
        "родословие", "класиране", "състав", "references", "external links", "see also", "notes"}
HEAD = re.compile(r"^(={2,6})\s*(.*?)\s*\1\s*$", re.M)
BULLET = re.compile(r"^[*#:;]+\s*(.*)$")
BG_AUTHORS = {
    "Иван Вазов", "Йордан Йовков", "Добри Немиров", "Христо Ботев", "Петко Славейков", "Васил Левски",
    "Христо Смирненски", "Димитър Подвързачов", "Георги Раковски", "Алеко Константинов", "Стефан Стамболов",
    "Александър Вутимски", "Анастас Иширков", "Райко Жинзифов", "Никола Вапцаров", "Добри Чинтулов",
    "Пенчо Славейков", "Христо Матов", "Гео Милев", "Пейо Яворов", "Чичо Стоян", "Мара Белчева",
    "Лазар Поптрайков", "Антон Страшимиров", "Любен Каравелов", "Григор Пърличев", "Христо Македонски",
    "Иван Хаджийски", "Атанас Буров", "Константин Жостов", "Георги Вазов", "Стамен Панчев", "Васил Попович",
    "Димчо Дебелянов", "Елин Пелин", "Захарий Стоянов", "Теодор Траянов", "Кирил Христов", "Цанко Церковски",
    "Стоян Михайловски", "Тодор Влайков", "Михалаки Георгиев", "Петко Тодоров", "Николай Лилиев",
    "Константин Величков", "Иван Андрейчин", "Васил Друмев", "Илия Блъсков", "Найден Геров",
}
ROOT_AUTHOR = {}                 # work title -> author, read from the dump before cleaning
H = bgwikitext.HEADING


def cut_sections(text):
    out, pos, skip = [], 0, 0
    for m in HEAD.finditer(text):
        if not skip: out.append(text[pos:m.start()])
        lvl = len(m.group(1)); name = re.sub(r"[\[\]']", "", m.group(2)).strip().lower()
        if skip and lvl <= skip: skip = 0
        if not skip and name in STOP: skip = lvl
        if not skip: out.append(m.group(0))
        pos = m.end()
    if not skip: out.append(text[pos:])
    return "".join(out)


def drop_short_bullets(text):
    keep = []
    for l in text.split("\n"):
        b = BULLET.match(l)
        if b and nwords(re.sub(r"\[\[[^\]|]*\|", "", b.group(1))) < 6: keep.append(""); continue
        keep.append(l)
    return "\n".join(keep)


def author_of(text):
    m = HEADER.search(text)
    if not m: return "", ""
    a = re.search(r"\|\s*автор\s*=\s*([^\n|]*)", m.group(1))
    name = re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]", r"\1", a.group(1)).strip() if a else ""
    return name, m.group(1)


def clean(job):
    pid, title, text, kind, min_words = job
    lost = collections.Counter(); author = ""
    if TRANSLATED.search(text): return pid, title, "dropped: translation credit", 0, author, None, lost
    if REWRITE.search(text): return pid, title, "dropped: marked for rewriting", 0, author, None, lost
    if DISAMBIG.search(text): return pid, title, "dropped: disambiguation", 0, author, None, lost
    if kind == "wikisource":
        author, header = author_of(text)
        if not author:
            part = PART_OF.search(text)
            for root in ([part.group(1).strip()] if part else []) + [title.split("/")[0]]:
                author = ROOT_AUTHOR.get(root.lower(), "")
                if author: break
        if USGOV.search(text) or re.search(r"превод|преведе|преводач", header, re.I) or "{{преводен текст" in text.lower():
            return pid, title, "dropped: translation", 0, author, None, lost
        if author not in BG_AUTHORS: return pid, title, "dropped: author not in the Bulgarian list", 0, author, None, lost
        if not PD.search(text): return pid, title, "dropped: no public-domain notice", 0, author, None, lost
        text = HEADER.sub("", text)
    paras = bgwikitext.strip(drop_short_bullets(cut_sections(text)), lost)
    kept = []
    for p in paras:
        head = p.startswith(H)
        p = "\n".join(x for x in (tidy(l) for l in p.lstrip(H).split("\n")) if x)
        if p and is_bulgarian(p): kept.append((head, p))
    out = []
    for i, (head, p) in enumerate(kept):          # a heading stays only when text follows it
        if head and (i + 1 == len(kept) or kept[i + 1][0]): continue
        out.append(p)
    body = "\n\n".join(out)
    words = nwords(body)
    if words < min_words: return pid, title, f"dropped: under {min_words} Bulgarian words", words, author, None, lost
    return pid, title, "kept", words, author, body, lost


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dump"); ap.add_argument("out"); ap.add_argument("kind", choices=["wikipedia", "wikinews", "wikisource"])
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--min-words", type=int, default=50)
    ap.add_argument("--limit", type=int, default=0, help="stop after N main-namespace pages (test runs)")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)

    def jobs():
        n = 0
        for pid, title, ns, text, red in bgwikitext.dump_pages(a.dump):
            if ns != 0 or red: continue
            n += 1
            if a.limit and n > a.limit: return
            yield pid, title, text, a.kind, a.min_words

    if a.kind == "wikisource":
        for pid, title, ns, text, red in bgwikitext.dump_pages(a.dump):
            if ns == 0 and not red and author_of(text)[0]: ROOT_AUTHOR[title.lower()] = author_of(text)[0]
    tot = collections.Counter(); lost = collections.Counter(); authors = collections.Counter()
    left = collections.Counter()
    with multiprocessing.Pool(a.workers) as pool, \
         open(f"{a.out}/pages.jsonl", "w", encoding="utf-8") as o, \
         open(f"{a.out}/clean_stats.tsv", "w", encoding="utf-8") as rep:
        rep.write("id\tstatus\twords\tauthor\ttitle\n")
        for pid, title, status, words, author, body, l in pool.imap(clean, jobs(), chunksize=200):
            tot[status] += 1; lost.update(l)
            if body is not None:
                tot["words kept"] += words; authors[author] += words
                o.write(json.dumps({"id": pid, "title": title, "text": body}, ensure_ascii=False) + "\n")
            elif "author not" in status: left[author] += 1
            rep.write(f"{pid}\t{status}\t{words}\t{author}\t{title}\n")
    with open(f"{a.out}/dropped_templates.tsv", "w", encoding="utf-8") as o:
        for k, v in lost.most_common(): o.write(f"{v}\t{k}\n")
    for k, v in sorted(tot.items()): print(f"{v:>10}  {k}")
    print("Bulgarian words inside dropped templates:", sum(lost.values()), lost.most_common(25))
    if a.kind == "wikisource":
        print("authors (words kept):", authors.most_common(80))
        print("authors left out (pages):", left.most_common(60))


if __name__ == "__main__":
    main()
