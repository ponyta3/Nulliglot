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
| Hindi Samay (hindisamay.com), downloaded 8 Dec 2026 | public domain: writers who died in 1965 or earlier, by the years on the site's writer pages (our own check; the site has no open licence) | 216 of 322 works by 11 Hindi writers, 4.55M words; 181 works and 2.73M words after duplicate removal (Wikisource holds many of the same texts) | works with a translator named; translations made by these writers and four damaged collected-works volumes (hand list `exclusions/hindisamay_flags.tsv`); works with impossible letter sequences in more than 0.3% of the words; works under 100 words (about 50 are PDF only); 17 works the site fails to serve; all other writers (only 37 of 2,034 writer pages give a death year) |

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

## Search of 11 December 2026 (asked: about 20M more words not yet in the corpus)

Checked from the laptop. Many state sites do not answer from this network (mpinfo.org,
dprcg.gov.in, dipr.rajasthan.gov.in, himachalpr.gov.in, prharyana.gov.in, the Rajasthan,
Jharkhand and Himachal Pradesh assembly sites); they stay unchecked.

### Passes on licence, needs the Hindi-only reader: Uttar Pradesh Vidhan Sabha proceedings, 1947 to 1965

| Point | Finding |
|---|---|
| Source | upvidhansabhaproceedings.gov.in, the Assembly's own digitised proceedings (1887 to 2025). One "book" of page pictures per sitting day. |
| Licence basis | Public domain by age: a government work is protected for 60 years from publication, so proceedings printed in 1965 or earlier are free in 2026. Same basis as the Lok Sabha debates of 1952 to 1965. Later years are not taken. |
| Size | 1,426 sitting days for 1947 to 1965 (list of the site, 11 Dec 2026). Sample of 3 sitting days a year: about 95 pages a day, about 135,600 pages in all. Two random pages of each sampled day read with the stock Hindi-only Tesseract model: about 500 Hindi words a page. Estimate: about 67M Hindi words before any filter (1947 to 1949 about 7M, 1950 to 1965 about 60M). The OCR filter will keep only a part of this. |
| Language | Hindi in Devanagari, one column. Not Hindi and English side by side as in the Lok Sabha debates. Urdu or English speeches of the first years were not counted separately. |
| Text | None. The site's search covers headings and speaker names typed by hand; the viewer's text file is empty for the sampled book. The pages must be read by OCR. |
| Scans | Two sizes: 1891 x 2877 (about 230 dpi) and 5253 x 7992 (about 600 dpi). Clean print, far better than the Lok Sabha scans (about 144 dpi). |
| Condition 5 | Fails with the stock Hindi-only Tesseract model: 17.9% of the words of three or more letters on the sampled pages are not in the word list of the cleaned corpus (words seen three times or more in Wikisource, Hindi Samay and 30,000 Wikipedia articles). The print uses the old letter forms (अ printed like श्र), the same cause as for the Lok Sabha pages. One page read at 600 dpi shows the same kind of errors. Nothing is taken until our own Hindi-only readers pass a hand-checked test on these pages. |
| Privacy | Speeches and questions of members and ministers in their public role, as in the Lok Sabha debates. |
| Download | `scripts/ocr/download_up_vidhansabha.py` (pages already saved are skipped). About 88 GB at the smaller size. Started on the laptop on 11 Dec 2026 into `data/raw/up_vidhansabha/` (two connections: 1965 back to 1957, and 1956 back to 1947); about one page every 3 to 4 seconds per connection, so about 3 days. |

### Checked and failed on 11 December 2026

| Source | Condition |
|---|---|
| Uttarakhand information department (uttarainformation.gov.in), press releases written in Hindi | 8: its policy allows reproduction only "after taking proper permission by sending a mail" (read on the site) |
| Uttar Pradesh information department (information.up.gov.in) | 8: permission by mail and no commercial use (from a search result; the site answered with an error) |
| Bihar Vidhan Sabha proceedings (vidhansabha.bihar.gov.in, 331 sitting days as PDF, 2016 to 2026) | 8: "All copyrights are reserved"; reuse without permission only for non-commercial research, private study, criticism, review and news reporting (read on the site) |
| Madhya Pradesh Vidhan Sabha proceedings (mpvidhansabha.nic.in, daily HTML and PDF) | 8: no reuse policy on the site |
| Open-access journals in Hindi | The journal directory DOAJ lists six journals with Hindi; three are CC BY (Dev Sanskriti, Yagya Research, Prachi Prajna, already known, under 1M words together), the other three are non-commercial |
| LORELEI Hindi language pack (LDC2025T12, 26M words), EKA pre-training corpus, HindMonoCorp | 6, 8, 9: forum and social text, paid or non-commercial licences, web crawls |
