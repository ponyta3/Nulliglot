# Search round 5: public-domain literature outside Wikisource, repositories, datasets, encyclopedias (7 Dec 2026)

Survey only. Nothing was downloaded for the corpus, no existing file was changed, no git, no
remote server. Probe files are in
`/private/tmp/claude-501/s/176278128122/scratchpad/round5/` (`dl/` data, `tools/` scripts). All
requests used the User-Agent `research-downloader/1.0`, 1.5 s apart, `robots.txt` read first.
The National Parliamentary Library was not probed.

"Measured" = counted today from the site's own files or metadata. "Estimated" = everything else,
with the basis given. No figure is a count after cleaning.

## Short answer

- Nothing large exists in these search areas under the strict conditions. New text that passes:
  about **0.2 million words** (estimated), all of it 19th and early 20th century fiction and drama.
- Every sizeable typed collection of public-domain Georgian literature on the web leads back to
  two places: the National Parliamentary Library (dropped) and the Ilia State University
  library e-books (answers 403 to our client). The other sites are either closed to automated
  access, forbid AI use, are commercial, or hold a few dozen short pieces.
- No university repository other than those already checked carries a per-item open licence.
  No rights-holder dataset of original Georgian text was found on Hugging Face (601 dataset
  entries read), GitHub, LINDAT or ParlaMint.
- Tens of millions of new non-legal words cannot be reached this way. See the bottom line.

## Passing candidates (sorted by estimated new words after overlap with Wikisource)

| Source | URL | Basis of right | Host terms and robots | Documents | Georgian words | How to fetch | Risks |
|---|---|---|---|---|---|---|---|
| ELTeC-geo, Georgian Novel Corpus (COST Action "Distant Reading", editor Irakli Khvedelidze, Ilia State University) | https://github.com/COST-ELTeC/ELTeC-geo | Public domain by author: all 16 authors died 1860 to 1944 (years from the project's Wikisource author table where present, otherwise from the ELTeC metadata or general knowledge, to be checked for G. Tsereteli, Mgaloblishvili and Tatarishvili: Chonkadze 1860, Ardaziani 1870, Kazbegi 1893, Ninoshvili 1894, G. Tsereteli 1900, Chavchavadze 1907, Purtseladze 1913, A. Tsereteli 1915, Lomtatidze 1915, Mgaloblishvili 1925, Aragvispireli 1926, Tatarishvili 1929, Kldiashvili 1931, Barnovi 1934, Gabashvili 1938, N. Lortkipanidze 1944). README: "All texts included in this collection are in the public domain. No claim to copyright or similar protections is made for the composition of the corpus, the collection and presentation of the metadata, or the transcription and encoding of the texts." Each TEI header links CC0 | GitHub; no restriction. Each file names its digital source and print edition in the header (documented) | 29 novels and long stories (measured); 21 are already in the corpus from Wikisource (title match against `data/clean/wikisource/metadata.tsv`), 8 are new | All 29: about 747,000 (estimated: plain files 13,993,068 bytes / 18.74 bytes per word, ratio measured on one file; the metadata column sums to 679,016 but repeats some values). **New: about 178,000** (same basis; metadata says 169,957) in 8 works: G. Tsereteli "პირველი ნაბიჯი" 58,000 and "მამიდა ასმათი" 15,800; Tatarishvili "მამელუკი" 23,900; Mgaloblishvili two works 39,200; Lomtatidze two works 26,800; N. Lortkipanidze "კერიასათვის" 14,500 | `plain/*.txt` (or `level1/*.xml`) from the repository, 8 files | The typed text was taken from the National Parliamentary Library e-books (12 files) or "National Parliamentary Library / Ilia State University" (16 files; link to library.iliauni.edu.ge/ebooks, digital edition 2004); 1 from "საქართველოს მაცნე". So the copy is free on GitHub, but its origin is the library the user dropped: the user must decide whether a third party's public-domain release of 8 texts is acceptable. Metadata has errors (the death year of Giorgi Tsereteli is given as 1894; some word counts repeated). Version 0.1.0, "level 1" encoding; one sample read by script only |
| GeorgDraCor, Georgian Drama Corpus (DraCor, same editor) | https://github.com/dracor-org/georgdracor | Public domain by author for 6 of 7 plays: Giorgi Eristavi (died 1864) 3 comedies, Zurab Antonov (died 1854) 2, Akaki Tsereteli (died 1915) 1. `corpus.xml` and each header: CC0, "In the public domain". The 7th play (Polikarpe Kakabadze, died 1972) is OUT | GitHub; no restriction. Sources named per file: National Parliamentary Library e-books, or theatrelife.ge ("Electronic archive of Georgian theater") | 6 plays | About 42,000 (3 files measured: 7,272, 9,531 and 8,430 Georgian words; the other 3 estimated from file size) | `tei/*.xml`, strip speaker labels and stage markup | Same origin question as above. Comedies of the 1850s: Tbilisi speech of the time, old spelling, and lines in Russian (Cyrillic), which the row filter removes. Overlap with Wikisource not checked (Eristavi and Antonov are not among the Wikisource authors in the corpus) |

