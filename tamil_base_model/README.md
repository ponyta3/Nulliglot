# Tamil base model

A strictly monolingual Tamil base language model, pre-trained from scratch. This is a separate
project from the Bulgarian (`bul_100m`) and German work in the rest of this repository: it shares
no model, tokenizer or data with them.

## Where this project lives

| Place | Path |
|---|---|
| Laptop | `~/Desktop/Research/CS 795/tamil_base_model/` |
| Hopper | `/scratch/pgopalan/tamil_base_model/` |
| GitHub | `tamil_base_model/` in `ponyta3/Nulliglot` |

## Rules decided so far (23 November 2026)

- The model is trained only on Tamil text. No multilingual base model, tokenizer, adapter or data.
- Latin-script brand names and digits inside Tamil text are allowed.
- No machine-translated or synthetic text.
- No corrupted text, no social media or Tanglish, no poorly documented datasets.
- The model will be released on Hugging Face for research, so sources with no licence or a
  non-commercial licence are left out.
- Data comes from Hugging Face datasets: first select good Tamil datasets, then filter and drop
  unwanted rows (English sentences, Tamil written in Latin letters, other Indian scripts).

## Plan

1. **Survey** Tamil datasets, on and off Hugging Face, and shortlist the good ones. Done: see
   `survey/strict_shortlist.md`.
2. **Download and filter** the shortlisted datasets; remove duplicates across sources. Done:
   95.3 million Tamil words in `data/final/` on Hopper (see Status, 25 Nov 2026).
3. **Train a Tamil-only tokenizer** on the filtered text. Done: trained at six vocabulary
   sizes; 32,000 is chosen, in `tokenizer/bpe_32000/` (see Status, 25 and 26 Nov 2026).
4. **Pre-train** the base model on Hopper. Done: eight runs; the 24-layer run H is chosen as
   the base model (see Status, 26 and 29 Nov 2026).
5. **Test** it: validation loss, context use, copying a text from the prompt. Done: test loss
   3.675 on the held-out test split (see Status, 29 Nov 2026).

## Status

- 23 Nov 2026: project started. A strict survey on and off Hugging Face found about
  120 million words that meet every rule with a licence from the authors or publisher
  (Wikipedia, proofread Wikisource, Thamizh Mann nationalised books, small news and ebook sets).
  The large sources (Sangraha verified, about 2.2 billion words; HPLT 3.0) carry a licence from
  the collector only. A third search found nothing substantial to add, and an audit found that
  about a third of Tamil Wikipedia is machine-translated or bot-generated; with that removed,
  the fully compliant group is about 95 to 100 million words. Which groups to use is not
  decided. Nothing has been downloaded yet.
- 23 Nov 2026: OCR pilot on 19 nationalised books from the Tamil Digital Library
  (`survey/tdl_ocr_pilot.md`). Books printed from about 1979 onward come out clean (96.4% of
  words exact on a proofread benchmark book); books printed before 1970 come out noisy. Whether
  to scale this up is not decided. Pilot PDFs and text are on the laptop only (`data/tdl_pilot/`).
- 24 Nov 2026: full OCR run on Hopper finished: 1,766 nationalised books read. After the
  confidence gate, cleaning and removal of pages already proofread on Wikisource, 27.6 million
  words remain at gate 84 and 20.1 million at gate 87. About one word in 20 to 30 is still
  wrong. Whether this meets the "no corrupted text" rule, and which gate to use, is not decided.
- 24 Nov 2026: second OCR run with a Tesseract model retrained on scanned Tamil books
  (`tam_v3.1`). Real letter mistakes fall from about 1 word in 15 to 1 in 44 on a 28-book
  benchmark. 40.5 million words after cleaning and duplicate removal; 33.1 million with a
  line-level confidence filter. Which version to use is not decided.
- 24 Nov 2026: decided to use the second run without the line filter (40.5 million words). A
  test on older print showed books of 1950 to 1978 read almost as well (about 1 wrong word in
  30), books before 1950 do not (about 1 in 14). The 1950 to 1978 books were then run: 1,036
  books read, 19.6 million words after cleaning and duplicate removal. OCR source total: about
  60 million words, before a text-level check against Wikisource and Thamizh Mann.
- 25 Nov 2026: PDFs deleted; raw OCR text and word confidences kept. The text was cleaned again
  from the saved OCR output: sentences now run on across page breaks, and pages that appear in
  more than one book are removed. Final OCR text: 54.2 million words in 2,651 books
  (`data/tdl_v31/c_final`, `data/tdl_1950_78/c_final`).
- 25 Nov 2026: raw files of sources 1 to 6 of `survey/final_list.md` downloaded to
  `data/raw/` on Hopper with `scripts/download_sources.py`: the Wikisource, Wikinews, Wikibooks
  and Wikiquote dumps (dated 1 to 2 Nov 2026, checksums verified), the Thamizh Mann folder
  (640 files), all 2,375 Kaniyam posts, and 484 FreeTamilEbooks EPUBs. The 414 ebooks with a
  non-commercial or no-derivatives licence were not downloaded; 136 of the 484 state no exact
  licence on their page and need a check inside the book. Nothing is cleaned or filtered yet.
