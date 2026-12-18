# Hindi base model

A strictly monolingual Hindi base language model of about 120M parameters, to be pre-trained
from scratch under the 14 conditions below.

Scope for now (7 December 2026): source survey, data collection, cleaning and validation.
No tokenizer or model is built until the user approves it.

## Where this project lives

| Place | Path |
|---|---|
| Laptop | `~/Desktop/Research/CS 795/Hindi/` |
| Hopper | `/scratch/pgopalan/Hindi/` |
| GitHub | `Hindi/` in `ponyta3/Nulliglot` |

Downloaded text and model weights stay out of git (`data/`, `models/`).

## The 14 conditions

1. One language only. The model is trained only on Hindi text. No multilingual model.
2. Helper tools too. No multilingual model anywhere in building the corpus (OCR readers,
   filters, voters, language detectors).
3. Allowed inside Hindi text: brand names in Latin script, and digits.
4. No machine-translated or synthetic text. A Hindi text that is a translation of an English
   twin is also left out.
5. No corrupted text. For OCR, the bar is about 1 wrong word in 30 or better.
6. No social media, and no Hindi written in Latin letters.
7. No poorly documented datasets. The origin of the text must be known.
8. Licence for release. The model will be released on Hugging Face for research, so sources
   with no licence or a non-commercial licence are left out.
9. Who gives the licence. Only an open licence from the authors, publisher or government:
   government public documents, free school, college, story and library books, or public
   domain. Web-crawl collections licensed only by the collector (FineWeb-2, CulturaX, HPLT
   and similar) are not used.
10. Uploader licences do not count.
11. Row filter. A paragraph is kept when at least 90% of its words are in Devanagari.
12. The text must not run on continuously; paragraphs are separated by proper gaps.
13. Relatively few NLP research papers (a condition on the language).
14. A large amount of freely available text suitable for a 120M-parameter model (a
    condition on the language).

Hindi does not meet condition 13: it is one of the most studied languages in NLP. The
condition is about the choice of language, not about any text, so it does not change the
corpus; it is recorded here because it was checked.

## The corpus on 17 December 2026

44.6 million Hindi words (a word is a run of Devanagari letters), after duplicate removal.

| Source | Documents | Paragraphs | Hindi words | Words not in Devanagari |
|---|---|---|---|---|
| Hindi Wikipedia | 79,671 articles | 738,061 | 32,870,291 | 0.21% |
| Hindi Wikisource | 233 books | 136,283 | 7,127,900 | 0.01% |
| pmindia.gov.in speeches given in Hindi, 2014 to 2026 | 1,616 speeches | 39,213 | 1,856,784 | 0.12% |
| Hindi Samay, 11 writers who died in 1965 or earlier | 182 works | 73,622 | 2,780,860 | 0.00% |
| Total | 81,702 | 987,179 | 44,635,835 | 0.16% |

17 December 2026, user's decision ("drop those English words from the corpus"): the pmindia rule of 11 December is
applied to every source. A paragraph with an English word in Latin letters is dropped; paragraphs whose only Latin
words are names, acronyms or numbers stay (condition 3). The Latin words of all four sources are sorted into English
words and names by `scripts/latin_words.py` (form and the macOS Webster word list, no model) into
`survey/exclusions/latin_words.tsv`, which replaces `pmindia_latin_words.tsv`. Dropped: Wikipedia 12,887 paragraphs
(1,329,606 words), Wikisource 704 (155,988), Hindi Samay 368 (75,207), pmindia 1 more paragraph. Before: 46,196,658
words; the earlier build is kept on the laptop in `data/final_before_latin_rule_2026-12-17/`.
Not dropped, on purpose: English words written in Devanagari (कोरम, क्लासेज, फ़िल्म). They are how Hindi is written,
condition 6 is about text in Latin letters, cutting single words out of sentences would corrupt them (condition 5),
and telling them apart from other Hindi words would need English knowledge or a multilingual model (condition 2).

