# Belarusian sources checked against the 14 conditions

Searched and measured 7 December 2026. Conditions: `../README.md`. Word counts marked
"measured" come from the cleaned files; the others are estimates.

## Legal basis

- Copyright law of Belarus (No. 262-Z of 2011), article 20(2): the author's life and fifty
  years after death, counted from 1 January of the following year. Since 19 November 2024
  the term is life plus 70 years, without reviving rights that had expired (Wikimedia
  Commons, "Copyright rules by territory/Belarus"; the Civil Code article itself was not
  read). So authors who died in **1973 or earlier** are in the public domain in 2026.
- Article 7: official documents (legal acts, court decisions, other administrative and
  court documents) and their official translations are not protected, nor are works of folk
  art with no known author.
- Not settled: in the United States the works of authors who died between 1947 and 1973
  (Kolas, Maur, Charnyshevich) may still be protected through the 1997 restoration date.
  The earlier projects used the law of the home country only; the same is done here.

## The four sources named by the user

| Source | What was read | Verdict |
|---|---|---|
| Belarusian N-korpus (bnkorpus.info; Hugging Face `alex73/bnkorpus`, 4,320,854 paragraph rows) | The site confirms about 177M word occurrences. The download has no licence tag and no author, title or source column. The site says the paragraphs are shuffled "so that the source text cannot be restored – this solves the copyright problem". Its licences (GPLv3, CC BY-SA) cover the software and the grammar database, not the texts. 2.9M of the 4.3M rows are state-media sites (zviazda.by, tvr.by, belta, president.gov.by), of which the corpus authors write that a large part is translated from Russian, often edited machine translation. | Fails 7, 8, 9, 4 |
| Radio Svaboda | No published corpus was found under that name. svaboda.org terms: reuse of text welcome with a link in the first paragraph, sale prohibited, permission can be withdrawn at any time. RFE/RL policy (about.rferl.org/use-our-content): "The use of RFE/RL content to train artificial intelligence (AI) systems is prohibited." | Fails 8 |
| Zviazda 1938 to 1940 OCR (Zenodo 10.5281/zenodo.8424771, CC BY 4.0 from the researcher) | 14.3M tokens, Tesseract 5.3.0. Word error rate 10% and 27% on the two sample pages; no corrected part. | Fails 5 (also 10) |
| Nasha Niva (nashaniva.com) | Footer of every page: "© Усе правы абароненыя. Выкарыстанне матэрыялаў дазваляецца пры ўмове ўказання крыніцы і наяўнасці актыўнай гіперспасылкі на nashaniva.com у першым абзацы." Editors, 19 Sept 2019 (nashaniva.com/237680): free reprint, with the link, of their own materials in the Belarusian version only; all texts are written in Belarusian first and the Russian is a technical translation. 400,000th article on 16 July 2026 (count includes the Russian and English versions). Sitemap by day from 1997; robots.txt asks for 10 seconds between requests. | Needs the user's decision, see below |

## In the corpus (measured)

See `../README.md` for the counts after duplicate removal.

| Source | Licence basis | What is taken | What is left out |
|---|---|---|---|
| Belarusian Wikisource (dump of 1 Dec 2026) | public domain: authors who died by 1973 (death year read from the author page); folk works; official documents | work pages with a header; scan pages only when proofread or validated (20,165 of 87,032 scan pages); typed texts | translations (1.83M words), and 53,000 words more by authors and states that did not write in Belarusian where the page names no translator (Pushkin, Shevchenko, acts of the Commonwealth, the Grand Duchy, the USSR and the BSSR constitution of 1978); works with a scan page still raw OCR (0.56M); authors with no death year (about 31,000 words) or who died after 1973, whatever licence tag the uploader put on the page (`PD-Беларусь`, CC BY-SA); texts in Latin letters, Russian or Old Belarusian; edition lists |
| Belarusian Wikipedia, official spelling (be.wikipedia.org) | CC BY-SA 4.0 from the authors | see the README table | translation tool, bots, batch-filled pages (`{{Заліўка ...}}`), sentence-pattern stubs, pages with a machine-translation, spelling or copyright notice, year, date and list pages; inside kept pages the reference sections, lists, tables, formulas and non-Belarusian paragraphs |
| Belarusian Wikipedia, classical spelling (be-tarask.wikipedia.org) | CC BY-SA 4.0 from the authors | same | same |

## Decided by the user on 7 December 2026

