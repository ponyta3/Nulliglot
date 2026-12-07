# Alutiiq base model

A strictly monolingual base language model for Alutiiq (also called Sugpiaq or Sugt'stun;
ISO 639-3 `ems`, Pacific Gulf Yupik), planned at about 120M parameters and to be pre-trained
from scratch under the 14 conditions below.

Scope for now (7 December 2026): source survey, data collection, cleaning and validation.
No tokenizer or model is built until the user approves it.

## Where this project lives

| Place | Path |
|---|---|
| Laptop | `~/Desktop/Research/CS 795/Alutiiq/` |
| Hopper | `/scratch/pgopalan/Alutiiq/` |
| GitHub | `Alutiiq/` in `ponyta3/Nulliglot` |

Downloaded text and model weights stay out of git (`data/`, `models/`).

## The 14 conditions

1. One language only. The model is trained only on Alutiiq text. No multilingual model.
2. Helper tools too. No multilingual model anywhere in building the corpus (OCR readers,
   filters, voters, language detectors).
3. Allowed inside Alutiiq text: brand names in Latin script, and digits.
4. No machine-translated or synthetic text. An Alutiiq text that is a translation of an
   English twin is also left out.
5. No corrupted text. For OCR, the bar is about 1 wrong word in 30 or better.
6. No social media, and no text of the language written in Latin letters.
7. No poorly documented datasets. The origin of the text must be known.
8. Licence for release. The model will be released on Hugging Face for research, so sources
   with no licence or a non-commercial licence are left out.
9. Who gives the licence. Only an open licence from the authors, publisher or government:
   government public documents, free school, college, story and library books, or public
   domain. Web-crawl collections licensed only by the collector (FineWeb-2, CulturaX, HPLT
   and similar) are not used.
10. Uploader licences do not count.
11. Row filter. A paragraph is kept when at least 90% of its words are in the script of the
    language.
12. The text must not run on continuously; paragraphs are separated by proper gaps.
13. Relatively few NLP research papers (a condition on the language).
14. A large amount of freely available text suitable for a 120M-parameter model (a
    condition on the language).

## The user's decisions on 7 December 2026

1. Size: take as much text as can be had ("how much ever possible max").
2. Letters: "only brand name and numbers are allowed" in Latin script. Read here as:
   Alutiiq written in the Latin alphabet stays out (condition 6), so the corpus is the
   Alutiiq written in Cyrillic. This reading is ours and is to be confirmed.
3. Licences: only what can be taken without writing to anyone for permission, that is,
   public domain or an open licence already given.

## The corpus on 7 December 2026

24,775 Alutiiq words in 1,639 paragraphs (a word is a run of Cyrillic letters), after
removal of repeated paragraphs: `data/final/alutiiq_corpus.txt` (423 KB).

| Book | Paragraphs | Alutiiq words |
|---|---|---|
| Gospel of St. Matthew, Ilya Tyzhnov, St. Petersburg 1848 | 1,090 | 14,269 |
| Sacred History and Christian Catechism, Tyzhnov, 1847 | 415 | 8,065 |
| Aleut-Kodiak Primer, Tyzhnov, 1848 | 38 | 1,012 |
| Primer and Prayerbook, Constantine Larionov, manuscript 1855-1867 | 105 | 1,548 |
| Total before duplicate removal | 1,648 | 24,894 |

All four are in the public domain by age. The files are the typed editions of asna.ca
(All Saints of North America Orthodox Church, "Alaskan Texts"), so no OCR is involved
(condition 5) and no model of any kind (condition 2).

What this means for the conditions:

- **Condition 14 is not met.** 24,775 words is about 4,000 times less than the 100 million
  words the other projects aim at. A 120M-parameter model cannot be trained on it; no model
  size has been chosen.
- **Condition 4, to be decided.** The Gospel and most of the catechism and prayers are
  translations from Church Slavonic and Russian. The condition names English twins only, so
  they were kept; without them almost nothing is left.
- **Condition 11** holds as written: every kept paragraph is Cyrillic.
- **Condition 12:** one verse or one paragraph of the book per paragraph, 15 words on
  average, 150 at most.

## Rules added for Alutiiq

- The Tyzhnov books are set in a Church Slavonic font in which digits are accents and Latin
  keys are old letters. `scripts/clean_asna.py` decodes it (table in the script, checked
  against page images): stress and breathing marks are removed; the special letters become
  ҟ, ҥ, ў, ӆ, ҳ, ӷ. Larionov's own marks for the same sounds are written with the same
  letters. The two books still spell differently (Tyzhnov has no о, с, в; Larionov has).
- Not taken from the books: the Church Slavonic and Russian parallel text, verse and item
  numbers, headings, alphabet and syllable tables, word lists with Russian glosses, and
  words with a gap in the manuscript.
- Not checked: nobody who reads Alutiiq has looked at the result. The decoding was compared
  with page images for the letter table only, not page by page.

## Scripts

| Script | What it does |
|---|---|
| `clean_asna.py` | the four PDFs in `data/raw/asna/` to one text file per book in `data/clean/asna/`, the log `data/clean/asna.log` and the final corpus |

## Status

- 7 Dec 2026: folder created in the three places; first source survey.
- 7 Dec 2026: after the user's three decisions, the four Cyrillic books were downloaded,
  decoded and joined: 24,775 words. No tokenizer or model is built.
