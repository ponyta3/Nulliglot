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

## Three conditions do not fit Alutiiq as written

These need the user's decision before any collection starts (details in
`survey/sources.md`).

- **Condition 14 is not met and cannot be met.** Alutiiq has between about 20 and a few
  hundred speakers, depending on the count, and no Wikipedia, Wikisource or newspaper. The
  written record is a few 19th-century church books, a dictionary, a grammar, textbooks and
  transcribed stories. Our estimate (not measured) is well under one million words in
  total, before the licence conditions remove most of it. The other projects aim at about
  100 million words for 120M parameters.
- **Condition 6 and condition 11.** Modern Alutiiq is written in Latin letters; that is its
  own alphabet, not a romanisation. Read literally, condition 6 leaves out all modern
  Alutiiq and keeps only the 19th-century Cyrillic church texts. And with a Latin alphabet
  the script rule of condition 11 cannot tell Alutiiq from English, so a letter-pattern
  rule would be needed (as for Belarusian against Russian).
- **Conditions 8 and 9.** The largest holder of Alutiiq text, the Alaska Native Language
  Archive, releases its files under CC BY-NC-ND 3.0 US (non-commercial), which fails
  condition 8. The Alutiiq Museum's free downloads carry no open licence that we found.

## Status

- 7 Dec 2026: folder created in the three places. First source survey written
  (`survey/sources.md`). Nothing downloaded.
