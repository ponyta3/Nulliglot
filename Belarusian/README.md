# Belarusian base model

A strictly monolingual Belarusian base language model of about 120M parameters, to be
pre-trained from scratch under the 14 conditions below.

Scope for now (7 December 2026): source survey, data collection, cleaning and validation.
No tokenizer or model is built until the user approves it.

## Where this project lives

| Place | Path |
|---|---|
| Laptop | `~/Desktop/Research/CS 795/Belarusian/` |
| Hopper | `/scratch/pgopalan/Belarusian/` |
| GitHub | `Belarusian/` in `ponyta3/Nulliglot` |

Downloaded text and model weights stay out of git (`data/`, `models/`).

## The 14 conditions

1. One language only. The model is trained only on Belarusian text. No multilingual model.
2. Helper tools too. No multilingual model anywhere in building the corpus (OCR readers,
   filters, voters, language detectors).
3. Allowed inside Belarusian text: brand names in Latin script, and digits.
4. No machine-translated or synthetic text. A Belarusian text that is a translation of an
   English twin is also left out.
5. No corrupted text. For OCR, the bar is about 1 wrong word in 30 or better.
6. No social media, and no Belarusian written in Latin letters.
7. No poorly documented datasets. The origin of the text must be known.
8. Licence for release. The model will be released on Hugging Face for research, so sources
   with no licence or a non-commercial licence are left out.
9. Who gives the licence. Only an open licence from the authors, publisher or government:
   government public documents, free school, college, story and library books, or public
   domain. Web-crawl collections licensed only by the collector (FineWeb-2, CulturaX, HPLT
   and similar) are not used.
10. Uploader licences do not count.
11. Row filter. A paragraph is kept when at least 90% of its words are in Cyrillic.
12. The text must not run on continuously; paragraphs are separated by proper gaps.
13. Relatively few NLP research papers (a condition on the language).
14. A large amount of freely available text suitable for a 120M-parameter model (a
    condition on the language).

Condition 14 is not met yet: 48 million words pass today, and the route to 120 million
depends on decisions listed in `survey/sources.md`.

## The corpus on 7 December 2026

48.0 million Belarusian words (a word is a run of Cyrillic letters), after duplicate removal.

| Source | Documents | Paragraphs | Belarusian words | Words not in Cyrillic |
|---|---|---|---|---|
| Belarusian Wikipedia, official spelling | 128,980 articles | 1,072,150 | 30,851,415 | 0.40% |
| Belarusian Wikipedia, classical spelling | 49,632 articles | 431,007 | 13,103,978 | 0.37% |
| Belarusian Wikisource | 4,151 works | 146,583 | 4,056,119 | 0.08% |
| Total | 182,763 | 1,649,740 | 48,011,512 | 0.36% |

How the number came about:

| Step | Wikipedia (official) | Wikipedia (classical) | Wikisource |
|---|---|---|---|
| In the dump | 277,019 articles, 39.5M words after markup removal | 91,663 articles, 15.0M | 26,367 work pages; 87,032 scan pages, 20,165 of them proofread |
| After the page exclusions | 132,226 articles, 31.6M | 54,223 articles, 14.3M | 4,397 works, 4.17M |
| After duplicate removal | 30.9M | 13.1M | 4.06M |

The largest exclusions: 4.5M words of Wikipedia articles made with the translation tool,
1.6M created by bots, 0.4M in 20,305 pages filled in from data tables, 1.83M words of
translations on Wikisource and 0.56M words of Wikisource works whose scan pages are still
raw OCR. Every excluded page is listed with its reason in `survey/exclusions/`.

Checks on the final text: 23.7% of the words are common Belarusian function words (30% in
the Wikisource prose); 0.025% of the words have a letter sequence Belarusian spelling does
not allow; the average paragraph has 29 words, and the longest has 2,421.

## The sources named at the start

The Belarusian N-korpus, the Radio Svaboda material and the Zviazda OCR set fail the
conditions; Nasha Niva needs a decision. The quoted wording is in `survey/sources.md`.

## Rules added for Belarusian

- Cyrillic is also the script of Russian and Ukrainian, so the 90% script rule alone does
  not show that a paragraph is Belarusian. The spelling does: Belarusian has і and ў and
  never и, щ or ъ. A paragraph is kept when at most 15% of its words have a letter
  Belarusian does not have (и щ ъ ї є and the old church letters) and, for 8 words or more,
  at least 10% have і or ў (`scripts/textutil.py`). This is a letter test, not a model
  (condition 2).
- Both spellings are Belarusian: the official one and the classical one (tarashkevitsa).
  The two Wikipedias are separate sources. Articles on the same subject are written
  separately, but where one was converted from the other the duplicate remover does not see
  it, because the spellings differ.
- Public domain means the author died in 1973 or earlier (`survey/sources.md`, legal basis).
- Stress marks are removed (Мі́нск becomes Мінск); the apostrophe inside a word is written
  as '; a Latin letter that looks like a Cyrillic one inside a Cyrillic word (most often a
  Latin i for і) is replaced by the Cyrillic letter.

## Scripts

| Script | What it does |
|---|---|
| `build_corpus.sh` | the whole build, from the dumps to `data/final/` and its summary (about 8 minutes on the laptop) |
| `download_sources.py` | the Wikimedia dumps of 1 December 2026, each checked against its published checksum |
| `clean_wikisource.py` | work pages to one text file each; proofread scan pages only; drops translations and works without a public-domain basis |
| `wikipedia_origin.py` | who created each article, translation-tool tags, bot accounts |
| `clean_wikipedia.py` | one text file per article; page exclusions and paragraph rules (also Wikibooks, Wikiquote) |
| `corpus_dedup.py`, `corpus_sources.tsv` | selection of sources and removal of repeated text |
| `corpus_summary.py` | counts per source |
| `textutil.py`, `wikitext.py` | shared: word counting, the script and language rules, markup removal |

The scripts are adapted from `Hindi/scripts/`.

## Status

- 7 Dec 2026: folder created in the three places. Source survey written
  (`survey/sources.md`). Wikisource and the two Wikipedias downloaded, cleaned and joined
  on the laptop: 48.0M words. Wikibooks (38,788 words) and Wikiquote (3,375 words) cleaned,
  counted and left out. Not done: the corpus validation report of the Georgian project
  (character inventory, leftover markup, samples per source), and a by-eye review of the
  Wikisource work list.