Total passing: about 0.22 million new words (estimated), if the origin of the typed text is accepted.

## Doubtful (not counted)

| Source | URL | What was seen | Size if cleared | What must be confirmed |
|---|---|---|---|---|
| Ilia State University library e-books | https://library.iliauni.edu.ge/ebooks/ | Named in the ELTeC headers as the 2004 digital edition of classic prose (for example `/ebooks/tchola-lomthathidze-krebuli/`). The host answered **403 (Cloudflare block) to robots.txt and to our client**. Stopped | Unknown; probably the largest typed set of public-domain prose outside the National Library (guess: 1 to 3 million words, largely the same works as Wikisource) | The university's permission or its terms; nothing can be read without it. Not to be worked around |
| Burusi (personal blog of Tengiz Verulava) | https://burusi.wordpress.com/ | No terms of use on the blog; robots.txt allows. Sitemap shows 772 posts (measured; the sitemap is capped, older posts are missing). Mostly modern authors, translations (Baudelaire, Hayek, Plato, Nietzsche) and the owner's own articles. Posts by public-domain authors seen in the sitemap: Chavchavadze, Vazha-Pshavela, Gogebashvili, Uznadze, M. Javakhishvili, Iashvili, Takaishvili (about 20 slugs); one 2010 slug is "ilia-chavchavadze-17", so there are more | 0.1 to 0.3 million words (guess: 100 to 200 posts of about 1,500 words) | Each post's author and death year by hand; where the blogger took the text (not stated: poorly documented); overlap with Wikisource not measured. Low value for the work |
| Konrad Adenauer Foundation, South Caucasus office | https://www.kas.de/ka/web/suedkaukasus | **403 from its firewall**. Stopped. From general knowledge (not verified today) its publications carry CC BY-SA 4.0 | Small; Georgian publications are few and partly translated | Access; licence per publication; original language |
| The Kartvelologist (CC BY-ND), carried over from round 4 | openjournals.ge | 154 records, CC BY-ND | not re-measured | No-derivatives licence: doubtful by rule |

## Out, and why

Typed literature hosts (area A):

- **aura.ge**: 403 to robots.txt and to our client. Stopped.
- **litklubi.ge**, **el.ge**: no answer (connection fails); litklubi appears to be gone.
- **lib.ge**: the old electronic library no longer exists; the site is now a paid course academy
  ("Lib.ge – გიორგი კეკელიძის არაფორმალური განათლების აკადემია"); `/biblioteka/` is a description only.
- **library.accept.ge** ("ACCEPT! Library"): robots.txt carries "Content-Signal: search=yes,
  ai-train=no" and "ANY RESTRICTIONS EXPRESSED VIA CONTENT SIGNALS ARE EXPRESS RESERVATIONS OF
  RIGHTS". Forbidden for our purpose.
- **eon.ge** (PDF books): robots.txt blocks GPTBot, ClaudeBot, CCBot, Google-Extended and other
  AI crawlers by name; origin of the PDFs not stated.
- **lit.ge**, saba.com.ge: commercial e-book shops.
- **mcvane.ge**: entertainment site with user posts (jokes, horoscopes, amateur writing). Footer:
  "© 2026 Mcvane.ge ყველა უფლება დაცულია. საიტის დიზაინსა და კონტენტზე ვრცელდება საავტორო
  უფლებები." Classics are mixed in without editions or sources. The rules page speaks only of
  user conduct.
- **poetry.ge**: user portal (1,887 personal pages, measured), mostly living amateur authors;
  classic-author pages are user copies (Chavchavadze: about 25 items). No terms. Social-type
  content and undocumented copies.
- **orthodoxy.ge**: holds a few Chavchavadze essays under `/tserilebi/ilia/`, but the directory
  lists answer 403 and pages carry no navigation, so the set cannot be listed; church site,
  otherwise translations and old texts. Small.
- **saunje.ge**: enthusiasts' heritage site; its texts are 20th-century scholarship by authors
  still in copyright and Old Georgian chronicles; no licence.
- **nateba.webbreeze.net** (Open Society project on Georgian enlighteners): about 40 short
  compiled excerpts (about 250 words each) and 300 modern biographies with no licence.
- **iberiana.wordpress.com**, motivi.ge, ai-ia.info: mixed reposts, modern and Russian text.
- **TSU press (press.tsu.ge)**: the "books" are one-page catalogue flyers (the Kazbegi file:
  1 page, 164 words, measured). No licence on the site.
