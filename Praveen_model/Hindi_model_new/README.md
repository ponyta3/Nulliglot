# Hindi_model_new

The Hindi base model built with the new approach. Folder created 2026-12-25.

The approach and corpus conditions are in `../CLAUDE.md`.

## Locations

- Laptop: `~/Desktop/Research/CS 795/Praveen_model/Hindi_model_new/`
- GitHub: `Praveen_model/Hindi_model_new/` in `ponyta3/Nulliglot`
- Hopper home: `/home/pgopalan/Praveen_model/Hindi_model_new/`
- Hopper scratch: `/scratch/pgopalan/Praveen_model/Hindi_model_new/`

## History

- 2026-12-25: folder created in all four places. No data, tokenizer or model yet.
- 2026-12-25: FineWeb-2 `hin_Deva` downloaded (checksums verified) and filtered with the shared pipeline (`../scripts/`, described in `../README.md`). Train: 22,095,985 documents in the split, 0.02 of them drawn at random (441,726), 430,784 kept, 3,308 dropped as machine translated, 84.6% of the text kept, 174,097,673 words. Test (whole split): 53,935 of 55,242 documents kept, 21,891,303 words. Counts and examples of dropped text are in `stats/`. Token counting waits for access to the Gemma 3 tokenizer.
- 2026-12-25: tokenized with the Gemma 3 tokenizer. Training: exactly 100,000,000 tokens from 184,371 documents (74,678,826 words, 1.34 tokens per word). Held-out slice: 1,000,295 tokens from 1,794 documents. Test: 29,310,624 tokens from 53,935 documents. Details in `stats/tokens_meta.json`.
