# Georgian sources: strict shortlist

Survey of 4 December 2026, seven searches run in parallel. Details are in the files named in
the last column. Nothing is downloaded for the corpus yet: every word figure below is an
estimate made before cleaning, not a count.

## Sources that pass every condition

| Source | Licence basis | Georgian words (estimate) | What has to be removed | Details |
|---|---|---|---|---|
| Georgian Wikipedia (dump of 1 Dec 2026, 202,490 articles) | CC BY-SA 4.0 from the contributors | 31 to 34 million | 6,208 pages made with the translation tool; one-line template stubs (about 23% of articles, 3% of words); disambiguation, year and list pages | `wikimedia.md` |
| Voice of America, Georgian service, 2010 to 2025 (MOT archive, `kat_amerikiskhma.tgz`) | Public domain: text produced by the Voice of America | 8 to 15 million | items from AP, Reuters, AFP; items translated from English VOA reports; audio and video stubs | `sources_checked.md` |
| Open-access journals, 15 titles, and the Journal of Constitutional Law | CC BY or CC BY-SA printed by the publisher, checked per article | 4.5 to 5 million | translation sections, English articles, records with another licence or none, reference lists; some PDFs in old fonts | `publishers.md` |
| Georgian Wikisource, modern literature by authors dead by 1955 | Public domain by author | 1.3 to 1.5 million | authors still in copyright, translations, modern scholarship | `wikimedia.md` |
| Wikibooks, Wikiquote | CC BY-SA 4.0 | about 0.2 million | short pages, translated quotes, Bible text | `wikimedia.md` |
| Subtotal, without legal text | | about 45 to 56 million | | |
| Legislative Herald (matsne.gov.ge): consolidated laws, decrees, orders, ordinances, municipal acts | Article 8(1)(a) of the copyright law: official documents | 50 to 100 million raw | 1,428 treaties and the EU acts (translations), tables, older versions of the same act | `government_public_domain.md` |

On the Legislative Herald figure: 21 sampled documents give about 100 million words (range 60
to 150); an existing crawl of the site holds 48.8 million. The count will be known only after
the fetch, which takes about a week at the site's requested pace.

Tamil had 95.3 million words after cleaning, Telugu has 36.6 million so far.

## Sources that depend on a decision or a check

| Source | Georgian words (estimate) | Open point |
|---|---|---|
| Old and Middle Georgian texts on Wikisource (chronicles, charters, Vakhushti) | about 1.5 million | Georgian in the modern alphabet, but old language. Not decided |
| Typed classics of the National Library ("Georgian Literature", 2,397 works) | 1 to 4 million, overlapping Wikisource | The works are public domain for authors dead by 1955, but the library's terms allow personal use only |
| Court decisions (Supreme Court, common courts, Constitutional Court site) | tens of millions | Official documents by law. Counts and access not verified; the common-courts text has names replaced by dashes; publication seems to have stopped in 2020 |
| Parliament stenograms and bills | unknown | The site refuses automated requests; whether speeches are official documents is unclear |
| Journal of Law, Tbilisi State University | about 2 million | Article pages say CC BY-SA, the policy page says CC BY-NC-ND. Out unless the editors confirm |
| Gulani (Sokhumi State University), Economic Profile (Kutaisi University) | about 0.6 million and unknown | Licence statement covers the journal as a whole, not the older articles; old fonts |
| Ministry and agency websites (education, foreign affairs, city hall and others) | about 5 million | No licence stated; news items are probably not official documents |
| Geostat publications | under 5 million | Reuse allowed for any purpose with attribution; mostly tables |
| accreditation.ge (Public Health Institute) | about 0.2 million | CC BY 4.0 for its own text; origin of the Georgian text not checked |
| OCR of National Library newspapers before about 1920 | 60 to 100 million after cuts | See below |

## The OCR route (`ocr_route.md`)

- Public-domain scanned books are few (an estimated 800 to 1,400) and mostly low resolution.
- Newspapers of the 1860s to about 1920 are the only large pool.
- The stock Georgian-only Tesseract model reads the best pages at about 1 wrong word in 20 to
  30; the bar is 1 in 30. There is no benchmark text, and nobody on the project reads Georgian.
- The library's `robots.txt` blocks AI crawlers by name. No bulk download without the
  library's permission.
- The text would be Georgian of 100 to 160 years ago.

## Website list from FineWeb-2 (`web_pointer.md`)

FineWeb-2 was used only as a list of websites; its text was counted and deleted. It holds
3,706,659 Georgian documents and 1,177.6 million Georgian words from 32,072 domains. All 820
domains with at least 200,000 words were checked (564 could be read):

| Verdict | Domains | Words in FineWeb-2 (millions) |
|---|---|---|
| Open licence from the publisher | 6 | 22.5 |
| Government body | 16 | 16.2 |
| All rights reserved | 189 | 249.2 |
| No statement | 336 | 341.0 |
| Translated content | 28 | 64.2 |
| Social media or forum | 4 | 48.3 |
| Site gone | 139 | 97.9 |
| Refused automated access, or not reached | 101 | 173.1 |
| Non-commercial | 1 | 0.2 |

The six with an open licence are Wikipedia, Voice of America, Wikisource, accreditation.ge,
Wikibooks and a fan wiki. No large Georgian news site that could be read carries an open
licence. Not checked: the 31,252 smaller domains (19% of the words) and single blogs on
wordpress.com and blogspot.com.

## Left out

- Web collections with a licence from the collector only: FineWeb-2, CulturaX, FinePDFs,
  CulturaY, GlotCC, `RichNachos/georgian-corpus`, `tsch00001/georgian_news_corpus`,
  `mewmeters/georgian-web-raw` and `-dedub-filtered`, `iraklixyz/georgian-news-cleaned`,
  `ZurabDz/geo_small_corpus`, `TomC333/georgian-language-corpus`, and the small student
  scrapes. Leipzig Corpora Collection (not opened; from memory, crawled sentences).
- Non-commercial: BTU Georgian corpus (public part).
- No open licence: Georgian National Corpus, TITUS / ARMAZI, lib.ge, el.ge, school textbooks,
  reports of the Public Defender, the National Bank and the State Audit Office.
- All Georgian news sites and NGO sites that were checked (list in `publishers.md`).
- Translations and parallel sets: OPUS, Bible corpora, `Darsala/english_georgian_corpora`.
- Internet Archive scans (raw OCR, uploader licences).

## Instruction data (`instruction_data.md`)

No human-written Georgian instruction set and no human-written passage question-answer set
for training was found. Passing: LR-Sum (1,511 human-written news summaries) and template
passage tasks from our own corpus. For testing only: Belebele (900 passage questions,
human-translated) and about 890 native questions without a passage.

## Limits of this survey

- No figure is a count after cleaning.
- The Wikipedia total rests on 300 random articles; the Legislative Herald total on 21
  documents; journal totals on 5 or 6 PDFs each.
- The Voice of America public-domain sentence is on VOA's terms page, which names voanews.com;
  the Georgian site links to it.
- Nobody on the project reads Georgian, so "reads as human-written" was judged from structure,
  not from the language.
