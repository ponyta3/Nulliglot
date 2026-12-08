# Georgian sources already checked

One row per source, so that none is looked at twice. The conditions are in `../README.md`.

## Left out

| Source | Checked | What it is | Why it is out |
|---|---|---|---|
| BTU Georgian research corpus | 4 Dec 2026 | Reported as over 7 billion tokens inside a research environment; about 12 million tokens released publicly | The public set is CC BY-NC (non-commercial). The larger corpus is not released. Sizes are from the user's note, not measured by us. |
| CulturaX, Georgian part (`uonlp/CulturaX`, `ka`) | 4 Dec 2026 | Multilingual collection built from mC4 and OSCAR web crawls; 7 files, 8.86 GB; gated on Hugging Face | Web crawl with a licence from the collector only; the sites the text was taken from gave no licence. Not downloaded. |
| FineWeb-2, Georgian part (`HuggingFaceFW/fineweb-2`, `kat_Geor`) | 4 Dec 2026 | Multilingual web crawl from Common Crawl; 2 files, 6.8 GB; ODC-BY | Web crawl with a licence from the collector only. Not downloaded. May be used only as a list of websites to look for publishers with their own open licence, as was done for Telugu. |

Decided by the user on 4 Dec 2026: these three stay out, and the conditions hold for every
step of the Georgian work.

## Checked on 4 Dec 2026 (second round): legal sources of `mewmeters/georgian-web-dedub-filtered`

The dataset is a web crawl with a licence from the collector only, so it is not a source by
itself. Its legal parts were checked one by one, because laws and court decisions are official
documents under Article 8(1)(a) of the copyright law.

| Source | Checked | What it is | Result |
|---|---|---|---|
| `legali` (legali.ge) | 4 Dec 2026 | Court judgments republished by a private website: 105,072 documents and 215.6 million Georgian words in the raw crawl (116.3 million in the filtered version) | Out. The site's terms forbid automated collection and any reproduction of its database; Georgian law gives a database maker a 15-year right against extraction of a significant part (Article 54). Every text in it comes from a court's own site. Details in `legali.md`. Nothing was cleaned |
| `ecd-court`, `const-court` | 4 Dec 2026 | Common-court and Constitutional Court decisions | See `courts.md` |
| `matsne` | 4 Dec 2026 | Legislative Herald | See `matsne.md` |

What `legali` points to: the Supreme Court's own site (supremecourt.ge), not covered by any
other source. In the crawl its decisions are 63,087 documents and 101.7 million words, about
half of them rulings that an appeal is inadmissible. Not fetched.

## Checked on 6 Dec 2026 (third round): non-legal sources asked for by the user

| Source | What it is | Result |
|---|---|---|
| Zenodo, Georgian-language open records (489; 475 CC BY 4.0) | 126 master's theses deposited by Business and Technology University in its own community, 47 books, 72 conference papers, 34 preprints | Theses: licence passes (set by the university). 16 are dated 2019 to 2022 (154,918 Georgian words in the text layer, not cleaned); 110 are dated 2023 to 2026 and stay out, because it cannot be shown that they were written without a text generator (condition: no synthetic text). The 16 are in the corpus since 6 Dec 2026 (`scripts/download_zenodo.py`, journal cleaner; 126,677 words). Books are mostly Russian; the preprints are one author's notes of 2026: out |
| Free story books, school textbooks, online libraries (StoryWeaver, el.ge, lib.ge, litklubi) | | Out, as found on 4 Dec: no open licence, or translations (StoryWeaver) |
| Voice of America articles about Georgia without a byline (3,822 articles, 939,130 words) | group "cannot be told" | Out: public domain, but not shown to be original |
| Geostat (geostat.ge) | releases, publications, methodology | In the corpus since 6 Dec 2026: licence passes (terms page: any purpose, also commercial, with Geostat named). 378,419 words cleaned, 107,587 after the removal of repeats; translated and third-party documents out. See `geostat.md` |
| National Library typed collections | | Out. Usable only with written permission from the library; the user decided on 6 Dec 2026 not to ask. Nothing downloaded |

## Checked on 7 Dec 2026 (fourth round): wide search for non-legal text

Asked for by the user (aim: 50 million non-legal words). Full findings:
`search_round4_scholarly.md` and `search_round4_public_media.md`.

| Source | Result |
|---|---|
| Globalization and Business; Text and Interpretation; Civilization Researches | In (per-article CC BY or CC BY-SA): 97 articles, 172,601 words |
| Gori State University, three journals (sciencejournals.ge) | Out by the per-article rule: CC BY 4.0 is stated for each journal as a whole and printed on every article page, not in the article's own record. 1.5 to 2.2 million words (estimate). Dropped by the user on 7 Dec 2026 |
| openscience.ge (National Science Library repository) | Out: theses carry no licence; CC BY 4.0 appears only in DOI metadata for 393 items and it is not shown who set it |
| State Audit Office reports; Public Defender reports | Out: "all rights reserved" on the body's own site; not clearly official documents under Article 8(1)(a) |
| Journal of Law (TSU), Economic Profile, Herald of Law, Vectors of Social Sciences | Out: licence statements conflict or are journal-wide only |
| Georgian Wikinews and Wikivoyage test projects, ge.boell.org CC BY posts | Pass, but about 0.06 million words together and partly translated: not added |
| News sites, NGOs, ministries, National Bank, Parliament records | Out: no licence, all rights reserved, reuse by consent only, or automated access refused |

Note: Zenodo's robots.txt disallows its search address, which `scripts/download_zenodo.py`
used on 6 Dec. The script is not to be run again as it is.

Decided by the user on 7 Dec 2026: the Gori journals, the State Audit Office and Public Defender
reports, and the theses without a licence are dropped. The conditions are not loosened.

## Checked on 7 Dec 2026 (fifth round): public-domain literature, other repositories, datasets

Full findings: `search_round5.md`.

| Source | Result |
|---|---|
| ELTeC-geo (Georgian Novel Corpus) and GeorgDraCor on GitHub | In, by the user's decision of 7 Dec 2026: public-domain authors (died 1854 to 1944), released by the two projects without any claim (public domain statement, CC0). The projects name the National Library e-books as the origin of the typed text; nothing was taken from the library's site. Cleaned by `scripts/clean_github_lit.py`: 35 works, 756,991 words before the removal of works already in Wikisource. One play is out (Kakabadze, died 1972) |
| Ilia State University library e-books | Out: refuses automated access (403) |
| Other literature sites (aura.ge, litklubi.ge, el.ge, lib.ge, poetry.ge, mcvane.ge, eon.ge, library.accept.ge) | Out: access refused, gone, rights reserved, AI training refused in robots.txt, or undocumented user copies |
| Georgian National Corpus, Georgian Language Corpus (Ilia State), TITUS / ARMAZI | Out: no download, no licence, or non-commercial |
| Hugging Face Georgian datasets (601 entries), ParlaMint, UD treebanks | Out: crawls, Wikipedia copies, translations, synthetic, or tiny |
| dspace.tsu.ge, eprints.iliauni.edu.ge, GTU e-library, georgianencyclopedia.ge | Out: no licence on any item, or access refused |

Result of rounds 4 and 5: no further non-legal source of any size passes the conditions.
