# Georgian instruction and evaluation data

Survey of 4 December 2026 (Hugging Face: 633 dataset ids with a Georgian tag or name read;
GitHub; papers). Figures marked "measured" were read from the dataset server or the card that
day. No row has been read by a Georgian speaker.

## Result

- Human-written Georgian instruction and answer pairs: none found.
- Passage question answering with human-written free answers: none found.
- Passage question answering, multiple choice: Belebele only (900 items, human-translated from
  English), usable as a test.
- Native human-written questions without a passage: about 890, all for evaluation only.
- Human-written passage-to-text pairs for training: LR-Sum, 1,511 news summaries, before the
  rows are read.

The Aya human-annotated set has no Georgian (0 rows, measured). Tamil had Aya and IndicQA;
Georgian has neither.

## Candidates for training

| Dataset | Georgian size | Task | How it was made | Licence | Status |
|---|---|---|---|---|---|
| `bltlab/lr-sum`, `kat` | 511 train, 500 validation, 500 test (measured) | News article to a one-line summary | Human-written summaries of Voice of America Georgian articles (public domain) | CC BY 4.0 from the authors | Passes; every row to be read. In 500 rows: 30 summaries repeat the article's opening, 4 articles have words glued together; some articles are adaptations of English VOA reports |
| Template passage tasks from our own corpus | as built | Same nine tasks as Tamil | Ours | Ours | Passes |
| MASSIVE `ka-GE` | 11,514 / 2,033 / 2,974 (measured) | Short assistant commands with intent labels | Translated from English by paid workers | CC BY 4.0 | Human translation; not decided |
| JRC Georgian sentiment (Stefanovitch et al. 2022) | 330 train, 1,200 test (measured) | Sentiment of news sentences | Human labels on news sentences | Reuse notice excludes third-party rights; sentences belong to news sites | To be checked |
| Universal Dependencies Georgian (GLC, GNC) | 3,164 and 1,878 sentences | Treebank | Hand-corrected | CC BY-SA 4.0 | Passes, very small; GNC holds translated fiction |

## Evaluation only

| Dataset | Georgian size | Task | How it was made | Licence |
|---|---|---|---|---|
| `facebook/belebele`, `kat_Geor` | 900 (measured) | Passage, question, four options | Human-translated from English | CC BY-SA 4.0 |
| `CohereLabs/include-base-44`, Georgian | 500 + 5 (measured) | Exam questions, four options, no passage | Taken from Georgian exams; source exams not named | Apache 2.0 from the benchmark authors |
| `mrlbenchmarks/global-piqa-nonparallel`, `kat_geor` | 100 (measured) | Two-choice commonsense | Written by native speakers | CC BY-SA 4.0; training on it is forbidden |
| `georgekobaidze/georgian-language-benchmarks` (GitHub) | 287 | Number words, verb forms, cloze, correction | Hand-written by a native speaker, per its README | CC BY 4.0 |
| `DanielGallagherIRE/georgian-case-alignment` | 370 | Minimal pairs for case marking | From UD GLC plus forms by a native speaker | CC BY 4.0 |
| `Davlan/sib200`, `kat_Geor` | 701 / 99 / 204 (measured) | Topic of a sentence | Human-translated sentences | CC BY-SA 4.0 |

## Left out

- Machine-translated: `CohereLabs/aya_collection` Georgian (3,572,365 rows), `MBZUAI/Bactrian-X`
  (also non-commercial), `Temo/alpaca-kartuli-0.1`, `saillab/alpaca-georgian-cleaned`,
  `saillab/alpaca_georgian_taco`, `jojo-ai-mst/Roleplay-Georgian`, `MrDimitri/georgian-quora-faq`,
  the `tbilisi-ai-lab/*-ka` benchmark ports (machine translation corrected by people),
  `Darsala/GraphRAG-Bench-Georgian`, `akoksal/muri-it` (instructions machine-translated),
  `CohereLabs/xP3x`.
- Written by a language model: `tbilisi-ai-lab/wiki-ka-QA`, the other `tbilisi-ai-lab` sets,
  `iraklixyz/georgian-sft-conversations`, `alexandrainst/multi-wiki-qa` (also non-commercial),
  `nkatsitadze/georgian-legal-retrieval`, `future-architect/WikiOriginQA`,
  `sarahooker/georgian-math-problems`, `GiorgiDuchidze/ilia-persona-sharegpt`.
- Scraped without rights: `PaDaS-Lab/webfaq`, `jupyterjazz/georgian-faq`
  (`mteb/GeorgianFAQRetrieval`).
- Non-commercial: GeoLogicQA; Zenodo 17013189 (question pairs from textbooks).
- Social media: `Human-Convs/Bluesky-Georgian-Multi-Turn-Conversations`.
- No Georgian in them: Aya human-annotated set, TyDi QA, XQuAD, MLQA, MKQA, XL-Sum.

## Not verified

- National exam papers (naec.ge): no licence or terms page found; treated as no licence.
- Question bases of the quiz game "რა? სად? როდის?": no public archive or licence found.
- The source exams of the INCLUDE Georgian part.
- Gated sets whose cards could not be read: `foldl/deda-ena`,
  `iraklixyz/georgian-language-coding-qa`, `psyfreak/corp23_QA`.
- Zenodo was effectively not searched (its query returned nothing).
