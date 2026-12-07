# Search round 4: scholarly and book sources (7 Dec 2026)

Survey only. Nothing was downloaded for the corpus and no existing file was changed. Probe
files (metadata harvests, 20 sample PDFs, page copies) are in
`/private/tmp/claude-501/s/176278128122/scratchpad/round4_scholarly/` (`dl/` data, `tools/`
scripts). All requests used the User-Agent `research-downloader/1.0`, at least 1.5 s apart per
host, with `robots.txt` checked first.

"Measured" = counted today from the site's own metadata or from a sample file. "Estimated" =
record count times a sample mean; no figure is a count after cleaning.

## Short answer

- The journal route is nearly exhausted. One new platform passes: three journals of Gori State
  University (about 1.5 to 2.2 million words, estimated). Everything else that passes is under
  0.15 million words each.
- Passing candidates together: about 1.7 to 2.5 million words (estimated). This is far from the
  16 million asked for.
- The only large pool is the national repository openscience.ge (about 2,600 Georgian theses
  dated before 2023, plus books), but its items carry no licence on the site. A CC BY 4.0 tag
  exists only in the DOI metadata of 393 items. It stays doubtful until the National Science
  Library confirms who chose that licence.
- The doubtful journals (Journal of Law, Economic Profile, Vectors, Herald of Law) add up to
  about 3 to 3.5 million words if all were cleared.

## Passing candidates (sorted by estimated Georgian words)

| Source | URL | Licence and where stated | Who set it | Years | Documents | Georgian words | Access | Risks |
|---|---|---|---|---|---|---|---|---|
| Gori State University, three journals: History, Archaeology, Ethnology (HAE); Philological Researches (NJ); Economics, Business and Administration (bu) | http://sciencejournals.ge/ | "Journal "History, Archaeology, Ethnology" by Gori State Teaching University is licensed under a Creative Commons Attribution 4.0 International License." Same sentence for NJ and bu. It is a block shown on every page of the journal, including the article page (seen on `/HAE/about`, `/NJ/about`, `/bu/about` and `/HAE/article/view/178`) | Publisher (the university) | 2017 to 2026 | 863 records, 767 with a Georgian title: HAE 446, NJ 277, bu 44 (measured) | 1.5 to 2.2 million (estimated: 10 PDFs gave 29,290 Georgian words, mean 2,929, median about 1,990; 767 x 2,929 = 2.25 million before cleaning) | OAI-PMH `http://sciencejournals.ge/index.php/index/oai` (or per journal `/index.php/HAE/oai`, `/NJ/oai`, `/bu/oai`); PDF at `/article/download/<id>/<galley>` | The statement covers the journal as a whole; the per-record rights field says only "Copyright (c) year, journal name". This is the same situation as the older Yearbook of Kartvelian Linguistics articles, except that here the sentence is printed on each article page. 1 of 10 sampled PDFs was an English article under a Georgian title. 2 of 10 use the old AcadNusx font for part of the text. Site is http only. Translation sections not checked |
| Globalization and Business (European University) | https://eugb.ge/index.php/111 | Per record CC BY-SA 4.0 on 126 of 367 records; About page: "Copyrights are ensured under the CC BY-SA 4.0 license" | Publisher | 2018, 2023 to 2026 | 126 BY-SA records (measured); Georgian share unknown, 1 of 2 sampled PDFs was Georgian | about 0.1 million (estimated: about 30 Georgian articles x 3,300) | OAI-PMH `https://eugb.ge/index.php/111/oai` | 214 other records carry CC BY-NC-SA and stay out. All titles in the feed are English, so Georgian articles must be found by script after download. Recent issues look English |
| Text and Interpretation (Tbilisi State University) | https://interpretation.tsu.ge/index.php/main | Per article, on the article page: "ეს ნამუშევარი ლიცენზირებულია Creative Commons Attribution 4.0 საერთაშორისო ლიცენზიით"; also in the record's rights field | Publisher | 2023 to 2025 | 67 records, 63 with CC BY 4.0 and a Georgian title (measured) | 0.05 to 0.1 million (estimated: 1 Georgian PDF had 1,484 words; 1 of 2 sampled files was English) | OAI-PMH `https://interpretation.tsu.ge/index.php/main/oai` | Short articles; some files are English versions. The earlier round looked for this journal at openjournals.ge and found no records |
| Civilization Researches (Tbilisi State University) | https://civilizationresearches.journals.humanities.tsu.ge/index.php/civilizationresearches | Per record CC BY 4.0 on all 9 records (measured in the feed; article page not opened) | Publisher | 2023 | 9 records, 8 with a Georgian title | about 0.03 million (estimated, no PDF sampled) | OAI-PMH on the same address | Very small; language of the full text not checked |

