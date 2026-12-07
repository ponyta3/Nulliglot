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
| Belarusian Wikisource (dump of 1 Dec 2026) | public domain: authors who died by 1973 (death year read from the author page); folk works; official documents | work pages with a header; scan pages only when proofread or validated (20,165 of 87,032 scan pages); typed texts | translations (1.83M words); works with a scan page still raw OCR (0.56M); authors with no death year (about 30,000 words) or who died after 1973; texts in Latin letters, Russian or Old Belarusian; edition lists |
| Belarusian Wikipedia, official spelling (be.wikipedia.org) | CC BY-SA 4.0 from the authors | see the README table | translation tool, bots, batch-filled pages (`{{Заліўка ...}}`), sentence-pattern stubs, pages with a machine-translation, spelling or copyright notice, year, date and list pages; inside kept pages the reference sections, lists, tables, formulas and non-Belarusian paragraphs |
| Belarusian Wikipedia, classical spelling (be-tarask.wikipedia.org) | CC BY-SA 4.0 from the authors | same | same |

## Needs the user's decision

| Source | Estimate | Point to settle |
|---|---|---|
| Nasha Niva, Belarusian originals | 40 to 80M words (not measured; 400,000 articles in three languages, short news items) | A publisher's reprint permission with a required link, under "all rights reserved". It is not a named open licence and says nothing about datasets or models. It is the publisher's own statement (conditions 9, 10 hold) and the Belarusian text is the original (condition 4). Agency reprints, reader comments and the Latin-letter version must be removed. The outlet's channels were declared extremist by a Minsk court in 2021. A written confirmation from the editors would settle it. A polite crawl takes weeks at 10 seconds per page. |
| Novy Chas (novychas.online) | 10 to 30M words (not measured) | Footer: "Выкарыстанне матэрыялаў дазваляецца пры ўмове спасылкі (для інтэрнэт-рэсурсаў — гiперспасылкi) на https://novychas.online". The same kind of permission as Nasha Niva; Belarusian original, text from 2008. |
| knihi.com (Belaruskaja Palichka), authors who died by 1973 only | 5 to 15M words before overlap with Wikisource | The site asks only for a link; it is not the rights holder, so only public-domain authors could be taken, by our own list of death years (the rule used for Chitanka). Source editions are not cited (condition 7 is weaker than on Wikisource). |
| Legal acts adopted in Belarusian (pravo.by, etalonline.by) | a few million words | Free under article 7. The sites did not answer from this network. Most acts are Russian; codes translated into Belarusian would stay out (condition 4), so acts adopted in Belarusian must be told apart. |
| CC BY journals with Belarusian articles (Studia Białorutenistyczne, UMCS Lublin, 2013 to 2025, and four others in DOAJ) | 1 to 2M words | Multilingual journals: Belarusian articles must be picked one by one from PDF. |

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

pravo.by, etalonline.by, zviazda.by, lim.by, e-padruchnik.adu.by (school textbooks),
elib.bsu.by, nlb.by, kamunikat.org, euroradio.fm, belsat.eu, vershy.ru. Textbooks and news
are not official documents, so each needs its own explicit licence.

## Limits

- Only labelled machine translation is removed from Wikipedia (translation-tool tags,
  notices, batch markers). Many Belarusian articles were translated by hand from the
  Russian Wikipedia; there is no marker to find them.
- Wikisource works were judged by header fields, licence templates and author pages, not by
  reading each work.
- Nobody has read a random sample of the final text in full; the checks are by script and
  by spot reading.
