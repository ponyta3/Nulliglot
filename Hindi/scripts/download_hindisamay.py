#!/usr/bin/env python3
"""Download from Hindi Samay (hindisamay.com, Mahatma Gandhi Antarrashtriya Hindi
Vishwavidyalaya) the works of authors whose works are in the public domain.

  python download_hindisamay.py <raw_dir> writers      every writer page, then writers.tsv
  python download_hindisamay.py <raw_dir> works        the works of the selected writers

The site has no open licence, so nothing is taken on the site's word. A writer is selected
by our own rule, from the dates on the writer's page:
  - the page names Hindi among the writer's languages (works of Bengali, Urdu, Russian ...
    authors are translations: condition 4). A writer with Hindi and other languages is
    taken (Premchand: Hindi, Urdu); a work that names a translator is dropped later by
    clean_hindisamay.py
  - EXTRA: writers taken by hand because the page gives no language (Sahajanand Saraswati,
    1889 to 1950, wrote in Hindi)
  - the page gives a year of death, and it is 1965 or earlier (India: life + 60 years, so
    the works are in the public domain from 1 January 2026)
  - the year of birth is 1800 or later (earlier authors wrote verse in Braj and Awadhi,
    left out as on Wikisource)
Writes
  <raw_dir>/hindisamay/writers/<id>.html, writers.tsv (id, name, language, born, died,
      selected, works), works.tsv (writer, work id, title)
  <raw_dir>/hindisamay/works/<work id>_<part>.html   every part (chapter) of a work
One request a second; files on disk are not fetched again. Standard library only.
"""
import html
import os
import re
import sys
import time
import urllib.parse
import urllib.request

UA = "research-downloader/1.0"
BASE = "https://www.hindisamay.com"
PAUSE = 1.0
EXTRA = {1539}
TAG = re.compile(r"<[^>]+>")
YEAR = re.compile(r"(1[0-9]{3}|20[0-2][0-9])")
DEV_DIGITS = str.maketrans("०१२३४५६७८९", "0123456789")
WORK = re.compile(r'href="([^"]*?/content/(\d+)/1/[^"]*)"[^>]*>(.*?)</a>', re.S)
PART = re.compile(r'href="([^"]*?/content/(\d+)/(\d+)/[^"]*)"')


def address(href):
    """A link of the site as an address that can be fetched (the names in it are in Devanagari)."""
    p = urllib.parse.urlsplit(html.unescape(href).strip())
    return urllib.parse.urlunsplit(("https", "www.hindisamay.com", urllib.parse.quote(p.path), p.query, ""))


def fetch(url, tries=4):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=90) as r:
                return r.read()
        except Exception as e:
            if k == tries - 1:
                raise
            print(f"  retry {k + 1} after error: {e}", flush=True)
            time.sleep(15 * (k + 1))


def get(url, path):
    """Fetch url into path unless it is on disk. Returns the text."""
    if not os.path.exists(path):
        data = fetch(url)
        with open(path + ".part", "wb") as f:
            f.write(data)
        os.replace(path + ".part", path)
        time.sleep(PAUSE)
    return open(path, encoding="utf-8", errors="replace").read()


def text_of(markup):
    markup = re.sub(r"(?s)<(script|style).*?</\1>", " ", markup)
    return re.sub(r"\s+", " ", html.unescape(TAG.sub(" ", markup))).translate(DEV_DIGITS)


def field(text, label, stops):
    """The text after 'label :' up to the next label."""
    m = re.search(label + r"\s*:?\s*(.{0,160}?)(?=" + "|".join(stops) + r"|$)", text)
    return m.group(1).strip(" :") if m else ""


