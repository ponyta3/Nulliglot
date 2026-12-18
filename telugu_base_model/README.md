# Telugu base model

A strictly monolingual Telugu base language model, to be pre-trained from scratch. This is a
separate project from the Bulgarian and Tamil work in this repository: it shares no model,
tokenizer or data with them.

## Where this project lives

| Place | Path |
|---|---|
| Laptop | `~/Desktop/Research/CS 795/telugu_base_model/` |
| Hopper | `/scratch/pgopalan/telugu_base_model/` (created 29 Nov 2026) |
| GitHub | https://github.com/ponyta3/Nulliglot/tree/main/telugu_base_model (no data/ or models/) |

## Rules (same as the Tamil model)

- The model is trained only on Telugu text. No multilingual base model, tokenizer, adapter or data.
- Latin-script brand names and digits inside Telugu text are allowed.
- No machine-translated or synthetic text.
- No corrupted text, no social media, no Telugu written in Latin letters, no poorly documented
  datasets.
- Only sources with an open licence from the authors, publisher or government. Web-crawl
  collections with a licence from the collector only are not used.

## Plan

1. **Survey** Telugu sources and shortlist the good ones. Done: see
   `survey/strict_shortlist.md` and `survey/ocr_benchmark.md`.
2. **Download and filter** the shortlisted sources; remove duplicates across sources.
3. **Train a Telugu-only tokenizer.**
4. **Pre-train** the base model on Hopper.
5. **Test** it.

## Status

- 28 Nov 2026: project started. First survey on and off Hugging Face
  (`survey/strict_shortlist.md`). Sources that meet every rule hold roughly 35 to 45 million
  words: proofread Telugu Wikisource (about 14 million, half of it verse), cleaned Telugu
  Wikipedia (20 to 30 million, rough), the Auchithyam journal (about 1.3 million) and small
  Wikimedia projects. Tamil had 95 million. Telugu has no nationalised books, and the existing
  OCR text of the 18,221 scanned Telugu books on the Internet Archive has about 1 wrong word
  in 3. Nothing has been downloaded.
- 28 Nov 2026: OCR benchmark on 47 books from Telugu Wikisource (`survey/ocr_benchmark.md`).
  The best existing system has 1 wrong word in 8.7 against the Wikisource text, and an
  estimated 1 in 21 after a hand check; Tesseract has about 1 in 2. No system reaches the
  Tamil bar of 1 in 30 on print before 1990. A random sample of 279 Telugu Wikipedia articles
  found 25% of the words in bot-created articles and 16% in tool-translated ones.

- 29 Nov 2026: second search round (`survey/round2_search.md`). No new source of useful size
  meets every rule as delivered. Most modern Telugu PDFs are set in old non-Unicode fonts.
- 29 Nov 2026: font-conversion test (`survey/font_conversion.md`). Converting the old fonts
  to Unicode by fixed tables gives an estimated 0.1 to 0.5% of words wrong for the two main
  font families and about 2% for the third. This opens about 4.4 to 5.6 million words that
  already have a licence from the rights holder (Ammanudi, Telangana Language and Culture
  Department books, author-released books). The converter is in `scripts/font_conversion/`.
- 29 Nov 2026: sizing of public-domain scanned books (`survey/pd_book_pool/summary.txt`):
  about 16.5 million words expected after the two-system OCR filter (range 7.8 to 23.3), from
  890 candidate books. No OCR has been run.
- 29 Nov 2026: Wikimedia dumps downloaded on Hopper (`data/raw/wikimedia/`, 834 MB). Cleaning
  has not started; `scripts/wikitext.py` and `scripts/textutil.py` are unfinished helpers.
- 3 Dec 2026: FineWeb-2 and HPLT used only as a list of websites (`survey/web_pointer.md`).
  Of 2,176 websites with at least 50,000 Telugu words, none is a new source with an open
  licence from its publisher. Factly Telugu (CC BY 4.0, about 1.2 million words) is confirmed
  in size, but some of its posts are Telugu versions of English ones.
- 3 Dec 2026: Factly Telugu and one author-licensed blog downloaded to the laptop
  (`data/raw/factly/`, `data/raw/blogs/`). 1.05 million Telugu words are kept; 1,023 Factly
  posts (0.30 million words) with an English twin are left out as translations. Expected
  corpus with every route, before cleaning: about 65 million words (range 53 to 75).

- 3 Dec 2026: the four Wikimedia dumps cleaned on Hopper (`scripts/build_wikimedia.slurm`, job
  4264623; same counts as the laptop run). Telugu words kept, before duplicates are removed:

  | Source | Documents | Words (millions) | Left out |
  |---|---|---|---|
  | Wikisource, proofread and validated pages | 884 books | 12.76 | 73 translated books (0.83), raw OCR pages, texts with no scan, Sanskrit verses (0.07) |
  | Wikipedia | 54,177 articles | 20.90 | 29,835 made with the translation tool, 26,364 bot-created, 5,382 village articles, 4,508 disambiguation pages, 146 flagged translations, 9,836 under 50 words |
  | Wikibooks | 413 pages | 0.27 | pages under 30 words |
  | Wikiquote | 1,234 pages | 0.18 | pages under 30 words |
  | Total | | 34.11 | |

  Factly and the blog are also on Hopper (`data/raw/`). Still to do for Wikisource: nine Syed
  Naseer Ahamed books are to be taken from the author's PDFs instead, because their Wikisource
  text has many errors (`survey/font_conversion.md`).

- 3 Dec 2026: seven suggested sources checked (`survey/journal_sources.md`). Sahithi Vani, a
  Telugu research journal under CC BY 4.0, is taken: 62 articles, 81,002 Telugu words
  (`data/raw/sahithivani/`). The others hold little or no usable Telugu text.

- 3 Dec 2026: the four web sources cleaned on Hopper (`scripts/build_web.slurm`, job 4267771;
  same counts as the laptop run). Telugu words kept, before duplicates are removed:

  | Source | Posts kept | Words (millions) | Left out |
  |---|---|---|---|
  | Auchithyam journal, Oct 2020 to Nov 2026 (72 issues) | 577 | 1.16 | footnotes and reference lists, tables, author addresses, 12 pages under 200 words |
  | Factly Telugu | 3,517 | 0.99 | 1,023 posts with an English twin (0.29), embedded tweets and videos, site advertisements |
  | Sahithi Vani | 53 | 0.08 | reference lists, notices and issue index pages |
  | Blog (`spveerapaneni`) | 268 | 0.04 | 55 posts under 50 words |
  | Total | 4,415 | 2.27 | |

  Cleaned so far, all sources: 36.38 million words (Wikimedia 34.11, web 2.27).

## Not decided yet

- Decided on 29 Nov 2026: the conditions stay as they are. Web-crawl collections are not
  added to reach a larger corpus, although the target was 120 million words and about 40 to
  45 million pass.
- Decided on 29 Nov 2026: no permission letters to publishers.
- Decided on 3 Dec 2026: the Assembly debates of 1952 to 1965 (public domain by age) join the
  OCR run. Books uploaded to the Internet Archive by the author's own account under an open
  licence are accepted; uploads by volunteers are not. Left out: Andhra Bharati,
  telugusahityam.com, Prajasakti, Nava Telangana, Veekshanam, newspapers and magazines before
  1966, Project Gutenberg, IndicVoices, DIKSHA, StoryWeaver, SANKALPA
  (`survey/sources_checked.md`).

- Decided on 3 Dec 2026: no multilingual model is used anywhere in building the corpus, not
  even as a voter in the OCR agreement filter. IndicOCR is out; the second OCR system must
  also be Telugu-only.
- 3 Dec 2026: `harsha-desaraju/telugu-ocr-model`, the best reader in the benchmark, is trained
  from scratch but on Telugu, English and Sanskrit lines (its card lists `te` and `en`; about
  a fifth of its synthetic lines are English). Under the strict rule it is not used either.
  Both OCR readers are to be trained by us from scratch on Telugu lines only. Set up on Hopper
  (`scripts/ocr/setup_ocr.slurm`, job 4267245): `tools/ocr-env` and the line images in
  `data/ocr/hf/` (660 thousand Wikisource line crops, 2.5 million rendered lines of which only
  the rows marked Telugu are used, and 1,044 human-checked test lines).

