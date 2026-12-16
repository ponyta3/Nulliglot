# Strict Telugu shortlist

First survey, 28 November 2026, on and off Hugging Face. It uses the same rules as the Tamil
survey (`tamil_base_model/survey/strict_shortlist.md`).

Status: the survey of sources and both measurements (Wikipedia sample, OCR benchmark) are
done. No text has been downloaded.

## Rules applied

A source is kept only if it meets all of these:

1. Original Telugu text in Telugu script. English brand names and digits are allowed.
2. No machine-translated or synthetic text.
3. A clear licence that allows a research release, granted by the authors, publisher or
   government. No "no licence", no non-commercial, no no-derivatives.
4. No corrupted text (bad OCR, broken font encodings).
5. No social media, no Telugu written in Latin letters.
6. Well documented: the source says where the text came from.

Web-crawl collections whose licence comes only from the collector are not used for training
(decision of 28 November 2026 for Tamil, applied here too). They are listed in Group B for the
record.

## Main result

Telugu has much less strict text than Tamil. The sources that meet every rule today hold
roughly 35 to 45 million words, against 95 million for Tamil. The two things that supplied
most of the Tamil corpus have no ready Telugu equivalent:

- **No nationalised books.** No Andhra Pradesh or Telangana scheme buys authors' rights and
  releases the books. Public-domain status has to be shown author by author.
- **OCR is far worse.** The existing text of the scanned books has about 1 wrong word in 3;
  the Tamil bar was about 1 in 30.

## Group A: meets every rule

