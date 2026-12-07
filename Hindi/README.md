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

## The corpus on 7 December 2026

41.7 million Hindi words (a word is a run of Devanagari letters), after duplicate removal.

| Source | Documents | Paragraphs | Hindi words | Words not in Devanagari |
|---|---|---|---|---|
| Hindi Wikipedia | 79,678 articles | 752,448 | 34,212,799 | 0.34% |
| Hindi Wikisource | 239 books | 140,918 | 7,509,835 | 0.04% |
| Total | 79,917 | 893,366 | 41,722,634 | 0.28% |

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

This is a third of the 120 million words aimed at in the other projects. The sources that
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

## Scripts

| Script | What it does |
|---|---|
| `build_corpus.sh` | the whole build, from the dumps to `data/final/` and its summary |
| `download_sources.py` | the Wikimedia dumps of 1 December 2026, each checked against its published checksum |
| `clean_wikisource.py` | proofread pages to one text file per book; drops translations, dictionaries, other languages |
| `wikipedia_origin.py` | who created each article, translation-tool tags, bot accounts, categories |
| `clean_wikipedia.py` | one text file per article; page exclusions and paragraph rules (also Wikibooks, Wikiversity) |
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
