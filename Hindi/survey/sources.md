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
| Allahabad High Court orders written in Hindi, 2019 to 2026 (bucket `indian-high-court-judgments`, downloaded 7 Dec 2026) | free to reproduce, s.52(1)(q)(iv) | 6,004 of 6,187 Hindi orders, read by Hindi-only OCR (the PDF text layer is damaged) | the English case headers; paragraphs with impossible letter sequences; 1.26M words of repeated standard wording. Measured 2.0M words after duplicate removal, far below the first estimate of 5 to 25M: about 6,000 Hindi orders exist, not 4,800 a year. Personal names in the orders: open decision. |
| Hindi Wikipedia (dump of 1 Dec 2026) | CC BY-SA 4.0 from the authors | 83,226 of 176,320 articles | 14,668 made with the translation tool; 14,334 created by bots; 35,302 written from a shared sentence pattern (villages, stations); 1,212 with a translation, not-Hindi or copy notice; year, date and list pages; pages under 30 words; inside kept pages the reference sections, lists, tables, formulas and non-Hindi paragraphs |

## Cleaned and counted, left out

| Source | Words (measured) | Why |
|---|---|---|
| Hindi Wikibooks | 2.80M | Conditions 7 and 10. Many pages are pasted third-party text: full stories and poems by authors still in copyright (course readers), exam notes, Reserve Bank leaflets, a translated UN charter. The page licence is the uploader's. A book-by-book review could recover part of it. |
| Hindi Wikiversity | 0.10M | Same kind of pages; small. |
| Hindi Wikiquote, Wiktionary, Wikivoyage | not cleaned | Quotations are mostly translated; dictionary entries are not running text; Wikivoyage pages are translated from English. |

## Passes on licence, needs a decision or more work

| Source | Estimate | Point to settle |
|---|---|---|
| Lok Sabha debates, 1952 to 1965, speeches made in Hindi | 20 to 30M words (estimate; one 1965 file had 13% Hindi words) | Public domain as government works older than 60 years. Later debates need the Speaker's permission. Tested 7 Dec 2026: reachable through elibrary.sansad.in, 12,457 original-language records. All are scans, Hindi and English in two columns. The Hindi-only Tesseract model on a 1965 page reads the old अ as श्र and merges the columns: fails condition 5 as is. Needs column splitting, a fix for the old letter forms, a split of Hindi from English speeches and an accuracy test; the full run is a cluster job. Rajya Sabha not tested. |
| Hindi Samay (hindisamay.com), authors dead by 1965 only | 5 to 10M words before overlap with Wikisource | The site has no open licence; only public-domain authors could be taken, by our own list of death years (the rule used for Chitanka in the Bulgarian project). Clean Unicode text. |
| Alt News Hindi | 2 to 3M words | Publisher states CC BY 3.0. Many posts are Hindi versions of English fact-checks (condition 4) and quote social-media posts (condition 6); both would have to be removed, as was done for Factly Telugu. |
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
