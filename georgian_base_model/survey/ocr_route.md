# OCR of public-domain scans: sizing for Georgian

Survey of 4 December 2026. About 55 MB of sample files were fetched; no harvest was run. The
listings and the test outputs are in `ocr_route/`. Error rates below were counted by eye on 50
to 120 words per page, by someone who does not read Georgian fluently.

## Result

- Scanned books are a weak pool: few public-domain volumes, thin, and mostly low-resolution
  files. This is not a repeat of the Tamil result (2,650 books).
- Newspapers of the National Parliamentary Library before about 1920 are the only pool of
  useful size: an estimated 60 to 100 million words after cuts.
- The stock Georgian-only Tesseract model reaches about 1 wrong word in 20 to 30 on the best
  pages and about 1 in 6 on poor ones. The bar is 1 in 30. It is not met yet.
- The library's `robots.txt` blocks AI crawlers by name, and its item pages say all rights
  reserved. No bulk download is to be run without the library's permission.

## Public-domain rule

Author died in 1955 or earlier; anonymous work published in 1955 or earlier. For periodicals
the test is per article author. Issues before about 1900 are nearly all safe; signed pieces of
1900 to 1921 need a check of the author's death year. Soviet state publications are not public
domain by publisher. Translations also carry the translator's term.

## Pools

| Source | Items (measured) | Period | Text layer | Public-domain words (estimate) |
|---|---|---|---|---|
| National Library books (dspace.nplg.gov.ge) | 22,060 | 88% from 1950 on | none in 4 of 5 sampled | 800 to 1,400 Georgian books before 1950, 15 to 30 million words gross |
| National Library newspapers | 176,104 issues | 1860s to today | none in the issue sampled | 80 to 130 million gross in the titles below; 60 to 100 million after cuts |
| National Library journals | 41,114 issues | mostly 1940 on | not tested | small before 1920 |
| Internet Archive, Georgian | 1,022 texts, 51 dated before 1956 | | not tested | under 0.5 million |
| HathiTrust, Google Books | not reached | | | unknown |

Newspaper and journal titles before the Soviet period (issues, measured): Iveria 5,422; Droeba
3,114 (plus 424 for 1908 to 1910); Tsnobis Purtseli 3,004; Sakhalkho Gazeti 1,213; Sakhalkho
Purtseli 879; Tsiskari 839; Kvali 573; Jejili 278; Moambe 143. One Iveria page held 2,407
words, so about 7,000 to 9,000 words per issue. Tsiskari and early Droeba use the old letters
ჱ ჲ ჳ ჴ ჵ.

Access: OAI-PMH at `https://dspace.nplg.gov.ge/oai/request` (1,261 sets, one per newspaper
title). `robots.txt` asks for 10 seconds between requests and blocks ClaudeBot,
archive.org_bot, Amazonbot and Yandex by name. About 16,000 issues at about 17 MB each is
about 270 GB.

## OCR readers

| Reader | Georgian only | Evidence |
|---|---|---|
| Tesseract `kat` (best and fast) | yes | character list unpacked: 33 modern letters, digits, punctuation and the Latin capitals I V X L C M for Roman numerals; trained on rendered fonts in 2017 |
| Tesseract `kat_old` | yes, but the old capital alphabet | not usable for modern print |
| Tesseract `script/Georgian` | no | 80 Georgian and 72 Latin characters |
| `IrakliJani/ka-ocr-v1-line` | no | Latin in its vocabulary; non-commercial licence |
| Transkribus, Kraken | no Georgian print model found | |
| EasyOCR, PaddleOCR, Surya, TrOCR, Google Vision, ABBYY, language models | no | multilingual |

## Test of Tesseract 5.5.4 `kat` on six pages

| Page | Image width | Wrong words (by eye) |
|---|---|---|
| 1936 book, black and white | 1,548 px | about 1 in 30 |
| 1896 Iveria, one column | 3,209 px (page) | about 1 in 20 |
| 1919 booklet | 504 px | about 1 in 20 to 25; first lines lost under the library watermark |
| 1899 booklet | 380 px | body about 1 in 20; footnotes about 1 in 4 |
| 1902 poems | 505 px | about 1 in 6 |
| 1886 chapbook | 800 px | about 1 in 6 |

Four of the five book files are only 380 to 800 pixels wide. Usual confusions: პ and ბ, ვ and
ე, quote marks, hyphens at line ends.

## Benchmark material

None exists: Georgian Wikisource has 2 Index pages and 3 Page pages, so there is no proofread
text aligned with scans. A benchmark needs 20 to 30 pages (5,000 to 8,000 words) typed by hand
by a Georgian reader.

## What has to be settled before any OCR run

1. Permission or bulk access from the National Library.
2. Scan resolution across 20 to 30 issues of each newspaper title.
3. A hand-typed benchmark, then the stock model measured against it.
4. Training of a Georgian-only reader on real lines of 1880 to 1915 print, measured again.
5. A filter by author death year for signed pieces after 1900.