- 25 Nov 2026: all sources cleaned and duplicates removed across sources
  (`scripts/build_corpus.slurm`, Hopper job 3910224, 1 h 42 min). Final corpus:
  **95.3 million Tamil words** in 10,906 documents (2.35 GB) in `data/final/` on Hopper, one
  folder per source, with `SUMMARY.tsv`, `dedup_stats.tsv` and `ocr_dup_pages.tsv`.

  | Source | Documents | Tamil words | Words in other scripts |
  |---|---|---|---|
  | OCR books, 1979 onward | 1,614 | 29,754,580 | 0.14% |
  | Wikisource | 1,888 | 26,968,120 | 0.72% |
  | Thamizh Mann | 549 | 18,900,192 | 0.29% |
  | OCR books, 1950 to 1978 | 956 | 14,939,626 | 0.13% |
  | FreeTamilEbooks | 296 | 3,704,381 | 0.66% |
  | Wikinews | 3,342 | 486,509 | 0.25% |
  | Kaniyam | 534 | 180,015 | 4.24% |
  | Wikibooks | 692 | 172,261 | 0.99% |
  | Wikiquote | 1,035 | 153,713 | 0.63% |
  | Total | 10,906 | 95,259,397 | 0.36% |

  Before duplicate removal the sources held 120.1 million words; 24.8 million (21%) were copies
  of text in another document. The largest overlaps: 5.2 million words of the 1979-onward OCR
  books are already on Wikisource (the Wikisource copy is kept), and FreeTamilEbooks loses
  almost half its words (7.1 to 3.7 million), nearly all to Wikisource. The two OCR sets fall
  from 60.0 to 44.7 million words. Of the 484 FreeTamilEbooks, 338 were kept by the cleaner
  before duplicate removal: 67 were dropped for a restricted licence found inside the book, 36
  for no licence stated, 24 as translations, 18 for damaged text and 1 for almost no Tamil text.
  Kaniyam has the most words in other scripts (4.24%) and should be looked at when the row
  filter is fixed.
- 25 Nov 2026: corpus split and tokenizer (`scripts/tokenizer.slurm`, Hopper job 3919375,
  20 minutes).
  - Split by whole document, fixed by a hash of the file path (`data/splits/` on Hopper):
    train 10,680 documents and 93.2 million words; validation 127 documents and 1.11 million
    words; test 99 documents and 0.97 million words. The test split is not used until the end.
  - Tokenizer: BPE over Unicode characters, trained only on the training split, with a
    SentencePiece-style byte fallback, so any text decodes back exactly and no token is half a
    Tamil letter. A byte-level BPE (the GPT-2 / Llama 3 kind) was tested first and rejected:
    about 150 of its tokens were pieces of a character. Words are cut with a pattern that keeps
    vowel signs and the pulli inside the word; the usual GPT-2 pattern would cut Tamil words at
    every vowel sign. Text is put in NFC form and zero-width characters are removed. 179
    characters have a token (the whole Tamil block, printable ASCII, the line break and 11
    common punctuation marks); they cover 99.998% of the training text. Token ids: 0 pad,
    1 begin of text, 2 end of text, 3 to 15 reserved, 16 to 271 bytes. The design is described
    at the top of `scripts/train_tokenizer.py`.
  - Six vocabulary sizes, compared on the validation split (`tokenizer/REPORT.tsv`; the same
    paragraphs cut by each size are in `tokenizer/samples.txt`). All six decode all 127
    validation documents back exactly.

    | Vocabulary | Tokens per Tamil word | Words that are one token | Tamil words in 1,024 tokens | Vocabulary seen in validation | Embedding table at width 768 (million parameters) |
    |---|---|---|---|---|---|
    | 8,000 | 1.99 | 38.5% | 453 | 97.0% | 6.1 |
    | 16,000 | 1.76 | 48.5% | 504 | 98.2% | 12.3 |
    | 24,000 | 1.65 | 54.2% | 534 | 98.4% | 18.4 |
    | 32,000 | 1.58 | 57.9% | 554 | 98.2% | 24.6 |
    | 48,000 | 1.50 | 62.8% | 581 | 96.8% | 36.9 |
    | 64,000 | 1.44 | 66.3% | 600 | 94.3% | 49.2 |

  - Chosen on 26 Nov 2026: 32,000 (`tokenizer/bpe_32000/`). The base model and the later
    instruction model both use it. Each extra 8,000 tokens shortens the text by 10.2%, 5.5%
    and 3.6% up to 32,000, then by 2.4% and 1.6%; above 32,000 more of the vocabulary goes
    unused in the validation text, and the embedding table doubles by 64,000 for 8% shorter
    text. This assumes a model of width 768 or more; for a much smaller model 24,000 would
    fit better. Ids 3 to 15 are reserved for the chat markers of the instruction model.
  - Noticed in the character count: the training text holds a little damaged text (stray
    Latin-1 letters and private-use codes, under 10 characters per million). It gets no tokens
    of its own and was not cleaned.
