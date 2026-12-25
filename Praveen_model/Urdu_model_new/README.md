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
