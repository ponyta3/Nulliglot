# Telugu sources already checked (as of 3 December 2026)

One list of every source looked at in the three searches (`strict_shortlist.md`,
`round2_search.md`, `web_pointer.md`), so that a new search can skip them. Details and sizes
are in those files.

## In use or planned

| Source | State |
|---|---|
| Telugu Wikisource, proofread and validated pages | Cleaned |
| Telugu Wikipedia | Cleaned |
| Telugu Wikibooks, Telugu Wikiquote | Cleaned |
| Factly Telugu (factly.in) | Cleaned; posts with an English twin left out |
| `spveerapaneni.blogspot.com` (free software blog) | Cleaned |
| Auchithyam research journal (auchithyam.com) | Cleaned, 1.16 million words |
| Sahithi Vani research journal (sahithivani.com) | Cleaned |
| Ammanudi monthly (Internet Archive), the 14 issues of March 2018 to November 2019 that print the publisher's CC BY-SA notice | Cleaned, 0.25 million words; the other 81 issues left out (licence set on the Archive page only) |
| Telangana Department of Language and Culture, 34 books on Wikimedia Commons | Cleaned (5 Dec 2026): 19 books, 0.53 million words, of which 16 books (0.33 million) are not on Wikisource; 12 need the scan route, 1 malformed, 2 left out |
| Author-released books on Wikimedia Commons with a permission ticket (Syed Naseer Ahamed, Vavilala Somayajulu, P. Jojayya and others), 76 files | Cleaned (5 Dec 2026): 31 books, 0.87 million words, of which 28 (0.73 million) are already in the Wikisource set and 3 (0.14 million) are new; 22 need the scan route, 7 not downloaded, 3 malformed, 13 left out |
| Authors' own uploads on the Internet Archive (account name matches the author) | Checked (5 Dec 2026): 11 items, none usable as converted text; 6 go to the scan route |
| Digital Library of India Telugu scans on the Internet Archive (18,221 books), public-domain ones | Planned, OCR |
| Telugu Wikisource scan pages not yet proofread | Planned, OCR |

## Decided on 3 December 2026

- **Added to the OCR run:** Assembly debates of Andhra and Hyderabad, 1952 to 1965 (scans).
  Located 4 December 2026 on the Internet Archive (Digital Library of India scans, language
  tag "mul"): 553 items titled Andhra / A P Legislative Assembly Debates or Questions and
  Answers, dated 1952 to February 1959; nothing for 1960 to 1965. Items dated before
  1 October 1953 (151) are left out: Andhra State did not exist yet, and the two sampled are
  Hyderabad Assembly volumes in Urdu, English and Hindi under the Andhra title. Of the rest,
  53 are second scans of the same sitting. List: `survey/assembly_debates/debates.tsv`
  (349 volumes, about 29 thousand pages estimated). Four sampled volumes of 1954 to 1958 are
  mainly Telugu with English motions; volumes of October 1953 to October 1956 may still
  include Hyderabad ones, so each volume is kept or dropped by its measured Telugu yield after
  reading. The official Andhra Pradesh and Telangana legislature sites answer 403 to
  automated requests and were not used.
- **Accepted:** books uploaded to the Internet Archive by the author's own account under an
  open licence. Uploads by volunteers are not accepted.
- **Left out:** Andhra Bharati (andhrabharati.com), `telugusahityam.com`, Prajasakti and Nava
  Telangana (contradictory licence terms), Veekshanam monthly (licence set by an uploader),
  newspapers and magazines before 1966 (Andhra Patrika, Bharathi, Gruha Lakshmi and others),
  Project Gutenberg (six novels by Mahidhara Ramamohan Rao), IndicVoices Telugu transcripts,
  DIKSHA school material, StoryWeaver Telugu, SANKALPA journal.

## Checked on 3 December 2026: journals and Zenodo (`journal_sources.md`)

- **Nothing useful:** IJCRT and JETIR (CC BY 4.0, but Telugu papers cannot be listed), Indian
  Journal of Multilingual Research and Development (no Telugu text), Mahatma Gandhi Institute
  Mauritius (no licence, beginner workbooks).
- **Passes but tiny:** International Journal of Academic Research (5 Telugu articles), Ch.
  Savithri's book (old font), SVLNS GDC Multidisciplinary Journal (about 8 articles).
- **All of Zenodo** was searched for Telugu: 182 records; apart from Auchithyam, about 0.1 to
  0.2 million extractable words.
- **In use:** Sahithi Vani (sahithivani.com), CC BY 4.0, 78,038 words after cleaning.

## Rejected: large web collections (licence from the collector only)

Sangraha (verified, unverified, synthetic), HPLT 2.0 and 3.0, FineWeb-2, IndicCorp v2,
IITB-IndicMonoDoc, WMT News Crawl, GlotCC, MADLAD-400, OSCAR, CC-100, CulturaX, Glot500,
Leipzig corpora, `telugu_wac_corpus`.

## Rejected: all rights reserved or no licence

- **News and media:** Eenadu, Sakshi, Andhra Jyothy, Namasthe Telangana, Andhra Prabha,
  Vaartha, Surya, Andhra Bhoomi, BBC Telugu, The Wire Telugu, News18 Telugu, Asianet News
  Telugu, Filmibeat, Oneindia, Samayam, ABP Desam, TV9, 10TV, V6, NTV, HMTV, TV5 and the other
  news, film and gossip sites in the web collections (2,176 websites checked, list in
  `web_pointer/licence_check.tsv`).