- 26 Nov 2026: pre-training started on Hopper.
  - Token files: `scripts/prepare_tokens.py` (job 3921501) wrote the three splits as token ids
    to `data/tokens/bpe_32000/`: 173,482,327 training tokens, 2,053,586 validation, 1,852,468
    test. Each document is stored as begin-of-text, its tokens, end-of-text; every document
    decodes back to the same text.
  - Training script: `scripts/pretrain.py`, run with `scripts/pretrain.slurm` on one A100. A
    Llama-style decoder (`LlamaForCausalLM`), 12 layers, width 768, 12 heads, MLP width 3072,
    the 32,000 vocabulary with one shared embedding table: 137.8 million parameters. Training
    windows are continuous text from the document stream, never shuffled sentences; one epoch
    reads every window once, with the cut shifted by a random amount each epoch. A run that is
    interrupted continues from its last checkpoint and gives the same result as an
    uninterrupted one (checked on a small model).
  - Every evaluation also runs the two context tests used on `bul_100m`: the loss on the same
    tokens with 1, 8, 32, 128 and 960 tokens of context, and the loss on a passage given
    straight after a copy of itself.
  - First comparison, on the validation split (65,536 tokens per step, AdamW, cosine schedule,
    about 124,000 tokens per second, 28.6 GB of GPU memory):

    | Run | Weight decay | Learning rate | Epochs | Context | Validation loss | Bits per character | Loss on a repeated passage | Hours |
    |---|---|---|---|---|---|---|---|---|
    | A `a_wd01_lr4e4_ep10` | 0.1 | 4e-4 | 10 | 1,024 | 4.166 (lowest 4.146 at epoch 7.9) | 1.226 | 3.04 | 4.2 |
    | B `b_wd08_lr1e3_ep16` | 0.8 | 1e-3 | 16 | 1,024 | 3.947 | 1.162 | 2.34 | 6.7 |
    | C `c_wd16_lr1e3_ep16` | 1.6 | 1e-3 | 16 | 1,024 | 4.065 | 1.196 | 2.48 | 6.7 |
    | D `d_wd08_lr1e3_ep16_ctx2048` | 0.8 | 1e-3 | 16 | 2,048 | 3.960 | 1.166 | 2.96 | 8.5 |

    Run B is the best. Run A over-fits after epoch 8. Weight decay 1.6 is too strong. The
    2,048 context gives no gain: run D is measured on windows twice as long and is still not
    below B, and it copies worse; the context stays 1,024. Run B was still improving at its last
    step. Between A and B three settings change together (weight decay, learning rate,
    epochs), so the gain is not assigned to one of them.
  - Context use of run B against `bul_100m` (its numbers are from the Bulgarian notes, on
    Bulgarian text): the loss falls by 0.31 from 8 to 128 tokens of context (`bul_100m`:
    0.09), and by 1.59 when the passage is a copy of the text just before it (`bul_100m`:
    0.07). Run B does not copy fully: its loss on the copy is 2.34, and full copying would be
    near zero.
  - Queued on 26 Nov: run B's settings for 24 epochs (E) and 32 epochs (F), and a 24-layer
    model of 251 million parameters with run B's settings (G).
  - The stronger weight decay, higher learning rate and longer training were taken from a
    literature search on training at 100 to 200 million tokens (arXiv 2509.14786 and others).
    The papers were not checked by hand; the comparison above is the check.
- 28 Nov 2026: data decided: the base model is trained on the strict corpus only (95.3 million
  words). Sangraha verified (about 2.2 billion words) is not used: 1 of 43 documents read in
  the survey looked machine-translated and there is no label to remove such pages, and its
  licence comes from the collector, not from the news sites the text was taken from. FineWeb-2,
  IndicCorp v2 and HPLT 2.0 stay rejected for the reasons in `survey/strict_shortlist.md`.
- 29 Nov 2026: pre-training finished; run H is the base model.
  - Four more runs, all with run B's settings (weight decay 0.8, learning rate 1e-3, context
    1,024). E and F train the 12-layer model longer. G and H use 24 layers (251.1 million
    parameters; 16 windows per forward pass and 4 passes per step, so a step is still 65,536
    tokens; about 66,000 tokens per second, 23.6 GB of GPU memory).

    | Run | Layers | Epochs | Validation loss | Perplexity | Bits per character | Training loss | Loss on a repeated passage | Hours |
    |---|---|---|---|---|---|---|---|---|
    | B `b_wd08_lr1e3_ep16` (from above) | 12 | 16 | 3.947 | 51.8 | 1.162 | 3.336 | 2.34 | 6.7 |
    | E `e_wd08_lr1e3_ep24` | 12 | 24 | 3.940 | 51.4 | 1.160 | 3.282 | 2.24 | 10.1 |
    | F `f_wd08_lr1e3_ep32` | 12 | 32 | 3.925 (lowest 3.923 at epoch 31.0) | 50.6 | 1.155 | 3.273 | 2.25 | 13.5 |
    | G `g_24L_wd08_lr1e3_ep16` | 24 | 16 | 3.795 | 44.5 | 1.117 | 3.040 | 1.79 | 12.5 |
    | H `h_24L_wd08_lr1e3_ep24` | 24 | 24 | 3.791 | 44.3 | 1.116 | 2.979 | 1.90 | 18.8 |

  - Depth gives the only large gain: 24 layers lower the validation loss by 0.15 at the same
    settings (B to G). Longer training gives little: 0.02 from 16 to 32 epochs with 12 layers,
    and 0.004 from 16 to 24 epochs with 24 layers, while the training loss keeps falling (the
    distance between training and validation loss grows from 0.75 in G to 0.81 in H). More
    epochs on this corpus are not worth their GPU time.
  - G and H are equal within the noise of the measurements. H has the lowest validation loss
    and is chosen as the base model: `models/h_24L_wd08_lr1e3_ep24/best` on Hopper (its best
    step is its last step, so `best` and `final` are the same model). The loss on a repeated
    passage moves by about 0.15 between evaluations of the same run, so the difference
    between G (1.79) and H (1.90) there is not a result.
  - The model still does not copy fully: the loss on a repeated passage is about 1.9, and
    full copying would be near zero. This matters for the instruction stage, where answers
    are to be taken from a supplied passage.
  - Final test: `scripts/test_model.py` (run with `scripts/test_model.slurm`) loads the saved
    model the way a user would, measures the validation split again to confirm it is the
    model measured during training, then measures the test split (1,852,468 tokens, never
    read until now) and writes text after test openings. It refuses to run twice on the same
    model.
  - Test result of run H (job 4050232, `runs/h_24L_wd08_lr1e3_ep24/test.json`). The
    validation loss measured again on the saved model is 3.7905, the same as during training.

    | Split | Documents | Tokens | Loss | Perplexity | Bits per character | 1 token of context | 8 | 32 | 128 | 960 | Passage after its own document | Passage after a copy of itself |
    |---|---|---|---|---|---|---|---|---|---|---|---|---|
    | Validation | 127 | 2,053,586 | 3.791 | 44.3 | 1.116 | 4.361 | 4.178 | 3.995 | 3.847 | 3.773 | 3.773 | 1.904 |
    | Test | 99 | 1,852,468 | 3.675 | 39.4 | 1.099 | 4.242 | 4.036 | 3.853 | 3.690 | 3.597 | 3.634 | 1.845 |

    The test loss is 0.12 below the validation loss. The two splits hold different documents
    (99 and 127), so this is a difference between the texts, not a gain; what it shows is
    that the model was not fitted to the validation split. The context and copy tests give
    the same picture on both splits: the loss falls by 0.64 from 1 to 960 tokens of context,
    and by 1.79 when the passage is a copy of the text before it.
  - Text after eight test openings (`runs/h_24L_wd08_lr1e3_ep24/test_samples.txt`), read by
    hand: the Tamil is grammatical and keeps the style of the opening (verse with glosses,
    a book's front matter and preface, news reports). The facts are invented (a news item
    about Sachin Tendulkar continues with a player from Colombia). Three of the eight samples
    fall into repeating one phrase, and a few words are malformed. This is what was expected
    from 95 million words: fluent Tamil, unreliable facts.
