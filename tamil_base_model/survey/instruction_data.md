# Tamil instruction data: first survey (3 Dec 2026)

Goal of the instruction model (decided 3 Dec 2026): (1) answer from a passage given in the
prompt, (2) give a relevant answer when there is no passage. Both if possible, not required.

The rules of the base model apply: Tamil only, no machine-translated or synthetic text, open
licence that allows a research release.

## Checked by downloading the files

| Dataset | Tamil size | Licence | How it was made | Fits |
|---|---|---|---|---|
| `CohereLabs/aya_dataset` (human-annotated part of Aya) | 14,133 prompt and answer pairs by 66 annotators; answers hold 1.37 million words | Apache 2.0 | Written or edited by volunteer speakers (7,945 original, 6,188 re-annotated) | Goal 2 |
| `ai4bharat/IndicQA` | 1,804 questions on 253 Wikipedia passages (median 204 words); 1,277 have an answer in the passage, 527 have none | CC BY 4.0 | Questions written by annotators; made as a test benchmark | Goal 1 |

Notes on Aya, Tamil rows:

- 3,146 rows repeat an earlier prompt and 328 repeat prompt and answer. After removing
  repeated prompts about 11,000 rows are left.
- 10,661 rows have at least 90% of their words in Tamil script (a quick count on
  whitespace-split words, not the project's `is_tamil`); 62 rows are below 50%.
- Prompts are short (median 7 words); only 357 are 60 words or longer. So Aya has almost no
  rows that answer from a passage.
- Answers: median 17 words; 700 are longer than 400 words. Some answers read like Wikipedia
  text pasted by the annotator. Whether single rows were machine-translated by an annotator
  cannot be seen from the data; 6 rows were read, not a real sample.

## Seen on the dataset card only, not checked

| Dataset | Tamil size | Licence | Problem |
|---|---|---|---|
| chaii (Google, Kaggle) | about 364 Tamil questions on Wikipedia passages | not confirmed | Licence must be read on Kaggle |
| `aitamilnadu/thirukkural_instruct` | 3,990 | Apache 2.0 | Kural and its meaning turned into prompts by template; source of the meaning text not named |
| `aitamilnadu/tamil_stories` | 1,202 | Apache 2.0 | Stories scraped from two websites; the licence comes from the collector, not the sites |

Rejected: Tamil versions of SQuAD, Alpaca, Dolly and the Aya Collection (machine-translated);
XL-Sum (non-commercial licence).

## What this means

- Goal 2 has one usable source: Aya, about 11,000 pairs after cleaning.
- Goal 1 has very little human-written training data: IndicQA (1,277 answerable questions) and
  perhaps chaii (364). IndicQA is a test benchmark, so using it for training removes it as a
  test.
- The Bulgarian project filled this gap with tasks built from its own text by fixed templates
  (`make_stage_b.py`: copy the passage, first sentence, last sentence, and so on). The same
  can be built from the strict Tamil corpus. The passages are real text; only the instruction
  line is a template.

## Aya Tamil: 100 rows read (3 Dec 2026)

100 rows drawn at random (seed 795) from the 10,987 rows left after removing repeated prompts,
read by Claude, not by a Tamil speaker.

- About 85 to 90 of the 100 are natural Tamil with an answer that fits the question.
- 4 read as machine-translated from English (stiff word order, English terms spelled in Tamil
  letters) and 2 more may be. They come from four different annotators, three of them among
  the largest, so they cannot be removed by dropping an annotator, and there is no label.
- 3 have English in the prompt (translate an English word, "Find the sentiment").
- About 4 have an answer that does not fit the question.
- Kinds of rows: about half are quiz facts with a very short answer; about a quarter are
  school Tamil grammar and literature questions; the rest are recipes, riddles, essays,
  quotations and Wikipedia-style explanations.

Counts over all 10,987 rows:

- Answer length: 4,087 have 5 words or fewer; 3,176 have 6 to 50; 3,146 have 51 to 400; 578
  have more than 400 (too long for the 1,024-token context).
- 5,432 prompts start with a label (வினா, கேள்வி) and 6,234 answers start with one (விடை,
  பதில்). These should be removed so the model does not learn to write them.
- 307 prompts and 387 answers contain a Latin-letter word.

## Aya Tamil: every row read (3 Dec 2026)

Decided by the user on 3 Dec 2026: use Aya, after every row is read and the rows that look
machine-translated are dropped.

- `scripts/aya_prepare.py` cleans the 14,133 rows by rule (labels removed, English rows,
  repeats, rows built from other datasets, rows too long for the model, at most 3 answers per
  question): 10,191 rows are left. The counts are in `data/instruct/aya/STATS.tsv`.
- All of these rows were read by Claude in 37 batches (questions cut at 70 words, answers at
  45). 1,576 rows were flagged: 780 machine-translated, 409 possibly machine-translated, 225
  templates over another dataset, 149 with an answer that does not fit, 13 junk. The list with
  a reason per row is `survey/exclusions/aya_flagged_rows.tsv`. All flagged rows are dropped,
  the "possibly" ones too.
- Final set: 8,615 question and answer pairs, 546,000 words of answers
  (`data/instruct/aya/final.jsonl`). 3,469 answers have 5 words or fewer, 2,221 have 6 to 50,
  2,935 have more than 50.
- Check after the screening: 50 kept rows with an answer of more than 12 words were read
  again; none read as machine-translated.
- Limits: the reader was Claude, not a Tamil speaker; a long answer was judged on its first 45
  words; a row that was translated and then edited well cannot be told from native text. The
  screening lowers the share of translated text, it does not prove it is zero.

## Decided

- Aya is used after the screening above (3 Dec 2026).
- Template tasks built from the strict corpus are allowed (3 Dec 2026): the passage is real
  text, only the instruction line is fixed.

- Passage tasks are built by `scripts/make_passage_tasks.py`: 39,135 training rows, 1,840
  validation rows and 1,831 test rows over nine tasks (see the README, 3 Dec 2026).

- Changed later on 3 Dec 2026 by the user: IndicQA is split by passage, 805 questions for
  training, 116 validation, 243 test (`data/instruct/set_qa/`), because the first model could
  not answer a free question about a passage. The first decision was:
- IndicQA is a test only, never training (3 Dec 2026): its passages are Tamil Wikipedia
  text, where machine-translated articles cannot be ruled out, and training on it would
  remove the only human-written test of a free question about a passage. 1,164 questions are
  used (`data/instruct/set/test_indicqa.jsonl`).