- **Literary sites and magazines:** Kathanilayam, eemaata, Koumudi, Saaranga, Sirimalle,
  Sanchika, Vihanga, Neccheli, Gotelugu, Misimi, pustakam.net, Bhavaveena, Dravidi, Maalika,
  Chandamama, Pratilipi, Kinige.
- **Institutions:** Tirumala Tirupati Devasthanams ebooks, Vikaspedia, All India Radio,
  Publications Division, the Telangana government magazine, Telugu Akademi, SCERT, Telugu
  University, the open-university repositories, the agricultural universities, Sundarayya
  Vignana Kendram, school textbooks.
- **Legislatures:** Andhra Pradesh and Telangana Assembly debates, 1966 to 2024 (permission
  required).

## Rejected: non-commercial or restricted licence

Kottapalli children's magazine, Swecha's Chandamama stories and `wiki.swecha.org`, LDC-IL
Telugu corpus, EMILLE, the Chicago dictionaries, all IIIT Hyderabad LTRC sets, Shodhganga
theses, Bharatavani, PARI, telugubhagavatam.org, personal blogs under CC BY-NC-SA
(madhuravaani, kothavakaya, maanasasanchara, blog.mpradeep.net), poojalu.com.

## Rejected: translated, synthetic or not Telugu

Sangraha synthetic, NVIDIA Nemotron Indic sets, the translated BabyLM set, Telugu Alpaca,
Dolly and Aya instruction sets, generated story sets, Press Information Bureau and other
parallel government text, the Marxists Internet Archive, Bible and religious translation
sites (ebible.org, wordproject.org, door43.org, vanipedia.org, jw.org), the Actualidad blog
network (machine-translated from Spanish), government orders on the Internet Archive (in
English).

## Rejected: corrupted, undocumented or copies

`opentelugu/telugu-history-public-domain` (damaged OCR), the existing OCR text of the Digital
Library of India scans, re-uploads of Wikipedia, `harsha-desaraju/telugu-text` and similar
sets with no card. All 1,628 Telugu datasets on Hugging Face and 595 on Kaggle were listed;
none passes except copies of Wikipedia and Wikisource.

## Not checked yet (places a new search could look)

- National Digital Library of India, HathiTrust, British Library Endangered Archives, State
  Central Library Hyderabad (about 10,000 digitised Telugu books, not online)
- Open-access journal listings (DOAJ, ROAD) for more journals like Auchithyam
- GitLab, CLARIN, ELRA, Bhashini
- Nadustunna Charithra magazine (74 issues announced under CC BY-SA in 2015; text not found)
- Sites that did not answer: FreeGurukul, Media Academy of Telangana, Visalaandhra
- The 169 websites in the web collections that refused automated access

## Checked on 6 December 2026: Telugu parts of multilingual datasets

Taking only the Telugu records of a multilingual collection is within the rules (the rule is
about the text and the models used).

- **Accepted:** Room-Across-Room (RxR) Telugu directions, one per path, 768,543 words;
  Crossmodal-3600 Telugu captions, 50,135 words. Both written directly in Telugu, CC BY, Google.
- **Left out:** XOR-TyDi Telugu questions (tiny; from TyDi QA, kept clean as a possible test set).
- **On hold:** Vaani Telugu transcripts (gated, not sampled, spoken register with inline tags).

## Checked on 7 December 2026: Internet Archive beyond the Digital Library of India set

The Archive lists 714,499 Telugu texts; 17,583 are the Digital Library of India (DLI) items used
so far. Of the other 696,916, 13,415 are dated 1965 or earlier.

- **Started (accepted class: government work published by 1965):** official Andhra Pradesh
  Assembly proceedings, collection `andhrapradeshlegislature` (2,914 sittings, 1952 to 2024,
  scans of sessions.aplegislature.org). 439 items for 408 sittings from 1 October 1953 to 1965
  that are not yet in the cleaned text are being read (`survey/assembly_debates/legislature_items.tsv`,
  sets leg1 to leg4). Left out: 120 items before 1 October 1953, 192 sittings already in the
  cleaned text from the DLI volumes, 2,163 items after 1965 (the public-domain mark on those is
  the uploader's, not the government's).
- **Leads, not started:**
  - Universal Library scans (`universallibrary`), 2,821 Telugu items dated to 1965, about 402
    thousand pages, nearly all with a named author. Needs the author check of the book pool and
    a duplicate check against the DLI items (many are the same Million Books scans).
  - `telugu-library` collection, 1,857 items dated to 1965, Telugu titles and authors; includes
    translations and authors still in copyright, so the same author check applies.
  - Public-domain drama and verse inside the DLI set, left out of the book pool only because
    prose was preferred: drama about 6.8 million raw words, verse about 11.9 million.
- **Still out (decision of 3 December):** magazines and newspapers before 1966 (Zamin Ryot,
  Bharathi, Andhra Patrika, Gruha Lakshmi, Andhra Mahila, Chandamama; about 4,000 issues in the
  JaiGyan and magazine collections): the contributors' death years are not known.

Universal Library, first look (7 December 2026): 9,447 Telugu items outside the DLI identifiers,
about 1.35 million pages. Titles and authors are romanised there and in Telugu script in the DLI
table, so neither the duplicate check nor the author check can be done by plain comparison; the
author table of 29 November (Wikidata death years) was not kept and has to be rebuilt first.
Drama list ready: `survey/ocr_pool/drama.tsv` is to hold the keyword-confirmed public-domain
drama books of the DLI set chosen with the book-pool rule (not started).