- 3 Dec 2026: goal of the instruction model decided. It should do two things, if possible:
  (1) answer from a passage given in the prompt, and (2) give a relevant answer to a question
  that comes with no passage. Having both is wanted but not required. The base model is
  uploaded to Hugging Face as a private repository, not a public one:
  `pgopalan/tamil-base-251m` (weights, config, tokenizer and `model_card.md` as its README).
  The corpus (`dataset_card.md`, `scripts/make_hf_dataset.py`) is built on the laptop in
  `data/hf_dataset/` and is not uploaded.
- 3 Dec 2026: instruction data, first part. Survey in `survey/instruction_data.md`. For
  questions without a passage the source is the Tamil part of the Aya human-annotated dataset
  (Apache 2.0). `scripts/aya_prepare.py` cleans it by rule (14,133 rows to 10,191); then every
  row was read and 1,576 were dropped, 1,189 of them because they read as machine-translated
  (`survey/exclusions/aya_flagged_rows.tsv`). 8,615 question and answer pairs are left
  (`data/instruct/aya/final.jsonl`). Template tasks built from the strict corpus are allowed
  for the passage part (the passage is real text, only the instruction line is fixed).
- 3 Dec 2026: instruction data, second part: passage tasks (`scripts/make_passage_tasks.py`,
  output in `data/instruct/passage/`, run on the laptop in under a minute).
  - Nine tasks whose answer is in the passage: copy the passage; its first or last sentence;
    its first or last three words; the sentence that holds a given word; the sentence after
    or before a given sentence; and, for Wikinews, the headline of a news item. Each task has
    two fixed Tamil instruction wordings.
  - Rows: 39,135 for training from 9,083 training documents, 1,840 for validation from 110
    validation documents, 1,831 for the test from 86 test documents (the split of the base
    model). Passages have 54 words at the median and up to about 200.
  - Only sentences that can be cut without doubt are used as answers (rules at the top of the
    script). Checked on all rows: every answer sentence occurs exactly once in its passage. A
    second run writes the same files.
  - The Tamil instruction wordings were written by Claude and read by the user, a Tamil
    speaker, on 3 Dec 2026: accepted as they are.
- **3 Dec 2026: instruction set put together.** `scripts/make_instruct_set.py` writes
  `data/instruct/set/`:

  | File | Rows | Questions without a passage (Aya) | Passage tasks |
  |---|---|---|---|
  | `train.jsonl` | 47,248 | 8,113 (514,000 answer words) | 39,135 (551,000 answer words) |
  | `val.jsonl` | 2,084 | 244 | 1,840 |
  | `test.jsonl` | 2,089 | 258 | 1,831 |
  | `test_indicqa.jsonl` | 1,164 | | IndicQA, test only |

  - Aya questions are split by a hash of the question (94/3/3), so no validation or test
    question is in training. Passage rows keep the document split of the base model.
  - Nothing is repeated or weighted: counted in answer words the two kinds are about equal.
  - IndicQA (`ai4bharat/IndicQA`, CC BY 4.0) is used as a test only. Its passages are Tamil
    Wikipedia text, so it is kept out of training.
