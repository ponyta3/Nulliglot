---
language:
- ta
license: cc-by-sa-4.0
library_name: transformers
pipeline_tag: text-generation
base_model: pgopalan/tamil-base-251m
tags:
- tamil
- monolingual
- from-scratch
- instruction
---

# Tamil instruction model (251M parameters, Tamil only)

An instruction model for Tamil, fine-tuned from `pgopalan/tamil-base-251m`, a base model
pre-trained from scratch on 95.3 million words of Tamil text. Nothing in it comes from another
model: no multilingual base model, tokenizer, adapter or data was used.

It is released for research. Run name in the project: `c_qa_rep10_lw8k_lr5e-5_ep3`.

## What it can and cannot do

- Given a Tamil passage and one of the fixed tasks it was trained on (copy the passage, first
  or last sentence, first or last three words, the sentence with a given word, the sentence
  before or after a given sentence), it gives the exact answer in about 9 cases of 10.
- Given a passage and a free question about it, it mostly answers with a piece of the passage
  (70% of answers), and it picks the right piece for about one question in six.
- Given a question with no passage, it writes fluent Tamil on the topic of the question. Its
  facts are not reliable: a short expected answer was found in 11.5% of the test answers.
  95 million words are enough for fluent Tamil, not for knowledge.
- It can fall into repeating a phrase. The generation settings stored with the model (greedy,
  repetition penalty 1.2, at most 160 new tokens) reduce this.
- It reads at most 1,024 tokens, about 550 Tamil words, for the prompt and the answer together.
- It answers one instruction. It was not trained on conversations with several turns, on
  English, or on Tamil written in Latin letters.

## How to use

```python
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

name = "pgopalan/tamil-instruct-251m"
tok = AutoTokenizer.from_pretrained(name)
model = AutoModelForCausalLM.from_pretrained(name).eval()

passage = "சென்னை தமிழ்நாட்டின் தலைநகரம். இது வங்காள விரிகுடாவின் கரையில் அமைந்துள்ளது."
question = "பின்வரும் பத்தியைப் படித்து, இந்த வினாவுக்கு விடை எழுதுக: தமிழ்நாட்டின் தலைநகரம் எது?"
messages = [{"role": "user", "content": question + "\n\n" + passage}]

ids = tok.apply_chat_template(messages, add_generation_prompt=True, return_tensors="pt",
                              return_dict=True)
out = model.generate(**ids)   # greedy, repetition penalty 1.2, at most 160 new tokens
print(tok.decode(out[0][ids["input_ids"].shape[1]:], skip_special_tokens=True))
```

The prompt the model was trained on is

```
<|begin_of_text|><|user|>{instruction}\n\n{passage}<|assistant|>{answer}<|end_of_text|>
```

The blank line and the passage are left out when there is no passage. `<|user|>` and
`<|assistant|>` are token ids 3 and 4, two of the ids the base tokenizer had kept free, so the
vocabulary is the same as in the base model. The chat template of the tokenizer writes this
prompt.

Instruction wordings used in training (each task has two; one is given here):

| Task | Wording |
|---|---|
| Free question about a passage | `பின்வரும் பத்தியைப் படித்து, இந்த வினாவுக்கு விடை எழுதுக: {question}` |
| Copy | `பின்வரும் பத்தியை எந்த மாற்றமும் இல்லாமல் அப்படியே எழுதுக.` |
| First sentence | `பின்வரும் பத்தியின் முதல் வாக்கியத்தை மட்டும் எழுதுக.` |
| Last sentence | `பின்வரும் பத்தியின் கடைசி வாக்கியத்தை மட்டும் எழுதுக.` |
| First three words | `பின்வரும் பத்தியின் முதல் மூன்று சொற்களை மட்டும் எழுதுக.` |
| Last three words | `பின்வரும் பத்தியின் கடைசி மூன்று சொற்களை மட்டும் எழுதுக.` |
| Sentence with a word | `பின்வரும் பத்தியில் “{word}” என்ற சொல் இடம்பெறும் வாக்கியத்தை மட்டும் எழுதுக.` |
| Next sentence | `பின்வரும் பத்தியில் “{sentence}” என்ற வாக்கியத்தை அடுத்து வரும் வாக்கியத்தை மட்டும் எழுதுக.` |
| Previous sentence | `பின்வரும் பத்தியில் “{sentence}” என்ற வாக்கியத்திற்கு முன் வரும் வாக்கியத்தை மட்டும் எழுதுக.` |
| Headline for a news item | `பின்வரும் செய்திக்கு ஒரு தலைப்பு எழுதுக.` |

