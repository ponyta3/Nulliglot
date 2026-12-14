# CS 795: monolingual base models

One folder per language (for example `tamil_base_model/`, `telugu_base_model/`, `Hindi/`). Each has
a `README.md` (full history) and `where_we_are_right.txt` (current status). Decisions that apply
to one language only are kept in that language's README, not here.

## The 14 corpus conditions (all languages)

1. One language only. The model is trained only on text in one language. No multilingual models.
2. Helper tools too. No multilingual model is used anywhere in building the corpus (OCR readers,
   filters, voters, language detectors).
3. Allowed inside the text: brand names in Latin script, and digits.
4. No machine-translated or synthetic text. Text that is a translation of an English twin is also
   left out.
5. No corrupted text. For OCR, the bar is about 1 wrong word in 30 or better.
6. No social media, and no text of the language written in Latin letters.
7. No poorly documented datasets. We must know where the text comes from.
8. Licence for release. The model will be released on Hugging Face for research, so sources with
   no licence or a non-commercial licence are left out.
9. Who gives the licence. Only an open licence from the authors, publisher or government:
   government public documents, free school books, free college books, free story or other books,
   free library books, or public domain. Web-crawl collections licensed only by the collector
   (FineWeb-2, CulturaX, HPLT and similar) are not used.
10. Uploader licences do not count. A licence set by someone who is not the author or publisher
    is not accepted.
11. Row filter. A paragraph is kept when at least 90% of its words are in the language's script.
12. Paragraph breaks are kept: the text is not one continuous run of lines, there is a proper gap
    between paragraphs.
13. Choice of language: languages with relatively few NLP research papers.
14. Goal: a large amount of freely available text, about 120 million words.

## General decisions under the conditions

- Translations are out: a work presented as a translation of a named work from another language,
  a book that holds a section of translations, and official translations of English originals
  (acts, reports, policies). Original compositions in the language stay, even when the story
  comes from elsewhere.
- Borderline cases: apply the conditions as written, decide, and record the decision and its
  reason in the language's README. Do not ask again. A small corpus is acceptable.

## How to work

- Collecting, cleaning and validating data is fine. No tokenizer and no base model is built
  without the user's approval.
- Hopper (shared GMU cluster): touch only the user's own folders, run work through Slurm only,
  and go through `./hopper.sh` (it logs every command to `hopper_activity.log`).
- Keep the laptop, Hopper and GitHub copies in step; compare checksums after copying.
- Update the language's `where_we_are_right.txt` and `README.md` after each step.