- **3 Dec 2026: instruction model fine-tuned, five runs.** `scripts/finetune_instruct.py`
  (`finetune_instruct.slurm`), from base model H. All weights are trained, the loss is counted
  on the answer only, 3 epochs (1,434 steps), about 13 minutes per run on one A100. The prompt
  is `<|begin_of_text|><|user|>{instruction}\n\n{input}<|assistant|>{output}<|end_of_text|>`;
  the two markers are token ids 3 and 4, which the tokenizer had kept free. Only the peak
  learning rate differs between the runs. Validation rows, each run at its best checkpoint
  (lowest `val_loss`, the mean of the two losses):

  | Run | Learning rate | Best at epoch | val_loss | Aya loss | Passage loss | Passage tasks exact |
  |---|---|---|---|---|---|---|
  | `a_lr1e-5_ep3` | 1e-5 | 2 | 1.5615 | 3.062 | 0.061 | 86.0% |
  | `a_lr2e-5_ep3` | 2e-5 | 2 | 1.5205 | 2.991 | 0.050 | 89.0% |
  | `a_lr5e-5_ep3` | 5e-5 | 2 | 1.5187 | 2.984 | 0.053 | 87.9% |
  | `a_lr1e-4_ep3` | 1e-4 | 2 | 1.6031 | 3.144 | 0.063 | 85.0% |
  | `a_lr2e-4_ep3` | 2e-4 | 3 | 1.7865 | 3.496 | 0.077 | 84.6% |

  - "Passage tasks exact" is the mean over the eight tasks with one right answer, 60
    validation rows each, generated greedily.
  - 5e-5 and 2e-5 are equal within what 244 Aya validation rows can show; lower and higher
    rates are worse. In the four lower-rate runs the Aya loss rises again in the third epoch.
  - **Chosen: `a_lr5e-5_ep3`, checkpoint after 2 epochs** (lowest `val_loss`). At that
    checkpoint six tasks are 92 to 100% exact; "last three words" is 53% and "sentence that
    contains a given word" 77%. Headline word overlap (F1) is 0.25.
  - Answers to 12 validation questions without a passage were read by Claude
    (`runs_instruct/a_lr5e-5_ep3/samples.txt`): fluent Tamil, on the topic and in the form
    asked for (an essay with headings, one option of a multiple choice); of 8 questions with
    one right answer 1 was answered correctly; some answers repeat a phrase.
  - Settings, logs, evaluations and samples of every run are in `runs_instruct/<run>/`; the
    weights are on Hopper in `models_instruct/<run>/best/`.
- **3 Dec 2026: final test of the instruction model.** `scripts/test_instruct.py`
  (`test_instruct.slurm`), run once on `a_lr5e-5_ep3` (checkpoint after 2 epochs), on rows the
  model never saw. The test files were not opened before. All answers are generated greedily.
  Results and every generated answer are in `runs_instruct/a_lr5e-5_ep3/test/`.

  | Passage task (test documents) | Rows | Exactly right |
  |---|---|---|
  | Copy the passage | 200 | 94.5% |
  | First sentence | 200 | 99.0% |
  | Last sentence | 200 | 93.5% |
  | First three words | 100 | 96.0% |
  | Last three words | 100 | 51.0% |
  | Sentence that contains a given word | 500 | 91.6% |
  | Sentence after a given sentence | 250 | 94.4% |
  | Sentence before a given sentence | 250 | 86.8% |
  | Mean of the eight tasks | | 88.4% |
  | All 1,800 rows | 1,800 | 90.7% |

  - Headline for a news text (31 rows): word overlap (F1) 0.39. Loss per answer token on all
    1,831 passage rows: 0.041.
  - Questions without a passage (258 Aya rows): loss per answer token 3.12 (validation: 2.98).
    Of the 87 questions whose expected answer has at most 5 words, the generated answer
    contains the expected answer in 12 (13.8%). The count is loose in both directions: a right
    answer in other words is missed, and a multiple-choice answer that lists several options
    is counted. So the model knows few facts, as expected from 95 million words.
  - IndicQA (1,164 free questions about a Wikipedia passage, a task the model was not trained
    on): exact match 0%, word F1 0.03, the generated answer contains an expected answer in
    12.6%, and only 3.6% of the generated answers are a piece of the passage. Read by Claude,
    12 answers: the model does not pick the answer out of the passage; it writes a sentence or
    more on the topic of the question (median 15 words), often repeating the question.
  - What this means: goal 1 (answer from a passage) is reached for the fixed tasks the model
    was trained on, and not for a free question about a passage. Goal 2 (a relevant answer
    without a passage) is reached in form and topic, not in facts.
- **3 Dec 2026: IndicQA used for training (decided by the user).** The first model could not
  answer a free question about a passage, and IndicQA is the only human-written Tamil data of
  that kind that was found. This is an exception to the strict rule for the IndicQA passages
  only: they are Tamil Wikipedia text, where machine-translated articles cannot be ruled out.
  The questions and answers were written by annotators.
  - `make_instruct_set.py --indicqa-train --out set_qa` splits IndicQA by passage (hash of the
    passage text): 805 questions for training, 116 for validation, 243 for the test. No
    passage is in two parts. Everything else in `data/instruct/set_qa/` is the same as in the
    first set, which is kept.