Total passing: about 1.7 to 2.5 million words (estimated).

## Doubtful (not counted as passing)

| Source | URL | What was seen | Size if cleared | What has to be confirmed |
|---|---|---|---|---|
| openscience.ge, "Digital Repository of Georgian Scientific Works" (National Science Library; DSpace) | https://openscience.ge/ | 3,428 records (measured, OAI-PMH); 3,116 in Georgian: 2,463 master's and about 185 doctoral theses (2,567 dated 2015 to 2022), about 270 articles, 85 books. No record has a licence in its rights field; item pages show only the repository's end-user agreement. The policy text says: "The use and reuse of materials depend on the license under which the item is deposited. The repository recommends the use of the Creative Commons Attribution International 4.0 (CC BY 4.0) license". Separately, the DOI metadata at DataCite gives CC BY 4.0 for 393 items (372 with a Georgian title: about 210 articles, 58 books, 28 doctoral theses of which 25 are dated 2023 or later) | 393 tagged items: 3 to 6 million (estimated; one sampled book has 678 pages and about 185,000 words, in the old AcadNusx font). All pre-2023 theses: tens of millions, not estimated further | Whether the CC BY 4.0 in the DOI metadata was chosen by the depositor (author or institution) or is a default set by the library. Without that, the items have no licence. The theses have none at all |
| Journal of Law (Tbilisi State University) | https://jlaw.tsu.ge/index.php/JLaw | 360 records carry CC BY-SA 4.0 per article (measured; 339 with a Georgian title); the article page says "This work is licensed under a Creative Commons Attribution-ShareAlike 4.0 International License". The Copyright page read today has no Creative Commons wording at all. DOAJ still lists the journal as CC BY-NC-ND (measured today) | about 2 million (earlier estimate) | The conflict is now between the article pages and DOAJ. The site footer also carries injected gambling links, so the site may be compromised. Needs the editors' answer |
| Economic Profile (Central University of Europe, Kutaisi) | http://economicprofile.org/ | About page: "„ეკონომიკური პროფილის" ლიცენზირება Creative Commons Attribution 4.0 საერთაშორისო ლიცენზიის მიხედვით (CC BY 4.0)"; DOAJ: CC BY. No licence on article pages or in the 3 sampled PDFs. 31 issues, about 420 articles (estimated from article numbers) | about 0.6 to 0.8 million (estimated: samples had 0 readable, 3,042 and about 900 words) | Licence is for the journal only. Old issues are in the AcadNusx font. Each article has a Georgian and an English file, and some authors are foreign (a Nigerian paper has a Georgian file), so part of the Georgian text is translated. Two-column layout with line-end hyphens |
| Herald of Law (Union of Law Scientists) | https://heraldoflaw.com/ | Colophon of issue 6: "ჟურნალში ნაშრომები ქვეყნდება – creative commons ლიცენზიით (CC BY CA)" ("CC BY CA" is not a licence name); home page shows a CC BY-SA 4.0 image link; footer says "ALL RIGHTS RESERVED" | about 0.25 to 0.35 million (13 issues; issue 6 has 29,257 Georgian words, measured) | Which licence is meant. Issues hold Georgian and English versions of each article, and several authors are German or Ukrainian (translated) |
| Vectors of Social Sciences (Georgian National University SEU) | https://vectors.ge/ (data from https://admin.vectors.ge/api/) | About text: "ჟურნალში ნაშრომები განთავსდება – creative commons ლიცენზიით, კერძოდ Creative Commons Attribution (CC BY) 2.0 ლიცენზიით"; DOAJ: CC BY. Nothing in the sampled issue PDF | about 0.3 million (11 issues, 2021 to 2026, each with a Georgian and an English PDF; issue 4 has 26,744 Georgian words, measured) | Licence is for the journal only, not printed in the issues. Which language version is the original is not stated |
| Innovative Economics and Management (Batumi) | https://iem.ge/ojs/index.php/journal | Footer "Creative Commons «Attribution» 4.0 WorldWide"; per record CC BY 4.0 only on 45 English records of 2025 and 2026 | under 0.1 million | The 86 records with a Georgian title (2020 to 2022) have no licence, and the one sampled file was mostly English with a Georgian summary |
| Zenodo deposits by single authors (outside the BTU community) | zenodo.org | 644 non-thesis records tagged Georgian (measured through DataCite): about 150 are Russian-language works of one author, 68 are one author's notes of 2026, the rest are scattered self-deposits, many dated 2023 or later | under 0.2 million | Whether each depositor holds the rights to articles already published in journals. Not worth the work |