- 3 Dec 2026: our own OCR readers, first steps on Hopper (`scripts/ocr/`).
  - `prep_lines.py` (job 4268905) marks the lines used: 346,833 Wikisource line crops for
    training and 28,234 from 23 other books for validation; 1,668,078 rendered lines marked
    Telugu for training. Left out: lines with Latin letters or another script, lines the
    makers of the set had rejected, the 47 benchmark books (82,455 lines) and the pages of the
    1,044 human-checked test lines. Alphabets: 132 characters, 8,108 aksharas.
  - `train_ocr.py`: reader A (convolutions and a two-way LSTM, writes characters, 13.4 million
    weights) and reader B (convolutions and a transformer encoder, writes aksharas, 21.3
    million weights). CTC loss only, no language model, no weights loaded from anywhere.
  - Pilot runs of 3,000 steps (13 minutes each on one A100), on the 1,042 human-checked test
    lines: reader A 2.4% of characters and 16.7% of words wrong; reader B 2.4% and about 16%.
    For comparison the Telugu, English and Sanskrit model that is no longer used reports 1.2%
    and 9.5% on the same lines.
  - Full runs of 120,000 steps submitted: `a1` (job 4269425) and `b1`. Results go to
    `models/ocr/<run>/` (`log.tsv`, `best.json`).

## Folders

| Folder | Content |
|---|---|
| `scripts/` | `download_sources.py` fetches raw files; `clean_wikisource.py`, `wikipedia_origin.py` and `clean_wikipedia.py` clean the Wikimedia dumps (`wikitext.py` and `textutil.py` are their helpers; `build_wikimedia.slurm` runs them on Hopper); `factly_twins.py` marks Factly posts that have an English twin; `clean_web.py` cleans Factly, Sahithi Vani and the blogs (`build_web.slurm` runs it on Hopper) |
| `scripts/font_conversion/` | converter from old Telugu fonts (Anu, Shree-Lipi) to Unicode, with its tables and test scripts |
| `survey/` | `strict_shortlist.md` is the survey result; `round2_search.md` is the second search round; `font_conversion.md` is the font-conversion test; `ocr_benchmark.md` is the OCR benchmark, with its tables, book list and code in `ocr_benchmark/`; `pd_book_pool/` is the sizing of public-domain scanned books; `web_pointer.md` is the check of websites listed in FineWeb-2 and HPLT, with its tables and code in `web_pointer/` |

## Ammanudi magazine (old-font PDFs), 3 December 2026

- Downloaded on Hopper: 101 issues, 2015 to 2025, 304 MB (`download_sources.py`, source `ammanudi`).
- Converted with `scripts/font_conversion/convert_all.py` (job 4271641). Report:
  `data/interim/ammanudi/convert_stats.tsv` on Hopper.
- 95 issues have text: 4,971 pages, 2.00 million Telugu words before cleaning. Fonts: Anu 6 in
  93 issues, Anu 7 in the two 2024 issues of volume 10. Lines whose font could not be read: 271
  of 352,000.
- Six issues have no text layer (page images only): 2018 issues 5, 7, 8, 10, 11 and the 2025 issue.
- Licence notice printed by the publisher on the contents page ("published under the CC BY-SA
  licence"): 14 of the 95 text issues, March 2018 to November 2019 (2018: 3, 4, 6, 9, 12;
  2019: 1, 2, 3, 4, 5, 8, 9, 10, 11). These hold 0.29 million words before cleaning. No issue
  before March 2018 or after November 2019 prints it.
- Cleaned on 4 December 2026, see below.

## OCR readers: full runs and agreement check, 4 December 2026

Full runs, 120,000 steps each (`models/ocr/a1`, `models/ocr/b1` on Hopper). On the 1,042
human-checked test lines:

| | Reader A | Reader B |
|---|---|---|
| Characters wrong | 1.28% | 1.45% |
| Words wrong | 10.4% | 11.3% |
| Lines exact | 69.6% | 66.1% |

Agreement (`scripts/ocr/agree_test.py`, `filter_test.py`; results in `models/ocr/agree_a1_b1`
and `models/ocr/filter_a1_b1`): the two readers give the same string on 79% of the test lines
(78% of the words) and on 80% of 9,909 validation lines from books kept out of training.
Against the reference text the agreed lines show 7.1% of words wrong (test), which is above
the 3.3% bar. The differences were then compared with the line images:

- 65 of the 182 differing lines differ in spacing only. In all 14 looked at, the print has
  no gap where the reference has a space: the reference uses modern spacing, the readers
  follow the print.
- 84 lines differ in letters. 46 of them were compared with the image by eye: in 41 the
  readers match the print and the reference has a slip (missing vowel sign, వ్వ for వ్య,
  words left out); in 5 the readers are wrong or the print is unclear.
- So about 9 of the 825 agreed lines (1%) carry a real reading error, roughly 0.2 to 0.3
  wrong words per 100. The 7.1% mostly measures the reference. This rests on a sample
  judged by eye, by someone who does not read Telugu fluently.

Confidence (lowest per-character peak probability of either reader) on top of agreement
removes little: at a limit of 0.8 the kept words fall from 78% to 60% and letter differences
per 100 words from 2.60 to 2.47 (test). Decision: keep agreed lines; store both confidences
with every line so that a limit can be applied later without reading the pages again.

## Ammanudi cleaned, 4 December 2026

`scripts/clean_ammanudi.py` (job 4275977). Output on Hopper: `data/clean/ammanudi/` (the 14
issues that print the CC BY-SA notice, found from the notice text) and, for comparison only,
`data/interim/ammanudi_all/` (all 95 issues with text).

| Choice | Issues | Words kept |
|---|---|---|
| Issues that print the notice | 14 | 245,435 |
| All issues with text | 95 | 1,739,658 |