- **4 Dec 2026: instruction model with IndicQA, five runs.** Same settings as the first chosen
  model (learning rate 5e-5, 3 epochs); the runs differ only in how many times each IndicQA
  training question is used per epoch (`--repeat-indicqa`). `val_loss` is now the mean of
  three losses (Aya, passage tasks, IndicQA). Validation rows, each run at its best
  checkpoint (after 2 epochs in every run):

  | Run | Repeats | val_loss | Aya loss | Passage loss | IndicQA loss | Passage tasks exact | IndicQA exact (116) | IndicQA F1 |
  |---|---|---|---|---|---|---|---|---|
  | `b_qa_rep1_lr5e-5_ep3` | 1 | 1.6294 | 2.972 | 0.052 | 1.864 | 89.0% | 7.8% | 0.09 |
  | `b_qa_rep4_lr5e-5_ep3` | 4 | 1.5291 | 2.986 | 0.053 | 1.548 | 89.2% | 11.2% | 0.17 |
  | `b_qa_rep10_lr5e-5_ep3` | 10 | 1.5074 | 3.039 | 0.060 | 1.424 | 89.6% | 18.1% | 0.22 |
  | `b_qa_rep20_lr5e-5_ep3` | 20 | 1.5980 | 3.105 | 0.073 | 1.616 | 84.8% | 17.2% | 0.24 |
  | `b_qa_rep40_lr5e-5_ep3` | 40 | 1.7771 | 3.303 | 0.103 | 1.926 | 81.3% | 13.8% | 0.20 |

  - **Chosen: `b_qa_rep10_lr5e-5_ep3`, checkpoint after 2 epochs** (lowest `val_loss`). More
    repeats do not help IndicQA and make the other two kinds worse. 116 validation questions
    are few, so differences of a few points between runs can be chance.
- **4 Dec 2026: final test of the instruction model with IndicQA.** `test_instruct.py` on
  `b_qa_rep10_lr5e-5_ep3`, run once; files in `runs_instruct/b_qa_rep10_lr5e-5_ep3/test/`.
  The first model (`a_lr5e-5_ep3`) is given for comparison.

  | Test | First model | Model with IndicQA |
  |---|---|---|
  | IndicQA, 243 test questions: exact match | 0.0% | 18.1% |
  | IndicQA: word F1 | 0.03 | 0.24 |
  | IndicQA: answer contains an expected answer | 10.3% | 21.0% |
  | IndicQA: answer is a piece of the passage | 3.3% | 71.6% |
  | Passage tasks, all 1,800 rows exact | 90.7% | 89.7% |
  | Passage tasks, mean of the eight tasks | 88.4% | 87.5% |
  | Headline word F1 (31 rows) | 0.39 | 0.32 |
  | Questions without a passage: loss per answer token | 3.12 | 3.18 |
  | Questions without a passage: short answer found (87 rows) | 13.8% | 9.2% |

  - The first model's IndicQA numbers here are counted again on the same 243 questions, from
    its answers to all 1,164.
  - What this means: with 805 training questions the model learned to take its answer out of
    the passage (72% of answers), and it picks the right piece for about one question in
    five. The other skills fell slightly. The 243 test questions were among the 1,164 that
    the first model was tested on and read from; no setting was chosen on them.
- **6 Dec 2026: search for more instruction data.** Web and Hugging Face were searched for
  Tamil data that fits the rules and could help the weak points. Nothing large exists.
  Possible, both to be checked by the user first: chaii (about 364 Tamil questions written by
  speakers about Wikipedia articles; licence must be read on Kaggle) and MILU (AI4Bharat,
  CC BY 4.0, gated; 6,372 Tamil exam questions, 1,524 of them marked as translated). Rejected:
  Tamil SQuAD, Extended chaii and `vazhi` (machine-translated); `videxpulse-tamil-wiki-qa-200k`
  and the Tamil agriculture advisory set (written by a model); IndicGenBench XQuAD-IN (human
  translation from English, card forbids training); `Srini99/TamilQA`, a TNPSC set and
  `AswiN037/tamil-question-answering-dataset` (no licence, unknown origin, or mixed with
  translated SQuAD). Not used so far.
- **6 Dec 2026: two fixes that need no new data (decided by the user).**
  - Repetition: `scripts/gen_settings.py` generated answers to the 244 Aya validation
    questions with `b_qa_rep10_lr5e-5_ep3` under six settings
    (`runs_instruct/b_qa_rep10_lr5e-5_ep3/gen_settings/`):

    | Setting | Answers that repeat a 4-word run | Short expected answer found (103) |
    |---|---|---|
    | no penalty | 62.3% | 15.5% |
    | repetition penalty 1.1 (used in the tests above) | 47.5% | 15.5% |
    | repetition penalty 1.2 | 25.4% | 16.5% |
    | repetition penalty 1.3 | 8.6% | 13.6% |
    | no repeated 4-token run | 4.1% | 8.7% |
    | penalty 1.1 and no repeated 4-token run | 2.5% | 11.7% |

    Recommended: repetition penalty 1.2. The stronger settings also stop the model from
    using the words of the question, and the answers drift (read by Claude on the same
    answers under 1.1, 1.2 and 1.3).
  - "Last three words" (51% exact; the wrong answers mostly have 2 or 4 words): the task had
    2,000 training rows, the fewest. `make_passage_tasks.py --extra last_words=6000` wrote
    6,000 more from training documents (`train_extra_last_words.jsonl`; the other files are
    unchanged, same md5), and `make_instruct_set.py --indicqa-train --passage-extra ...
    --out set_qa2` made `data/instruct/set_qa2/` (validation and test files identical to
    `set_qa`). The run `c_qa_rep10_lw8k_lr5e-5_ep3` on this set uses the settings of `b_qa_rep10_lr5e-5_ep3`.
