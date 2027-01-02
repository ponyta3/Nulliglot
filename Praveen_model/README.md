# Praveen_model

A new model built with a new approach. Folder created 2026-12-25.

The approach (data source, tokenizer, token budget, filters) is written in `CLAUDE.md` in this folder.
Language folders: `Tamil_model_new/`, `Malayalam_model_new/`, `Hindi_model_new/`, `Urdu_model_new/`.

## Locations

- Laptop: `~/Desktop/Research/CS 795/Praveen_model/`
- GitHub: `Praveen_model/` in `ponyta3/Nulliglot`
- Hopper home: `/home/pgopalan/Praveen_model/`
- Hopper scratch: `/scratch/pgopalan/Praveen_model/`

## Data pipeline (built 2026-12-25)

All four languages run the same code in `scripts/`; only the row of `scripts/languages.tsv` differs.

1. `download_fineweb2.slurm`: FineWeb-2 train and test files of `tam_Taml`, `mal_Mlym`, `hin_Deva` and `urd_Arab` (55 GB, 18 files). Every file matches the SHA-256 that Hugging Face publishes (`<language>/stats/fineweb2_sha256.txt`).
2. `setup_tools.slurm`: Python environment, fastText `lid.176.bin`, FLORES-200, and the Gemma 3 tokenizer (see "Blocked" below).
3. `explore_sources.py`, `site_keys.py`, `build_mt_domains.py`: survey of the sites, used to build the machine-translation list.
4. `filter_corpus.py`: the filter. Steps, in order:
   1. Machine translation, whole document: dropped when its site is in `mt_domains.txt` or its text matches `mt_markers.txt`.
   2. Script check, per paragraph: kept when at least 90% of its words are written only in the language's script (digits and punctuation are not counted).
   3. English words, per paragraph: one or two Latin-letter words are allowed (brand names); more than two and the paragraph is dropped.
   4. Language ID, per paragraph: fastText `lid.176` with the thresholds of `run_mixed_language_audit.py` (30 characters, 12 letters, confidence 0.5). A paragraph is kept only when every judged piece of it is the target language. Paragraphs too short to judge are kept only inside a document that is mostly the target language.
   5. FLORES-200: sentences matching `dev` or `devtest` are removed (letters and digits compared, spacing and punctuation ignored).

### Decisions made while building it (mine, under the conditions)

- **Random sample.** Every document gets a number from a hash of seed 1 and its id. Only documents below a set share are filtered, and the kept ones are later taken in order of that number until the token budget is full. This is a uniform random sample of the filtered train split, without filtering all 35.8M documents. The shares were set so that each language has over 160M kept words, more than enough for 100M Gemma tokens plus the held-out slice.
- **Machine-translated sites, rule A.** A site with 20 or more documents in at least 3 of the 4 languages is taken as automatically translated, unless it is in `mt_allow.txt` (121 publishers that write or hand-translate each language: Indian news groups, broadcasters, governments, Wikimedia, religious publishers). 658 sites are listed; most are Spanish, Portuguese or German sites machine-translated into every language.
- **Machine-translated sites, rule B.** 12 sites whose own pages say they are machine translated (`mt_evidence_hosts.txt`).
- **Markers.** Only statements that the page itself is machine translated are used. A plain mention of "Google Translate" is not, because pages that only talk about the tool use it.
- **Unsure language.** A paragraph the language-ID model labels with low confidence is dropped, not kept.

### Known limits

- A machine-translated site that exists in only one or two of the four languages is not caught by rule A.
- A genuine multi-language site that I did not recognise is dropped by rule A. The loss is small.
- fastText labels some short Urdu headlines as Persian or Arabic; about 2% of Urdu paragraphs and 0.3% of Urdu documents are lost this way. Hindi loses about 0.2% of paragraphs. Tamil and Malayalam lose almost nothing.
- No FLORES sentence was found in any train draw or test split. The removal code was tested on real FLORES sentences with changed spacing and punctuation and removes them.

### Result of the filter (2026-12-25)

