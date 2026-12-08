# Hindi sources checked against the 14 conditions

Searched and measured 7 December 2026. Conditions: `../README.md`. Word counts marked
"measured" come from the cleaned files; the others are estimates.

Legal basis used below (Indian Copyright Act, 1957): an author's works are protected for
life plus 60 years, so authors who died in 1965 or earlier are in the public domain in 2026;
government works are protected for 60 years from publication; section 52(1)(q) lets anyone
reproduce Acts and court judgments. It does not cover legislature debates.

## The four sources named by the user

All four fail, for the reasons the table itself gave. None was downloaded.

| Source | Condition |
|---|---|
| hiTenTen17 (1,228M words) | 9: web crawl, no licence from the publishers; not freely downloadable |
| COSH (about 200M words) | 8: research and education only, redistribution prohibited |
| IndicCorp Hindi | 8, 9: CC BY-NC, and a collector's licence on a web crawl |
| Hindi Legal Documents Corpus | 8, 10: CC BY-NC from the collector; processed with named-entity models (condition 2 not shown) |

## In the corpus (measured)

See `../README.md` for the counts after duplicate removal.

| Source | Licence basis | What is taken | What is left out |
|---|---|---|---|
| Hindi Wikisource (dump of 1 Dec 2026) | public domain (authors dead by 1965), a few books released by their authors | proofread and validated scan pages only (80,375 of 178,247 pages), grouped into books | raw OCR pages; 105 books with a translator or source notes (Gandhi's collected works alone are 45 volumes, about 8.5M words, translated from English and Gujarati and still a government copyright for volumes printed after 1965); 89 more books found by reading the list: unmarked translations, authors who died after 1965, editions of Braj and Awadhi verse; dictionaries |
| pmindia.gov.in speeches, 2014 to 2026 (downloaded 7 Dec 2026) | site policy: "may be reproduced free of charge ... reproduced accurately ... source must be prominently acknowledged"; accepted by the user 7 Dec 2026; silent on commercial use | 1,681 of 2,250 speech pages: those with a form of address used before a Hindi-speaking audience | 499 speeches whose original language is not shown (summits, visits abroad); 45 with a note that all or part was in Gujarati; the embedded social-media posts; press releases (not downloaded) |
| Hindi Wikipedia (dump of 1 Dec 2026) | CC BY-SA 4.0 from the authors | 83,226 of 176,320 articles | 14,668 made with the translation tool; 14,334 created by bots; 35,302 written from a shared sentence pattern (villages, stations); 1,212 with a translation, not-Hindi or copy notice; year, date and list pages; pages under 30 words; inside kept pages the reference sections, lists, tables, formulas and non-Hindi paragraphs |
| Hindi Samay (hindisamay.com), downloaded 8 Dec 2026 | public domain: writers who died in 1965 or earlier, by the years on the site's writer pages (our own check; the site has no open licence) | 216 of 322 works by 11 Hindi writers, 4.55M words; 181 works and 2.73M words after duplicate removal (Wikisource holds many of the same texts) | works with a translator named; translations made by these writers and four damaged collected-works volumes (hand list `exclusions/hindisamay_flags.tsv`); works with impossible letter sequences in more than 0.3% of the words; verse; works under 100 words (about 50 are PDF only); 17 works the site fails to serve; all other writers (only 37 of 2,034 writer pages give a death year) |

## Cleaned and counted, left out

| Source | Words (measured) | Why |
|---|---|---|
| Hindi Wikibooks | 2.80M | Conditions 7 and 10. Many pages are pasted third-party text: full stories and poems by authors still in copyright (course readers), exam notes, Reserve Bank leaflets, a translated UN charter. The page licence is the uploader's. A book-by-book review could recover part of it. |
| Hindi Wikiversity | 0.10M | Same kind of pages; small. |
| Allahabad High Court orders written in Hindi, 2019 to 2026 (bucket `indian-high-court-judgments`, downloaded 7 Dec 2026) | 3.27M cleaned, 2.01M after duplicate removal | Passes on licence (free to reproduce, s.52(1)(q)(iv)), but the orders name accused persons, victims and witnesses: left out by the user's decision of 7 Dec 2026. For the record: 6,187 Hindi orders exist in the bucket (not 4,800 a year as first estimated); the PDF text layer is damaged, so the pages were read with the Hindi-only Tesseract model; no page was checked by hand. |
| Alt News Hindi (downloaded 8 Dec 2026) | 0.23M words in the 305 posts with no English twin; 5,189 posts in all | Publisher licence CC BY 3.0 passes. Fails condition 4: 4,872 posts are Hindi versions of English posts on the same site (same address, a translation credit, or at least half of the outside links and pictures shared with one English post within 45 days); 12 more are weak matches. Page code of 2026 posts shows a translation tool in 103 of 283. Table: `exclusions/altnews_twins.tsv`. |
| Hindi Wikiquote, Wiktionary, Wikivoyage | not cleaned | Quotations are mostly translated; dictionary entries are not running text; Wikivoyage pages are translated from English. |

## Passes on licence, needs a decision or more work

| Source | Estimate | Point to settle |
|---|---|---|
| Lok Sabha debates, 1952 to 1965, speeches made in Hindi | about 13M words (estimate from a sample; the first guess was 20 to 30M) | Public domain as government works older than 60 years. Later debates need the Speaker's permission. Source: elibrary.sansad.in, 12,457 original-language records, all scans, Hindi and English in two columns. Tested 7 Dec 2026 on a random sample of 139 records (10 a year, 1,151 pages): each page split at the white strip between the columns and read with the Hindi-only Tesseract model; a line counts as Hindi when 60% of its words of three or more letters are in the word list of the cleaned corpus. Result: 139 Hindi words a page on average. Accuracy fails condition 5: 10.2% of the words on Hindi lines are not in the word list (clean text: 1 to 2%); the best file has 4.1%, the median file 10.3%; on one 1965 page read against the picture about 1 word in 7 is wrong. Causes: scans of about 144 dpi, heavy ink, and the old letter forms (अ printed like श्र). Higher resolution drawing and smoothing change little. Not taken. To pass, it needs a Hindi-only reader trained on this typeface (the route of the Telugu project) and then a hand-checked test. Rajya Sabha not tested. |
| Internet Archive / Digital Library of India scans of Hindi books by authors dead by 1965 | large (53,000 Hindi items in the collection) | The OCR route used for Telugu: a Hindi-only OCR system, an accuracy test against condition 5, and an author list. |
| StoryWeaver Hindi originals; three CC BY journals in DOAJ (Dev Sanskriti, Yagya Research, Prachi Prajna) | under 1M words together | Small. StoryWeaver marks translations per story. |

## Fails

| Source | Condition |
|---|---|
| Lok Sabha and Rajya Sabha debates after 1965 | 8, 9: permission of the Speaker or Chairman required |
| State assemblies: Bihar (non-commercial only), Uttar Pradesh, Delhi, Madhya Pradesh (rights reserved or no policy), Haryana (permission by mail) | 8 |
| President of India site, Rajbhasha, Central Hindi Directorate, Vikaspedia | 8: reproduction only with permission |
| MyGov | 8, 6: personal use only; user-submitted content |
| All India Radio news, Publications Division magazines (Yojana, Kurukshetra, Aajkal) | 8: all rights reserved |
| PIB Hindi, Supreme Court judgments in Hindi, Global Voices Hindi, OPUS | 4: translations (the Supreme Court's are machine translations) |
| eGyanKosh / IGNOU, NCERT textbooks, Bharatkosh, Kavita Kosh, Gadya Kosh | 8: rights reserved |
| India Water Portal Hindi, Junputh, NIScPR Hindi science magazines, NIOS | 8: non-commercial licences (the last two from search results, not read directly) |
| Down To Earth, Gaon Connection, Khabar Lahariya, The Wire Hindi, Newslaundry, BBC Hindi, Dainik Jagran and other news sites | 8: rights reserved |
| Sangraha, FineWeb-2, CulturaX, HPLT, Zenodo scrape of Parliament | 9: collector's licence |
| District-court judgments (eCourts) | free to reproduce, but the site is behind a captcha and no bulk source exists |

## Not reached (to check from another network)

Parliament digital library (eparlib.sansad.in), NOPR, NIOS, Vigyan Prasar, the Rajasthan,
Jharkhand, Himachal Pradesh and Uttarakhand assembly sites, and the text of the Government
Open Data Licence (it covers datasets on data.gov.in, not website prose, as far as known).

## Limits

- Only labelled machine translation is removed from Wikipedia (translation-tool tags and
  notices). Some kept articles still read like edited machine translation; there is no
  marker to find them.
- Wikisource books were judged by title, author and index data, not by reading each book.
- Nobody has read a random sample of the final text in full; the checks are by script and
  by spot reading.
