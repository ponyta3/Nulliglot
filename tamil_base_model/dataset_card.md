---
language:
- ta
license: cc-by-sa-4.0
task_categories:
- text-generation
pretty_name: Strict Tamil corpus (95.3 million words)
size_categories:
- 10K<n<100K
configs:
- config_name: default
  data_files:
  - split: train
    path: data/train-*.parquet
  - split: validation
    path: data/validation-*.parquet
  - split: test
    path: data/test-*.parquet
---

# Strict Tamil corpus (95.3 million words)

The text that the Tamil base model pgopalan/tamil-base-251m was pre-trained on: 95,259,397 Tamil words in
10,906 whole documents (books, magazine articles, news items), with the same train, validation
and test split.

Every source had to meet these rules:

- original Tamil in Tamil script (Latin-script brand names and digits are allowed);
- no machine-translated or synthetic text;
- no social media and no Tamil written in Latin letters;
- an open licence given by the authors, the publisher or the government, not by a collector;
- documented origin.

## Sources

| `source` | What it is | Documents | Tamil words | Licence |
|---|---|---|---|---|
| `ocr_1979_on` | Nationalised books of the Tamil Digital Library printed 1979 onward, read by OCR | 1,614 | 29,754,580 | Declared CC0 by Tamil Virtual Academy |
| `wikisource` | Tamil Wikisource, proofread and validated pages only, one document per book | 1,888 | 26,968,120 | CC BY-SA 4.0 |
| `thamizh_mann` | Thamizh Mann nationalised books (Digital Tamil Studies, University of Toronto Scarborough) | 549 | 18,900,192 | CC BY-SA 4.0 |
| `ocr_1950_78` | Nationalised books of the Tamil Digital Library printed 1950 to 1978, read by OCR | 956 | 14,939,626 | Declared CC0 by Tamil Virtual Academy |
| `fte` | FreeTamilEbooks, open-licensed books only | 296 | 3,704,381 | CC0, public domain, CC BY or CC BY-SA per book |
| `wikinews` | Tamil Wikinews | 3,342 | 486,509 | CC BY 4.0 |
| `kaniyam` | Kaniyam magazine | 534 | 180,015 | CC BY-SA |
| `wikibooks` | Tamil Wikibooks | 692 | 172,261 | CC BY-SA 4.0 |
| `wikiquote` | Tamil Wikiquote | 1,035 | 153,713 | CC BY-SA 4.0 |
| Total | | 10,906 | 95,259,397 | |

Tamil Wikipedia is not included: about a third of it is machine-translated or made by bots.

## Splits

Whole documents, assigned by a hash of the file path.

| Split | Documents | Tamil words |
|---|---|---|
| train | 10,680 | 93,181,562 |
| validation | 127 | 1,110,336 |
| test | 99 | 967,499 |

## Columns

| Column | Content |
|---|---|
| `id` | `source/document`, the name of the file in the project |
| `source` | one of the nine sources above |
| `split` | train, validation or test |
| `title` | title of the book, article or page |
| `author` | author, where the source lists one (the Tamil Digital Library books, Thamizh Mann, Kaniyam); empty for the others, where the author is named on the linked page or in the first lines of the text |
| `year` | year of printing or posting, where the source lists it |
| `url` | page of the document at its source. Thamizh Mann rows link to the collection |
| `licence` | licence of this document |
| `tamil_words` | number of Tamil-script words |
| `text` | the document. Paragraphs are separated by a blank line or a line break |

## How the text was cleaned

- Kept: paragraphs in which at least 90% of the words are in Tamil script. 0.36% of all words
  are in other scripts (names, brand names, quotations).
- Removed: human translations into Tamil (from Wikisource, Thamizh Mann and FreeTamilEbooks),
  dictionaries, wiki markup and templates, unproofread Wikisource pages, ebooks with a
  non-commercial, no-derivatives or unstated licence, posts of one Kaniyam author suspected of
  machine-assisted translation, and text that appears in more than one source.
- OCR books: read with a Tesseract model retrained on scanned Tamil books; pages below a
  confidence gate, page headers and pages that are already proofread on Wikisource were
  removed. The OCR text still has wrong words: about 1 word in 44 on a benchmark of books
  printed from 1979 onward, about 1 in 30 for 1950 to 1978.

## Limits

- Much of the text is 20th-century printed books; present-day everyday Tamil is a small part.
- The OCR sources (47% of the words) contain reading mistakes.
- No OCR book in the corpus has a foreign author in the library's listing, but a translated
  book listed under its Tamil translator's name cannot be ruled out.
- The CC0 status of the nationalised books of the Tamil Digital Library rests on a statement
  by Tamil Virtual Academy filed on Wikimedia Commons.
- For 7 FreeTamilEbooks books the `licence` column says only that the licence is an open
  Creative Commons one; the exact licence is on the book's page.

## Licence and attribution

Each document keeps the licence of its source, given in the `licence` column, with the title,
author and link needed to attribute it. The collection as a whole is offered under CC BY-SA 4.0,
the strictest licence among the sources. If you use only rows with a CC0 or CC BY licence, the
licence of those rows applies.