- **6 Dec 2026: run with the extra "last three words" rows, and its final test.** Best
  checkpoint after 2 epochs (lowest `val_loss`). Validation: `val_loss` 1.5405 (run b:
  1.5074), "last three words" 83% of 60 rows (b: 50%), mean of the eight passage tasks 92.1%
  (b: 89.6%), IndicQA exact 12.9% of 116 (b: 18.1%; 15 against 21 questions). The final test
  (`runs_instruct/c_qa_rep10_lw8k_lr5e-5_ep3/test/`), run once, beside run b:

  | Test | Run b | Run c (extra rows) |
  |---|---|---|
  | Last three words (100 rows) | 52.0% | 80.0% |
  | Passage tasks, all 1,800 rows exact | 89.7% | 91.2% |
  | Passage tasks, mean of the eight tasks | 87.5% | 91.0% |
  | Headline word F1 (31 rows) | 0.32 | 0.33 |
  | IndicQA exact (243 questions) | 18.1% | 16.9% |
  | IndicQA word F1 | 0.24 | 0.25 |
  | IndicQA answer is a piece of the passage | 71.6% | 70.4% |
  | Questions without a passage: loss per answer token | 3.18 | 3.20 |
  | Questions without a passage: short answer found (87 rows) | 9.2% | 11.5% |

  - Run c is better on the task that was fixed and equal on the rest within what these row
    counts can show (IndicQA: 41 against 44 questions). Run b has the lower `val_loss`, so the
    choice of c is made on the task scores, with both test results in view; this is said here
    because it is not the rule used before.
  - **Chosen instruction model: `c_qa_rep10_lw8k_lr5e-5_ep3`** (Hopper:
    `models_instruct/c_qa_rep10_lw8k_lr5e-5_ep3/best/`). Its `generation_config.json` is set
    to greedy generation with repetition penalty 1.2 and at most 160 new tokens. The test
    numbers above were made with the test script's own settings (no penalty for the passage
    tasks and IndicQA, 1.1 for questions without a passage).
- **7 Dec 2026: more data for free questions about a passage (decided by the user: chaii,
  more template tasks, and government exam papers if they pass).**
  - Government exam papers: not used, they fail the licence rule. TNPSC (tnpsc.gov.in, web
    policy): "Contents of this website may not be reproduced partially or fully, without due
    permission". Directorate of Government Examinations (dge.tn.gov.in): all rights reserved.
    UPSC: reproduction only "after taking proper permission", and its papers are not in
    Tamil. With written permission from TNPSC its question papers and answer keys could be
    used later.
  - chaii: `scripts/chaii_prepare.py`. 368 Tamil rows; each holds a whole Wikipedia article,
    so the passage is cut around the answer (at most 250 words, median 229). 333 rows kept
    (21 passages with too much other script, 6 answers not Tamil, 6 repeats, 2 that overlap
    an IndicQA validation or test passage). Licence: Apache 2.0, any purpose, by the
    competition rules as given in a web search result; the rules page itself needs a login
    and was not read. Wikipedia passages: same exception as IndicQA.
  - Two new template tasks from the strict corpus, training rows only
    (`make_passage_tasks.py --extra`): `fill_blank` (a sentence of the passage with one to
    three words replaced by a line; 10,000 rows) and `word_after` (the word after two given
    words; 3,000 rows). The Tamil wordings were written by Claude and read by the user, a Tamil
    speaker, on 7 Dec 2026: accepted as they are.
  - `data/instruct/set_qa3/`: 67,386 training rows (8,113 Aya, 58,135 passage tasks, 805
    IndicQA and 333 chaii questions). Validation and test files are identical to `set_qa2`.
    One run with all three additions, `d_qa3_rep10_lr5e-5_ep3`, same settings as run c.
- **10 Dec 2026: instruction model uploaded to Hugging Face (asked by the user).** The chosen
  model `c_qa_rep10_lw8k_lr5e-5_ep3` (checkpoint `best/`, copied from Hopper, same md5) is the
  private repository `pgopalan/tamil-instruct-251m`: weights, config, generation settings,
  tokenizer with its chat template, and `model_card_instruct.md` as its README. The example in
  the card was run on the laptop copy before the upload. The laptop copy is in
  `models_instruct/`, which is not in git.