The table before 17 December: 46,196,658 words (Wikipedia 34,199,897; Wikisource 7,283,888; pmindia 1,856,806;
Hindi Samay 2,856,067).

Counts as of 11 December 2026, after the validation report of 10 December (`survey/validation.md`): three Wikisource
items removed (a 2023 criminal judgment naming accused and witnesses, a university syllabus, a book whose typed text is
uncorrected OCR), one long poem removed from Hindi Samay, and the small repairs of `scripts/corpus_fixes.py` applied
(counts in `data/final/postfilter_stats.tsv`; the report on the repaired text is `survey/validation_after_fixes.md`).
Then, by the user's decisions of 11 December: two Wikisource books with stretches of uncorrected OCR removed
(कायाकल्प, आँधी; Hindi Samay's typed copy of कायाकल्प now stands in their place), the poem put back (verse is not
excluded from Hindi Samay), and every pmindia paragraph with an English word in Latin letters dropped (names, acronyms
and numbers may stay; word list then `survey/exclusions/pmindia_latin_words.tsv`, since 17 December `latin_words.tsv`): 11,572 paragraphs, 1,683,950 words.
Before all this: 47,993,634 words.

The two sources worked on on 7 December 2026 (the second was taken out again the same day):

- pmindia.gov.in: 2,250 Hindi speech pages downloaded (8 failed). The site does not say in
  which language a speech was given, and the Hindi text of a speech given in English is a
  translation. A speech is kept only when it has a form of address used before a
  Hindi-speaking audience (साथियों, भाइयों और बहनों, देशवासियों): 1,681 speeches, 3.66M
  words. Left out: 499 speeches without one (0.53M words, mostly summits and visits
  abroad), 45 with a note that all or part was in Gujarati, 25 under 100 words. The rule is
  a heuristic. The embedded social-media posts are removed.
- Allahabad High Court (not in the corpus): 6,187 orders written in Hindi found among 19,802 candidate files
  (3,900 from 2023, 1,639 from 2025; the bucket has almost no 2024 files of the main
  bench). The PDF text layer stores the Devanagari letters in the wrong order, so the
  pages were drawn at 300 dpi and read with Tesseract and its Hindi-only model
  (13,138 pages). Cleaned: 6,004 orders, 3.27M words; duplicate removal takes 1.26M words
  of repeated standard wording (bail orders). OCR accuracy by proxy: 2.07% of the words
  are not in the Wikipedia and Wikisource vocabulary, against 1.10% in the pmindia text;
  no page was checked by hand. The orders name accused persons, victims and witnesses;
  the user decided on 7 December 2026 to leave the source out. It is listed as "out" in
  `scripts/corpus_sources.tsv`, and its three scripts are kept for the record.

The two sources checked on 8 December 2026:

- Hindi Samay (hindisamay.com, the literature site of a central university): the site has
  no open licence, so only writers in the public domain are taken, by the birth and death
  years on the site's own writer pages. Of 2,034 writer pages, 37 give a death year; 11
  are Hindi writers who died in 1965 or earlier (Premchand, Bharatendu Harishchandra,
  Hariaudh, Jaishankar Prasad, Guleri, Muktibodh, Ramchandra Shukla, Nirala, Lala
  Shrinivas Das, Sahajanand Saraswati, Rahul Sankrityayan), with 322 works. Kept after
  cleaning: 216 works, 4.55M words. Left out: 16 works with a translator named (0.37M
  words), 11 on a hand list (0.76M: translations by these writers, four collected-works
  volumes with font-conversion damage), 3 more with damaged text found by the letter
  check (0.26M, among them रंगभूमि), 11 that are verse or not Hindi prose, 50 under 100
  words (most of them offered as PDF only), and 17 that the site fails to serve.
  Duplicate removal then takes 1.82M words, mostly texts that Wikisource also has; 181
  works and 2.73M words remain. Not checked: translations with no credit on the page,
  and Premchand stories first written in Urdu.
