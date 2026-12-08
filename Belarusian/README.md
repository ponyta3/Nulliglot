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

Condition 14 is not met: 53.2 million words pass today. The remaining open sources
(`survey/sources.md`) add 1 to 2 million words, so 120 million words are not in sight.

## The corpus on 7 December 2026

53.2 million Belarusian words (a word is a run of Cyrillic letters), after duplicate removal.

| Source | Documents | Paragraphs | Belarusian words | Words not in Cyrillic |
|---|---|---|---|---|
| Belarusian Wikipedia, official spelling | 128,981 articles | 1,072,075 | 30,843,280 | 0.40% |
| Belarusian Wikipedia, classical spelling | 49,629 articles | 430,913 | 13,097,226 | 0.37% |
| knihi.com, authors who died by 1973 and folk works | 3,089 works | 231,417 | 5,312,888 | 0.01% |
| Belarusian Wikisource | 4,113 works | 145,173 | 3,995,223 | 0.07% |
| Total | 185,812 | 1,879,578 | 53,248,617 | 0.33% |

How the number came about:

| Step | Wikipedia (official) | Wikipedia (classical) | Wikisource | knihi.com |
|---|---|---|---|---|
| At the source | 277,019 articles, 39.5M words after markup removal | 91,663 articles, 15.0M | 26,367 work pages; 87,032 scan pages, 20,165 of them proofread | 1,368 authors; 173 died by 1973 by our own list; 4,288 text pages fetched |
| After the page exclusions | 132,227 articles, 31.6M | 54,222 articles, 14.3M | 4,359 works, 4.10M | 3,963 works, 7.29M |
| After duplicate removal | 30.8M | 13.1M | 4.00M | 5.31M |

The largest exclusions: 4.5M words of Wikipedia articles made with the translation tool,
1.6M created by bots, 0.4M in 20,305 pages filled in from data tables, 1.88M words of
translations on Wikisource, 0.56M words of Wikisource works whose scan pages are still
raw OCR, and 0.39M words of translations on knihi.com. 1.99M words of knihi.com are the
same texts as Wikisource or a second edition of the same work and were removed as
duplicates. Every Wikipedia page left out is listed with its reason in `survey/exclusions/`; every
Wikisource and knihi.com work, kept or dropped, in `survey/wikisource_works.tsv` and
`survey/knihi_works.tsv`.

Checks on the final text: 24.6% of the words are common Belarusian function words (30 to
33% in the Wikisource and knihi.com prose); 0.024% of the words have a letter sequence
Belarusian spelling does not allow; the average paragraph has 28 words, and the longest
has 3,905. The validation report is `survey/validation.md`.

## The sources named at the start

The Belarusian N-korpus, the Radio Svaboda material and the Zviazda OCR set fail the
conditions. Nasha Niva (and Novy Chas) give a reprint permission, not an open licence, and
were dropped by the user's decision of 7 December 2026. The quoted wording is in
`survey/sources.md`.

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
- A licence tag put on a page by the person who uploaded it decides nothing (condition 10).
  On Wikisource the author's death year is read from the author page; on knihi.com from
  our own list (`survey/knihi_authors.tsv`, death years from Wikisource and the two
  Wikipedias).
- A text by a public-domain author can still hold text of its modern editors. On knihi.com
  commentaries, and passages signed with a date after 1973, are removed from the work.
- Authors and states that did not write in Belarusian (Pushkin, Shevchenko, the acts of the
  Polish-Lithuanian Commonwealth, the Grand Duchy and the USSR) are dropped as translations
  also where the page names no translator. The constitutions of the Republic of Belarus
  and other acts adopted in Belarusian stay as official documents.
- Stress marks are removed (Мі́нск becomes Мінск); the apostrophe inside a word is written
  as '; a Latin letter that looks like a Cyrillic one inside a Cyrillic word (most often a
  Latin i for і) is replaced by the Cyrillic letter; Roman numerals typed with the Cyrillic letters Х and І
  are written in Latin letters.

## Scripts

| Script | What it does |
|---|---|
| `build_corpus.slurm` | the same build and the validation as a Slurm job on Hopper |
| `build_corpus.sh` | the whole build, from the dumps to `data/final/` and its summary (about 8 minutes on the laptop) |
| `download_sources.py` | the Wikimedia dumps of 1 December 2026, each checked against its published checksum; the knihi.com pages of the authors in `survey/knihi_authors.tsv` |
| `knihi_authors.py` | death years for the knihi.com authors, from the Wikisource author pages and the Wikipedia categories |
| `clean_knihi.py` | one text file per knihi.com work; drops translations and authors outside the list; removes the editors' text |
| `clean_wikisource.py` | work pages to one text file each; proofread scan pages only; drops translations and works without a public-domain basis |
| `wikipedia_origin.py` | who created each article, translation-tool tags, bot accounts |
| `clean_wikipedia.py` | one text file per article; page exclusions and paragraph rules (also Wikibooks, Wikiquote) |
| `corpus_dedup.py`, `corpus_sources.tsv` | selection of sources and removal of repeated text |
| `corpus_summary.py` | counts per source |
| `corpus_validate.py` | the validation report, read from the final text only |
| `textutil.py`, `wikitext.py` | shared: word counting, the script and language rules, markup removal |

The scripts are adapted from `Hindi/scripts/`.

## Status

- 7 Dec 2026: folder created in the three places. Source survey written
  (`survey/sources.md`). Wikisource and the two Wikipedias downloaded, cleaned and joined
  on the laptop: 48.0M words. Wikibooks (38,788 words) and Wikiquote (3,375 words) cleaned,
  counted and left out.
- 7 Dec 2026, later: the user dropped Nasha Niva and Novy Chas and approved knihi.com for
  public-domain authors. knihi.com added (4.78M words after duplicate removal). Legal acts
  on pravo.by sampled from Hopper: almost none are in Belarusian, not downloaded. Validation
  report written; the Wikisource and knihi.com work lists reviewed by eye, which removed
  unmarked translations, works kept on an uploader's tag alone and editors' prefaces.
  Corpus: 52.7M words.
- 7 Dec 2026, evening: the user asked for 60 to 70M words. A second search of the knihi.com
  author list (names spelled differently on the site, pen names) added 22 authors who died
  by 1973, checked one by one (`survey/knihi_authors_checked.tsv`); Zmitrok Biadula is the
  largest. Laws of 1991 to 1995 on pravo.by were sampled: they are stored in Russian.
  Corpus: 53.2M words. The same build ran on Hopper (`build_corpus.slurm`, job 4311832, 1 h 50 min) and gave the same checksum as the laptop. 60M words are
  not reachable under the conditions with the sources known today (`survey/sources.md`).
- Not done: nobody has read a random sample of the final text in full. Hyphenation left
  from line breaks in typed Wikisource texts (333 cases) and footnote digits glued to a
  word (4,799 cases, mostly Wikipedia) remain.
- Next: the user's decision on the tokenizer and the model. Nothing is built before that.
