---
license: cc-by-4.0
language:
- ta
library_name: transformers
pipeline_tag: text-generation
datasets:
- HuggingFaceFW/fineweb-2
tags:
- tamil
- monolingual-pretraining
- pretraining
- base-model
- fineweb-2
---

# tamil-base-fineweb2-100m

A Tamil-only base language model, trained from scratch on 100 million tokens of Tamil web text from FineWeb-2. It is a base model: it continues Tamil text. It has had no instruction tuning and does not follow instructions or answer questions.

[Code and full records](https://github.com/ponyta3/Nulliglot/tree/main/Praveen_model) | [Training manifest](configs/train_manifest.json) | [Data manifest](configs/data_manifest.json)

## Model

- Decoder-only causal language model, Llama-style (`LlamaForCausalLM`): 12 layers, hidden size 512, 8 attention heads, MLP size 2048, 512-token context, tied input and output embeddings.
- 184,562,176 parameters: about 134M in the embedding table and 50M in the layers.
- The tokenizer and vocabulary (262,144 tokens) come from `google/gemma-3-1b-pt`; no pretrained Gemma weights are loaded. The model is trained from an untrained state.

## Data

- Source: the Tamil part (`tam_Taml`) of [FineWeb-2](https://huggingface.co/datasets/HuggingFaceFW/fineweb-2), train split only. No other data source.
- Before training the text was filtered:
  - documents from machine-translation sites, or stating that they are machine translated, were dropped;
  - a paragraph was kept only when at least 90% of its words are in Tamil script (digits and one or two Latin-letter words such as brand names are allowed);
  - paragraphs that a language-ID model (fastText `lid.176`) did not confidently label as Tamil were dropped;
  - sentences of the FLORES-200 dev and devtest sets were removed.
- Training tokens: exactly 100,000,000 Gemma tokens, from 153,960 randomly sampled documents (41,773,557 words).

## Training

- One pass over the data, no repeated epochs: 12,207 steps of 8,192 tokens (16 windows of 512 tokens).
- AdamW (betas 0.9 and 0.95), peak learning rate 8e-4, linear warm-up for 600 steps and then a cosine fall to zero, weight decay 0.1 on the weight matrices, gradient clipping 1.0, no dropout, bfloat16 mixed precision, seed 1.
- The learning rate was chosen from four one-pass Tamil runs (2e-4, 4e-4, 8e-4, 1.6e-3) by validation loss.
- About 38 minutes on one NVIDIA A100 80GB.

## Results

| Measured on | Tokens | Loss | Perplexity | Bits per character |
|---|---|---|---|---|
| Validation: held-out slice of the train split, never trained on | 1,069,039 | 3.1085 | 22.39 | 1.194 |
| Test: the whole filtered FineWeb-2 test split | 26,161,134 | 3.0587 | 21.30 | 1.171 |

Loss is the mean cross-entropy per Gemma token; perplexity is per Gemma token, so it cannot be compared directly with models that use another tokenizer. The test split was used only for this final measurement. The numbers are in `eval_results.json`.

### FLORES+ devtest

Bits per character on the 1,012 Tamil sentences of FLORES+ devtest (`openlanguagedata/flores_plus`), each sentence scored by itself after the start token. Bits per character does not depend on the tokenizer, so models can be compared. The [Goldfish](https://huggingface.co/goldfish-models) Tamil models were measured on the same sentences with the same script.

| Model | Text | Bits per character |
|---|---|---|
| This model | Tamil | 1.467 |
| goldfish-models/tam_taml_5mb | Tamil | 1.881 |
| goldfish-models/tam_taml_10mb | Tamil | 1.790 |
| goldfish-models/tam_taml_100mb | Tamil | 1.435 |
| goldfish-models/tam_taml_1000mb | Tamil | 1.280 |
| This model | English | 3.421 |
| This model | Hindi | 4.950 |
| This model | Urdu | 6.062 |
| This model | Malayalam | 6.179 |

The FLORES sentences were removed from the training text. On other languages the model is far worse, as expected for a Tamil-only model. The numbers are in `configs/train_manifest.json`.

![Training loss](assets/tamil_training_loss.png)

![Validation loss](assets/tamil_validation_loss.png)

![Validation perplexity](assets/tamil_perplexity.png)

## Use

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

tok = AutoTokenizer.from_pretrained("pgopalan/tamil-base-fineweb2-100m")
model = AutoModelForCausalLM.from_pretrained("pgopalan/tamil-base-fineweb2-100m")

inputs = tok("தமிழ்நாட்டின் தலைநகரம்", return_tensors="pt")
out = model.generate(**inputs, max_new_tokens=60, do_sample=True, temperature=0.8, top_p=0.9)
print(tok.decode(out[0], skip_special_tokens=True))
```

The tokenizer adds the begin-of-text token (id 2) by itself, which is how every training document started. The context is 512 tokens.

## Limits

- This is a small model trained on 100M tokens. It writes fluent-looking Tamil, but what it writes is often factually wrong.
- It was trained on web text and can repeat errors and biases found there. The filters are automatic and do not catch everything.
- It is meant for research on language-model pretraining, not for use in applications.
- Only text is supported. The Gemma tokenizer has one extra image token (id 262144) that is outside this model's vocabulary and must not be used.

## Licence

The model weights and configuration files are released under CC BY 4.0. The tokenizer files (`tokenizer.json`, `tokenizer_config.json`) are Google's, copied unchanged from `google/gemma-3-1b-pt`, and remain under the [Gemma Terms of Use](https://ai.google.dev/gemma/terms). The training text comes from FineWeb-2, which is released under the ODC-By 1.0 licence and is built from Common Crawl.
