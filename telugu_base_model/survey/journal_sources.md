# Seven suggested sources: research journals, Zenodo, Mauritius (3 Dec 2026)

Checked against the same rules as the other surveys. Only Sahithi Vani is taken (81,002 words). Everything usable together is about 0.2 to 0.3
million words.

| Source | Licence | Telugu text found | Verdict |
|---|---|---|---|
| Sahithi Vani (sahithivani.com), monthly Telugu research journal, since April 2026 | CC BY 4.0, stated by the publisher in the copyright policy, the open-access policy and the footer; authors keep copyright | 62 posts as Unicode web pages, 81,002 Telugu words; about 7 articles a month | Passes. Downloaded (`data/raw/sahithivani/`) |
| IJCRT (ijcrt.org) | CC BY 4.0, authors keep copyright (journal policy page) | Search found only English papers about Telugu; the site has no list by language | Not usable now: Telugu papers cannot be listed |
| JETIR (jetir.org) | CC BY 4.0, authors keep copyright (journal policy page, as reported by web search) | Same as IJCRT; the site refuses automated access | Not usable now |
| International Journal of Academic Research (ijar.org.in, Likhitha Publications) | CC BY 4.0 on its Zenodo records; no statement on its own site | 5 Telugu articles on Zenodo (46 records in all); 3 extract as Unicode (about 9,700 words), 2 are old-font | Passes, tiny |
| Indian Journal of Multilingual Research and Development | CC BY 4.0 on every article | 121 articles, all tagged English; 4 mention Telugu | Nothing to take |
| Mahatma Gandhi Institute, Mauritius | No licence statement | Beginner workbooks: 423 Telugu words in a 16-page workbook, with broken vowel signs | Fails |
| Ch. Savithri, తులనాత్మక అధ్యయనం (Zenodo 14941856) | CC BY 4.0, uploaded by the author | 178 pages in an old font with no names; no Unicode text | Passes on licence; needs font conversion; perhaps 30,000 to 40,000 words |

## Zenodo as a whole

Several of these came from Zenodo, so all of it was searched: 182 Telugu records, 177 under
CC BY 4.0.

- 110 are Auchithyam articles, already in the plan.
- 72 are other items. 35 PDFs were downloaded and tested (`pymupdf` text layer):

  | Text layer | PDFs | Telugu words |
  |---|---|---|
  | Clean Unicode | 10 | 91,289 |
  | Unicode with broken vowel signs or conjuncts | 13 | 100,047 |
  | Old font or scan | 12 | not extractable |

  The largest clean items are a dissertation on journalists in the Telangana movement
  (54,516 words) and two books by Kotthireddy Mallareddy.
- Not usable whatever the licence: 12 working papers by one English author issued in Telugu
  (translations), a translated psychotherapy handbook, a betting advertisement, speech and
  image datasets, and conference volumes re-uploaded by one contributor.

## Concerns with pay-to-publish journals (IJCRT, JETIR, IJAR)

The licence is granted by the journal and the author, which meets the rule. But these
journals publish for a fee with light checking, so an article can contain text copied from
books still in copyright, and the licence does not cover that. Nobody on the project reads
Telugu, so this cannot be checked by reading.