| Language | Train documents in FineWeb-2 | Share drawn | Drawn | Kept | Machine-translated sites | Text kept | Words kept (train draw) | Words kept (whole test split) |
|---|---|---|---|---|---|---|---|---|
| Tamil | 5,528,854 | 0.11 | 610,219 | 595,197 | 12,461 | 89.4% | 161,215,268 | 10,934,828 |
| Malayalam | 3,322,526 | 0.2 | 663,227 | 652,954 | 8,274 | 91.6% | 162,582,618 | 8,475,426 |
| Hindi | 22,095,985 | 0.02 | 441,726 | 430,784 | 3,308 | 84.6% | 174,097,673 | 21,891,303 |
| Urdu | 4,809,542 | 0.07 | 336,737 | 326,864 | 7,739 | 89.8% | 161,149,253 | 23,257,763 |

Filtered text is on Hopper only: `/scratch/pgopalan/Praveen_model/<language>/data/filtered/{train,test}/` (3.5 GB in total). Counts and examples of dropped text are in `<language>/stats/` in all places.

### Tokens (2026-12-25)

`prepare_tokens.py` tokenizes with the Gemma 3 tokenizer (`google/gemma-3-1b-pt`, files only; the licence was accepted on the Hugging Face account on 2026-12-25). Each document is stored as `<bos>`, its tokens, `<eos>`. Documents are taken in the random order: first the held-out slice (about 1M tokens, whole documents, never trained on), then exactly 100,000,000 training tokens (the last document is cut short). The whole filtered test split is tokenized for the final evaluation. No document is shared between the three sets.

| Language | Training tokens | Training documents | Training words | Tokens per word | Held-out tokens | Test tokens |
|---|---|---|---|---|---|---|
| Tamil | 100,000,000 | 153,960 | 41,773,557 | 2.39 | 1,069,039 | 26,161,134 |
| Malayalam | 100,000,000 | 118,281 | 29,501,050 | 3.39 | 1,000,620 | 28,691,763 |
| Hindi | 100,000,000 | 184,371 | 74,678,826 | 1.34 | 1,000,295 | 29,310,624 |
| Urdu | 100,000,000 | 138,472 | 67,934,307 | 1.47 | 1,000,269 | 34,267,784 |

The same 100M tokens hold very different amounts of text: about 75M words of Hindi but only about 30M words of Malayalam, because the Gemma tokenizer splits Malayalam and Tamil words into more pieces.

Token files are on Hopper only: `/scratch/pgopalan/Praveen_model/<language>/data/tokens/gemma-3-1b-pt/`. `meta.json` (counts and checksums) is copied to `<language>/stats/tokens_meta.json`.

## History

