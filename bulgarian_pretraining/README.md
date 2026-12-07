# Continued Bulgarian pre-training of bul_100m

Continued pre-training of the base model `iamshnoo/bul_100m` on native Bulgarian text only, to
see whether the base model learns to use a passage it has just read. Run on the Hopper cluster
on 6 and 7 December 2026.

## Result

- The model predicts Bulgarian text much better: validation loss 3.88 to 2.37 (perplexity 48.3
  to 10.7).
- It still does not answer from a passage. On the 60 passage questions (`data/passage_qa/`,
  plain prompt, pick the right word out of four) it scores 23%; the original scores 25%, and
  chance is 25%.
- The passage matters a little more than before. Answer perplexity with the own passage is
  34.7 against 52.8 with no passage (original: 58.4 against 63.9). The second copy of a
  repeated written passage is at 14.0 against 17.7 for the first (original: 27.4 against 28.5).
- In the training-time copy test (`rep_plain`, `rep_copy` in `eval.tsv`) a passage after a copy
  of itself is still harder (2.41) than after ordinary text (2.29).

No instruction model has been tuned on this base.

## Corpus

Chosen against 14 corpus conditions: one language, no machine-translated or synthetic text,
licence from the authors, publisher or government, no web-crawl collections. The source
decisions are in `survey/sources.md`.

| Source | Documents | Words |
|---|---|---|
| Bulgarian Wikipedia (CC BY-SA) | 191,910 | 58.3M |
| National Assembly transcripts, ParlaMint-BG 5.0 (CC BY 4.0) | 919 | 25.6M |
| Bulgarian Wikisource, Bulgarian authors in the public domain | 1,021 | 0.67M |
| Bulgarian Wikinews | 389 | 0.11M |

After duplicate removal: train 190,330 documents, 82.7M words, 229.9M tokens; validation 1,922
documents, 2.2M tokens; test 1,987 documents, 3.0M tokens.

Dropped from Wikipedia: 79,635 pages under 50 words, 27,365 pages with a translation credit,
10,720 disambiguation pages, 3,494 pages marked for rewriting. A translated article with no
credit template cannot be detected. A paragraph is kept when at least 90% of its words are in
the Bulgarian alphabet.

The State Gazette legislation (MARCELL corpus) passes the conditions but could not be
downloaded; it is not in this corpus.

Not covered by the 14 conditions: the original training text of `bul_100m` and its multilingual
Llama-3 tokenizer, which this run keeps.

## Training

Run `bg_cont_v1`: 3 epochs, 21,048 steps of 32,768 tokens, context 512, learning rate 1e-4 with
500 warm-up steps and a cosine fall, one A100 80GB, 2 h 35 min. The text is one long token
stream cut into windows that do not overlap. Settings are in `results/bg_cont_v1/run.json`.

## Layout

| Path | Content |
|---|---|
| `survey/sources.md` | sources that pass, are left out, or are not verified |
| `scripts/download_sources.py` | Wikimedia dumps and ParlaMint-BG |
| `scripts/explore_wiki.py` | counts of templates, headings and translation credits |
| `scripts/bgwikitext.py`, `bgtext.py` | wikitext to plain text; Bulgarian word and paragraph tests |
| `scripts/clean_wiki.py`, `clean_parlamint.py` | cleaners, one JSON line per document |
| `scripts/build_tokens.py` | duplicate removal, split, token files |
| `scripts/continue_pretrain.py` | the training script |
| `scripts/*.slurm` | the Slurm jobs as they ran |
| `results/corpus/` | corpus counts and the Wikipedia templates that were dropped |
| `results/bg_cont_v1/` | training log, evaluation rows, samples, passage and perplexity tests of the original and the new model |
| `logs/` | Slurm job logs |

Text and weights are not in git. On Hopper they are under
`/scratch/pgopalan/bulgarian_pretraining/` (`data/`, `models/bg_cont_v1/best`).
