# Urdu_model_new

The Urdu base model built with the new approach. Folder created 2026-12-25.

The approach and corpus conditions are in `../CLAUDE.md`.

## Locations

- Laptop: `~/Desktop/Research/CS 795/Praveen_model/Urdu_model_new/`
- GitHub: `Praveen_model/Urdu_model_new/` in `ponyta3/Nulliglot`
- Hopper home: `/home/pgopalan/Praveen_model/Urdu_model_new/`
- Hopper scratch: `/scratch/pgopalan/Praveen_model/Urdu_model_new/`

## History

- 2026-12-25: folder created in all four places. No data, tokenizer or model yet.
- 2026-12-25: FineWeb-2 `urd_Arab` downloaded (checksums verified) and filtered with the shared pipeline (`../scripts/`, described in `../README.md`). Train: 4,809,542 documents in the split, 0.07 of them drawn at random (336,737), 326,864 kept, 7,739 dropped as machine translated, 89.8% of the text kept, 161,149,253 words. Test (whole split): 47,636 of 49,136 documents kept, 23,257,763 words. Counts and examples of dropped text are in `stats/`. Token counting waits for access to the Gemma 3 tokenizer.
- 2026-12-25: tokenized with the Gemma 3 tokenizer. Training: exactly 100,000,000 tokens from 138,472 documents (67,934,307 words, 1.47 tokens per word). Held-out slice: 1,000,269 tokens from 1,329 documents. Test: 34,267,784 tokens from 47,636 documents. Details in `stats/tokens_meta.json`.
- 2027-01-01: the user approved training ("we can start Malayalam, Hindi and Urdu, just follow the tamil method and corpus"). Before submitting, checked: `pretrain.py` and `pretrain.slurm` on Hopper equal the laptop copies (SHA-256) and are unchanged since the Tamil run; the train, held-out and test token files on Hopper match the checksums recorded on 25 Dec; the training file holds exactly 100,000,000 tokens; no document is shared between train, held-out and test.
- 2027-01-01: trained with the Tamil command and settings (`sbatch --job-name=..._lr8e-4 scripts/pretrain.slurm Urdu_model_new lr8e-4 --lr 8e-4`, peak learning rate 8e-4, seed 1). Hopper job 5636172: COMPLETED, 12,207 steps, 0.622 hours on one A100 80 GB (`gpuq` partition; the Tamil run used `contrib-gpuq`, same GPU type, nothing else differs). Held-out slice (1,000,269 tokens, never trained on): loss 2.9495, perplexity 19.10. The last step was the best one. Model: `/scratch/pgopalan/Praveen_model/Urdu_model_new/models/lr8e-4/final` (184,562,176 parameters; a saved model for every 500 steps in `checkpoints/`). Small result files: `stats/lr_test/lr8e-4/` (the folder name is kept from Tamil so the shared scripts find it; only one rate was run here).
- 2027-01-01: measured on the whole filtered FineWeb-2 test split with `scripts/eval_test.py` (Hopper job 5668465, COMPLETED; nothing trained). Test split, 34,267,784 tokens from 47,636 documents: loss 2.9602, perplexity 19.30 per Gemma token, 1.339 bits per character, word perplexity 78. The same script reproduces the held-out loss of the training run (2.9495). Result file: `stats/test_eval.json`.
- 2027-01-01: the final model (`models/lr8e-4/final`, 738 MB) copied from Hopper scratch to Hopper home and to the laptop with `run.json`, `done.json`, `best.json` and `test_eval.json`; the weights match by SHA-256 in the three places (`1c407ff92d7c0838...`). `checkpoints/` (about 21 GB) is on Hopper scratch only. Weights and `tokenizer.json` stay out of git.
- 2027-01-01: three curves drawn with `scripts/plot_curves.py`: `stats/plots/urdu_training_loss.png`, `urdu_validation_loss.png`, `urdu_perplexity.png`.
- 2027-01-01: FLORES+ devtest checks with `scripts/eval_flores.py` on the laptop CPU, same method as Tamil (`openlanguagedata/flores_plus`, revision `678db6d4`, 1,012 sentences per language; the sentence files have the same checksums as in the Tamil check). Leak check: all 1,012 devtest FLORES+ sentences and 995 of the 997 dev sentences are identical (letters, marks and digits compared) to the FLORES-200 sentences that `filter_corpus.py` removed from the training text; two dev sentences were reworded in FLORES+, and dev is not used for scoring. Bits per character: this model on urd_Arab 1.732; Goldfish `urd_arab` models on the same sentences: 5mb 2.200, 10mb 2.094, 100mb 1.711, 1000mb 1.538; this model on other languages: tam_Taml 4.814, hin_Deva 5.075, mal_Mlym 6.341, eng_Latn 3.359. The model lies between the Goldfish 10mb and 100mb models, close to the 100mb one, and is far worse on every other language, so it learned Urdu specifically. Result files: `stats/flores/`.
- 2027-01-01: run `urdu_lr8e-4` added to `configs/train_manifest.json`. Not uploaded to Hugging Face; that needs a separate instruction from the user.
