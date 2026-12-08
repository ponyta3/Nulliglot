# New Bulgarian base model

A strictly monolingual Bulgarian base language model of about 120M parameters, to be
pre-trained from scratch. It is separate from the continued pre-training of `bul_100m` in
`bulgarian_pretraining/` and shares no model or tokenizer with it.

Scope for now (7 December 2026): source survey, data collection, cleaning and validation.
No tokenizer or model is built until the user approves it.

## Where this project lives

| Place | Path |
|---|---|
| Laptop | `~/Desktop/Research/CS 795/Praveen_new_Bulgarian_Model/` |
| Hopper | `/scratch/pgopalan/Praveen_new_Bulgarian_Model/` |
| GitHub | `Praveen_new_Bulgarian_Model/` in `ponyta3/Nulliglot` |

Downloaded text and model weights stay out of git (`data/`, `models/`).

## The 14 conditions

1. One language only. The model is trained only on Bulgarian text. No multilingual model.
2. Helper tools too. No multilingual model anywhere in building the corpus (OCR readers,
   filters, voters, language detectors).
3. Allowed inside Bulgarian text: brand names in Latin script, and digits.
4. No machine-translated or synthetic text. A Bulgarian text that is a translation of an
   English twin is also left out.
5. No corrupted text. For OCR, the bar is about 1 wrong word in 30 or better.
6. No social media, and no Bulgarian written in Latin letters.
7. No poorly documented datasets. The origin of the text must be known.
8. Licence for release. The model will be released on Hugging Face for research, so sources
   with no licence or a non-commercial licence are left out.
9. Who gives the licence. Only an open licence from the authors, publisher or government:
   government public documents, free school, college, story and library books, or public
   domain. Web-crawl collections licensed only by the collector (FineWeb-2, CulturaX, HPLT
   and similar) are not used.
10. Uploader licences do not count.
11. Row filter. A paragraph is kept when at least 90% of its words are in Cyrillic script.
12. The text must not run on continuously; paragraphs are separated by proper gaps.
13. Relatively few NLP research papers (a condition on the language).
14. A large amount of freely available text suitable for a 120M-parameter model (a
    condition on the language).

## Status

- 7 Dec 2026: folder created on the laptop, Hopper and GitHub. Source survey written:
  `survey/sources.md`.
- 7 Dec 2026: the user approved the downloads on Hopper and a narrow use of Chitanka
  (original Bulgarian works by authors dead for 70 years only). Download jobs started for
  the plenary and committee transcripts, the State Gazette corpus and the public-domain
  literature; cleaners written and tested on samples.
- 7 Dec 2026: all downloads and cleaning finished. Literature rule settled with the user:
  a work is taken when its author is Bulgarian and died by 1955 and the work is not a
  translation; the site's own rights mark is not used.
- 7 Dec 2026: corpus assembled in `data/final/` on Hopper (one file per source), duplicates
  across sources removed, validation written to `survey/corpus_validation.md`.
  No tokenizer or model has been built.

## Corpus (7 Dec 2026)

| Source | Documents | Bulgarian words |
|---|---|---|
| Plenary transcripts, parliament.bg | 4,382 | 116,605,677 |
| Committee transcripts, parliament.bg | 10,087 | 83,202,267 |
| Wikipedia | 192,035 | 58,209,820 |
| State Gazette (MARCELL), treaties left out | 27,424 | 38,766,639 |
| Literature, public-domain authors (Chitanka) | 4,562 | 5,278,149 |
| Wikisource | 474 | 344,601 |
| Wikinews | 388 | 107,644 |
| **Total** | 239,352 | **302,514,797** |

- When two sources hold the same text, the copy is kept in this order: literature,
  Wikisource, State Gazette, plenary, committee, Wikinews, Wikipedia. About half of
  Wikisource is the same works as the literature source. Figures: `survey/dedup_stats.tsv`.
- Repairs made while assembling (leftover HTML codes, control characters, letter-spaced
  headings, run-together Gazette table rows, the library's emphasis marks):
  `survey/polish_stats.tsv`.
- Known leftovers: 2 Wikipedia paragraphs under the 90% rule (the script is corrected; they
  go at the next build); about 0.6% of literature paragraphs keep old-spelling letters
  (ѣ, ѫ) from works in their original orthography.
- Open decisions: whether to cap the parliament share (two thirds of the corpus), the
  optional sources in `survey/sources.md`, and the train/validation/test split.

## Scripts

| Script | What it does |
|---|---|
| `download_parliament.py` | plenary and committee transcripts from parliament.bg, one JSON record per sitting |
| `download_chitanka_pd.py`, `pd_authors.tsv` | public-domain works: the author must be on our list (dead by 1955) and the work must not be a translation |
| `download.slurm` | runs one download per Slurm job (`WHAT=plenary`, `committee`, `marcell`, `chitanka`) |
| `clean_parliament.py`, `clean_marcell.py`, `clean_chitanka.py` | one JSON line per document in `data/clean/<source>/pages.jsonl`, with the 90% paragraph filter |
| `clean.slurm` | runs one cleaning step per Slurm job |
| `corpus_build.py` | repairs leftover debris, removes text held twice across sources, writes `data/final/<source>.jsonl` |
| `corpus_validate.py` | checks the final text against the conditions and writes the report and samples |
| `build_corpus.slurm` | runs the two scripts above as one Slurm job |
| `bgtext.py` | the shared paragraph filter (same file as in `bulgarian_pretraining/scripts/`) |

Wikipedia, Wikisource and Wikinews were cleaned on 6 December in
`/scratch/pgopalan/bulgarian_pretraining/data/clean/` and are reused from there. The
ParlaMint copy of the 2014-2022 plenary transcripts is not used here, because the same
sittings come from parliament.bg in one format.
