---
language:
- ta
license: cc-by-sa-4.0
library_name: transformers
pipeline_tag: text-generation
tags:
- tamil
- monolingual
- from-scratch
- base-model
---

# Tamil base model (251M parameters, trained from scratch on Tamil only)

A base language model for Tamil, pre-trained from scratch on 95.3 million words of Tamil text.
Nothing in it comes from another model: no multilingual base model, tokenizer, adapter or data
was used. It is a base model. It continues a Tamil text; it does not follow instructions or
answer questions.

It is released for research.

## What it can and cannot do

- It writes grammatical Tamil and keeps the style of the text it is given (verse, book prose,
  news).
- Its facts are not reliable. In the test samples a news item about one person continued with
  invented names and events. 95 million words are enough for fluent Tamil, not for knowledge.
- It can repeat passages of its training text word for word, for example well-known verse.
- In 3 of 8 test samples it fell into repeating one phrase. A repetition penalty helps.
- It reads at most 1,024 tokens, about 550 Tamil words.
- Much of the training text is 20th-century printed books, so its style is closer to written
  book Tamil than to present-day everyday Tamil. It was not trained on social media or on Tamil
  written in Latin letters.

## How to use

```python
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

name = "pgopalan/tamil-base-251m"
tok = AutoTokenizer.from_pretrained(name)
model = AutoModelForCausalLM.from_pretrained(name).eval()

ids = tok("தமிழ்நாட்டின் தலைநகரம்", return_tensors="pt")
out = model.generate(**ids, max_new_tokens=100, do_sample=True, temperature=0.8, top_p=0.95,
                     repetition_penalty=1.1)
print(tok.decode(out[0], skip_special_tokens=True))
```

The tokenizer puts the begin-of-text token (id 1) in front of the text. The model saw the
end-of-text token (id 2) after every training document, so generation can stop by itself.

## Model

| | |
|---|---|
| Architecture | Llama-style decoder (`LlamaForCausalLM`): RMSNorm, rotary positions, SwiGLU |
| Layers / hidden size / heads | 24 / 768 / 12 |
| Feed-forward size | 3,072 |
| Context | 1,024 tokens |
| Vocabulary | 32,000, input and output embeddings shared |
| Parameters | 251,106,048 |
| Weights | 32-bit floating point, about 1.0 GB |

## Tokenizer

- BPE over Unicode characters, trained only on the training split of this corpus. Every token
  is made of whole characters, so the model cannot write half a Tamil letter.
- Characters outside its alphabet (other scripts, rare symbols) are written as UTF-8 bytes with
  256 byte tokens, so any text decodes back exactly and there is no unknown token.
- Text is put in Unicode NFC form, and zero-width characters and soft hyphens are removed.
- Token ids: 0 pad, 1 begin of text, 2 end of text, 3 to 15 reserved (for the markers of a
  later instruction model, so the vocabulary need not grow), 16 to 271 bytes.

## Training data

95,259,397 Tamil words in 10,906 documents. Rules for every source: original Tamil in Tamil
script, no machine-translated or synthetic text, no social media, an open licence from the
authors, the publisher or the government.

| Source | Documents | Tamil words | Licence |
|---|---|---|---|
| Nationalised books of the Tamil Digital Library, printed 1979 onward, read by OCR | 1,614 | 29,754,580 | Declared CC0 by Tamil Virtual Academy |
| Tamil Wikisource, proofread and validated pages | 1,888 | 26,968,120 | CC BY-SA 4.0; many books nationalised |
| Thamizh Mann nationalised books (Digital Tamil Studies, University of Toronto Scarborough) | 549 | 18,900,192 | CC BY-SA 4.0 |
| Nationalised books of the Tamil Digital Library, printed 1950 to 1978, read by OCR | 956 | 14,939,626 | Declared CC0 by Tamil Virtual Academy |
| FreeTamilEbooks, open-licensed books only | 296 | 3,704,381 | CC0, public domain, CC BY or CC BY-SA per book |
| Tamil Wikinews | 3,342 | 486,509 | CC BY 4.0 |
| Kaniyam magazine | 534 | 180,015 | Creative Commons, attribution and share-alike |
| Tamil Wikibooks | 692 | 172,261 | CC BY-SA 4.0 |
| Tamil Wikiquote | 1,035 | 153,713 | CC BY-SA 4.0 |

- Tamil Wikipedia is not in the corpus.
- The OCR text still has some wrong words: about 1 word in 44 on a benchmark of books printed
  from 1979 onward, and about 1 in 30 for 1950 to 1978.
- 0.36% of the words are in other scripts (names, brand names, quotations).
- Documents were split by a hash of the file path: train 10,680 documents (93.2 million words,
  173,482,327 tokens), validation 127 documents (2,053,586 tokens), test 99 documents
  (1,852,468 tokens).

## Training

| | |
|---|---|
| Objective | Next-token prediction on windows of 1,024 tokens of continuous documents |
| Epochs / steps | 24 / 63,528 |
| Tokens per step | 65,536 |
| Optimizer | AdamW, betas 0.9 and 0.95, weight decay 0.8 on weight matrices |
| Learning rate | 1e-3, linear warm-up over 1,000 steps, cosine decay to 1e-4 |
| Gradient clipping | 1.0 |
| Dropout | none |
| Precision | bfloat16 autocast |
| Hardware and time | one NVIDIA A100 40 GB, 18.8 hours |
| Seed | 1 |

The settings were chosen on the validation split from eight runs (weight decay, learning rate,
epochs, context length, 12 or 24 layers). The test split was not read until the model was chosen.

## Final test result (run H, held-out test split)

The test split was measured once, on the chosen model. The validation loss measured again on
the saved model is 3.7905, the same as during training.

| Split | Documents | Tokens | Loss | Perplexity | Bits per character |
|---|---|---|---|---|---|
| Validation | 127 | 2,053,586 | 3.791 | 44.3 | 1.116 |
| Test | 99 | 1,852,468 | 3.675 | 39.4 | 1.099 |

Loss is the average negative log-likelihood per token, in nats. The test loss is lower than
the validation loss because the two splits hold different documents.

Use of context: the loss on the same 64 tokens when the model is given only the last k tokens
before them.

| Split | k = 1 | 8 | 32 | 128 | 960 |
|---|---|---|---|---|---|
| Validation | 4.361 | 4.178 | 3.995 | 3.847 | 3.773 |
| Test | 4.242 | 4.036 | 3.853 | 3.690 | 3.597 |

Copying: the loss on a 256-token passage placed after the text of its own document, and after
a copy of the passage itself.

| Split | After its own document | After a copy of itself |
|---|---|---|
| Validation | 3.773 | 1.904 |
| Test | 3.634 | 1.845 |

The model uses long context (the loss falls by 0.64 from 1 to 960 tokens). It copies only in
part: full copying would bring the last column near zero.

## Licence

The model is released under CC BY-SA 4.0, the licence of the largest share-alike sources in
the training text. The sources are listed above for attribution.
