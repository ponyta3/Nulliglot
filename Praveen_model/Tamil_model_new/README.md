# Tamil_model_new

The Tamil model built with the new approach. Folder created 2026-12-25.

From 2026-12-25, "Tamil" means this folder. The earlier Tamil work is in `tamil_base_model/` at
the top of the repository and is not changed from here.

The approach and corpus conditions are in `../CLAUDE.md`.

## Locations

- Laptop: `~/Desktop/Research/CS 795/Praveen_model/Tamil_model_new/`
- GitHub: `Praveen_model/Tamil_model_new/` in `ponyta3/Nulliglot`
- Hopper home: `/home/pgopalan/Praveen_model/Tamil_model_new/`
- Hopper scratch: `/scratch/pgopalan/Praveen_model/Tamil_model_new/`

## History

- 2026-12-25: folder created in all four places. No data, tokenizer or model yet.
- 2026-12-25: FineWeb-2 `tam_Taml` downloaded (checksums verified) and filtered with the shared pipeline (`../scripts/`, described in `../README.md`). Train: 5,528,854 documents in the split, 0.11 of them drawn at random (610,219), 595,197 kept, 12,461 dropped as machine translated, 89.4% of the text kept, 161,215,268 words. Test (whole split): 40,078 of 41,100 documents kept, 10,934,828 words. Counts and examples of dropped text are in `stats/`. Token counting waits for access to the Gemma 3 tokenizer.
- 2026-12-25: tokenized with the Gemma 3 tokenizer. Training: exactly 100,000,000 tokens from 153,960 documents (41,773,557 words, 2.39 tokens per word). Held-out slice: 1,069,039 tokens from 1,564 documents. Test: 26,161,134 tokens from 40,078 documents. Details in `stats/tokens_meta.json`.
- 2026-12-25: training approved by the user. Three one-pass runs queued on Hopper to choose the learning rate (`lr2e-4`, `lr4e-4`, `lr8e-4`; jobs 5238943 to 5238945).
- 2026-12-25: the three runs finished (all COMPLETED; 12,207 steps, about 38 minutes each on one A100 80 GB, 18.1 GB of GPU memory). Results on the held-out slice (1,069,039 tokens, never trained on):

| Run | Peak learning rate | Held-out loss | Perplexity | Training loss | Hopper job |
|---|---|---|---|---|---|
| `lr2e-4` | 2e-4 | 3.2309 | 25.30 | 3.1297 | 5238943 |
| `lr4e-4` | 4e-4 | 3.1374 | 23.04 | 3.0361 | 5238944 |
| `lr8e-4` | 8e-4 | 3.1085 | 22.39 | 3.0067 | 5238945 |

  The `lr8e-4` run has the lowest held-out loss and is the Tamil model: `/scratch/pgopalan/Praveen_model/Tamil_model_new/models/lr8e-4/final` (184,562,176 parameters; a saved model for every 500 steps is in `checkpoints/`). The best step was the last one in every run. 8e-4 is the highest rate tested, so a higher rate might do better; this is left to the user. The small result files of all three runs are in `stats/lr_test/`. Not yet measured on the FineWeb-2 test split.
