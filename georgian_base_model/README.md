# Georgian base model

A strictly monolingual Georgian base language model, to be pre-trained from scratch. This is a
separate project from the Bulgarian, Tamil and Telugu work in this repository: it shares no
model, tokenizer or data with them.

## Aim (4 December 2026)

Build the Georgian base model first, then an instruction model on top of it. The instruction
model should be good at giving relevant answers. The corpus, tokenizer and base model are
chosen with that goal in mind.

Scope for now (4 December 2026): data collection, cleaning and validation only. No base model
is built (tokenizer, pre-training) until the user approves it.

## Where this project lives

| Place | Path |
|---|---|
| Laptop | `~/Desktop/Research/CS 795/georgian_base_model/` (created 4 Dec 2026) |
| Hopper | not created yet (planned: `/scratch/pgopalan/georgian_base_model/`) |
| GitHub | not pushed yet |

## Rules (same as the Tamil model)

- The model is trained only on Georgian text. No multilingual base model, tokenizer, adapter or
  data.
- No multilingual model is used anywhere in building the corpus either (OCR readers, filters,
  voters).
- Latin-script brand names and digits inside Georgian text are allowed.
- No machine-translated or synthetic text.
- No corrupted text, no social media, no Georgian written in Latin letters, no poorly documented
  datasets.
- The model will be released on Hugging Face for research, so sources with no licence or a
  non-commercial licence are left out.
- Only sources with an open licence from the authors, publisher or government, or in the public
  domain. Web-crawl collections with a licence from the collector only (Sangraha-style sets,
  HPLT, FineWeb-2 and similar) are not used.
- A licence set by an uploader who is not the author or publisher does not count.
- Row filter: a paragraph is kept when at least 90% of its words are in Georgian script.

## Plan (same steps as the Tamil model)

1. **Survey** Georgian sources, on and off Hugging Face, and shortlist the ones that meet every
   rule. Done: see `survey/strict_shortlist.md`.
2. **Download and filter** the shortlisted sources; remove duplicates across sources.
3. **Train a Georgian-only tokenizer** on the training split (BPE over Unicode characters with
   a byte fallback, compared at several vocabulary sizes).
4. **Pre-train** the base model on Hopper (Llama-style decoder, continuous-text windows).
5. **Test** it: validation loss, context use, copying a text from the prompt; the test split is
   read once, at the end.
6. **Instruction model**: fine-tune the base model so that it gives relevant answers, both to
   a question about a passage given in the prompt and to a question with no passage.

## Status

- 4 Dec 2026: project started. Folder created on the laptop.
- 4 Dec 2026: three sources proposed first (BTU corpus, CulturaX, FineWeb-2) break the rules
  and stay out (`survey/sources_checked.md`).
- 4 Dec 2026: survey finished (`survey/strict_shortlist.md`). Estimates before cleaning, not
  counts: Wikipedia 31 to 34 million words, Voice of America Georgian 8 to 15 million,
  open-access journals 4.5 to 5 million, Wikisource literature 1.3 to 1.5 million, small
  Wikimedia projects 0.2 million; about 45 to 56 million in all. Official legal text from the
  Legislative Herald would add 50 to 100 million raw. No Georgian news site carries an open
  licence. OCR of scanned books is a weak route for Georgian (`survey/ocr_route.md`). No
  human-written Georgian instruction data was found (`survey/instruction_data.md`). Nothing
  has been downloaded for the corpus.

- 4 Dec 2026: Georgian Wikisource cleaned on the laptop (`scripts/clean_wikisource.py`; two
  runs give the same files). 7,334 pages sorted by rule; Georgian words after cleaning:

  | Group | Works | Words | Used |
  |---|---|---|---|
  | Original Georgian, author died 1801 to 1955 | 1,517 | 1,720,348 | yes |
  | Author died after 1955 or alive | 834 | 186,996 | no |
  | Translations into Georgian | 136 | 508,831 | no |
  | Old and Middle Georgian (author died by 1800, chronicles, charters) | 1,370 | 1,258,266 | not decided |
  | Modern scholarship | 1,414 | 217,077 | no |
  | Official documents | 13 | 29,171 | kept apart |
  | Author or year of death unknown | 31 | 14,716 | no |
  | Index pages and stubs under 10 words | 1,918 | 9,447 | dropped |

  Author death years come from Wikisource, Wikidata and Wikipedia
  (`survey/exclusions/wikisource_authors.tsv`). Left in the text: some works exist as two
  pages (removed later with the duplicates); four works by authors born in the 18th century
  (149,873 words) are in old-style language.