- **Rustaveli Institute of Georgian Literature (litinstituti.ge)**: robots.txt disallows our
  client. Stopped. Its GitHub organisation holds one repository: 70 poems by Lado Asatiani
  (died 1943), no licence, about the same poems as Wikisource. Negligible.

Corpora (areas A and C):

- **Georgian National Corpus** (gnc.gov.ge): search interface only, no download, footer
  "Copyright (C) GNC Project 2011 – 2026"; its server clarino.uib.no has "User-agent: *
  Disallow: /". The modern part is 1,993,022 tokens; the 202.7 million token reference corpus
  is web and newspaper text (sizes from its corpus list, measured).
- **Georgian Language Corpus, Ilia State University** (corpora.iliauni.edu.ge): no licence or
  terms; robots.txt disallows `/view_corpus/*`, the full-text view.
- **TITUS / ARMAZI** (also LINDAT item "TITUS Modern Georgian", about 600,000 tokens): "The
  texts must not be used for any kind of commercial usage"; scholarly use only. Mostly Old and
  Middle Georgian.
- **Hugging Face**: 601 dataset entries tagged or named Georgian were read through the site's
  API. All are web crawls, Wikipedia copies, translations, synthetic or instruction sets, speech,
  or have no card. `bartholomeo/georgian_books` is gated with no card; `foldl/deda-ena` is
  speech with machine transcripts, non-commercial; nothing from a rights holder.
- **BTU "georgian-language-ai-expanded-corpus"** (GitHub): "Controlled synthetic
  Georgian-language corpus". Synthetic.
- **ParlaMint**: no Georgian corpus (country list read from the project repository: GE absent).
- **UD Georgian GLC / GNC treebanks**: CC BY-SA, about 3,000 sentences, partly from Wikipedia;
  too small, and the licence is the annotators'.
- **ELRC-SHARE "Legal Georgian Crawling"** (CC0, 3 million tokens): a collector's crawl of legal
  sites. JRC Georgian sentiment set: news snippets of third parties. Leipzig, OPUS: as before.
- Project Gutenberg: its catalogue service answered 503; from general knowledge it has no
  Georgian-language books.

Repositories (area B):

- **dspace.tsu.ge**: 2,514 records harvested by OAI-PMH (1,503 with a Georgian title; 1,751
  articles, 519 theses, 94 books). **No record has a rights field** (measured).
- **eprints.iliauni.edu.ge**: robots.txt disallows `/cgi/` (the OAI interface); the policy page
  states no licence.
- **gtu.ge/book**: 403. Stopped.
- Caucasus International University repository page, University of Georgia thesis pages: no
  licence. Batumi, Kutaisi, Telavi and Samtskhe-Javakheti universities have no repository of
  their own that could be found; their items sit in openscience.ge (out since round 4).

Encyclopedias and educational resources (area D):

- **georgianencyclopedia.ge** (Academy of Sciences, encyclopedia "Sakartvelo"): bare "© 2026",
  no licence or reuse statement on the instruction and information pages.
- No openly licensed Georgian-original textbook or course collection was found. Typed
  public-domain reference works outside the National Library were not found.

## Could not be checked

- Kaggle and the CLARIN VLO / ELG catalogues were searched only through a web search engine
  (nothing found), not through their own interfaces.
- The full post list of Burusi (the sitemap is capped).
- Whether the 21 ELTeC texts that overlap Wikisource are better copies than the Wikisource ones.

## How the search was done

- Read first: README, `sources_checked.md`, both round 4 files, `wikimedia.md`,
  `strict_shortlist.md`, `publishers.md`, the Wikisource summary and author table.
- About 60 page requests on 35 hosts; one OAI-PMH metadata harvest (dspace.tsu.ge, 26 requests);
  Hugging Face and GitHub APIs; 18 web searches. Files fetched: the ELTeC metadata table and 3
  sample files, 3 DraCor plays, one TSU press PDF.
- Overlap: ELTeC titles matched by script against the 1,517 Wikisource literature titles.

## Limits

- Nobody read the Georgian text; language and quality were judged by script and structure.
- Word figures for the passing sources rest on one sample file (ELTeC) and three (DraCor).
- Web search engines index Georgian sites poorly; a small private site with typed classics may
  have been missed. None of realistic size is known.

## Bottom line

This round adds at most about 0.2 million words that pass (8 novels and 6 plays released as
public domain on GitHub, whose typed text originally came from the National Library and Ilia
State University), plus perhaps 0.1 to 0.3 million from one undocumented blog if the user wanted
it. The pools that would matter are closed: the National Library's typed collection (dropped),
the Ilia State University e-books (403), the two national corpora (no download, robots
disallow), and theses and repository items with no licence. Together with round 4, the
realistic total of new non-legal text still reachable under the conditions as written is well
under 1 million words; tens of millions are not available without changing a condition or
obtaining a permission (Ilia State University library, National Science Library, National
Library).