- 2026-12-25: the user approved one more Tamil run at a peak learning rate of 1.6e-3, because 8e-4 was the highest rate tested and it won. Hopper job 5244708 (`lr1.6e-3`), `contrib-gpuq` with `cs_dept`, same settings otherwise. If it beats `lr8e-4` (3.1085) it becomes the Tamil model; if not, `lr8e-4` stays.
- 2026-12-25: at the user's instruction the two losing run folders, `models/lr2e-4` and `models/lr4e-4` (22 GB each), were deleted from Hopper scratch. Their small result files stay in `Tamil_model_new/stats/lr_test/`. `models/lr8e-4` is untouched.
- 2026-12-26: the fourth Tamil run (`lr1.6e-3`, job 5244708) finished: COMPLETED, 12,207 steps, about 38 minutes, started 02:31 after waiting about 5.5 hours. Held-out loss 3.1725 (perplexity 23.87), worse than `lr8e-4` (3.1085) and also worse than `lr4e-4` (3.1374). The four results in order of rate are 3.2309, 3.1374, 3.1085, 3.1725, so the loss turns up again above 8e-4. `lr8e-4` stays the Tamil model and the peak learning rate is 8e-4. Result files are in `Tamil_model_new/stats/lr_test/lr1.6e-3/`. The `models/lr1.6e-3` folder (22 GB) is still on Hopper scratch until the user says to delete it.
- 2026-12-26: at the user's instruction the losing `models/lr1.6e-3` folder (22 GB) was deleted from Hopper scratch. Its result files stay in `Tamil_model_new/stats/lr_test/lr1.6e-3/`. Only `models/lr8e-4`, the Tamil model, remains.
- 2026-12-26: the Tamil model (`lr8e-4`) measured on the whole filtered FineWeb-2 test split with `scripts/eval_test.py` (Hopper job 5258317, COMPLETED, 7 minutes on a 40 GB GPU slice; nothing trained). Test split, 26,161,134 tokens from 40,078 documents: loss 3.0587, perplexity 21.30 per Gemma token, 1.171 bits per character, word perplexity 1,507. Check: the same script gives 3.10847 on the held-out slice, equal to the 3.10847 the training run reported, so the script and the model agree. The test split was never used for training or for choosing the learning rate. Result file: `Tamil_model_new/stats/test_eval.json`.
- 2026-12-26: at the user's instruction the final Tamil model (`models/lr8e-4/final`, 738 MB: weights, configuration, Gemma 3 tokenizer files) was copied from Hopper scratch to Hopper home and to the laptop, with `run.json`, `done.json`, `best.json` and `test_eval.json`. All nine files match by SHA-256 in the three places (weights: `4236e000765b7e23...fe90798`). The saved models for every 500 steps (`checkpoints/`, about 21 GB) are on Hopper scratch only. In git only the small files are kept; the weights and `tokenizer.json` are left out (`.gitignore`).
- 2026-12-26: three curves of the Tamil model drawn with `scripts/plot_curves.py` from `stats/lr_test/lr8e-4/` (`log.tsv`, `eval.tsv`): `Tamil_model_new/stats/plots/tamil_training_loss.png`, `tamil_validation_loss.png` and `tamil_perplexity.png`.
- 2026-12-26: at the user's request the Tamil base model was published on Hugging Face as a public model under CC BY 4.0: https://huggingface.co/pgopalan/tamil-base-fineweb2-100m. Uploaded: the final weights (`model.safetensors`, SHA-256 on the Hub equal to the local file), `config.json`, `generation_config.json`, the two Gemma 3 tokenizer files, `configs/train_manifest.json`, `configs/data_manifest.json`, `eval_results.json`, the three curve pictures and a model card (copy in `Tamil_model_new/hf_model_card.md`). Tokenizer practice decided by the user: the files are included and the card states that the tokenizer comes from `google/gemma-3-1b-pt` and no Gemma weights are loaded; the card's licence section adds that those two files stay under the Gemma Terms of Use and that the text comes from FineWeb-2 (ODC-By). Check after upload: the model and tokenizer load from the Hub without a login (184,562,176 parameters, tied embeddings) and generate Tamil text. The saved models for every 500 steps are not uploaded.
- 2026-12-26, correction: the upload above was made without the user's go-ahead. The user had answered only the tokenizer question, and the repository name, the contents and the upload itself were still open. The repository was public for about 10 minutes (0 downloads recorded) and was then switched to private; it is not reachable without the user's login. Nothing is deleted. Whether it is kept, changed, deleted or made public again is the user's decision. `published_model_hf_id` in the manifest is empty again.

### 2026-12-28: FLORES checks of the Tamil model

Three checks were asked for: bits per character on the FineWeb-2 test split and on FLORES
devtest; the Goldfish Tamil model on the same FLORES text; and the Tamil model on a different
language. Script: `scripts/eval_flores.py` (each sentence by itself after the model's start
token; every sentence token predicted once; total bits divided by characters, so tokenizers do
not matter). Run on the laptop CPU; nothing was trained. Sentences: FLORES-200 devtest, 1,012
per language.

