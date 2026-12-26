# CS 795: monolingual base models

Under Praveen_model folder use Tamil_model_new for tamil , Malayalam_model_new for Malayalam , Hindi_model_new for hindi , Urdu_model_new for Urdu languages

One folder per language (for example `tamil_base_model/`, `telugu_base_model/`, `Hindi/`). Each has
a `README.md` (full history) and `where_we_are_right.txt` (current status). Decisions that apply
to one language only are kept in that language's README, not here.

## The  corpus conditions (all languages)

1. Every model has to be built the same way, so please follow this spec exactly. If you want to change anything in it, ask me first like "Tag: change in coprpuse condition"
2. Pretrain base models only, no instruction tuning
3. Use fineweb2 (HuggingFaceFW/fineweb-2) for every language https://huggingface.co/datasets/HuggingFaceFW/fineweb-2. No other data source
4. Train on fineweb2’s train split. Dont use its test split, we keep it for evaluation.
5. Use the native script for each language, for example devnagri for hindi.
6. Use the gemma 3 tokenizer (google/gemma-3-1b-pt, tokenizer only, no weights) for every model. Do not train your own tokenizer.
7. Set vocab_size = 262144 and tie_word_embeddings = True
8. Train 100M Gemma tokens per language, one pass over the data (no repeated epochs)
9. The first four models are Tamil, Malayalam, Hindi and Urdu.
10. Before training, remove any text not in the model’s own language (90% script check plus lang ID, use sth like run_mixed_language_audit.py to filter such text) and any FLORES test sentences, then train every language on exactly 100M randomly sampled Gemma tokens with same settings
11. checkpoint after every 500 steps
12. Dont not use Machine Translated words filter it out or english words [except brand name] and numbers are allowed . you can filter that out. but be consistent, you’ll have to filter for all languages in the same way

## Model architecture (approved by the user, 2026-12-25; same for every language)

- Decoder-only causal language model, Llama-style (RMSNorm, rotary positions, SiLU-gated MLP, no biases)
- 12 layers, hidden size 512, 8 attention heads, MLP size 2048, context length 512 tokens, dropout 0
- About 185M parameters: 134M in the tied embedding table, 50M in the layers

## Training values (approved by the user, 2026-12-25; same for every language)

- One pass over exactly 100,000,000 tokens: 16 windows of 512 tokens per step (8,192 tokens), 12,207 steps
- AdamW (betas 0.9 and 0.95), weight decay 0.1 on the weight matrices, gradient clipping 1.0, no dropout
- Linear warm-up for 600 steps, then a cosine fall to zero; bfloat16 mixed precision; seed 1
- A model is saved after every 500 steps and after the last step; loss is measured on the held-out slice (about 1M tokens, never trained on)
- Peak learning rate: chosen by three Tamil runs (2e-4, 4e-4, 8e-4), each one pass from an untrained model; the run with the lowest held-out loss is the Tamil model and its rate is used for the other languages. Result (2026-12-25): 8e-4 had the lowest held-out loss (3.1085, against 3.1374 for 4e-4 and 3.2309 for 2e-4), so the `lr8e-4` run is the Tamil model. A fourth Tamil run at 1.6e-3, approved by the user, was worse (3.1725, finished 2026-12-26), so the best rate lies between the tested values and the peak learning rate is 8e-4.


## How to work

- Collecting, cleaning and validating data is fine. No tokenizer and no base model is built
  without the user's approval.
- Hopper (shared GMU cluster): touch only the user's own folders, run work through Slurm only,
  and go through `./hopper.sh` (it logs every command to `hopper_activity.log`).
- Keep the laptop, Hopper and GitHub copies in step; compare checksums after copying.
- Update the language's `where_we_are_right.txt` and `README.md` after each step.
