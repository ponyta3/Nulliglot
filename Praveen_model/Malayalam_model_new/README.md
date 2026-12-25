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
