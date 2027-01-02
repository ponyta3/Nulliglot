# Malayalam_model_new

The Malayalam base model built with the new approach. Folder created 2026-12-25.

The approach and corpus conditions are in `../CLAUDE.md`.

## Locations

- Laptop: `~/Desktop/Research/CS 795/Praveen_model/Malayalam_model_new/`
- GitHub: `Praveen_model/Malayalam_model_new/` in `ponyta3/Nulliglot`
- Hopper home: `/home/pgopalan/Praveen_model/Malayalam_model_new/`
- Hopper scratch: `/scratch/pgopalan/Praveen_model/Malayalam_model_new/`

## History

- 2026-12-25: folder created in all four places. No data, tokenizer or model yet.
- 2026-12-25: FineWeb-2 `mal_Mlym` downloaded (checksums verified) and filtered with the shared pipeline (`../scripts/`, described in `../README.md`). Train: 3,322,526 documents in the split, 0.2 of them drawn at random (663,227), 652,954 kept, 8,274 dropped as machine translated, 91.6% of the text kept, 162,582,618 words. Test (whole split): 34,054 of 34,542 documents kept, 8,475,426 words. Counts and examples of dropped text are in `stats/`. Token counting waits for access to the Gemma 3 tokenizer.
- 2026-12-25: tokenized with the Gemma 3 tokenizer. Training: exactly 100,000,000 tokens from 118,281 documents (29,501,050 words, 3.39 tokens per word). Held-out slice: 1,000,620 tokens from 1,194 documents. Test: 28,691,763 tokens from 34,054 documents. Details in `stats/tokens_meta.json`.
- 2027-01-01: the user approved training ("we can start Malayalam, Hindi and Urdu, just follow the tamil method and corpus"). Before submitting, checked: `pretrain.py` and `pretrain.slurm` on Hopper equal the laptop copies (SHA-256) and are unchanged since the Tamil run; the train, held-out and test token files on Hopper match the checksums recorded on 25 Dec; the training file holds exactly 100,000,000 tokens; no document is shared between train, held-out and test.
- 2027-01-01: trained with the Tamil command and settings (`sbatch --job-name=..._lr8e-4 scripts/pretrain.slurm Malayalam_model_new lr8e-4 --lr 8e-4`, peak learning rate 8e-4, seed 1). Hopper job 5636169: COMPLETED, 12,207 steps, 0.622 hours on one A100 80 GB (`gpuq` partition; the Tamil run used `contrib-gpuq`, same GPU type, nothing else differs). Held-out slice (1,000,620 tokens, never trained on): loss 2.4704, perplexity 11.83. The last step was the best one. Model: `/scratch/pgopalan/Praveen_model/Malayalam_model_new/models/lr8e-4/final` (184,562,176 parameters; a saved model for every 500 steps in `checkpoints/`). Small result files: `stats/lr_test/lr8e-4/` (the folder name is kept from Tamil so the shared scripts find it; only one rate was run here).
- 2027-01-01: measured on the whole filtered FineWeb-2 test split with `scripts/eval_test.py` (Hopper job 5668463, COMPLETED; nothing trained). Test split, 28,691,763 tokens from 34,054 documents: loss 2.4705, perplexity 11.83 per Gemma token, 1.219 bits per character, word perplexity 4,287. The same script reproduces the held-out loss of the training run (2.4704). Result file: `stats/test_eval.json`.
- 2027-01-01: the final model (`models/lr8e-4/final`, 738 MB) copied from Hopper scratch to Hopper home and to the laptop with `run.json`, `done.json`, `best.json` and `test_eval.json`; the weights match by SHA-256 in the three places (`f973b2725acd1b7d...`). `checkpoints/` (about 21 GB) is on Hopper scratch only. Weights and `tokenizer.json` stay out of git.
- 2027-01-01: three curves drawn with `scripts/plot_curves.py`: `stats/plots/malayalam_training_loss.png`, `malayalam_validation_loss.png`, `malayalam_perplexity.png`.
- 2027-01-01: FLORES+ devtest checks with `scripts/eval_flores.py` on the laptop CPU, same method as Tamil (`openlanguagedata/flores_plus`, revision `678db6d4`, 1,012 sentences per language; the sentence files have the same checksums as in the Tamil check). Leak check: all 997 dev and 1,012 devtest FLORES+ sentences are identical (letters, marks and digits compared) to the FLORES-200 sentences that `filter_corpus.py` removed from the training text. Bits per character: this model on mal_Mlym 1.620; Goldfish `mal_mlym` models on the same sentences: 5mb 2.003, 10mb 1.896, 100mb 1.524, 1000mb 1.335; this model on other languages: tam_Taml 4.676, hin_Deva 4.930, urd_Arab 5.958, eng_Latn 3.520. The model lies between the Goldfish 10mb and 100mb models, close to the 100mb one, and is far worse on every other language, so it learned Malayalam specifically. Result files: `stats/flores/`.
- 2027-01-01: run `malayalam_lr8e-4` added to `configs/train_manifest.json`. Not uploaded to Hugging Face; that needs a separate instruction from the user.
