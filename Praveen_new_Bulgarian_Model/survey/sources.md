# Bulgarian sources for the new base model

Searched 7 December 2026 against the 14 conditions in `../README.md`. Word counts marked
"cleaned" are measured; the others are estimates until the files are downloaded and cleaned.

Legal basis used below: the Bulgarian copyright act, Art. 4(1), excludes from copyright
"нормативни и индивидуални актове на държавни органи за управление, актовете на
съдилищата, както и официалните им преводи". Art. 27 sets the term at the author's life
plus 70 years, so authors who died in 1955 or earlier are in the public domain.

## Pass

| Source | Licence basis | Words | State |
|---|---|---|---|
| Bulgarian Wikipedia | CC BY-SA from the authors | 58.5M cleaned | cleaned on 6 Dec in `/scratch/pgopalan/bulgarian_pretraining/data/clean/`; articles with a translation credit already dropped |
| Wikisource, Wikinews | public domain, CC BY-SA | 0.8M cleaned | cleaned on 6 Dec; Bulgarian authors only |
| National Assembly plenary transcripts, 2014-2022 (ParlaMint-BG 5.0) | government public documents; CC BY 4.0 | 25.6M cleaned | cleaned on 6 Dec |
| National Assembly plenary transcripts, 1990s to 2026 (parliament.bg, `api/v1/pl-sten/{id}`) | government public documents | about 110M in all, so about 85M beyond ParlaMint | not downloaded; estimate from a sample of 155 of about 11,600 records; the site shows no reuse notice |
| National Assembly committee transcripts (parliament.bg, `api/v1/com-steno/bg/{id}`) | government public documents | tens of millions | not downloaded; sample still partial (about 8,700 words per record over the first 1,650 records) |
| State Gazette legislation (MARCELL, from `DCL-IBL/IfGPT-OPEN-Dataset` on Hugging Face, published by the Bulgarian Academy of Sciences institute that built it) | not copyrightable, Art. 4(1); marked public domain | about 45M tokens, 25,000 texts | not downloaded (772 MB); ratified treaties and other translations to be dropped |

Measured so far: 85M words. With the rest of the plenary archive and the legislation the
total would be about 200M words before duplicates are removed, more with committees.

Pre-1944 plenary records on parliament.bg are scanned PDFs in the old spelling; they are
not counted above and would need a Bulgarian-only OCR test against condition 5.

## Pass on licence, needs work or a decision

| Source | Point to settle |
|---|---|
| Court acts (legalacts.justice.bg, Supreme Judicial Council) | Not copyrightable under Art. 4(1), and very large. The portal has only a search form: no bulk download, no reuse notice found. Personal data is a second point to check. |
| Public-domain Bulgarian literature (Vazov, Yovkov, Elin Pelin and others who died by 1955) | Wikisource holds only 0.7M words. Chitanka marks such works "Обществено достояние" in the year field, but it was left out on 6 Dec (volunteer uploads, mixed catalogue). Using only original Bulgarian works by authors dead 70 years would add literary text; this needs the user's decision. Slovo.bg could not be reached. |
| CURLICAT Bulgarian (22.8M tokens, same Hugging Face repository) | Mixed CC BY, CC BY-SA and CC BY-NC, recorded per document; much of it comes from the Bulgarian National Corpus. Only CC BY and CC BY-SA documents whose licence comes from the author or publisher could pass. |
| CC BY journals with Bulgarian articles (DOAJ) | 20 journals with CC BY or CC BY-SA; the ones mostly in Bulgarian are small (Българска кардиология 321 articles, Педагогически форум 266, Езиков свят 238, Българска неврология 213, Икономика и компютърни науки 141). PDF extraction; a few million words at most. |
| Zenodo records in Bulgarian | 3,281 open records, 3,135 with PDFs, mostly history and archaeology; licence must be read per record. |

## Left out

| Source | Condition |
|---|---|
| `hasankursun/bulgarian-corpus-33b`, FineWeb-2, CulturaX, HPLT | 9: web crawl, collector's licence |
| Bulgarian BabyLM (`climb-mao/Bulgarian-BabyLM`) | 9, 10: scanned children's books, uploader's licence |
| `whodatbo1/bulgarian-state-gazette-ocr` | 5: model OCR output; the same text exists clean in MARCELL |
| Constitutional Court site | acts are free under Art. 4(1), but small; site claims copyright on its content |
| BTA, Bulgarian National Corpus, NC or ND journals, Europarl, EU law, translated question sets, Alpaca translations, social media sets | 8, 4, 6 (as on 6 Dec) |

## Balance

Parliament and law would be about two thirds of the corpus. Wikipedia is the only large
general source that passes; public-domain literature is the main way to add other styles.