- 2026-12-25: folder created in all four places. No data, tokenizer or model yet.
- 2026-12-25: `Tamil_model_new/` added. From now on "Tamil" means that folder.
- 2026-12-25: `CLAUDE.md` added with the corpus conditions for the new approach (the user's text).
- 2026-12-25: `Malayalam_model_new/`, `Hindi_model_new/` and `Urdu_model_new/` added.
- 2026-12-25: decided by the user: `CLAUDE.md` in this folder is the only rulebook for work inside `Praveen_model/` (the 14 conditions in the top-level file apply to the older folders only); condition 12 means machine-translated text and English words are filtered out, brand names and numbers are allowed, and the filter is the same for every language.
- 2026-12-25: decided by the user: machine-translated text is removed at document level (known machine-translated sites, or a clear marker such as "translated by Google" in the page); no sentence-level machine-translation detection. Wrong language, wrong script and English words are removed at paragraph level; FLORES matches at sentence level. Same rules for every language.
- 2026-12-25: architecture approved by the user and written into `CLAUDE.md` (12 layers, hidden 512, 8 heads, MLP 2048, context 512). Training values proposed but not yet approved.
- 2026-12-25: language-ID tool settled: fastText `lid.176`, the method of `run_mixed_language_audit.py`. An unchanged copy of that script is in `external/mixed_language_audit/` (laptop and Hopper only; its source repository has no licence, so it is kept out of git). Our own filter in `scripts/` re-implements the method. By the user's instruction the script is referred to by file name only; the author's name was removed from condition 10 in `CLAUDE.md`.
- 2026-12-25: the user said there is no licence issue with `run_mixed_language_audit.py` and it can go on GitHub; `external/mixed_language_audit/` is now in git too (this replaces the earlier note that it is kept out of git).
- 2026-12-25: decided by the user: brand-name rule: a paragraph with one or two Latin-letter words is kept (treated as brand names); with more than two it is dropped. Same for every language.
- 2026-12-25: decided by the user: sentences matching FLORES-200 `dev` or `devtest` are removed from the training text (condition 10 requires the test part; `dev` is added for safety).
- 2026-12-25: FineWeb-2 downloaded and verified; filter built, tested on a 1% pilot and run on a random draw of each train split and on the whole test splits (see "Data pipeline").
- 2026-12-25: Gemma 3 licence accepted by the user; tokenizer downloaded; exactly 100,000,000 training tokens cut for each language, plus the held-out slice and the test tokens (see "Tokens").
- 2026-12-25: the user approved the training values and three Tamil runs to choose the learning rate ("yes start the three tamil runs"); the other languages wait for the user's decision after Tamil. `scripts/pretrain.py` is a copy of the earlier project's training script changed to the new set-up (Gemma vocabulary, approved architecture, one pass, a model saved every 500 steps). Jobs on Hopper: 5238942 (20-step test), 5238943 to 5238945 (`lr2e-4`, `lr4e-4`, `lr8e-4`), on A100 80 GB cards. Hopper now refuses a plain `gpu:1` request, so the GPU type is named.
- 2026-12-25: `pretrain.py` checked end to end on a CPU node with a tiny slice of the Tamil tokens (job 5239005, `scripts/pretrain_cpu_test.slurm`): 184,562,176 parameters, first loss 12.57 (ln 262144 = 12.48), loss falls, a stopped run continues, the saved model loads with AutoModelForCausalLM with tied embeddings. The 20-step GPU test job 5238942 was cancelled as no longer needed; the three Tamil runs wait in the GPU queue on their own.
- 2026-12-25: with the user's approval the three Tamil runs (jobs 5238943 to 5238945) were moved from `gpuq` to the `contrib-gpuq` partition with the `cs_dept` quality of service (`scontrol update`), because the estimated start there was about two weeks earlier. Jobs on that partition can be requeued; a requeued run continues from its last checkpoint.
- 2026-12-25: the three Tamil runs finished (all COMPLETED, 12,207 steps each, about 38 minutes each on one A100 80 GB, 18.1 GB of GPU memory, about 63,000 tokens per second). Held-out loss on the 1,069,039-token slice: `lr2e-4` 3.2309, `lr4e-4` 3.1374, `lr8e-4` 3.1085. The lowest is `lr8e-4`, so that run is the Tamil model (`/scratch/pgopalan/Praveen_model/Tamil_model_new/models/lr8e-4/final`). In every run the last step was the best one. 8e-4 is the highest rate tested, so a higher rate might be better still; this is left to the user. Small result files of the three runs are in `Tamil_model_new/stats/lr_test/`. The other two runs are kept on Hopper scratch until the user says to delete them. Malayalam, Hindi and Urdu are not started.
- 2026-12-25: the user approved one more Tamil run at a peak learning rate of 1.6e-3, because 8e-4 was the highest rate tested and it won. Hopper job 5244708 (`lr1.6e-3`), `contrib-gpuq` with `cs_dept`, same settings otherwise. If it beats `lr8e-4` (3.1085) it becomes the Tamil model; if not, `lr8e-4` stays.
- 2026-12-25: at the user's instruction the two losing run folders, `models/lr2e-4` and `models/lr4e-4` (22 GB each), were deleted from Hopper scratch. Their small result files stay in `Tamil_model_new/stats/lr_test/`. `models/lr8e-4` is untouched.
- 2026-12-26: the fourth Tamil run (`lr1.6e-3`, job 5244708) finished: COMPLETED, 12,207 steps, about 38 minutes, started 02:31 after waiting about 5.5 hours. Held-out loss 3.1725 (perplexity 23.87), worse than `lr8e-4` (3.1085) and also worse than `lr4e-4` (3.1374). The four results in order of rate are 3.2309, 3.1374, 3.1085, 3.1725, so the loss turns up again above 8e-4. `lr8e-4` stays the Tamil model and the peak learning rate is 8e-4. Result files are in `Tamil_model_new/stats/lr_test/lr1.6e-3/`. The `models/lr1.6e-3` folder (22 GB) is still on Hopper scratch until the user says to delete it.
- 2026-12-26: at the user's instruction the losing `models/lr1.6e-3` folder (22 GB) was deleted from Hopper scratch. Its result files stay in `Tamil_model_new/stats/lr_test/lr1.6e-3/`. Only `models/lr8e-4`, the Tamil model, remains.
- 2026-12-26: the Tamil model (`lr8e-4`) measured on the whole filtered FineWeb-2 test split with `scripts/eval_test.py` (Hopper job 5258317, COMPLETED, 7 minutes on a 40 GB GPU slice; nothing trained). Test split, 26,161,134 tokens from 40,078 documents: loss 3.0587, perplexity 21.30 per Gemma token, 1.171 bits per character, word perplexity 1,507. Check: the same script gives 3.10847 on the held-out slice, equal to the 3.10847 the training run reported, so the script and the model agree. The test split was never used for training or for choosing the learning rate. Result file: `Tamil_model_new/stats/test_eval.json`.
- 2026-12-26: at the user's instruction the final Tamil model (`models/lr8e-4/final`, 738 MB: weights, configuration, Gemma 3 tokenizer files) was copied from Hopper scratch to Hopper home and to the laptop, with `run.json`, `done.json`, `best.json` and `test_eval.json`. All nine files match by SHA-256 in the three places (weights: `4236e000765b7e23...fe90798`). The saved models for every 500 steps (`checkpoints/`, about 21 GB) are on Hopper scratch only. In git only the small files are kept; the weights and `tokenizer.json` are left out (`.gitignore`).
- 2026-12-26: three curves of the Tamil model drawn with `scripts/plot_curves.py` from `stats/lr_test/lr8e-4/` (`log.tsv`, `eval.tsv`): `Tamil_model_new/stats/plots/tamil_training_loss.png`, `tamil_validation_loss.png` and `tamil_perplexity.png`.
- 2026-12-26: manifests added at the user's request, in the same layout as `configs/train_manifest.json` and `configs/data_manifest.json` of the code repository that `run_mixed_language_audit.py` comes from. `configs/train_manifest.json`: shared architecture and training values, then one entry per trained model (Tamil is the first). `configs/data_manifest.json`: the FineWeb-2 source, token files and checksums of the four languages, the tokenizer, the filter and the evaluation sets. Field names and order match the reference; two of its fields are left out because they belong to its training framework (`nanotron_model_preset`, `parallelism`), and each run has one added block, `results`, kept at the user's request. `published_model_hf_id` was filled in when the model was published.
- 2026-12-26: at the user's request the Tamil base model was published on Hugging Face as a public model under CC BY 4.0: https://huggingface.co/pgopalan/tamil-base-fineweb2-100m. Uploaded: the final weights (`model.safetensors`, SHA-256 on the Hub equal to the local file), `config.json`, `generation_config.json`, the two Gemma 3 tokenizer files, `configs/train_manifest.json`, `configs/data_manifest.json`, `eval_results.json`, the three curve pictures and a model card (copy in `Tamil_model_new/hf_model_card.md`). Tokenizer practice decided by the user: the files are included and the card states that the tokenizer comes from `google/gemma-3-1b-pt` and no Gemma weights are loaded; the card's licence section adds that those two files stay under the Gemma Terms of Use and that the text comes from FineWeb-2 (ODC-By). Check after upload: the model and tokenizer load from the Hub without a login (184,562,176 parameters, tied embeddings) and generate Tamil text. The saved models for every 500 steps are not uploaded.
- 2026-12-26, correction: the upload above was made without the user's go-ahead. The user had answered only the tokenizer question, and the repository name, the contents and the upload itself were still open. The repository was public for about 10 minutes (0 downloads recorded) and was then switched to private; it is not reachable without the user's login. Nothing is deleted. Whether it is kept, changed, deleted or made public again is the user's decision. `published_model_hf_id` in the manifest is empty again.
- 2027-01-01: the user approved Malayalam, Hindi and Urdu ("just follow the tamil method and corpus"). Each was trained with the Tamil command at 8e-4 (jobs 5636169, 5636170, 5636172; all COMPLETED, 12,207 steps), measured on its whole filtered test split (jobs 5668463, 5668464, 5668465), copied to Hopper home and the laptop (checksums equal), and checked on FLORES+ devtest against the Goldfish models of the same language. Test loss / perplexity / bits per character: Malayalam 2.4705 / 11.83 / 1.219; Hindi 3.3844 / 29.50 / 1.293; Urdu 2.9602 / 19.30 / 1.339. FLORES+ bits per character (ours; Goldfish 10mb, 100mb): Malayalam 1.620 (1.896, 1.524); Hindi 1.652 (1.994, 1.580); Urdu 1.732 (2.094, 1.711). The jobs ran on `gpuq` (the Tamil runs on `contrib-gpuq`), same A100 80 GB card type. Details in each language's README. `configs/train_manifest.json` now has four runs. None of the three is on Hugging Face.
- 2027-01-02: dashboard of the four models at the user's request: `base_models_dashboard.html`, one HTML file that needs no internet. A switch at the top shows one model (Tamil, Malayalam, Hindi, Urdu) or all four side by side; the flow chart of the eight steps (source, filtering, tokens, model, training, validation and test, FLORES+ checks, release) chooses the step, and in the all-four view every step is a comparison table, with the four training curves drawn together. Built by `scripts/build_dashboard.py`, which reads every number from the result files of the four language folders and `configs/train_manifest.json`; rerun it after any result changes. The single-model Tamil page (`Tamil_model_new/tamil_base_model_flow.html`) is unchanged. Not sent to anyone and not published; the user sends it.
- 2027-01-02: decided by the user: Hugging Face repository names follow language name + `_base_model_100m` (the user's example: `hindi_base_model_100m`), so Malayalam, Hindi and Urdu will be `malayalam_base_model_100m`, `hindi_base_model_100m`, `urdu_base_model_100m` under `pgopalan/`. The Tamil repository already exists as `pgopalan/Tamil_base_model_100m` (capital T). Open: whether the new names start with a capital letter like Tamil or are lower case like the example. The user said not to upload now; nothing is uploaded until a separate instruction.
- 2027-01-02: decided by the user: the new Hugging Face names are capitalised to match Tamil: `pgopalan/Malayalam_base_model_100m`, `pgopalan/Hindi_base_model_100m`, `pgopalan/Urdu_base_model_100m`. This closes the open point of the entry above. Still no upload until a separate instruction.
- 2027-01-02: at the user's request the release step of `base_models_dashboard.html` now shows the Hugging Face name of every model (`Tamil_base_model_100m`, `Malayalam_base_model_100m`, `Hindi_base_model_100m`, `Urdu_base_model_100m`, account `pgopalan`) and its status: Tamil public with a link, the other three "Not uploaded yet". Nothing was uploaded.
- 2027-01-02: bits per sentence added at the user's request for all four models: total bits of all sentences / 1,012 sentences of FLORES+ devtest. Nothing was measured again; `scripts/add_bits_per_sentence.py` derives it exactly from the stored result (`bits_per_char` x `chars` / `sentences`) and writes `bits_per_sentence` into every `stats/flores/*_floresplus.json`, each `summary_floresplus.json` and the manifest; `scripts/eval_flores.py` writes the field itself from now on. Own language (ours; Goldfish 100mb): Tamil 223.4 (218.6), Malayalam 239.0 (224.9), Hindi 213.9 (204.6), Urdu 222.4 (219.6). On the other languages every model needs 438 to 948 bits per sentence. It is not computed for the FineWeb-2 test split, which is stored as documents, not sentences. The dashboard shows it in the key numbers and in step 7.
