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