- Columns are rebuilt from the word boxes (the converter's own order mixes columns).
- Words broken at line ends without a hyphen are rejoined by a word-list rule: 86.9% of cut
  words rejoined, 0.54% of separate pairs wrongly joined in the test. Left in the text: about
  0.07 broken and 0.05 wrongly joined words per 100.
- Dropped: 126 articles with a printed translation credit (89,189 words), headers, footers,
  contents and masthead pages, addresses and notices, lines in unreadable fonts, Sanskrit.
- The two Anu 7 issues (2024, volume 10) have 2.11% malformed words in the kept text against
  0.02% for Anu 6; recommended left out (27,693 words). Both are outside the notice span.
- Decided 4 December 2026: only the 14 issues that print the notice are used (245,435 words).
  The other 81 issues stay out: their only licence is the one set on the Internet Archive page.
  Cleaned total so far: 36.63 million words.

## Line cutter and OCR sample run, 4 December 2026

**Line cutter.** `scripts/ocr/cut_lines.py` cuts a scanned page into text lines with image
arithmetic only (no trained model); the steps are listed at the top of the file.
`cut_test.py` tests it on the pages behind the human-checked test lines. Job 4276187 compared
six settings on 761 checked lines: the settings in the file recover 97.0% of the lines (17
cut inside a longer line, 6 missing); the other settings are within 0.3 points, so the file
is unchanged.

**Sample run.** 40 public-domain books drawn from the book pool
(`survey/ocr_sample/sample_books.tsv`, 6,106 pages), downloaded with `ocr_fetch.py` (job
4276173) and read with `ocr_books.py` (job 4276201, CPU node, 2 h 57 min, no failed pages).
Every cut line is read by both readers and stored with both readings and confidences in
`data/ocr/books/sample/lines/` on Hopper; nothing is filtered at this step.
`sample_yield.py` gives the yield (`survey/ocr_sample/sample_yield.tsv`, per book and per era).

| Print era | Books | Words read | Kept, exact agreement | Kept, spaces next to punctuation ignored | Kept, all spaces ignored |
|---|---|---|---|---|---|
| 1900–29 | 12 | 203,116 | 51.0% | 55.5% | 59.9% |
| 1930–49 | 14 | 263,140 | 57.4% | 61.0% | 65.2% |
| 1950–65 | 10 | 137,697 | 60.3% | 65.6% | 69.6% |
| after 1965 | 4 | 155,897 | 73.7% | 76.0% | 76.9% |
| All | 40 | 759,850 | 59.6% | 63.4% | 67.0% |

- 150,551 lines cut, 89,809 agreed exactly (452,651 words). Books range from 16% to 84%.
- Words read are 87% of the pool's estimate for these books (78% for the books before 1966).
- Kept lines are not continuous text: 22% of kept words sit in runs of one or two lines, 28%
  in runs of ten or more lines.
- Applied per era to the pool (890 books, estimate 27.8 million raw words), kept lines come to
  about 13 to 15 million words before cleaning. Books before 1900 (109) and the four books
  after 1965 make this uncertain at both ends.
- Not done yet: the script that puts kept lines together into text, and the full run.

## OCR full run: book pool and Assembly debates, 5 December 2026

**Reading.** The other 850 books of the pool in eight sets (`survey/ocr_pool/pool1..8.tsv`;
download jobs 4279761–4279775, reading jobs 4279762–4279776) and 349 volumes of the Andhra
Legislative Assembly debates of 1953–59 in two sets (`survey/assembly_debates/debates.tsv`;
jobs 4279826–4279829). All files downloaded, no page failed. Lines with both readings are in
`data/ocr/books/<set>/lines/` on Hopper.

| Source | Items | Pages | Words read | Words in exactly agreed lines |
|---|---|---|---|---|
| Book pool | 850 | 179,571 | 22.34 million | 11.97 million |
| Assembly debates | 349 | 31,654 | 7.99 million | 1.83 million |

**Text.** `scripts/ocr/ocr_assemble.py` (rules at the top of the file; `ocr_assemble.slurm`).
Decided 4 December 2026: a line is kept when the readers agree with spaces next to
punctuation ignored, and only in runs of three or more agreed lines. Runs are not trimmed to
whole sentences (on the sample that costs 23% of the kept words; `--trim` does it); a half
word at an open run end is removed. Output: `data/interim/ocr_books/` (job 4286360, the
sample's 40 books included) and `data/interim/ocr_debates/` (job 4286361); per-book numbers in
`survey/ocr_pool/assemble_stats_books.tsv` and `survey/assembly_debates/assemble_stats_debates.tsv`.

| Books | Count | Words read | Words kept |
|---|---|---|---|
| PD-confident | 573 | 14.37 million | 6.45 million |
| PD-probable | 317 | 7.69 million | 2.77 million |
| All | 890 | 22.06 million | 9.22 million |

- By print era, kept share of words read: before 1900 9%, 1900–29 33%, 1930–49 43%, 1950–65
  51%, after 1965 61%. Sanskrit dropped: 78,928 words.
- Words broken at line ends: the rule rejoins 65.4% of cut words in the test (0.50% wrong
  joins); estimated left in the text: 0.90 broken and 0.03 wrongly joined words per 100.
- Debates: 1.06 million words kept from 290 volumes. 115 volumes keep under 5% of their
  words (other languages); kept share is 11–17% for 1953–56 and 28% for 1957–58. Join test:
  82.2% rejoined, 0.32 broken words per 100.
- Not decided: whether PD-probable books enter the corpus. Nothing here is in `data/clean/` yet.

## Old-font books released by authors, publisher or government, 5 December 2026

List with the licence evidence of every book: `survey/oldfont_books/books.tsv` (121 files).
Scripts: `scripts/fetch_oldfont_books.py`, `font_conversion/convert_all.py`,
`scripts/clean_oldfont_books.py` (reading order, paragraphs and line-end rule imported from
`clean_ammanudi.py`), `scripts/overlap_with_corpus.py`, all run by `scripts/oldfont_books.slurm`
(jobs 4280136 and 4286448 download and conversion, 4288334 final cleaning and overlap check).
Output on Hopper: `data/clean/oldfont_books/` (50 text files, `clean_stats.tsv`, `overlap.tsv`).

| Group | Files listed | For use | Converted | Kept | Words kept | Already on Wikisource | New books | New words |
|---|---|---|---|---|---|---|---|---|
| Telangana Language and Culture Department, Commons (ticket 2024100810005087) | 34 | 32 | 32 | 19 | 534,329 | 3 books, 202,377 | 16 | 331,952 |
| Author-released books on Commons with a permission ticket | 76 | 63 | 56 | 31 | 865,079 | 28 books, 725,407 | 3 | 139,672 |
| Authors' own uploads on the Internet Archive | 11 | 5 | 5 | 0 | 0 | | 0 | 0 |
| Total | 121 | 100 | 93 | 50 | 1,399,408 | 31 books, 927,784 | 19 | 471,624 |

- "Already on Wikisource": 20% or more of the book's five-word sequences stand in one book of
  the cleaned Wikisource set (`overlap.tsv` names it). These 31 books must not be counted twice;
  the cross-source duplicate step has to keep one copy. The converted copies differ from the
  Wikisource text on a large share of sequences (overlap 23 to 89%), as found on 29 November for
  the Syed Naseer Ahamed books. Which copy to keep is not decided.
- Not added to the cleaned total yet. New text if the 31 are left to Wikisource: 471,624 words.
- Left out before download (21): translations, scripture translations, dictionaries, an almanac,
  cartoons, a Banjara-language book, lists, files without a permission ticket, second copies.
- No usable text (40): 23 files are page images, 15 are set in fonts the converter cannot read,
  and 2 Internet Archive items were known to be page images (counted among the 21 above). List
  for the scan route, 6,436 pages in the converted ones:
  `survey/oldfont_books/needs_scan_ocr.tsv` (with 7 files that Wikimedia refused to serve to the
  generic downloader, HTTP 429; these were not fetched another way).
- Left out as malformed (5, over 1% of words with an impossible letter sequence): four PDFs in
  Unicode fonts whose text layer is out of order (4 to 7%), and one department book (1.05%).
- One systematic converter miss is put right in the cleaner: "మీ" came out as "విూ" in some
  Anu 6 books (380 times in one book). After that the kept books have 0.00 to 0.47% malformed
  words; Anu 7 books here have 0.00 to 0.19% (the two Anu 7 Ammanudi issues had 2.11%).
- Line ends: 86.5% of test words rejoined, 0.30% wrong joins; estimated left in the text: 0.01
  broken and 0.05 wrongly joined words per 100.
- No book was left out as verse (limit 50%); six department anthologies hold 19 to 27% verse.

## Book pool into the corpus, 5 December 2026

Decided 5 December 2026 (`scripts/ocr/pool_select.py`, `pool_corpus.slurm`, job 4288368; list
with the reason for every book: `survey/ocr_pool/books_in_corpus.tsv`):

- In: PD-confident books (569); PD-probable books whose author was matched as a spelling
  variant of a known author (180) or that were printed before 1900 (88).
- Out: PD-probable books matched only by a one-letter fuzzy match (35) or not matched and
  printed in 1900 or later (13); four books of which every page is proofread at Wikisource;
  one translation left out by hand (`survey/ocr_pool/left_out_by_hand.tsv`).
- 33 of the books are also Wikisource books with proofread pages; those pages (3,537 pages
  wanted remain in `pool_pages_wanted.tsv`) are left out page by page, because that text is in
  the corpus from Wikisource.

Output on Hopper: `data/clean/ocr_books/`, 824 books with text, 8.55 million words. Join test
on this run: 65.0% of cut words rejoined; estimated 0.91 broken and 0.04 wrongly joined words
per 100. The Assembly debates (`data/interim/ocr_debates/`, 1.06 million words) are not in
`data/clean/` yet: volumes mostly in other languages are still to be taken out.

## Three decisions applied, 6 December 2026

Nothing was deleted: files taken out of `data/clean/` were moved to
`data/interim/held_out_of_clean/` on Hopper.

- **Translation removed from Wikisource.** `ws_00476` ("Oka Yogi Atmakatha", Telugu version of an
  English book, 109,393 words) moved out of `data/clean/wikisource/`; its row in `clean_stats.tsv`
  now reads "removed by hand: translation of an English book". The Wikisource cleaner did not
  catch it because the index page names no translator.
- **Old-font books: only the new ones.** The 31 books with 20% or more of their five-word
  sequences in one cleaned Wikisource book were moved out; the proofread Wikisource copy stays.
  `data/clean/oldfont_books/` now holds 19 books, 471,624 words. List:
  `survey/oldfont_books/in_corpus.tsv`.
- **Assembly debates: volumes chosen by Telugu yield.** A volume is in when at least 5% of the
  words read from it were kept by the assembly. 234 of 349 volumes are in, 1,050,085 words,
  copied to `data/clean/assembly_debates/`; 115 volumes (mostly Urdu, English or Hindi sittings,
  12,441 words together) are out. List: `survey/assembly_debates/volumes_in_corpus.tsv`.

## Directions and captions written in Telugu, 6 December 2026

Two Google datasets whose Telugu text was written by people directly in Telugu, not translated.
Only the Telugu records of each are read. Script `scripts/clean_rxr_xm3600.py` (download and
clean), job 4291926 via `scripts/clean_rxr_xm3600.slurm`.

| Source | Licence | Read | Kept | Words kept | Output |
|---|---|---|---|---|---|
| Room-Across-Room (RxR), walking directions | CC BY (README of the dataset) | 41,999 directions on 14,003 paths, 2,332,393 words | 13,999 directions, one per path | 768,543 | `data/clean/rxr/` |
| Crossmodal-3600, photo captions | CC BY 4.0, Google | 7,200 captions, 50,948 words | 7,059 different captions | 50,135 | `data/clean/xm3600/` |

- RxR is very repetitive (13,482 different word forms in the public files; the 100 most common
  words are 72% of the text), so only one direction per path is kept, the one with the lowest
  instruction_id. 4 directions were dropped as not Telugu.
- Crossmodal-3600: 138 repeated captions and 3 malformed ones dropped. The machine-translated
  caption files on the same site were not downloaded.
- Checked and not used: XOR-TyDi Telugu questions (7,596 words; they come from TyDi QA, which is
  kept clean as a possible test set); Vaani Telugu transcripts (CC BY 4.0, IISc, but gated behind
  a contact form and not sampled; spontaneous speech with inline noise tags; same class as
  IndicVoices, left out on 3 December). Vaani can be measured if access is requested.

## Wikisource pages not yet proofread, 6 December 2026

Scans behind Telugu Wikisource index pages, pages that nobody has proofread there, read with the
two line readers like the book pool. Lists by `scripts/ocr/wsun_list.py` (1,052 books, 168,487
pages wanted; translations, books already in the pool and fully proofread books left out).

- **Scans.** Wikimedia refuses bulk downloads (HTTP 429): 14 scans came from there. 409 more
  came from the Internet Archive item the Wikisource file was copied from, accepted only when the
  PDF has exactly the page count of the Wikisource file (`scripts/ocr/wsun_ia.py`, job 4287772,
  `survey/wikisource_unproofread/ia_match.tsv`). 629 books could not be fetched (595 name no
  archive item, 19 differ in page count, 15 items missing).
- **Reading** (jobs 4291438 to 4291446, all completed, no failed pages): 423 books, 81,216 pages,
  10.84 million words read, 5.35 million in exactly agreed lines.
- **Assembly** (job 4293991, same rules as the book pool): 4,040,189 words kept of 10,162,648 read
  in body lines (40%); Sanskrit dropped 39,660 words. Line-end test: 58.4% of cut words joined
  again; estimated 0.65 broken words and 0.02 wrong joins per 100 words.
- **Licence classes.** In: public domain (352 books, 3,772,060 words) and CC with a verified
  permission ticket (3 books, 2,583 words). Out: CC without a verified ticket (37 books, 208,665
  words), other or no licence (10 books, 56,881 words); 21 books gave no text.
- Output: `data/clean/wikisource_unproofread/` (355 books, 3,774,643 words, with
  `books_in_corpus.tsv`, `assemble_stats.tsv`, `join_test.log`); all assembled text in
  `data/interim/ocr_wsun/`.

## Old-font books without usable text, read as scans, 6 December 2026

The 38 downloaded files of `survey/oldfont_books/needs_scan_ocr.tsv` (page images, or fonts the
converter cannot read; 6,436 pages) were read with the two line readers (set `oldfont1`, job
4295639, no failed pages) and assembled with the book-pool rules (job 4295640).

- Read 1,104,895 words, 865,219 in exactly agreed lines (78%; modern typesetting reads far better
  than old scans). Kept 797,047 of 1,045,068 body words; 36 books gave text.
- Overlap with all cleaned text (`scripts/overlap_with_corpus.py`, job 4298236): books with 15%
  or more of their five-word sequences in one cleaned file are out (17 books, 16 of them 27 to
  100%, one at 17.9% that is part of a book already present). In: 19 new books, all under 3%.
- Output: `data/clean/oldfont_books_ocr/` (19 books, with `in_corpus.tsv`, `overlap.tsv`,
  `assemble_stats.tsv`, `join_test.log`). List also in `survey/oldfont_books/in_corpus_ocr.tsv`.
- Some of the small author files share passages with each other (up to 31% of the smaller file);
  left for the cross-source duplicate step.

## Wikisource scans as page pictures, started 6 December 2026

Wikimedia still refuses whole-file downloads after a few files. Its refusal message names page
pictures in standard sizes as the way to use, so `wsun_fetch.py` got the mode `pictures`: every
book is fetched as 1920-pixel page pictures, wanted pages only, one request every 10 seconds, one
stream. 533 books with status PD or CC-VRT not yet saved (`files_allowed.tsv` on Hopper), 79,021
pages, jobs 4297716 to 4297730 chained set after set; each set is read after its fetch (jobs
4297717 to 4297731). About ten days in all.

## More sources, 7 December 2026

- **Official Assembly proceedings, October 1953 to 1965** (Internet Archive collection
  `andhrapradeshlegislature`, scans of the legislature's own site): 439 files for 408 sittings not
  yet in the cleaned text, sets leg1 to leg4 (jobs 4301933 to 4301940). Government work published
  by 1965. List: `survey/assembly_debates/legislature_items.tsv`.
- **Public-domain drama of the DLI set**: 111 books chosen with the book-pool rule from the
  keyword class "drama" (16,139 pages, about 2.26 million raw words), sets drama1 and drama2 (jobs
  4302137 to 4302140). List: `survey/ocr_pool/drama.tsv`. The class "drama?" (Latin titles) is
  left out: the items seen are Sanskrit texts. Verse is left out: 6 of 29 sampled verse books
  were translations.
- **Universal Library (Million Books) scans, checked 7 December 2026.** The collection holds 9,447
  Telugu items outside the `in.ernet.dli.*` identifiers (1.43 million pages). Screened with the
  rules of the DLI pool: every named person died in 1965 or earlier, original Telugu prose or
  drama only, no duplicates. Titles and creators are in Latin letters, so Telugu names and titles
  from Wikidata, Telugu Wikisource and the DLI table were transliterated by rule and folded the
  same way on both sides; no model was used. 6,791 items (72%) are the same works as DLI items.
  Of the 454 items with a qualifying public-domain status, 346 are DLI duplicates; most of the
  rest are verse, translations, Sanskrit texts or of uncertain genre. Six books remain (415 pages):
  five plays and one essay volume printed 1898 to 1925. Hand check: the five matched authors are
  correct; the 1898 play rests on its print year alone. Set ul1. Lists:
  `survey/ocr_pool/universal_library.tsv`, `survey/pd_book_pool/ul_items_status.tsv`,
  `survey/pd_book_pool/ul_handcheck.tsv`; author table kept as `survey/pd_book_pool/people_all.json`.

## Assembly proceedings, drama and Universal Library books added, 7 December 2026

All reading jobs ended without error. Text assembled with the loose rule (jobs 4310985, 4310986),
compared with the cleaned text by five-word sequences (jobs 4311054, 4311055), and chosen with
`scripts/ocr/ocr_select_new.py` (job 4311099). A file is left out when no text was kept, when 20%
or more of it already stands in the cleaned text, or when it shares 20% or more with a larger new
file. For Assembly sittings also when fewer than 5% of the read words were kept (the sitting is
mostly English or Urdu).

| Set | Files read | Kept | Words kept | Left out |
|---|---|---|---|---|
| Assembly proceedings 1953-65 | 438 | 327 | 1,229,495 | 37 without text, 72 below 5% yield (17,091 words), 2 already present (9,452 words) |
| Drama (111) and Universal Library (6) | 117 | 92 | 435,317 | 21 already present (239,903 words), 4 same as a larger new file (33,508 words) |

One of the 439 Assembly files could not be downloaded. Cleaned text: `data/clean/assembly_proceedings/`
and `data/clean/ocr_books_drama/`, each with `files_in_corpus.tsv` (decision and reason for every
file). Assembled text of all files stays in `data/interim/ocr_legislature/` and
`data/interim/ocr_drama_ul/`.

Cleaned text so far, before duplicate removal across sources: 51.53 + 1.23 + 0.44 = **53.19
million words**.

## Wikisource page pictures, sets 1 and 2 added, 8 December 2026

Sets 1 and 2 fetched as page pictures and read (jobs 4297718, 4297719). Assembled (job 4324188),
compared with the cleaned text and chosen with `ocr_select_new.py` (job 4324189); only books of
`survey/wikisource_unproofread/files_allowed.tsv` (public domain or CC with verified release)
can pass. Of the 218 books of the two sets: 104 are not in that list (read before, or licence not
verified), 5 have no text, 14 already stand in the cleaned text (199,289 words), 1 is the same as
a larger new book. **94 new books, 506,856 words**, in
`data/clean/wikisource_unproofread_pictures/sets_1_2/` with `files_in_corpus.tsv`.

Cleaned text so far, before duplicate removal across sources: 53.19 + 0.51 = **53.70 million
words**. Sets 3 to 8 follow (jobs 4297720 to 4297731).

## Wikisource page pictures, set 3 added, 11 December 2026

Set 3 fetched as page pictures and read (jobs 4297720, 4297721). Assembled (job 4358339),
compared with the cleaned text and chosen with `ocr_select_new.py` (job 4358340), same settings
as sets 1 and 2; the comparison now also includes `sets_1_2`. Of the 121 books of the set: 62 are
not in the allowed list (431,995 words), 5 have no text, 4 already stand in the cleaned text
(65,575 words). **50 new books, 572,080 words**, in
`data/clean/wikisource_unproofread_pictures/sets_3/` with `files_in_corpus.tsv`. Assembled text of
all books: `data/interim/ocr_wsun_pictures_3/`. The laptop copy has the same checksum as Hopper.

Cleaned text so far, before duplicate removal across sources: 53.70 + 0.57 = **54.27 million
words**. Set 4 is being fetched (job 4297722; 60 books, 9,991 pages left on 11 Dec at noon); sets
5 to 8 wait (47,576 pages). Wikimedia refuses many requests (HTTP 429), so a set takes about two
days.

## Translations and Sanskrit works left out of the page-picture books, 12 December 2026

The allowed list (`survey/wikisource_unproofread/files_allowed.tsv`) was built on licence only.
Its translation rule (translator field or a Telugu word for translation in the title) missed
books such as Tolstoy's stories, whose index page names no translator. Every one of the 533
books was checked by hand from its index page in the Wikisource dump (title, author, editor,
remarks; book pages and categories). Decision, my reading of the conditions, confirmed by the
user on 12 Dec 2026 ("if any translation found drop that", "stick with our 14 conditions
strictly"):
- out: a book presented as a translation of a named work from another language, including
  modern Telugu renderings of Sanskrit works and of scripture; a book that holds a section of
  translations; a book whose text is mainly Sanskrit;
- kept: classical Telugu kavyas, prabandhas and puranas, original Telugu compositions even when
  the story comes from Sanskrit, as in the proofread Wikisource text already in the corpus.

29 books left out, with the reason for each, in
`survey/wikisource_unproofread/left_out_translations.tsv`; applied with
`scripts/ocr/drop_translations.py` (the old list is kept as
`files_allowed_before_translation_check_2026-12-12.tsv`; 504 books remain). Six of them were
already in the corpus (sets 1 to 3, 76,914 words); their text was moved to
`data/interim/held_out_of_clean/translations_2026-12-12/` and `files_in_corpus.tsv` gives the
reason. Downloads of sets 6 to 8 read the new list and skip the 15 books there; set 5 started
with the old list, so its 4 books are fetched but cannot pass selection. Laptop and Hopper give
the same checksums.

Cleaned text so far, before duplicate removal across sources: 54.27 - 0.08 = **54.19 million
words**.

The same check was then made by hand on the other book sources (2,205 books with text in the
corpus: proofread Wikisource 883, book pool 837, drama and Universal Library 92, old-font books
38, Wikisource pages read with our readers 355), from titles and authors. Same line as above,
plus: Telugu versions of central acts, a court judgment, the UN declaration, CAG and
parliamentary reports, the governor's address and the state budget speeches are left out as
official translations of English originals (for the budget speeches this is my reading, not
verified). **219 books with text, 1,912,915 words**, moved to
`data/interim/held_out_of_clean/translations_2026-12-12/<source>/`; list with reasons in
`survey/left_out_translations_other_sources.tsv`, applied with
`scripts/drop_translations_other_sources.py`; each source folder has `left_out_2026-12-12.tsv`.
By source: proofread Wikisource 64 books (613,090 words), book pool 122 (922,630), drama 11
(89,731), Wikisource pages read with our readers 21 (286,834), old-font 1 (630). The check used
titles and authors only; a translation whose title and author do not show it can still be in.

The laptop copy still held `wikisource/ws_00476.txt`, the translation removed on Hopper on 6 Dec;
it was moved to `data/interim/held_out_of_clean/wikisource/` as on Hopper. After this, all cleaned
text on the laptop and on Hopper has the same checksum.

Cleaned text so far, before duplicate removal across sources: 54.19 - 1.91 = **52.28 million
words**.

## Wikisource page pictures, set 4 added, 13 December 2026

Set 4 fetched (job 4297722, 75 books, 18,163 pages) and read on CPU (job 4297723, 9 h 50 min).
Assembled (job 4386738) and chosen with `ocr_select_new.py` (job 4386739) with the allowed list
after the translation check; the comparison includes `sets_1_2` and `sets_3`. Of the 124 files:
54 not in the allowed list (331,651 words; 5 of them are translations left out on 12 Dec), 6 with
no text, 10 already in the cleaned text (128,645 words), 54 chosen (349,179 words).

Reading the titles of the 54 under the rule of 12 Dec found two more that hold translations, now
in `survey/wikisource_unproofread/left_out_translations.tsv` and applied with
`scripts/ocr/drop_translations.py` (allowed list 504 -> 501 books):
- `wsun_0023693_Bible_Sametalu_2`: Telugu proverbs set beside Bible proverbs, about 95 verses of
  the Telugu Bible quoted (and `wsun_0023719_Bible_Sametalu_4` of set 5, same series);
- `wsun_0171712_New_Education_Policy_2020_Telugu_VBS_JVV`: the numbered paragraphs of the National
  Education Policy 2020 (English original) in Telugu, with a commentary.
Their text (13,234 words) is in `data/interim/held_out_of_clean/translations_2026-12-12/`.

**52 new books, 335,945 words**, in `data/clean/wikisource_unproofread_pictures/sets_4/` with
`files_in_corpus.tsv`. Assembled text of all books: `data/interim/ocr_wsun_pictures_4/`. Copied to
the laptop.

Cleaned text so far, before duplicate removal across sources: 52.28 + 0.34 = **52.62 million
words**. Set 5 is being fetched (job 4297724); sets 6 to 8 wait.

### Sets 7 and 8 downloaded on the laptop, from 13 December 2026

At the user's request ("run sets 7 and 8 on laptop") the Hopper download and reading jobs of sets
7 and 8 (4297728 to 4297731) were cancelled. Wikimedia limits each address, not the computer, so a
second address halves the time. Both sets are fetched on the laptop at the same time, with the
same script and settings as on Hopper:
`caffeinate -i python3 -u scripts/ocr/wsun_fetch.py survey/wikisource_unproofread/files_allowed.tsv
survey/wikisource_unproofread/pages_wanted.tsv wsun7 data/ocr/books/wsun7/pdf pictures` (and
`wsun8`), logs in `logs/wsun_fetch_wsun7_laptop.log` and `logs/wsun_fetch_wsun8_laptop.log`. Set 7:
64 books, 14,271 pages; set 8: 68 books, 13,670 pages (allowed list). The saved PDFs then go up to
`data/ocr/books/wsun7/pdf/` and `wsun8/pdf/` on Hopper and are read there with
`ocr_books_cpu.slurm` (20 h), then assembled and selected as for the earlier sets.

Running both downloads on the laptop at once drew an HTTP 429 refusal citing Wikimedia's robot
policy within minutes, so set 8 was stopped (two books already saved, kept) and the laptop fetches
one set at a time: set 7, then set 8. Set 7 book `wsun_0185365` (55 pages) failed with HTTP 404 on
its page 2 picture; it is tried once more when set 7 ends.

## Wikisource page pictures, set 5 added, 14 December 2026

Set 5 fetched on Hopper (job 4297724, 31.8 h, 68 books, 9,872 pages) and read (job 4297725,
5 h 53 min). Assembled (job 4434688) and chosen with `ocr_select_new.py` (job 4434689); the
comparison now also includes `sets_4`. Of the 121 files: 58 not in the allowed list (426,214
words), 4 with no text, 10 already in the cleaned text (159,876 words), **49 chosen, 383,198
words**, in `data/clean/wikisource_unproofread_pictures/sets_5/` with `files_in_corpus.tsv`.
Titles and text of the 49 were checked for translations: none left out. The Ammanudi issues
mention translation often, but in essays about the Telugu language and its translations, not as
translated pieces; the classical kavyas mention their Sanskrit sources. Assembled text:
`data/interim/ocr_wsun_pictures_5/`. The laptop copy has the same checksum as Hopper.

Cleaned text so far, before duplicate removal across sources: 52.62 + 0.38 = **53.00 million
words**.

Set 7 fetched on the laptop (63 of 64 books, 8,669 pages); `wsun_0185365` failed with HTTP 404 on a
second try too and is recorded as unavailable. The 63 PDFs (5.3 GB) were uploaded to
`data/ocr/books/wsun7/pdf/` on Hopper, same checksums, and read there (job 4437775), then assembled
and selected (jobs 4437776, 4437777; comparison includes `sets_4` and `sets_5`). Set 8 fetch then
started on the laptop.

## Wikisource page pictures, set 7 added, 14 December 2026

Set 7 read on Hopper (job 4437775, 5 h 3 min), assembled (4437776) and chosen (4437777). Of the 119
files: 56 not in the allowed list (561,006 words), 5 with no text, 12 already in the cleaned text
(66,762 words), 46 chosen (344,792 words). Titles and text checked for translations: one book
holds translated pieces (`wsun_0203041_Vidya_Vikasam_VBS_JVV`: essays on education, pieces marked
"అనువాదం", one "హిందీ నుంచి అనువాదం") and was left out (21,180 words; allowed list 501 -> 500).
Kept after a look: `wsun_0219013_Chyavanudu_In_Telugu`, an original Telugu essay gathering the
Sanskrit sources on Chyavana; Arudra's Samagra Andhra Sahityam and the Ammanudi issues, which write
about translations. **45 books, 323,612 words**, in
`data/clean/wikisource_unproofread_pictures/sets_7/`. The laptop copy has the same checksum.

Cleaned text so far, before duplicate removal across sources: 53.00 + 0.32 = **53.32 million
words**.

## Wikisource page pictures, set 6 added, 15 December 2026

Set 6 fetched on Hopper (job 4297726, 73 books, 11,013 pages) and read (job 4297727, 7 h 20 min),
assembled (4457320) and chosen (4457321); the comparison includes sets 4, 5 and 7. Of the 127
files: 54 not in the allowed list (385,923 words), 5 with no text, 14 already in the cleaned text
(98,768 words), **54 chosen, 472,206 words**, in `data/clean/wikisource_unproofread_pictures/sets_6/`.
Titles and text checked for translations: none left out. Looked at and kept: Budha Charitramu
(1956), an original Telugu prabandha in six cantos; a 1940s Telugu pamphlet on the Second World
War; the Ammanudi issues (essays about translation). The laptop copy has the same checksum.

Cleaned text so far, before duplicate removal across sources: 53.32 + 0.47 = **53.79 million
words**.

## Wikisource page pictures, set 8 added, 16 December 2026

Set 8 fetched on the laptop (68 of 68 books, 10,391 pages), uploaded to Hopper (same checksums), read
(job 4463317, 11 h 7 min), assembled (4463318) and chosen (4463319); the comparison includes sets 1
to 7. Of the 123 files: 55 not in the allowed list (474,109 words), 2 with no text, 13 already in
the cleaned text (450,731 words), 53 chosen (418,984 words). Two left out under the translation
rule (4,662 words; allowed list 500 -> 498):
- `wsun_0125526_Dyvanukaranamu`: a Telugu adaptation of C. M. Sheldon's *In His Steps* (1896) with
  Telugu names (a pastor, a jobless stranger who speaks up after the Sunday service and dies in the
  pastor's house, a newspaper editor, a mill secretary). The preface did not survive OCR; the
  identification is mine, from the plot.
- `wsun_0037919_Pratha_Nibandhana_Kathalu_2`: Old Testament stories retold with chapter and verse.
Kept after a look: Chaduvu (VBS JVV, no translated pieces), the Ammanudi issues and Samagra Andhra
Sahityam (writing about translations), the classical kavyas.

**51 books, 414,322 words**, in `data/clean/wikisource_unproofread_pictures/sets_8/`. All cleaned
text on the laptop and on Hopper has the same checksum.

All eight page-picture sets are done. Words added by them: 506,856 + 572,080 + 335,945 + 383,198 +
472,206 + 323,612 + 414,322 = 3,008,219, less 76,914 taken out on 12 Dec as translations.

Cleaned text so far, before duplicate removal across sources: 53.79 + 0.41 = **54.20 million
words**. Next: duplicate removal across all sources, the final corpus file, its validation.

## Word count recounted, 16 December 2026

The running total above (54.20 million) was built by adding the figure each step reported. The
OCR assemble step (`scripts/ocr/ocr_assemble.py`) counts words by spaces, so digits, punctuation
and Latin pieces were counted too; the other cleaners use the Telugu-letter rule
(`textutil.nwords`). All cleaned text was recounted with the one rule by `scripts/count_words.py`;
the table by source is `survey/word_count_2026-12-16.tsv`. Check: counted by spaces, the
page-picture sets hold 2,931,305 words, exactly the sum reported for them (3,008,219 - 76,914).

| source | files | Telugu words | by spaces |
|---|---:|---:|---:|
| wikipedia | 54,177 | 21,028,274 | 21,466,720 |
| wikisource (proofread) | 819 | 12,063,154 | 12,526,714 |
| ocr_books (book pool) | 702 | 7,470,460 | 7,625,522 |
| wikisource_unproofread | 334 | 3,392,942 | 3,487,809 |
| wikisource_unproofread_pictures (sets 1 to 8) | 389 | 2,858,224 | 2,931,305 |
| assembly_proceedings | 327 | 1,201,112 | 1,229,495 |
| auchithyam | 577 | 1,159,034 | 1,177,208 |
| factly | 3,517 | 1,038,848 | 1,056,607 |
| assembly_debates | 234 | 1,032,465 | 1,050,085 |
| rxr | 5 | 768,656 | 768,543 |
| oldfont_books | 19 | 471,624 | 478,469 |
| oldfont_books_ocr | 18 | 351,388 | 353,922 |
| ocr_books_drama | 81 | 338,085 | 345,586 |
| wikibooks | 413 | 266,899 | 275,881 |
| ammanudi | 14 | 245,435 | 247,644 |
| wikiquote | 1,234 | 184,824 | 188,920 |
| sahithivani | 53 | 78,149 | 79,229 |
| xm3600 | 1 | 50,134 | 50,135 |
| blogs | 268 | 43,463 | 42,342 |
| **total** | **63,182** | **54,043,170** | **55,382,136** |

Cleaned text, before duplicate removal across sources: **54,043,170 words (54.04 million)**.
Nothing was removed; only the count changed. From here on every count uses `count_words.py`.

All cleaned text, 63,234 files, has the same combined checksum on the laptop and on Hopper
(`372803c1662f67b4d0a8c1382875c298`). A second backup from Hopper to the laptop
(`hopper/backup_from_hopper.sh telugu_base_model`) then copied the scanned books of sets 4 to 8:
568 files, 21.5 GB; no laptop file was replaced.

On GitHub since 16 December 2026: `ponyta3/Nulliglot`, folder `telugu_base_model/` (commit d9cba3c,
452 files, 44 MB). `data/` and `models/` stay out of git, as for the other languages.

## Duplicate removal across all sources, 16 December 2026

`scripts/build_corpus.sh` (laptop, 17 minutes): `corpus_dedup.py` with `corpus_sources.tsv`, then
`count_words.py`. The method is the one of Tamil, Georgian and Hindi: exact copies of a whole
document first; then units of at least 60 words, each dropped when at least half of its 5-word
sequences occur in a higher-ranked document that shares text with it, or earlier in the same
document; sequences found in more than 40 documents are formula text and make no pair. Changed
for Telugu: words are runs of Telugu letters, the joiner after the Telugu virama is kept, and the
Hindi repairs are not used.

Which copy is kept: typed text before OCR (as for Tamil). Ranks: proofread Wikisource; Ammanudi,
Auchithyam, Sahithi Vani, the old-font books, Factly, the blog; Wikipedia, Wikibooks, Wikiquote;
RxR, Crossmodal-3600; then the seven OCR sources at one rank. Every `.txt` in the 19 folders is
taken: files left out earlier were moved out of `data/clean/` (checked against each folder's
list table).

Removed: 54 exact copies of a whole document (114,267 words), 1,526 near copies (289,268),
passages repeated from another document (1,781,921) and from the same document (124,605). In all 2,310,061 words; the post-filter for invisible
and private-use characters took 279 more (`postfilter_stats.tsv`). The
largest groups: two scans of one book in the book pool (436,893 words), Wikipedia articles
repeating each other (391,493), book-pool books also in proofread Wikisource (362,784), Wikisource
scans of books also proofread there (268,420), repeated RxR directions (147,469), Assembly debate
volumes held twice (16 exact copies, 90,161). Of the removed words, 565,534 are in passages whose
share is just over one half; five of these were read and all are real repeats.

| source | words before | words after | removed |
|---|---:|---:|---:|
| wikipedia | 21,028,274 | 20,457,251 | 571,023 |
| wikisource | 12,063,154 | 11,974,806 | 88,348 |
| ocr_books | 7,470,460 | 6,656,917 | 813,543 |
| wikisource_unproofread | 3,392,942 | 3,001,569 | 391,373 |
| wikisource_unproofread_pictures | 2,858,224 | 2,833,235 | 24,989 |
| assembly_proceedings | 1,201,112 | 1,199,443 | 1,669 |
| auchithyam | 1,159,034 | 1,152,192 | 6,842 |
| factly | 1,038,848 | 1,022,841 | 16,007 |
| assembly_debates | 1,032,465 | 913,650 | 118,815 |
| rxr | 768,656 | 574,519 | 194,137 |
| oldfont_books | 471,624 | 462,918 | 8,706 |
| oldfont_books_ocr | 351,388 | 350,150 | 1,238 |
| ocr_books_drama | 338,085 | 336,681 | 1,404 |
| wikibooks | 266,899 | 249,196 | 17,703 |
| ammanudi | 245,435 | 210,728 | 34,707 |
| wikiquote | 184,824 | 169,043 | 15,781 |
| sahithivani | 78,149 | 76,858 | 1,291 |
| xm3600 | 50,134 | 50,134 | 0 |
| blogs | 43,463 | 40,699 | 2,764 |
| total | 54,043,170 | 51,732,830 | 2,310,340 |

**Final corpus, before validation: 51,732,830 words in 61,602 documents** (`data/final/`, with
`SUMMARY.tsv`, `dedup_stats.tsv`, `dedup_docs.tsv`, `dedup_removed.tsv`, `selection.tsv`,
`postfilter_stats.tsv`; checksum of all files
`28d1d4f24fd50a36cd8a85dddf3bf1309814991a0c7f6c3374de4e339688a0f1`; log
`logs/build_corpus_laptop_2026-12-16.log`). Next: validation of the final corpus.

## Validation and the final corpus, 16 December 2026

`scripts/corpus_validate.py` is the Hindi validation script with Telugu letters, signs and common
words; the checks are the same (characters, other scripts, condition 11, leftover markup, letter
sequences, repeated paragraphs, samples). It is now step 3 of `build_corpus.sh`. The first run
found five things, each fixed as a post-filter in `corpus_dedup.py` (counts in
`data/final/postfilter_stats.tsv`):

| Problem | Fix | Count |
|---|---|---:|
| Condition 11 had been applied at 80% (cleaners run with `--min-telugu 0.8`) | paragraphs under 90% Telugu words dropped (`is_telugu(p, 0.9)`) | 19,234 paragraphs, 497,325 words |
| ౯ typed or read for the old-print final n (సౌతాంప్ట౯) | changed to న్ after a letter when no digit follows | 23,840 |
| 0 or ౦ typed for the anusvara (స౦ఘ౦) | changed to ం; money written రు0-6-0 left | 2,827 |
| old-font letter sequences (విూద, మిూరు, యెుక్క, హెూటలు) | విూ to మీ, ిూ to ీ, ెూ to ో, ెు to ొ | 2,984 |
| documents not in Unicode NFC (order of marks) | NFC | 1,372 paragraphs |

Accepted as they are (judgments in `survey/corpus_validation_notes.md`, put at the top of the
report): words in Latin letters 0.22% of all words (names, terms, abbreviations; none in the OCR
sources), classical verse, lists and tables of contents with few common Telugu words, 4,439 other
broken words (0.01%), 9 replacement characters. The glued-word and rare-form tests do not suit
Telugu, which joins words by sandhi; they are kept for comparing sources.

**Final Telugu corpus: 51,242,325 words in 61,595 documents** (`data/final/`; checksum of all files
`a546ded7de76f89dc081753b5511955d1503de197a1d47972e2814ebd4a563f4`; log
`logs/build_corpus_laptop_2026-12-16b.log`; report `survey/corpus_validation.md`).

| source | documents | Telugu words |
|---|---:|---:|
| wikipedia | 52,786 | 20,129,909 |
| wikisource | 809 | 11,880,969 |
| ocr_books | 699 | 6,659,172 |
| wikisource_unproofread | 320 | 3,002,967 |
| wikisource_unproofread_pictures | 389 | 2,834,309 |
| assembly_proceedings | 327 | 1,199,459 |
| auchithyam | 576 | 1,140,444 |
| factly | 3,515 | 973,938 |
| assembly_debates | 218 | 913,706 |
| rxr | 5 | 574,519 |
| oldfont_books | 19 | 459,189 |
| oldfont_books_ocr | 18 | 350,420 |
| ocr_books_drama | 81 | 336,772 |
| wikibooks | 335 | 244,308 |
| ammanudi | 14 | 210,237 |
| wikiquote | 1,173 | 166,863 |
| sahithivani | 52 | 75,307 |
| xm3600 | 1 | 50,134 |
| blogs | 258 | 39,703 |
| total | 61,595 | 51,242,325 |

## Which line cutter the OCR used, settled 16 December 2026

The laptop and Hopper copies of `scripts/ocr/cut_lines.py` differed (noted at the backup of 10
December). The laptop copy (4 December, 12:02:55) adds a "one band height" rule (`BAND`): every
line of the page's ordinary type gets the same strip height. The Hopper copy (12:01:04) does not.

Every OCR run used the **Hopper version, without the rule**:
- the Hopper file has not changed since 4 December 12:01:04 (checksum `910356a1...`);
- the OCR jobs run `cd scripts/ocr` on Hopper and `import cut_lines` from there;
- the first line file of any OCR run was written at 12:05:11 (`smoke/`, the first book; its
  reading is identical, byte for byte, to the one in the full run `pool4/`);
- the laptop draft was never copied to Hopper (`hopper_activity.log`), and the settings test (job
  4276187, margins, painting out, whitening) did not try it.

The laptop `cut_lines.py` is now the version that was used. The draft is kept, marked as never
used, as `scripts/ocr/cut_lines.band_rule_never_used_2026-12-04.py`. Nothing in the corpus changes.

## Corpus split and tokenizer, 17 December 2026

Approved by the user on 17 December. Scripts: `make_split.py`, `train_tokenizer.py`,
`eval_tokenizer.py`, run by `tokenizer.slurm` (Hopper job 4500666, 19 minutes,
`logs/tokenizer_4500666.out`). They are the Tamil scripts with Telugu letters; the design is
described at the top of `train_tokenizer.py`.

- **Split** by whole document, fixed by a hash of the file path (98% / 1% / 1%; `data/splits/`,
  counts in `tokenizer/SPLIT.tsv`): train 60,327 documents and 49,860,886 words; validation 622
  documents and 787,468 words; test 646 documents and 593,971 words. The test part is not used
  until the end.
- **Tokenizer**: BPE over whole Unicode characters, trained only on the training part, with byte
  fallback (any text encodes and decodes back exactly), NFC, and a word pattern that keeps vowel
  signs and the virama inside the word. **Changed for Telugu:** the zero-width non-joiner and
  joiner are kept and count as part of the word (లోక్‌సభ); Tamil removed them. 212 characters have
  a token (the Telugu block, the two joiners, printable ASCII, the line break, and ° । ॥ – — ‘ ’ “ ” •
  … ₹ ◆ ♦); they cover 99.994% of the training text. Token ids: 0 pad, 1 begin of text, 2 end of
  text, 3 to 15 reserved, 16 to 271 bytes.
- **Six sizes compared on the validation part** (`tokenizer/REPORT.tsv`, `SOURCES.tsv`,
  `samples.txt`). All six decode all 622 validation documents back exactly.

| Vocabulary | Tokens per Telugu word | Words that are one token | Telugu words in 1,024 tokens | Vocabulary seen in validation | Embedding table at width 768 (million parameters) |
|---|---|---|---|---|---|
| 8,000 | 2.32 | 30.7% | 391 | 97.2% | 6.1 |
| 16,000 | 2.04 | 39.6% | 439 | 98.3% | 12.3 |
| 24,000 | 1.90 | 44.8% | 467 | 98.2% | 18.4 |
| 32,000 | 1.82 | 48.4% | 486 | 97.6% | 24.6 |
| 48,000 | 1.71 | 53.3% | 512 | 94.7% | 36.9 |
| 64,000 | 1.64 | 56.6% | 531 | 90.9% | 49.2 |

- **Chosen: 32,000** (`tokenizer/bpe_32000/`), as for Tamil. Each extra 8,000 tokens shortens the
  text by 10.8%, 6.0% and 3.9% up to 32,000, then by about 2.5% and 1.8%; above 32,000 more of the
  vocabulary goes unused, and 64,000 doubles the embedding table for 8% shorter text. Telugu needs
  more tokens per word than Tamil (1.82 against 1.58 at 32,000): more of its grammar is joined to
  the word, and the OCR sources (2.0 to 2.2 tokens per word) hold old spellings. The base model is
  not trained until the user approves it.

## Base model: first run and known weaknesses, 17 December 2026

Approved by the user on 17 December. `prepare_tokens.py` (job 4501022) writes the token files;
`pretrain.py` (job 4501023, starts when 4501022 succeeds) trains run `a_24L_wd08_lr1e3_ep16`:
Tamil run G's settings (24 layers, width 768, 251M parameters, context 1,024, learning rate 1e-3,
weight decay 0.8, 16 epochs, 65,536 tokens per step) on one A100. The scripts are the Tamil ones
(only two comment lines differ); both were tried on the laptop first (40 documents per split; a
model of 2 layers for 3 steps). A larger model (about 400 to 500M parameters) is proposed as the
comparison run and waits for the user's go-ahead.

Weaknesses of the plan, checked on 17 December:

1. **The validation split is lopsided.** It is drawn by document, and two long books hold 41% of its
   words (`wikisource/ws_00224`, 21%; `wikisource_unproofread_pictures/sets_3_wsun_0220736`, 20%);
   one book holds 26% of the test split. The `val_loss` of `pretrain.py` is weighted by tokens and
   leans on them. **Fixed** with `scripts/eval_by_source.py`: the loss of every source on its own and
   their plain average (each source counted once). Models are compared on both numbers.
2. **No leak between the splits.** Only 0.50% of the validation text and 0.63% of the test text
   (13-word sequences) also occur in the training text; one validation document (Wikipedia
   363735, 366 sequences) is above 20%.
3. **The text is read 16 times** (the corpus is small), so the model can learn the text instead of
   the language; this shows as a growing distance between training and validation loss. Dropout
   is the usual remedy and is a candidate setting to try.
4. **About 30% of the text is OCR** with about 1 wrong word in 30 (condition 5); the model learns
   some of those errors.
5. **The style is uneven:** Wikipedia is 40% of the text, and much of the rest is books printed
   before 1965 in older spelling (ఁ, ఱ). Modern everyday Telugu is thin; only more text under the
   conditions would change that.
6. **The settings are Tamil's,** not tuned on Telugu.

### Tuning on Telugu, round 1 (learning rate), queued 17 December

Approved by the user ("yes start the tuning"). Plan: round 1 learning rate (short runs), round 2
model size (about 400 to 500M parameters), round 3 dropout, round 4 the best combination as the
final run; each winner chosen on the validation split, overall and per source
(`eval_by_source.slurm` after every run); the test split only once, at the end. At most two GPUs at
a time.

Round 1: three runs of 24 layers, weight decay 0.8, 3 epochs, learning rate 5e-4, 1e-3 and 2e-3
(`r1_24L_lr<rate>_ep3`, jobs 4501188, 4501190, 4501192, one after the other, beside the baseline;
scoring jobs 4501189, 4501191, 4501193; baseline scoring 4501194). Short runs find a good rate
cheaply; a 3-epoch schedule can favour a slightly higher rate than a 16-epoch one, which is kept
in mind when the rate is carried to the full runs.

GPU choice widened, 17 December 16:30: the queued jobs (4501023, 4501188 to 4501194) waited about
1.5 hours for an 80 GB A100. With the user's approval they now take any A100, 80 GB or 40 GB
(`--gres=gpu:1`, excluding gpu013, gpu014, gpu020 and gpu021, whose GPUs are split into small
slices); changed in place with `scontrol update`, and in `pretrain.slurm` and
`eval_by_source.slurm` for later runs. The 24-layer model fits on 40 GB: Tamil runs G and H ran
on dgx001 (40 GB cards, 23.6 GB used). Results do not depend on the card.

Time limits lowered, 17 December 20:55 (user's approval): after 6 hours in the queue (every A100
in use; our jobs 144th and 151st of 224 by priority, fair share of the account 0.13), the limits
were cut from 36 hours to what the jobs need, so Slurm can fit them into gaps (backfill): round 1
runs 3 hours (about 1.5 hours of training each), baseline 12 hours (about 8). Slurm then gave
start times for the first time: round 1's first run 17 Dec 22:00, baseline 18 Dec 03:48. A run that
reaches its limit continues from its last checkpoint when submitted again. Training on the laptop
was measured and not chosen: the M5 Max (40-core GPU) trains the 251M model at about 4,800 tokens
per second against about 66,000 on an A100, so the baseline would take about 4 days.