- 4 Dec 2026: Voice of America Georgian (amerikiskhma.com) cleaned on the laptop from the MOT
  archive, release 1.11 (`scripts/download_voa.py`, `voa_origin.py`, `clean_voa.py`; two runs
  give the same files; details in `survey/voa.md`). The service stopped on 15 March 2025.
  Kept: 34,967 articles, 6,561,312 Georgian words, in three groups:

  | Group | Articles | Words |
  |---|---|---|
  | Original: signed or credited to the Georgian service | 3,731 | 1,970,211 |
  | Translated or adapted from an English VOA text (found by rule) | 2,285 | 514,927 |
  | Cannot be told | 28,951 | 4,076,174 |

  Left out: audio, video and photo items (13,942 documents); Radio Free Europe, AFP, Reuters
  and AP items (1,214 documents, 273,401 words); the batch of June 2008 to May 2010, whose
  words are glued together (4,823 documents, 550,463 words); articles under 40 words;
  duplicates. Two open problems: the MOT copy lacks about 11% of the words of the live pages
  (text inside links, bold and italics is lost), and the public-domain sentence is on VOA's
  English terms page only; the Georgian site does not repeat it. Which groups are used, and
  whether the text is fetched again from the site, is not decided.

- 4 Dec 2026: Georgian Wikipedia, Wikibooks and Wikiquote cleaned on the laptop (dumps of
  1 Dec 2026; `scripts/build_wikimedia.sh` reruns everything; two runs give the same files).
  Georgian words kept, before duplicates are removed:

  | Source | Documents kept | Words | Left out |
  |---|---|---|---|
  | Wikipedia | 112,580 of 202,490 | 26,611,560 | 36,429 articles under 30 words; 36,041 template stubs; 6,242 year and date pages; 5,735 disambiguation pages; 4,304 made with the translation tool (1.89 million words); 837 list pages; 322 with a translation or language-model notice |
  | Wikibooks | 377 of 641 | 202,516 | pages under 30 words; 2 pages being translated |
  | Wikiquote | 356 of 1,342 | 85,069 | 810 pages of translated quotations; scripture; pages under 30 words |

  Template stubs are found by their wording (an article under 150 words whose word sequences
  recur in 50 or more articles), because most were created by human accounts. Inside kept
  Wikipedia articles, 1.34 million words in paragraphs under 90% Georgian and 0.72 million in
  list items that are not sentences were removed. Checked against the live pages for 39
  articles: 99.99% of the cleaned words are on the live page.
- 4 Dec 2026: the shared paragraph test (`scripts/textutil.py`) now counts Roman numerals and
  raised digits as numbers; Wikisource and Voice of America were cleaned again with it (the
  figures above are from that run).

- 4 Dec 2026: open-access journals fetched and cleaned on the laptop (`scripts/journal_records.py`,
  `download_journals.py`, `extract_journals.py`, `clean_journals.py`; two runs give the same
  files). The licence is read per article (`survey/exclusions/journal_records.tsv`): of 2,566
  records in 18 journals, 1,484 carry CC BY or CC BY-SA. Kept: 1,074 articles, 2,694,812
  Georgian words. The largest: Law and World 666,422; Herald of Oriental Studies 439,813;
  Health Policy, Economics and Sociology 356,961; Journal of Constitutional Law 317,030.
  Three journals were added on 7 Dec 2026 after the fourth search round (Text and
  Interpretation 85,116; Globalization and Business 60,856, its CC BY-SA articles only;
  Civilization Researches 26,629). That round found no other source that passes; see
  `survey/search_round4_scholarly.md` and `survey/search_round4_public_media.md`.
  Left out: 845 records with another licence or none (554 of them in the Yearbook of
  Kartvelian Linguistics, which states its licence for the journal only); 266 English or
  Russian articles; translations; scanned PDFs with no text layer (no OCR). Old fonts
  (Kolhety, AcadNusx and others) were converted by a fixed table in 72 kept articles (168,441
  words); 25 Kolhety files were compared with the page images, with no wrong letter found.
