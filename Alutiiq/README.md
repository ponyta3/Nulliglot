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

1. Size: take as much text as can be had; a corpus too small for 120M parameters is
   accepted.
2. Latin script: only brand names and digits are allowed; everything else in Latin letters
   is dropped. So Alutiiq written in the Latin alphabet is out, and the corpus is the
   Alutiiq written in Cyrillic.
3. Licences: only what can be taken without writing to anyone for permission (public
   domain, or an open licence already given).
4. The 14 conditions are applied strictly, as written, without further questions.
   Condition 4 names translations of an English twin; translations from Church Slavonic
   are therefore kept, and this is recorded here.

## The corpus on 7 December 2026

24,865 Alutiiq words in 1,757 paragraphs (a word is a run of Cyrillic letters), after
removal of repeated paragraphs: `data/final/alutiiq_corpus.txt`.

| Book | Paragraphs | Alutiiq words | Word types |
|---|---|---|---|
| Gospel of St. Matthew, Ilya Tyzhnov, St. Petersburg 1848 | 1,101 | 14,266 | 5,193 |
| Sacred History and Christian Catechism, Tyzhnov, 1847 | 515 | 8,055 | 3,380 |
| Aleut-Kodiak Primer, Tyzhnov, 1848 | 38 | 1,012 | 585 |
| Primer and Prayerbook, Constantine Larionov, manuscript 1855-1867 | 105 | 1,548 | 921 |
| Gospel of St. John 1:1-17, Gregory Terent'ev, printed 1846 | 17 | 152 | 115 |
| Total before duplicate removal | 1,776 | 25,033 | |

All five are in the public domain by age. The files are the typed editions of asna.ca
(All Saints of North America Orthodox Church, "Alaskan Texts"), so no OCR is involved
(condition 5) and no model of any kind (condition 2).

The conditions on this corpus:

- **Condition 14 is not met.** 24,865 words is about 4,000 times less than the 100 million
  words the other projects aim at. A 120M-parameter model cannot be trained on it. The
  second search (below) found no further usable text, so this is the whole corpus under
  the conditions.
- **Condition 4:** the Gospels and most of the catechism and prayers are translations from
  Church Slavonic and Russian, not from English; kept (decision 4 above).
- **Condition 11:** every paragraph passes; no Latin letter is left (`survey/validation.md`).
- **Condition 12:** one verse or one paragraph of the book per paragraph, 14 words on
  average, 132 at most.

## Rules added for Alutiiq

- The Tyzhnov books are set in a Church Slavonic font in which digits are accents and Latin
  keys are old letters, with further marks taken from a second font. `scripts/clean_asna.py`
  decodes them (table at the top of the script). Stress and breathing marks are removed.
  The letters of the result: ҟ, ҥ, ў, ӆ, ӷ, ҳ, ӓ, ӣ, and a consonant with a mark above
  (U+0313, U+0311 or U+0304) where the book has one.
- Larionov's marks for the same sounds are written with the same letters (ӆ, ӷ, ҳ, ҟ, ҥ).
  The books still spell differently: Tyzhnov has no о, с, в; Larionov has.
- Not taken from the books: the Church Slavonic and Russian parallel text, verse and item
  numbers, headings, alphabet and syllable tables, word lists with Russian glosses, and
  words with a gap in the manuscript.
- The Lord's Prayer of 1816 is left out: about 50 words, printed word by word between
  Russian glosses.

## Checks done

- Page proofreading: the decoded text of five pages (Matthew pages 6, 101 and 201,
  catechism page 51, primer page 16) and two Larionov pages was compared with the page
  images. This found three marks the first version lost (the tail of ӷ, the dots of ӓ, the
  bar of ӣ) and the lost question marks; all are now decoded. After the fix the sampled
  pages agree with the images, as far as the image resolution shows.
- Limits: the three second-font marks were identified on images of Matthew only; in the
  catechism and the primer they are recognised by the letter they follow. Nobody who reads
  Alutiiq has looked at the result.
- `survey/validation.md`: counts, character inventory, commonest words and samples per book.

## Scripts

| Script | What it does |
|---|---|
| `clean_asna.py` | the five PDFs in `data/raw/asna/` to one text file per book in `data/clean/asna/`, the log `data/clean/asna.log` and the final corpus `data/final/alutiiq_corpus.txt` |
| `corpus_validate.py` | the validation report `survey/validation.md` |

## Status

- 7 Dec 2026: folder created in the three places; first source survey.
- 7 Dec 2026: after the user's three decisions, the four Cyrillic books were downloaded,
  decoded and joined: 24,775 words. No tokenizer or model is built.
- 7 Dec 2026: John 1:1-17 added; decoder corrected after page proofreading; validation
  report written; second search round done (nothing usable found). Corpus: 24,865 words.