def writer_info(markup):
    m = re.search(r'(?s)id="ContentPlaceHolder1[^"]*"[^>]*>(.*)', markup)
    body = text_of(m.group(1) if m else markup)
    cut = body.find("लेखक सूची पर वापस")
    body = body[:cut] if cut > 0 else body
    stops = ["जन्म", "भाषा", "विधाएँ", "विधा ", "मुख्य कृतियाँ", "सम्मान", "निधन", "संपर्क", "हिंदी समय में"]
    born = YEAR.search(field(body, "जन्म", stops[1:]))
    died = YEAR.search(field(body, "निधन", ["हिंदी समय में", "संपर्क", "विशेष"]))
    lang = field(body, "भाषा", stops[2:])
    name = re.search(r"हिंदी समय में (.{1,80}?) की रचनाएँ", body)
    works = []
    for href, wid, title in WORK.findall(markup):
        t = text_of(title).strip()
        if t and wid not in [w[0] for w in works]:
            works.append((wid, t, address(href)))
    return (name.group(1).strip() if name else ""), lang, (born.group(1) if born else ""), \
        (died.group(1) if died else ""), works


def selected(lang, born, died):
    hindi = re.search(r"(?<!\S)(?:हिंदी|हिन्दी)(?=[\s,।.]|$)", lang) is not None and "अवधी" not in lang
    return hindi and died != "" and int(died) <= 1965 and (born == "" or int(born) >= 1800)


def writers(raw):
    os.makedirs(f"{raw}/writers", exist_ok=True)
    page = get(f"{BASE}/writer/writer.aspx", f"{raw}/writer_list.html")
    ids = sorted({int(i) for i in re.findall(r"(?:writer_details_n\.aspx\?id=|\.cspx\?id=)(\d+)", page)})
    print(f"writers listed: {len(ids)}", flush=True)
    n_sel = 0
    with open(f"{raw}/writers.tsv", "w", encoding="utf-8") as out, \
            open(f"{raw}/works.tsv", "w", encoding="utf-8") as wout:
        out.write("id\tname\tlanguage\tborn\tdied\tselected\tworks\n")
        wout.write("writer\twork\ttitle\taddress\n")
        for k, i in enumerate(ids, 1):
            try:
                markup = get(f"{BASE}/writer/writer_details_n.aspx?id={i}", f"{raw}/writers/{i}.html")
            except Exception as e:
                print(f"FAILED writer {i}: {e}", flush=True); continue
            name, lang, born, died, works = writer_info(markup)
            sel = selected(lang, born, died) or i in EXTRA
            n_sel += sel
            out.write(f"{i}\t{name}\t{lang}\t{born}\t{died}\t{int(sel)}\t{len(works)}\n")
            if sel:
                for wid, title, url in works:
                    wout.write(f"{i}\t{wid}\t{title}\t{url}\n")
            if k % 200 == 0:
                print(f"  {k} writer pages, {n_sel} selected", flush=True)
    print(f"writers {len(ids)}, selected {n_sel}")


def page(url, path):
    """A work page; a page on which the site reports an error is fetched once more, then given up."""
    for attempt in (1, 2):
        text = get(url, path)
        if "Error on Page" not in text[:3000]:
            return text
        os.remove(path)
    raise RuntimeError("the site reports an error on this page")


def works(raw):
    os.makedirs(f"{raw}/works", exist_ok=True)
    rows = [l.rstrip("\n").split("\t") for l in open(f"{raw}/works.tsv", encoding="utf-8")][1:]
    seen, parts_total, failed = set(), 0, 0
    for k, (writer, wid, title, url) in enumerate(rows, 1):
        if wid in seen:
            continue
        seen.add(wid)
        try:
            first = page(url, f"{raw}/works/{wid}_1.html")
            parts = {int(p): address(h) for h, w, p in PART.findall(first) if w == wid and int(p) > 1}
            for p in sorted(parts):
                page(parts[p], f"{raw}/works/{wid}_{p}.html")
            parts_total += len(parts) + 1
        except Exception as e:
            failed += 1
            print(f"FAILED work {wid}: {e}", flush=True)
        if k % 100 == 0:
            print(f"  {k} of {len(rows)} works, {parts_total} parts", flush=True)
    print(f"works {len(seen)}, parts {parts_total}, failed {failed}")


if __name__ == "__main__":
    raw = os.path.join(sys.argv[1], "hindisamay")
    os.makedirs(raw, exist_ok=True)
    {"writers": writers, "works": works}[sys.argv[2]](raw)
