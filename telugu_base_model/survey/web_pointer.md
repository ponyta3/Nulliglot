# Web collections used as a list of websites (3 Dec 2026)

Question: do the large Telugu web collections point to websites that carry their own open
licence, so that their text could be downloaded from the site itself and still meet the rules?

Answer: no new source. The only site with an open licence from its publisher that is not
already in the plan is Factly Telugu (about 1.2 million words), which the second search round
had already found, and some of its posts are Telugu versions of English ones.

No text from the collections was kept. Only website names and word counts were recorded.

## What was counted

| Collection | Telugu documents | Telugu words | Websites |
|---|---|---|---|
| FineWeb-2, `tel_Telu` | 1,983,328 | 719 million | 17,598 |
| HPLT 2.0 cleaned, `tel_Telu` | 2,058,193 | 769 million | 22,309 |

Sangraha and IndicCorp v2 could not be used this way: they do not give the web address of
each document.

The largest websites are news and film sites (Filmibeat, Asianet News, Sakshi, Eenadu, 10TV,
News18, Oneindia, Andhra Jyothy) and Telugu Wikipedia. Full lists: `web_pointer/hosts_fineweb2.tsv`
and `web_pointer/hosts_hplt2.tsv`.

## Licence check

Every website with at least 50,000 Telugu words in either collection was checked: 2,176
websites, 89% of all the words. For each, the home page and up to five terms, copyright or
about pages were read by a script that looks for open-licence wording
(`web_pointer/scripts/check_licence.py`). Every hit was then read by hand.

| Result | Websites | Words (millions) |
|---|---|---|
| Open-licence wording found (read by hand, below) | 63 | 125 |
| "All rights reserved" | 295 | 241 |
| No licence statement on the pages read | 920 | 373 |
| Refused automated access | 169 | 77 |
| Website no longer exists | 609 | 127 |
| Other error | 120 | 42 |

A website with no statement keeps all rights by default. The websites that refused access
were not read; the large ones among them are commercial news sites (News18, TV5) or already
in the survey as failing (Sanchika). Per-website results: `web_pointer/licence_check.tsv`;
the wording found: `web_pointer/licence_hits.json`.

## The 63 websites with open-licence wording

| Group | Websites | Verdict |
|---|---|---|
| Wikimedia projects (Wikipedia, Wikisource, Wiktionary, Wikiquote, Wikibooks) | 6 | Already in the plan, taken from the official dumps |
| Prajasakti, Nava Telangana | 3 | Already known: terms say CC BY-SA 4.0 but the footer says all rights reserved |
| Factly | 1 | CC BY 4.0 from the publisher for everything except videos. See below |
| `spveerapaneni.blogspot` (free software blog) | 1 | CC BY-SA 3.0 from the author. Passes, but only about 56,000 words |
| Non-commercial licences: the Actualidad blog network (machine-translated from Spanish, about 20 sites), four personal blogs, `wiki.swecha.org`, `poojalu.com` | about 27 | Fail: restricted licence, and the blog network is machine translation |
| Bible and religious translations (`ebible.org`, `wordproject.org`, `door43.org`, `vanipedia.org`, `jw.org`) | 5 | Fail: translations |
| `telugusahityam.com` | 1 | Hosts older literature with a public-domain label per work; its own writing is all rights reserved. Same question as Andhra Bharati; about 73,000 words in the crawl |
| False hits: the wording is in a privacy policy, a photo credit or a prohibition (ABP, Jagriti, AstroSage, CarDekho and others) | about 19 | Fail |

## Factly Telugu

- 4,546 Telugu posts on the site on 3 Dec 2026; 272 Telugu words per post on average in a
  sample of 500, so about 1.2 million words.
- Licence: "Except for videos, content on this site is licensed under a Creative Commons
  Attribution 4.0 International License", in the site footer.
- Translation: in a sample of 30 posts, 4 clearly have an English post on the same subject
  within a few days. The search only finds twins with similar wording, so the true share may
  be higher and is not known. Nobody on the project reads Telugu, so the posts cannot be judged
  by reading.
- All posts are fact-checks with a fixed layout, so the text is repetitive.

## Gathered on 3 Dec 2026

Downloaded to `data/raw/` on the laptop with `scripts/download_sources.py` (sources `factly`
and `blogs`). Counts are Telugu words in paragraphs that are mostly Telugu, before cleaning
and before removing duplicates.

| Source | Posts | Telugu words | Used |
|---|---|---|---|
| Factly Telugu, no English twin found | 3,144 | 928,438 | yes |
| Factly Telugu, Telugu web address, cannot be tested | 379 | 81,256 | yes |
| Factly Telugu, English twin found | 1,023 | 301,620 | no (translation) |
| `spveerapaneni.blogspot` | 323 | 43,669 | yes |
| **Added** | 3,846 | **1,053,363** | |

The twin test is `scripts/factly_twins.py`; the result for each post is in
`web_pointer/factly_posts.tsv`. `telugusahityam.com` was not gathered: most of its 1,798 pages
are a dictionary and the site's own descriptions, which are all rights reserved.
