# Praveen_model

A new model built with a new approach. Folder created 2026-12-25.

The approach (data source, tokenizer, token budget, filters) is written in `CLAUDE.md` in this folder.
Language folders: `Tamil_model_new/`, `Malayalam_model_new/`, `Hindi_model_new/`, `Urdu_model_new/`.

## Locations

- Laptop: `~/Desktop/Research/CS 795/Praveen_model/`
- GitHub: `Praveen_model/` in `ponyta3/Nulliglot`
- Hopper home: `/home/pgopalan/Praveen_model/`
- Hopper scratch: `/scratch/pgopalan/Praveen_model/`

## History

- 2026-12-25: folder created in all four places. No data, tokenizer or model yet.
- 2026-12-25: `Tamil_model_new/` added. From now on "Tamil" means that folder.
- 2026-12-25: `CLAUDE.md` added with the corpus conditions for the new approach (the user's text).
- 2026-12-25: `Malayalam_model_new/`, `Hindi_model_new/` and `Urdu_model_new/` added.
- 2026-12-25: decided by the user: `CLAUDE.md` in this folder is the only rulebook for work inside `Praveen_model/` (the 14 conditions in the top-level file apply to the older folders only); condition 12 means machine-translated text and English words are filtered out, brand names and numbers are allowed, and the filter is the same for every language.
- 2026-12-25: decided by the user: machine-translated text is removed at document level (known machine-translated sites, or a clear marker such as "translated by Google" in the page); no sentence-level machine-translation detection. Wrong language, wrong script and English words are removed at paragraph level; FLORES matches at sentence level. Same rules for every language.
- 2026-12-25: architecture approved by the user and written into `CLAUDE.md` (12 layers, hidden 512, 8 heads, MLP 2048, context 512). Training values proposed but not yet approved.
- 2026-12-25: language-ID tool settled: fastText `lid.176`, the method of `run_mixed_language_audit.py`. An unchanged copy of that script is in `external/mixed_language_audit/` (laptop and Hopper only; its source repository has no licence, so it is kept out of git). Our own filter in `scripts/` re-implements the method. By the user's instruction the script is referred to by file name only; the author's name was removed from condition 10 in `CLAUDE.md`.
- 2026-12-25: the user said there is no licence issue with `run_mixed_language_audit.py` and it can go on GitHub; `external/mixed_language_audit/` is now in git too (this replaces the earlier note that it is kept out of git).
- 2026-12-25: decided by the user: brand-name rule: a paragraph with one or two Latin-letter words is kept (treated as brand names); with more than two it is dropped. Same for every language.