## Checked and out

- openjournals.ge, whole platform (8,381 records in 73 journals, measured): every journal with
  CC BY or CC BY-SA on its records is already in the corpus or listed above. No licence on the
  records of: Contemporary Issues of Literary Studies (437), mpe (301), Intellect (193),
  Literary Researches (177), papers (157), Diplomacy and Law (102), Logos, Sjani, Critique,
  Air Transport, taas and the other small titles. Non-commercial: nbi (BY-NC-SA), ijml
  (BY-NC), Phasis (BY-NC). CC BY-ND, recorded apart as doubtful by rule: The Kartvelologist
  (154 records). Defense and Science has CC BY but is English.
- University of Georgia press (publishing.ug.edu.ge, 109 books, 98 Georgian): the site footer
  says CC BY 4.0, but the book itself prints "ყველა უფლება დაცულია" (all rights reserved) and
  the PDF is a 15-page preview. The economics series is translations.
- Georgian Technical University: Works (shromebi.gtu.ge) and Transport and Machinebuilding
  (journaltm.gtu.ge) are CC BY-NC 4.0 (seen in search results, sites not opened).
- Georgian Source-Studies (geo.sourcestudies.ge): CC BY-NC.
- No licence statement found: Sokhumi State University portal (journals.sou.edu.ge, 3 titles),
  Batumi State University (ojs.bsu.edu.ge, 3 titles), Environment and Society (es.tsu.ge),
  Georgian Institute of Politics, Civil Society Foundation, National Academy of Sciences site,
  Telavi State University.
- LaZAR archive of the German library network (6,163 Georgian-tagged DOIs): images, sound and
  scanned field notes, half of it CC BY-NC-SA. No text layer.
- DOAJ: 8 journals with Georgian as a language and 12 published in Georgia (measured). All are
  already in the corpus or listed above.
- Caucasus Journal of Social Sciences and the other University of Georgia journals: English.

## Could not be checked

- OAPEN (library.oapen.org): HTTP 403 to the search request. Stopped. DOAB was not tried again.
- journals.4science.ge and journals.atsu.edu.ge: timed out twice today. The earlier round found
  4science CC BY-NC-ND as a whole.
- gfsis.org.ge: HTTP 403.
- Zenodo: its `robots.txt` disallows `/api` (only `/api/records/*/files` is allowed), so its
  search was not queried; the record list came from DataCite. Note: `scripts/download_zenodo.py`
  uses that search address.
- Seven guessed university journal hosts do not exist (journals.seu.edu.ge, journals.cu.edu.ge
  and similar).

## How the search was done

- DOAJ search API (language Georgian; publisher country Georgia).
- OpenAlex: journals with country Georgia, and all works tagged Georgian grouped by licence
  and by journal (34,450 works; 887 CC BY, 2,204 CC BY-SA). This is how the Gori journals were
  found.
- DataCite: all DOIs tagged Georgian (7,609), by repository and licence.
- OAI-PMH metadata harvests: openjournals.ge (84 requests), openscience.ge (35),
  sciencejournals.ge (9), eugb.ge (4), iem.ge (3), interpretation.tsu.ge (1), University of
  Georgia press (2). These are more than "a handful of pages" for three sites; they are
  metadata only, through the interface made for harvesting.
- 20 PDFs opened with PyMuPDF for the text layer and word counts.

## Limits

- Word figures rest on 1 to 10 files per source.
- Nobody read the Georgian text; language was judged by script.
- Translations inside the passing journals were not checked.
- When the Gori licence sentence was first put on the site is not known.