- Alt News Hindi (not in the corpus): the publisher's CC BY 3.0 licence passes, but 4,872
  of the 5,189 posts are Hindi versions of English posts on the same site (same address,
  a translation credit, or the same outside links and pictures within 45 days), which
  condition 4 rules out. The 305 posts with no English twin hold 0.23M words, and
  posts of 2026 carry traces of a translation tool in the page code. Left out; the table
  is `survey/exclusions/altnews_twins.tsv`.

How the number came about:

| Step | Wikipedia | Wikisource |
|---|---|---|
| In the dump | 176,320 articles, 60.9M raw words | 80,375 proofread pages in 472 books |
| After markup removal and the paragraph rules | 44.0M words | 20.6M words |
| After the page and book exclusions | 35.2M words in 83,226 articles | 8.1M words in 239 books |
| After duplicate removal | 34.2M | 7.5M |

The largest exclusions: 9.9M words of translated books on Wikisource (8.5M of them Gandhi's
collected works), 6.0M words of Wikipedia articles made with the translation tool, 1.2M
with a translation notice, and 2.5M words of unmarked translations, in-copyright authors
and medieval verse found by reading the Wikisource book list
(`survey/exclusions/hiwikisource_flags.tsv`).

Checks on the final text: 39.7% of the words are common Hindi function words in both
sources (the level of running Hindi prose); 0.025% of the words have a letter sequence
Devanagari does not allow; the average paragraph has 47 words, and 26 paragraphs are longer
than 2,000 words.

This is 40% of the 120 million words aimed at in the other projects. The sources that
could add more, and the decision each one needs, are in `survey/sources.md`.

## Rules added for Hindi

- Devanagari is also the script of Sanskrit, Marathi, Nepali, Braj and Awadhi, so the 90%
  script rule alone does not show that a paragraph is Hindi. A paragraph of 12 words or more
  must also have at least 10% common Hindi function words and no Sanskrit word endings
  (`scripts/textutil.py`). This is a word list, not a model (condition 2). In the Premchand
  novels it removes under 0.1% of the words.
- Editions of Braj, Awadhi and other pre-modern verse (Tulsidas, Kabir, Surdas, Bihari and
  others) are left out as not modern standard Hindi, the same choice as for Old Georgian.
- Text is stored in Unicode NFC, so letters with a nukta (क़ ज़ ड़ ढ़ फ़) have one spelling.

- Hand-checked OCR test lines (17 Dec 2026). The first draw of 320 Parliament test lines
  held English print and lines cut across both columns (about 23 lines with Latin letters or
  junk readings of English, about 95 under 90% Hindi words in the first reading). It was
  replaced by a strict draw (`scripts/ocr/sample_parliament_lines.py`, seed 12, 1,500 pages):
  a line is taken only from a page cut as two columns, at most half the page wide, and its
  first reading has only Devanagari, spaces and plain punctuation (no Latin letter, no digit
  0-9, no other symbol) and no word that mixes digits and letters (२८वीं is allowed). All
  320 new lines pass these checks by script; they come from 169 pages of all 14 years.
  Lines with 0-9 numbers are lost to the rule, so the test is stricter than needed. The
  lines were screened by rule only, not by any model looking at the pictures (condition 2).
  The checking page is in Hindi. The first draw is kept in `data/ocr/parliament_test_v1/`.
  Second redraw the same day: English print was still read by the Hindi model as
  Hindi-looking junk ("एणांटए.", "छाह्ट ०प."). Added word rule (`--vocab`): a line needs
  3 words or more, at least half of them words of the Hindi corpus (seen 5 times or more in
  `data/ocr/vocab/hindi_corpus_words.tsv`, made from the corpus of 17 December), and at
  least 70% when Tesseract's confidence is under 62. The second draw is kept in
  `data/ocr/parliament_test_v2/`.
  Hindi words of English origin written in Devanagari (प्वाइंट आफ आर्डर, वाकआउट) are Hindi
  text and stay; condition 6 is about text in Latin letters.

