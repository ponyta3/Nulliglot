# Geostat (National Statistics Office of Georgia, www.geostat.ge/ka)

Checked, fetched and cleaned on 6 Dec 2026. Scripts: `scripts/download_geostat.py`,
`scripts/clean_geostat.py`. Figures: `data/clean/geostat/SUMMARY.tsv`.

## Licence

The terms of use page (`/ka/page/monacemta-gamoyenebis-pirobebi`, saved as
`data/raw/geostat/pages/terms.html.gz`, sha256 6c03099f…) is the office's own statement. It
lets users download, use, modify, distribute and copy the statistical data, metadata, official
publications and other published documents of the site for any purpose, commercial included,
without prior permission, on condition that Geostat is named as the source. Material whose
copyright belongs to a third party (photographs, illustrations) and logos are excepted.

So the licence comes from the government body that wrote the text (conditions 8 to 10).
`robots.txt` allows every address. One request at a time, 1.5 s pause, generic client name.

## What was fetched

| Part | Saved |
|---|---|
| News archive lists and news pages | 130 lists, 1,058 pages |
| PDF files attached to news items (press releases) | 1,018 |
| Methodology pages and files | 25 pages, 89 files |
| Publications (29 folders, 159 items) | 150 files |

Not fetched by rule: questionnaires, classification lists, files other than PDF or HTML, and
methodology files whose title or file name marks an international or foreign body (T1) or a
manual, recommendations, glossary or standard (T2).

## What was kept

| Kind | Documents | Georgian words | Share in paragraphs found in 3 or more documents |
|---|---|---|---|
| News release PDF | 916 | 150,820 | 40.2% |
| Publication | 64 | 165,734 | 74.2% |
| News page | 221 | 34,029 | 13.7% |
| Methodology file | 23 | 27,836 | 0.0% |
| All | 1,224 | 378,419 | 49.8% |

The repetition is the same wording used again in each monthly release and in each yearly
edition of a publication (forewords, method notes). The corpus build removes repeated
paragraphs, so the words added to the corpus are fewer than the words kept here; the figure
after the build is in `corpus_validation.md` and `data/final/SUMMARY.tsv`.

## What was left out, and why

- Translated or third-party documents (condition 4 and the exception in the terms): T1 and T2
  above, and T3: a translation named, or a copyright line of another body, on the first three
  pages. Publications: 19 documents, 110,696 words.
- Publications not in Georgian (under half of the words in Georgian script): 32.
- PDF files with a broken character table (14 publications, 5 methodology files), old-font
  text that did not convert cleanly (14 publications), and one PDF without a text layer. No OCR
  is used (condition 2).
- Questionnaires and forms (40 methodology files), files that are mostly tables or lists (9).
- Inside kept documents: tables, figure captions and labels, notes under tables, headers and
  footers, footnotes, contact lines, lines that are not sentences, paragraphs not in Georgian,
  and paragraphs with an unreadable character (U+FFFD).

## Checks

- No kept file holds U+FFFD or an 11-digit number (the form of a personal number).
- Samples of a publication foreword and of a press release were read: clean running prose.
- Not done: the kept files were not read one by one.
- Years: 35 documents of 2011 to 2021; 70 of 2022; 1,097 of 2023 to 2026; 22 undated. These
  are official releases of a state body built on a fixed wording that is older than 2023, so
  the date rule used for student theses (Zenodo) is not applied here.