- **10 Dec 2026: run d (chaii, `fill_blank`, `word_after`), and its final test.** The run
  `d_qa3_rep10_lr5e-5_ep3` on `set_qa3` was trained on 8 Dec (2,844 steps, 21 minutes; an
  epoch has 77,628 rows because the 1,138 IndicQA and chaii questions are used 10 times) and
  tested once on 9 Dec. Files in `runs_instruct/d_qa3_rep10_lr5e-5_ep3/`. Best checkpoint
  after 2 epochs. Validation: `val_loss` 1.5217 (run c: 1.5405; run b: 1.5074), mean of the
  eight passage tasks 92.7% (c: 92.1%), IndicQA exact 20.7% of 116 (c: 12.9%; 24 against 15
  questions), Aya loss 3.116 (c: 3.063). The final test, beside run c:

  | Test | Run c | Run d |
  |---|---|---|
  | IndicQA exact (243 questions) | 16.9% | 20.6% |
  | IndicQA word F1 | 0.25 | 0.27 |
  | IndicQA answer contains an expected answer | 22.6% | 24.7% |
  | IndicQA answer is a piece of the passage | 70.4% | 81.1% |
  | Passage tasks, all 1,800 rows exact | 91.2% | 91.0% |
  | Passage tasks, mean of the eight tasks | 91.0% | 91.4% |
  | Last three words (100 rows) | 80.0% | 87.0% |
  | Headline word F1 (31 rows) | 0.33 | 0.35 |
  | Questions without a passage: loss per answer token | 3.20 | 3.24 |
  | Questions without a passage: short answer found (87 rows) | 11.5% | 10.3% |

  - IndicQA question by question: both runs right on 27, only d on 23, only c on 14. The
    gain of 9 questions is within what chance can give with 243 questions. Read by Claude,
    12 IndicQA answers and 12 answers without a passage: the behaviour is the same as run c
    (one or two words taken from the passage, often the wrong ones; without a passage fluent
    Tamil on the topic with invented facts and some repetition).
  - Run d is better than run c on `val_loss`, on the validation scores and on the test for
    free questions about a passage and "last three words", and equal on the rest. No task
    for the two new templates is in the validation or test files, so they are not measured.
  - **Chosen instruction model: `d_qa3_rep10_lr5e-5_ep3`, on one condition** (recommended by
    Claude, accepted by the user on 10 Dec 2026): the chaii licence must first be read by the
    user on the Kaggle rules page, which needs a login. Until then the Hugging Face
    repository keeps run c. If the licence is as stated (Apache 2.0, any purpose), the
    repository gets run d's weights and a new card; if not, run c stays and run d is dropped.
  - TNPSC papers stay out; no permission is asked for (same decision).
- **10 Dec 2026: run d put in the Hugging Face repository (decided by the user).** The
  repository is private, so nothing is given to others and the chaii licence need not be
  confirmed first. `pgopalan/tamil-instruct-251m` now holds `d_qa3_rep10_lr5e-5_ep3/best/`
  (same sha256 as the laptop copy, same md5 as Hopper) and the rewritten
  `model_card_instruct.md`; run c is in the repository's history.
  - **Still to do before any public release:** read the chaii licence on the Kaggle rules
    page (needs the user's login). The card says so. If the licence does not allow it, one
    more run without the 333 chaii questions (about 21 minutes and the test) replaces run d.
  - Generation settings: run d's `generation_config.json` is set as run c's (greedy,
    repetition penalty 1.2, at most 160 new tokens); the file as trained is kept on Hopper as
    `d_qa3_rep10_lr5e-5_ep3/generation_config.as_trained.json`. Penalty 1.2 was chosen on 6
    Dec for questions without a passage. Measured on the laptop on 10 Dec with run d, it
    lowers the answers that come from a passage: IndicQA test, 49 exact of 243 without
    penalty and 40 with 1.2; copy, 35 and 22 of the first 40 test rows; first sentence, 39
    and 34 of 40. (Without penalty the laptop gives the same answer as the Hopper test for
    236 of the 243 questions.) So the card tells the reader to pass `repetition_penalty=1.0`
    when the prompt has a passage; the stored default is left as decided on 6 Dec.
  - The card's example, run on the laptop copy with the stored penalty 1.2: first sentence of
    a two-sentence passage, right; "which is the capital of Tamil Nadu" from the same passage,
    wrong ("வங்காள விரிகுடா"; without penalty "வங்காள விரிகுடாவின் கரையில்"; run c answered
    "சென்னை"). One example; the test above is the measure.

## Not decided yet

- The data is no longer open: the strict corpus only, 95.3 million words (28 Nov 2026). With
  this much text the model writes fluent Tamil but its facts are unreliable.
- What the instruction model should do is no longer open: answer from a passage given in the
  prompt, and give a relevant answer when there is no passage; both if possible, not required
  (3 Dec 2026).
- Model size is no longer open: 24 layers, 251.1 million parameters, vocabulary 32,000,
  context 1,024 (run H, 29 Nov 2026).
- The instruction data is no longer open: Aya after every row was read, and passage tasks
  built from the strict corpus (3 Dec 2026).
- The exact row filter is no longer open: the cleaners keep a paragraph when at least 90% of
  its words are in Tamil script (`scripts/textutil.py`, `is_tamil`).
- Advisor agreement and Hopper compute for the pre-training run.

## Folders

| Folder | Content |
|---|---|
| `survey/` | `final_list.md` is the final list of sources; `exclusions/` holds the items to drop; `strict_shortlist.md` is the full survey result (`dataset_shortlist.md` is the earlier, looser list); `probe.py` samples a Hugging Face dataset and measures how much of it is Tamil script |
| `scripts/` | `aya_prepare.py`, `make_passage_tasks.py` and `make_instruct_set.py` build the instruction data; `finetune_instruct.py` trains the instruction model and `test_instruct.py` runs its final test; download, OCR, cleaning and duplicate-removal scripts (`build_corpus.slurm` rebuilds `data/final/`); `tokenizer.slurm` makes the split and trains and compares the tokenizers; `prepare_tokens.py` and `pretrain.py` (with their `.slurm` files) make the token files and pre-train the model; `test_model.py` runs the final test on the chosen model |
| `data/`, `models/` | downloaded text and model weights; kept on the laptop and Hopper only, not in git |
| `tokenizer/`, `logs/` | the six Tamil tokenizers (`bpe_<size>/`), their comparison and the character count; logs |
| `runs_instruct/` | per fine-tuning run of the instruction model: the same kind of files; the weights are on Hopper in `models_instruct/<run>/best/` |
| `runs/` | per pre-training run: settings (`run.json`), training log, evaluations (`eval.tsv`) and text samples; the weights are on Hopper in `models/<run>/` |