- 4 Dec 2026: counted Georgian words that pass every rule, before duplicates across sources
  are removed: Wikipedia 26,611,560; journals 2,522,179; Wikisource 1,720,348; Wikibooks
  202,516; Wikiquote 85,069; **31,141,672 in all**. Not included: Voice of America
  (1,970,211 original, 4,076,174 that cannot be told), old Georgian texts (1,258,266), and
  official legal text (not fetched).

- 4 Dec 2026: the legal sources of a web-crawl dataset proposed by the user were checked
  (`survey/sources_checked.md`). Legali (court judgments republished by a private website,
  215.6 million words in the raw crawl) stays out: its terms forbid reproduction of its
  database and every text in it comes from a court's own site (`survey/legali.md`); its
  downloaded files were deleted. The Legislative Herald and the court decisions are being
  checked.
- 4 Dec 2026: decided by the user ("i go with your recommendation"):
  - Voice of America Georgian is accepted as public domain. Only the group shown to be
    original is used. The text is fetched again from the live site, because the archive copy
    lacks about 11% of the words.
  - Old and Middle Georgian texts on Wikisource stay out; so do four old-style works by
    authors born in the 18th century and one retelling that may be a translation.
  - Wikiquote quotations by authors still in copyright stay out.
  - Older articles of the Yearbook of Kartvelian Linguistics (licence stated for the journal
    only) stay out.
  - No bulk download from the National Library without its permission.
  - How much legal text is used is decided after its cleaned count and its repetition are
    known.

- 4 Dec 2026: legal text is paused to save usage (decided by the user). State on disk: the
  Legislative Herald was cleaned once from the raw crawl copy (`scripts/clean_matsne.py`,
  `data/clean/matsne/`: 38,668 documents, 47,061,328 Georgian words; laws and codes 787
  documents, 4,354,716 words). This is an interim figure: the comparison with the live site,
  the repetition measures and the reading by eye were not finished. The court decisions
  cleaner is written (`scripts/clean_courts.py`) and has not completed a run. Nothing from
  either is in the corpus (laws and codes were added on 6 Dec 2026, see the corpus table below). To resume: run the existing scripts and read their summaries, laws
  and codes first; no new agent.