| # | Source | Text | Words (millions) | Licence | Filter needed | Link |
|---|---|---|---|---|---|---|
| A1 | Telugu Wikisource, proofread and validated pages | Printed books typed and checked by volunteers; about half the pages are verse | about 14 (estimate from a sample of 1,376 pages) | CC BY-SA 4.0; underlying books public domain or released by their authors | Strip wiki markup; skip the 96,806 unproofread pages; separate Sanskrit works in Telugu script; find translated books | [site](https://te.wikisource.org/) · [dump](https://dumps.wikimedia.org/tewikisource/latest/) |
| A2 | Telugu Wikipedia, cleaned | Encyclopedia, 131,771 articles, 69.6 million words as delivered | 20 to 30 after cleaning (rough estimate, not measured) | CC BY-SA 4.0 | Drop village articles built from census templates (about half of all words in one sample), bot-created stubs, articles made with the Content Translation tool, and any left from the Google translation project | [site](https://te.wikipedia.org/) · [dump](https://dumps.wikimedia.org/tewiki/latest/) |
| A3 | Auchithyam research journal | Peer-reviewed articles on Telugu literature and language, 73 issues, 2020 to 2026, full text as web pages | about 1.3 (estimate from 3 issues and 2 articles) | CC BY 4.0, stated by the publisher in the footer of every page | Crawl article pages; check articles for machine-assisted translation (1 of 2 read looked like it); articles quote copyrighted poems | [site](https://auchithyam.com/) |
| A4 | Telugu Wikibooks and Wikiquote | Textbooks, quotations | 0.27 and 0.24 as delivered | CC BY-SA 4.0 | Strip wiki markup | [Wikibooks](https://te.wikibooks.org/) · [Wikiquote](https://te.wikiquote.org/) |

There is no Telugu Wikinews.

### Measurements behind A1

Counts from the Telugu Wikisource site on 28 November 2026, and a random sample of 2,500 pages
of the page namespace:

| Page status | Pages on the site | Mean Telugu words per page (sample) | Estimated words (millions) | Pages marked as verse (sample) |
|---|---|---|---|---|
| Validated | 54,730 | 117 | 6.4 | 41% |
| Proofread | 80,194 | 93 | 7.4 | 59% |
| Not proofread (raw OCR) | 96,806 | 136 | 13.2 | 2% |
| Problematic | 686 | 86 | 0.1 | 0% |
| Without text | 4,429 | 0 | 0 | 0% |

The site reports 29.0 million words in its content pages; that figure includes text from
unproofread pages.

Exact count from the full dump of 2 November 2026 (wiki markup stripped, Telugu-script words
only):

| Part of Wikisource | Pages | Telugu words (millions) |
|---|---|---|
| Validated scan pages | 54,483 | 6.03 |
| Proofread scan pages | 79,532 | 7.51 |
| Texts typed directly, with no scan behind them | 9,568 | 4.31 |
| Not proofread scan pages (raw OCR, not usable) | 65,936 | 9.04 |

Proofread and validated pages together hold 13.5 million words; 51% of those pages are
marked as verse. The 4.3 million directly typed words were not in the first estimate. They
include Pothana's Bhagavatam, but also Sanskrit works written in Telugu script (Vamana
Purana, Amarakosha, Vishnu Sahasranama) and a Quran translation, which must be removed, and
they have no scan to check against. Upper limit for Wikisource: about 17.8 million words
before those removals. 19,064 proofread or validated pages (2.0 million words) are not yet
placed in any finished book and need to be read from the page namespace directly.

Books released by their authors under CC BY-SA are on Wikisource and should be picked up with
A1: ten books of Indu Gnaana Vedika (2014), 17 to 19 books by seven authors from a 2016
relicensing campaign of the Centre for Internet and Society, and ten books by Syed Naseer
Ahamed.

For comparison, proofread plus validated pages on other Wikisources on the same day: Tamil
217,513; Telugu 134,924; Bengali 105,822; Hindi 80,375; Malayalam 37,194. Among these, only
Tamil has more than Telugu.

### What is known about A2

- Random sample of 279 articles, 28 November 2026 (first revision and current text of each;
  400 were drawn, 121 were lost to request limits). Margins are about 5 to 6 points either way.

  | How the article was created | Share of articles | Share of Telugu words |
  |---|---|---|
  | By a bot (all 56 in 2005 to 2008; 51 by one bot, Vyzbot) | 20% | 25% |
  | With the Content Translation tool (52 of 53 since 2019) | 19% | 16% |
  | Neither | 61% | 59% |

  The "neither" group is at most about 41 million words. It still contains village articles
  written by hand around census text, which have no label, so the usable amount is lower.
  A quarter of all articles have under 100 Telugu words; they hold 3% of the words.
- 46,307 revisions carry the Content Translation tag.
- About 30,000 village stubs were created by bot in 2006 to 2008 and were filled from 2019
  with text generated from the 2011 census. In a sample of 1,000 articles from the 2023 dump
  (taken in ten blocks, so not fully random), 36% were village articles and the census
  articles held about 52% of the words.
- The Google translation project (2009 to 2011) added 1,989 machine-translated pages; a talk
  page note says 1,808 of them were deleted on 5 February 2020. Old copies of Wikipedia on
  Hugging Face and in web crawls still contain them.

## Scanned public-domain books (possible later source, not usable today)

| Fact | Value |
|---|---|
| Telugu books of the Digital Library of India on the Internet Archive | 18,221, all downloadable as scans with an existing OCR text |
| Printed before 1950 / 1950 to 1965 / after 1965 / no year | 8,148 / 4,183 / 5,483 / 407 |
| Rights statement on the scans | None. 90 items carry a licence link; those checked are non-commercial |
| Books whose named authors all died in or before 1965 (exact name match with Wikidata) | 1,497 by 328 authors: 1,085 printed before 1950, 302 in 1950 to 1965, 100 later, 10 undated |
| Existing OCR text against proofread Wikisource pages | 1950 book: 28.5% of words wrong (1 in 3.5); 1926 book: 42% (1 in 2.4). Two books only |
| Best openly available Telugu OCR model (`harsha-desaraju/telugu-ocr-model`, its own figure) | 9.5% of words wrong (about 1 in 10) on Wikisource lines |

Estimate from the scan search: none of this text meets the bar today. If a retrained OCR model
reached about 1 wrong word in 30 on print from the 1950s and 1960s, the yield would be roughly
5 to 15 million words; perhaps 20 million if print from the 1930s and 1940s also passed. The
public-domain books are mostly older print, and much of it is verse, drama or commentary.

Telugu Wikisource has about 135,000 proofread pages tied to the same scans, which is training
material for an OCR model.

OCR benchmark on 47 books and 235 proofread pages (`ocr_benchmark.md`): the best system, the
Hugging Face line model, has 1 wrong word in 8.7 against the Wikisource text; Tesseract has
about 1 in 2. A hand check of 48 errors suggests the true rate of the best system is about 1
in 21, because the Wikisource text itself often differs from the print. Print before 1950 is
estimated at 1 in 15 to 18, and most public-domain books are from that period.

Other libraries: the State Central Library in Hyderabad reports about 10,000 Telugu books
digitised but they are not online. The National Digital Library of India, HathiTrust and the
British Library's Endangered Archives could not be checked.

## Needs a decision

| Source | Text | Words (millions) | Issue | Link |
|---|---|---|---|---|
| Andhra Bharati | Classical and modern literature typed by hand: Mahabharata, Bhagavata, satakas, kirtanas, plays; about 300 works | 2 to 4 (estimate) | The site grants no licence. The old works are public domain, but the collection also holds authors still in copyright, so each work needs an author check. Mostly classical verse | [site](https://andhrabharati.com/) |
| StoryWeaver, Telugu | Children's stories, 989 books | under 0.4 | CC BY 4.0, but all 15 stories sampled were translations | [site](https://storyweaver.org.in/) |
| Project Gutenberg, Telugu | Six novels by Mahidhara Ramamohan Rao | 0.3 to 0.5 (estimate) | Marked public domain in the USA; the author died in 2000, so still in copyright in India. Pages could not be read | [site](https://www.gutenberg.org/) |
| SANKALPA journal (Telangana tribal welfare society) | 4 Telugu articles, PDF | about 0.01 | CC BY 4.0, but tiny and PDF extraction untested | [site](https://twreisjournals.telangana.gov.in/) |

## Group B: large web collections, licence from the collector only (not used)

| Source | Size | Note |
|---|---|---|
| `ai4bharat/sangraha`, `verified/tel` | 7.08 million documents, about 1.9 billion words (weak estimate) | 89% web pages, 11% PDF, CC BY 4.0 from AI4Bharat |
| HPLT 3.0, `tel_Telu` | 6.2 million documents, about 2 billion words (inferred) | CC0 on the packaging only; sorted by a quality score |
| `HuggingFaceFW/fineweb-2`, `tel_Telu` | 1.96 million documents, about 1 billion words | Holds old Wikipedia copies with Google-translated articles; 11% of rows under 90% Telugu |
| `cfilt/IITB-IndicMonoDoc`, `te` | 16.6 GB of text | Mostly news, CC BY 4.0 from IIT Bombay |
| WMT News Crawl, Telugu | about 90 million words (inferred) | Shuffled single sentences |
| `cis-lmu/GlotCC-V1`, MADLAD-400, OSCAR | 90 million words; not measured; gated | Common Crawl; machine-translated pages seen in samples |

## Fails, do not reconsider

- **All rights reserved or no licence:** Kathanilayam (75,529 story scans), eemaata, Koumudi,
  Saaranga, Sirimalle, Sanchika, Vihanga, Neccheli, Gotelugu, Misimi, pustakam.net, Bhavaveena,
  Dravidi, Tirumala Tirupati Devasthanams ebooks (807 Telugu books), Vikaspedia, CC-100,
  CulturaX, and every scrape of Eenadu, Sakshi, Andhra Jyothy and other news or gossip sites,
  whatever licence the uploader chose.
- **Non-commercial or restricted:** Kottapalli children's magazine, Swecha's Chandamama stories,
  LDC-IL Telugu corpus, the Chicago dictionaries, `telugu_wac_corpus`, all IIIT Hyderabad LTRC
  sets.
- **Translated or synthetic:** Sangraha `synthetic`, NVIDIA Nemotron Indic sets, the translated
  BabyLM set, all Telugu Alpaca, Dolly and Aya instruction sets, generated story sets, PIB and
  other parallel government text, the Marxists Internet Archive.
- **Corrupted text:** `opentelugu/telugu-history-public-domain` (public-domain books with
  badly damaged OCR; its list of 5,599 catalogued works is useful as a title list only).
- **Isolated sentences, copies or undocumented:** IndicCorp v2, Leipzig corpora, re-uploads of
  Wikipedia, `harsha-desaraju/telugu-text` and similar sets with no card.
- **Government text:** no Telugu prose found under an open government licence. School
  textbooks assert copyright.

## Not verified

- Sites that did not answer or blocked access: Telugu Akademi, Kinige, FreeGurukul, Sundarayya
  Vignana Kendram, the Telangana magazine, SCERT Telangana, the Andhra Pradesh Legislature
  debates, Press Information Bureau, Project Gutenberg, HathiTrust.
- The Nadustunna Charithra magazine (74 issues) was announced for release under CC BY-SA in
  2015; no text was found.
- A reported plan of the Telangana Language and Culture Department to release 8 books under
  CC BY-SA could not be confirmed.
- Open-access journal listings (DOAJ, ROAD) were not searched for more journals like Auchithyam.

## Limits of this survey

- Most sizes are estimates from samples; the sample size is given where one was taken.
- The Wikipedia figure after cleaning is a rough estimate until the audit is done.
- The estimated true OCR error rate rests on 48 hand-judged errors.
- Only labelled machine translation can be removed from Wikipedia.