| Source | Decision | State |
|---|---|---|
| Nasha Niva, Novy Chas | Dropped. Both give a publisher's reprint permission with a required link under "all rights reserved" (Novy Chas footer: "Выкарыстанне матэрыялаў дазваляецца пры ўмове спасылкі (для інтэрнэт-рэсурсаў — гiперспасылкi) на https://novychas.online"), not an open licence (condition 8). | not downloaded |
| knihi.com (Belaruskaja Palichka), authors who died by 1973 only | Used. The site asks only for a link and is not the rights holder, so nothing rests on its word: authors are selected by our own death-year list (`knihi_authors.tsv`: 173 of the 1,368 authors of the site; death years from the Wikisource author pages and the two Wikipedias; 22 of them found in a second search and checked one by one, `knihi_authors_checked.tsv`), plus the folk-works section (0.43M words, mostly tales from the Academy of Sciences series "Беларуская народная творчасць"; folk art with no known author, article 7). Each page carries the library's record (author, edition, translator, original language, spelling), copied to `knihi_works.tsv`. Works with a translator or an original language are dropped. Prefaces and commentaries of the modern editors inside a kept work are removed (a commentary heading, or a signature dated after 1973). | 3,963 works, 7.29M words; 5.31M after duplicate removal (1.99M are the same texts as Wikisource or a second edition) |
| Legal acts adopted in Belarusian (pravo.by) | Checked, not worth a download. The site answers from Hopper only; etalonline.by refuses (403). In a sample of 140 act numbers of 2024 (40 laws, 100 Council of Ministers resolutions; 112 pages exist), no law is in Belarusian and 9 resolutions are, all of them one-sentence appointments, dismissals and award certificates ("Аб назначэнні В.В.Бірука"). At that rate the whole register holds on the order of 0.1M words of repeated formulas. robots.txt also forbids the paged lists. A second sample of Supreme Soviet acts of 1991 to 1995 (when Belarusian was the only state language) shows the register keeps them in Russian ("Закон Республики Беларусь от 29.10.1991 г. № 1202-XII «Об образовании»"). A few laws adopted in Belarusian exist (the Culture Code of 2016 and a small number of others) and could be fetched one by one. | not downloaded |
| CC BY journals with Belarusian articles (Studia Białorutenistyczne, UMCS Lublin, 2013 to 2025, and four others in DOAJ) | open: 1 to 2M words; multilingual journals, Belarusian articles must be picked one by one from PDF | not started |

## Cleaned and counted, left out

| Source | Why |
|---|---|
| Belarusian Wikibooks, Wikiquote | Small. Wikibooks pages are not reviewed for pasted third-party text; Wikiquote is quotations, many translated. Counts in `data/clean/*/SUMMARY.tsv`. |

## Fails

| Source | Condition |
|---|---|
| UD Belarusian-HSE | 9, 6, 4: collector's licence; Telegram channels; translations |
| Common Voice Belarusian sentences | 9, 12: CC0 not from the publishers (Euroradio, knihi.com, Nasha Niva, Novy Chas); shuffled single sentences |
| FineWeb-2, CulturaX, HPLT, Leipzig, OPUS | 9 |
| Budzma.org, Reform.news | 8: copyright mark only |
| BSU journals, Acta Albaruthenica, Topos and other DOAJ journals with NC or ND licences | 8 |
| State media in Belarusian (BelTA, tvr.by, president.gov.by) | 4 by the N-korpus authors' own description (translated from Russian); terms not read |

## Not reached (to check from another network)

etalonline.by (refuses from Hopper too), zviazda.by, lim.by, e-padruchnik.adu.by (school textbooks),
elib.bsu.by, nlb.by, kamunikat.org, euroradio.fm, belsat.eu, vershy.ru. Textbooks and news
are not official documents, so each needs its own explicit licence.

## What would be needed for 60 to 70 million words

53.2M words pass today. Still open under the conditions: the CC BY journals (1 to 2M words).
Everything larger fails a condition as written:

| Source | Words | Condition it fails |
|---|---|---|
| Wikipedia articles made with the translation tool | 4.5M | 4 (machine translation) |
| Wikipedia articles created by bots or filled from data tables | 2.0M | 4 (synthetic) |
| Translations on Wikisource and knihi.com (many by translators who died by 1973) | 2.2M | 4 as applied in these projects: native text only |
| Wikisource works with raw OCR pages | 0.56M | 5 |
| knihi.com authors who died after 1973 or have no known death year (1,195 authors) | not measured, by far the largest part of the library | 8, 9 |
| Nasha Niva, Novy Chas | tens of millions | 8 (dropped by the user) |
| N-korpus | 177M | 7, 8, 9, 4 |

## Limits

- Only labelled machine translation is removed from Wikipedia (translation-tool tags,
  notices, batch markers). Many Belarusian articles were translated by hand from the
  Russian Wikipedia; there is no marker to find them.
- Wikisource and knihi.com works were judged by their records and author pages; the kept
  lists (`wikisource_works.tsv`, `knihi_works.tsv`) were reviewed by author and by title,
  not by reading each work. Authors who wrote in another language were found by name; one
  that is not well known can have been missed.
- Nobody has read a random sample of the final text in full; the checks are by script and
  by spot reading.