- 4 Dec 2026: corpus assembled on the laptop (`scripts/build_corpus.sh`, about 2 minutes; two
  builds give the same files). `data/final/`, one folder per source, with `SUMMARY.tsv`,
  `dedup_stats.tsv` and the lists of what was removed. Words include the title line of each
  document.

  | Source | Documents | Georgian words | Words in other scripts |
  |---|---|---|---|
  | Wikipedia | 110,569 | 26,441,066 | 0.62% |
  | Official acts: ministers and other state bodies | 7,921 | 8,969,084 | 0.18% |
  | Official acts: Parliament, President, Government | 10,385 | 6,172,832 | 0.28% |
  | Official acts: municipalities and autonomous republics | 9,032 | 3,632,656 | 0.10% |
  | Laws and codes | 767 | 3,514,779 | 0.05% |
  | Voice of America, original group (text from the live site, fetched 4 to 6 Dec 2026) | 4,126 | 2,632,055 | 0.18% |
  | Journals (18) | 1,067 | 2,667,180 | 0.65% |
  | Official acts: Constitutional Court | 1,073 | 2,020,309 | 0.10% |
  | Wikisource, literature | 1,494 | 1,409,847 | 0.02% |
  | Wikibooks | 357 | 124,343 | 1.89% |
  | Geostat (National Statistics Office): releases, publications, methodology notes | 358 | 107,587 | 0.39% |
  | Master's theses, Business and Technology University (Zenodo), 2019 to 2022 | 16 | 126,677 | 2.05% |
  | Literature from ELTeC-geo and GeorgDraCor (GitHub), works not in Wikisource | 17 | 220,002 | 0.04% |
  | Wikiquote | 99 | 18,818 | 0.01% |
  | Total | 147,281 | 58,057,235 | |

  - Legal text (the five rows from the Legislative Herald, matsne.gov.ge) is 24,309,660 words,
    41.9% of the corpus. Added on 6 Dec 2026 because the user asked for more words (laws and
    codes first, then every other type of act). All are official documents, not protected
    (Article 8(1)(a)); cleaned by `scripts/clean_matsne.py` into `data/clean/matsne/` (38,668
    documents, 47,061,328 words before the corpus build).
  - Duplicates: 82.2 million words went into the build and 58.1 million came out. Most of the
    difference is official acts repeating each other (municipal acts fall from 16.2 to 3.6
    million words). The copy kept follows a fixed order: Wikisource, journals, Voice of
    America, laws, government acts, ministers' acts, Constitutional Court acts, municipal
    acts, Wikipedia, Wikibooks, Wikiquote, Geostat, theses, literature.
  - Literature (added 7 Dec 2026, user's decision): the Georgian Novel Corpus (ELTeC-geo) and
    the Georgian Drama Corpus (GeorgDraCor) on GitHub, 35 novels and plays by authors who died
    1854 to 1944 (public domain); both projects release their text without any claim. They
    name the National Library e-books as the origin of the typed text; nothing was fetched
    from the library. 757,059 words cleaned (`scripts/clean_github_lit.py`), 220,002 reach the
    corpus: 18 works are already there from Wikisource. Years of death come from a table in
    the script, not checked one by one against a reference.
  - Theses (added 6 Dec 2026): 16 master's theses that the university deposited in its own
    Zenodo community under CC BY 4.0, dated 2019 to 2022. The 110 theses dated 2023 or later
    are left out, because it cannot be shown that they were written without a text generator.
    Cleaned with the journal pipeline (`extract_journals.py`, `clean_journals.py`).
  - Geostat (added 6 Dec 2026): the site's terms allow any use, also commercial, with Geostat
    named as the source. 378,419 words were kept by the cleaner and 107,587 reach the corpus,
    because monthly releases and yearly editions repeat each other (805 documents removed as
    near-copies). Translated and third-party documents are left out. See `survey/geostat.md`.
  - Check against the official site (`scripts/matsne_fidelity.py`, 40 pages of all types): the
    crawl copy is identical to the site piece by piece; in the cleaned text 81 words in
    159,814 differ (about 1 in 2,000; mostly a space inside or between words).
  - Left out of the official acts by rule (`scripts/matsne_personal.py`,
    `survey/exclusions/matsne_personal_drops.tsv`): 194 documents that hold an 11-digit number
    (the form of a personal number; 195,951 words); 230 documents (287,940 words) and 142
    single paragraphs with the replacement character U+FFFD (letters lost on the official
    page). By hand: four draft bills (114,655 words), not adopted acts.
  - Wikiquote: quotations by authors who died before 1801 are out since 6 Dec 2026 (Old and
    Middle Georgian, the same rule as on Wikisource).
  - Not read by eye: no sample of the official acts was read after cleaning; the checks were
    by script.
  - Left out by hand (`survey/exclusions/corpus_manual_exclusions.tsv`): ten Wikisource works,
    273,237 words: old-style language (four authors born in the 18th century, and Platon
    Ioseliani) and two retellings (Greek myths, Bible stories).
  - Wikiquote: quotations by authors still in copyright or with no known year of death are
    out (`scripts/wikiquote_copyright.py`); 122 of 356 pages stay before duplicate removal.
  - Validation (`survey/corpus_validation.md`): invisible and private-use characters were
    removed at this step (1,285 paragraphs changed). No replacement characters, template
    braces or old-font text were found. Left in: about 1,300 words broken by a line-end
    hyphen in two Wikisource novels; headings as own paragraphs; a few hundred stray pipes
    and mixed-script words in Wikipedia; fragments in the Wikibooks software manuals.
    Samples of 15 documents per source were read for structure only; nobody on the project
    reads Georgian.

## Not decided yet

- Whether the share of legal text (41.9% on 7 Dec 2026) should be capped before training. Common-court and Supreme Court decisions are not used (personal data).
- The National Library is not asked for permission (user, 6 Dec 2026); its collections stay out.
- Where the human-written passage questions for the instruction model come from.
- Model size, vocabulary size and context length; these follow from the corpus size.

## Folders

| Folder | Content |
|---|---|
| `survey/` | `strict_shortlist.md` is the survey result; `wikimedia.md`, `government_public_domain.md`, `publishers.md`, `ocr_route.md`, `web_pointer.md` and `instruction_data.md` hold the details, with their data in the folders of the same name; `sources_checked.md` lists rejected sources; `exclusions/` holds the items to drop |
| `scripts/` | download, cleaning, tokenizer, pre-training and test scripts |
| `data/`, `models/` | downloaded text and model weights; laptop and Hopper only, not in git |
