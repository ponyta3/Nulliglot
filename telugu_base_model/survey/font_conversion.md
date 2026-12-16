# Converting old-font Telugu PDFs to Unicode

29 November 2026, run on the laptop. Most modern Telugu PDFs are typeset in old non-Unicode
fonts and extract as garbage. This test asks whether converting the font codes to Unicode by
fixed tables gives clean text.

## Result

It does. The converter's estimated word error is about 0.1 to 0.5% for the two main font
families and about 2% for the third. The bar is 3.3% (1 wrong word in 30). It is more
accurate than OCR of the same pages.

| Source | Font family | Estimated words wrong (range) | Meets the bar |
|---|---|---|---|
| Veekshanam, 2007 to 2019 | Anu 6 | about 0.2% (0.1 to 0.5%) | Yes |
| Ammanudi, 2015 to 2023 | Anu 6 | about 0.35% (0.2 to 0.7%) | Yes |
| Syed Naseer Ahamed books | Anu 6 | 0.1 to 0.5% | Yes |
| Andhra Pradesh Assembly debates, 2000 to 2017 | Shree-Lipi | 0.1 to 0.3% on normal pages | Yes, except pages whose print is itself garbled (seen in 2009 and 2011) |
| Telangana Assembly debates, 2015 to 2017 | Shree-Lipi | about 0.1% (0 to 0.3%) | Yes |
| Telangana Language and Culture Department books | Anu 7 mostly | about 2% (1.5 to 3%) | Yes, with little margin |
| School textbooks (DIKSHA) | Anu 7, fonts with no names | about 1.7% (1 to 3%) | Borderline |

The estimates are inferred: the measured disagreement with OCR, multiplied by the share of
disagreements that a hand check put down to the converter. The hand check covers 6 to 18
cases per source, so the ranges are wide. It was done from page crops by a non-native reader.

## How it was measured

- 32 PDFs, 4 pages each (128 pages). Two pages per PDF were used to repair the tables; the
  other two were held out and give every number here. The held-out pages are from the same
  documents, not from unseen ones.
- The converted text was compared with an independent OCR reading of the same pages (the
  Hugging Face Telugu line model at 300 dpi).

| Font family | Words | Disagree with OCR | Words with an unmapped glyph |
|---|---|---|---|
| Anu 6 | 10,220 | 0.99% | 0.05% |
| Anu 7 | 1,999 | 1.30% | 0.80% |
| Shree-Lipi | 7,557 | 1.28% | 0.01% |

Hand check of 72 disagreements: the converter was wrong in 26, the OCR in 40, both in 1, and
in 5 the print itself was garbled. For the Culture Department books the converter was wrong in
all 11 cases checked; for the Assembly debates in 2 of 26.

## Three ways to get the text, same pages

| Method | Estimated words wrong |
|---|---|
| Font conversion | 0.1 to 0.5% (Anu 6, Shree-Lipi); about 2% (Anu 7) |
| Hugging Face line OCR, given the converter's line positions | about 0.7 to 1.0% |
| Internet Archive's existing OCR | roughly 6 to 10% |

Keeping only lines where the converter and the OCR agree on every word keeps 92 to 94% of the
words. This is worth doing for Anu 7 material; for the other two families it mostly throws
away correct text.

## What is not convertible

- Scanned volumes: Telangana Assembly 2014 and 2019 to 2022, Andhra Pradesh Assembly 2014,
  2018 and 2023, Veekshanam 2003. Of 43 PDFs fetched, 10 were scans.
- A few display fonts on title lines: under 0.2% of words.

## Not measured

Tables, verse line structure, footnotes, paragraphs, headers and footers. Only words and
reading order within a line were measured. Urdu passages were not met.

## Side finding

Three Syed Naseer Ahamed books are marked validated on Telugu Wikisource. Their Wikisource
text differs from the converted PDF text on 6.3 to 9.9% of words, and in a sample of 14
differences about 11 were Wikisource errors. Validated pages of modern books on Wikisource
can therefore hold raw OCR text; this needs a check before the Wikisource text is used.

## Work left before use

An estimated 3 to 5 working days: enlarge the Anu 7 table, decide the font family per
document, fix the few known rule errors, and build a check of paragraphs, tables and verse.

## Files

- `scripts/font_conversion/` : the converter (`legacy2uni/`, with its tables) and the
  measurement scripts; `convert_pdf.py` is the command line.
- `survey/font_conversion/` : result tables, the hand-check listing, and the list of test PDFs.
  Test PDFs and page images are in the session's temporary folder only.