A question with no passage is given as it is, with no wording around it.

## Model

Same as the base model: Llama-style decoder (`LlamaForCausalLM`), 24 layers, hidden size 768,
12 heads, context 1,024 tokens, vocabulary 32,000, 251,106,048 parameters, 32-bit weights
(about 1.0 GB).

## Fine-tuning data

54,053 training rows; all text is Tamil written by people, none is machine-translated or
written by a model.

| Kind | Training rows | Source | Licence |
|---|---|---|---|
| Questions without a passage | 8,113 | Tamil part of the Aya human-annotated dataset, cleaned by rule and then every row read | Apache 2.0 |
| Passage tasks (nine tasks, fixed wordings) | 45,135 | Built by script from the training documents of the base model's corpus | As the corpus (CC0, CC BY, CC BY-SA) |
| Free questions about a passage | 805 | Tamil part of IndicQA (`ai4bharat/IndicQA`), split by passage | CC BY 4.0 |

- The IndicQA passages are Tamil Wikipedia text. Tamil Wikipedia is not in the base model's
  corpus, because machine-translated articles cannot be ruled out there; these passages are
  the one exception. The questions and answers were written by annotators.
- Each IndicQA training question is used 10 times per epoch, so an epoch has 61,298 rows.
- Validation and test rows come from documents, questions and passages that are not in the
  training rows.

## Fine-tuning

| | |
|---|---|
| Start | Base model `pgopalan/tamil-base-251m` (run H), all weights trained |
| Loss | Next-token prediction, counted on the answer only |
| Epochs / steps | 3 / 2,190; the saved model is the checkpoint after 2 epochs |
| Tokens per step | 16,384 |
| Optimizer | AdamW, beta2 0.95, weight decay 0.1 |
| Learning rate | 5e-5, warm-up over 109 steps, decay to 5e-6 |
| Gradient clipping | 1.0 |
| Hardware | one NVIDIA A100 40 GB |
| Seed | 1 |

## Final test result

Measured once on the held-out test rows. Answers were generated greedily, with no repetition
penalty for the passage tasks and the free questions, and penalty 1.1 for questions without a
passage.

| Passage task (exact match) | Rows | Result |
|---|---|---|
| Copy | 200 | 94.0% |
| First sentence | 200 | 98.0% |
| Last sentence | 200 | 90.5% |
| First three words | 100 | 94.0% |
| Last three words | 100 | 80.0% |
| Sentence with a word | 500 | 89.4% |
| Next sentence | 250 | 94.4% |
| Previous sentence | 250 | 88.0% |
| All eight tasks | 1,800 | 91.2% |
| Headline (word F1) | 31 | 0.33 |

| Free questions about a passage (IndicQA, 243 questions) | Result |
|---|---|
| Exact match | 16.9% |
| Word F1 | 0.25 |
| Answer contains an expected answer | 22.6% |
| Answer is a piece of the passage | 70.4% |

| Questions without a passage (Aya, 258 questions) | Result |
|---|---|
| Loss per answer token | 3.20 |
| Short expected answer found in the answer (87 questions) | 11.5% |

The last count is loose in both directions: a right answer in other words is missed, and an
answer that lists several options is counted.

## Licence

The model is released under CC BY-SA 4.0, as the base model. The sources of the base model's
corpus are listed in its card; the fine-tuning sources are listed above for attribution.