## Scripts

| Script | What it does |
|---|---|
| `build_corpus.sh` | the whole build, from the dumps to `data/final/` and its summary |
| `download_sources.py` | the Wikimedia dumps of 1 December 2026, each checked against its published checksum |
| `clean_wikisource.py` | proofread pages to one text file per book; drops translations, dictionaries, other languages |
| `wikipedia_origin.py` | who created each article, translation-tool tags, bot accounts, categories |
| `clean_wikipedia.py` | one text file per article; page exclusions and paragraph rules (also Wikibooks, Wikiversity) |
| `download_pmindia.py`, `clean_pmindia.py` | the Hindi speech pages of pmindia.gov.in; speech text only, translations left out |
| `download_allahabad.py`, `ocr_allahabad.py`, `clean_allahabad.py` | Not used in the corpus (source left out). Allahabad High Court orders in Hindi: selection from the metadata, PDFs, Hindi-only OCR, cleaning |
| `download_hindisamay.py`, `clean_hindisamay.py` | Hindi Samay: writer pages, selection by death year, the works; translations, damaged and short works left out |
| `download_altnews.py`, `altnews_twins.py` | Not used in the corpus (source left out). Alt News posts in Hindi and English, and the test for Hindi posts that have an English twin |
| `latin_words.py` | sorts the Latin-letter words of the corpus into English words and names, for the English-paragraph rule in `corpus_fixes.py` |
| `corpus_dedup.py`, `corpus_sources.tsv` | selection of sources and removal of repeated text |
| `corpus_summary.py` | counts per source |
| `textutil.py`, `wikitext.py` | shared: word counting, the script and language rules, markup removal |

The scripts are adapted from `georgian_base_model/scripts/`.

## Status

- 7 Dec 2026: folder created. The four sources named by the user (hiTenTen17, COSH,
  IndicCorp, Hindi Legal Documents Corpus) fail the conditions and were not downloaded.
  Source survey written (`survey/sources.md`). Wikipedia and Wikisource downloaded, cleaned
  and joined on the laptop: 41.7M words. Wikibooks and Wikiversity cleaned, counted and left
  out. The corpus validation report of the Georgian project (character inventory, leftover
  markup, samples per source) has not been run for Hindi yet.
- 7 Dec 2026 (later): the user accepted the pmindia.gov.in reuse wording and chose the
  Allahabad High Court judgments and the Parliament debates of 1952 to 1965. pmindia and
  Allahabad downloaded, cleaned and joined: 47.3M words. Parliament: reachable through
  elibrary.sansad.in (12,457 original-language records for 1952 to 1965), all scans with
  Hindi and English in two columns; a first test with the Hindi-only OCR model on a 1965
  page fails condition 5 (the old अ is read as श्र, the columns are merged), so it needs
  its own OCR pipeline and accuracy test before any text is taken. `build_corpus.sh` has
  not been run end to end with the new steps.
- 7 Dec 2026 (evening): the user decided to leave the Allahabad High Court orders out
  (they name accused persons, victims and witnesses). Corpus rebuilt without them: 45.3M
  words. Parliament debates tested on a random sample of 139 records (1,151 pages) with
  column splitting and the Hindi-only Tesseract model: about 13M Hindi words could be
  there, but 10% of the words read are not Hindi words (clean text: 1 to 2%), so the text
  fails condition 5 and none was taken. Details in `survey/sources.md`.
- 8 Dec 2026: Hindi Samay and Alt News Hindi checked. Hindi Samay: works of 11
  public-domain Hindi writers added, 2.73M words after duplicate removal. Alt News Hindi
  left out (94% of the posts are versions of English posts). Corpus: 48.0M words.