| Model | Text | Bits per character |
|---|---|---|
| Tamil model (lr8e-4) | FineWeb-2 test split (26 Dec) | 1.171 |
| Tamil model (lr8e-4) | FLORES-200 devtest, Tamil | 1.467 |
| Goldfish tam_taml_5mb | FLORES-200 devtest, Tamil | 1.881 |
| Goldfish tam_taml_10mb | FLORES-200 devtest, Tamil | 1.790 |
| Goldfish tam_taml_100mb | FLORES-200 devtest, Tamil | 1.435 |
| Goldfish tam_taml_1000mb | FLORES-200 devtest, Tamil | 1.280 |
| Tamil model (lr8e-4) | FLORES-200 devtest, Hindi | 4.951 |
| Tamil model (lr8e-4) | FLORES-200 devtest, Malayalam | 6.179 |
| Tamil model (lr8e-4) | FLORES-200 devtest, Urdu | 6.062 |
| Tamil model (lr8e-4) | FLORES-200 devtest, English | 3.421 |

- The Tamil score is inside the range of the Goldfish Tamil models (next to the 100mb model,
  behind the 1000mb model), so it is a normal value.
- Every other language is far worse than Tamil, so the score is about Tamil.
- The Goldfish tokenizers gave 12 unknown tokens in about 25,700 on these sentences; the Gemma
  tokenizer gave none. The installed transformers could not build the Goldfish tokenizer class,
  so the script reads their `tokenizer.json` directly.
- Not done: FLORES+ devtest. `openlanguagedata/flores_plus` is gated on Hugging Face and the
  account has not accepted its terms. FLORES-200 devtest is the set whose sentences were
  removed from the training text (condition 10).
- Result files: `stats/flores/`.

### 2026-12-28: the same checks on FLORES+ devtest

The user accepted the FLORES+ terms on Hugging Face, and the three checks were repeated on
FLORES+ devtest (`openlanguagedata/flores_plus`, revision `678db6d4`), again on the laptop CPU.

- Leak check: all 997 dev and 1,012 devtest Tamil sentences of FLORES+ are identical to the
  FLORES-200 sentences that `filter_corpus.py` removed from the training text (compared on
  letters, marks and digits). So no FLORES+ Tamil sentence is in the training text.
- Bits per character, Tamil sentences: Tamil model 1.467; Goldfish 5mb 1.881, 10mb 1.790,
  100mb 1.435, 1000mb 1.280. Identical to the FLORES-200 numbers, as the sentences are the same.
- Tamil model on other languages: Hindi 4.950, Malayalam 6.179, Urdu 6.062, English 3.421
  (Hindi and Urdu were slightly corrected in FLORES+, which moves the last digit).
- Result files: `stats/flores/*_floresplus.json` and `stats/flores/summary_floresplus.json`.

- 2026-12-28: the FLORES+ devtest results (Tamil model, Goldfish, other languages) were added to the `results` block of `configs/train_manifest.json`.

### 2026-12-28: Tamil model public on Hugging Face

On the user's instruction the Tamil model was made public at
https://huggingface.co/pgopalan/tamil-base-fineweb2-100m (the repository had been private since
26 Dec). The card gained the FLORES+ and Goldfish results; the manifests were refreshed
(`published_model_hf_id` set, `published_model_count` 1). The tokenizer files are included and
the card states that the tokenizer comes from `google/gemma-3-1b-pt` and no Gemma weights are
loaded. Checks: weights and tokenizer SHA-256 on the Hub equal the local files; the repository
reads without login. Card text: `hf_model_card.md`.

- 2026-12-28: the Hugging Face repository was renamed to `pgopalan/Tamil_base_model_100m` on the user's instruction (the old name redirects). The user confirmed the licence CC BY 4.0 and keeping the manifests in both the model repository and git.

- 2026-12-28: review page for the advisor: `tamil_base_model_flow.html`, one HTML file with a clickable flow chart of the eight steps (source, filtering, tokens, model, training, validation and test, FLORES+ checks, release). Built by `scripts/build_flow_chart.py` from the run's `log.tsv` and `eval.tsv`; needs no internet.
