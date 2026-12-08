# Validation of the assembled Georgian corpus

Written by `scripts/corpus_validate.py` from `data/final/`: 147,281 documents, 58,057,235 Georgian words, 1,430,927 distinct word forms. Independent of the cleaners: it reads only the final text.

"Words affected" = Georgian words of the paragraphs that hold the problem (for the glued-word test and the character classes: see the table). Shares are of the source's words.

## Findings and judgments (written by hand, 4 Dec 2026)

State of the sources at this run: Wikipedia, Wikibooks, Wikiquote, Wikisource and the journals as
cleaned on 4 Dec 2026; Voice of America still the first run from the MOT archive (the copy fetched
again from the site was not on disk yet). The figures below are from this run and change when a
source is rebuilt; the tables under this section are rewritten by every build, this section is not.

Nobody on the project reads Georgian: "read by eye" means structure (sentences, punctuation,
headings, debris), not the language.

### Fixed in the corpus build (`corpus_dedup.py`, post-filter)

- Invisible and private-use characters, found in five of the six sources: 1,735 private-use
  characters (1,724 in 113 journal articles: bullets of symbol fonts, and the letters of an
  Abkhaz font in `icl_11806`, `icl_11814`, `icl_11802`), 164 control characters (162 in 15
  articles of the Journal of Constitutional Law, after section numbers), 211 format characters
  (210 in Wikipedia: direction marks and 18 soft hyphens), 47 unusual spaces. All replaced by a
  space or removed, and 34 brackets that held nothing else (25 in Wikipedia, 9 in journals)
  removed with them; 1,285 paragraphs changed, no paragraph lost, 19 Georgian words fewer in
  Wikipedia (words that a soft hyphen had split). After the filter the corpus has no private-use,
  control, format or U+FFFD character. The same should be done in `textutil.tidy` (see below).

### Left in, with size

| Problem | Where | Size | Judgment |
|---|---|---|---|
| Words broken by a line-break hyphen ("გულ- ში", "და- ნოტიოებული") | Wikisource: `ws_05362` (659), `ws_04878` (537), 24 other works (122) | 1,318 breaks | Two novels by Kazbegi carry most. A join by word list was tried and rejected: it also joins real dashes ("ორ- და", "ერთ- ერთი"). Fix belongs in the Wikisource cleaner |
| The same pattern in other sources | Wikipedia 1,712; journals 305; Voice of America 209; Wikibooks 16 | 2,242 | Mostly a dash typed as a hyphen, or a suspended hyphen ("თერთმეტ- თორმეტი"), not broken words. Left in |
| Letters spaced out for emphasis ("კ ა ხ ბ ა ტ ო ნ ა დ") | Wikisource: `ws_05813` (303), `ws_05334` (117), 6 other works (9); Wikipedia 61 | 492 runs; 22,285 words in the paragraphs | Word boundaries inside a run are lost. Fix in the Wikisource cleaner |
| Backslash runs before quotation marks | Wikisource `ws_05311` (50), `ws_06153` (5) | 55 | Debris of the wiki page. Fix in the Wikisource cleaner |
| Pipe characters | Wikisource `ws_05813` (154 of 159); Wikipedia 355 in 181 articles; journals 108 (15 articles, a notation of linguistics); Wikibooks 67 | 689 | In `ws_05813` they mark line ends of the print. In Wikipedia, leftovers of tables and piped links |
| A stray Latin capital glued to a Georgian word ("Yღმერთმა") | Wikisource `ws_03580` (19), `ws_04776` (11), 12 other works (23) | 53 | Debris of a font conversion on the wiki page |
| Georgian and Latin letters in one word | Wikipedia 693; journals 106; Wikibooks 25; Voice of America 21 | 845 | Typing slips ("pირველ"), endings glued to Latin names ("BAFTAს"), Roman numerals ("IIს") |
| Georgian and Cyrillic letters in one word | Wikipedia 68; Wikisource 13; Voice of America 3; journals 2 | 86 | Typing slips |
| Digits glued to a word, or after closing punctuation (footnote numbers) | Wikipedia 1,437; journals 85; Wikisource 64; Voice of America 100; Wikibooks 35 | 1,721 | Not all are footnotes: road numbers ("ს12"), "რუსთავი2", dates typed without a space ("დ.14"). Real footnote numbers: Wikisource `ws_04878`, `ws_05362`; journals a few per article |
| Glued words (several words with no space) | journals `healthecosoc_12102` (4 strings), `healthecosoc_12119` (4), `kly_12179` (1); Wikipedia 34 strings in 16 articles | 43 strings over 30 letters | The PDF text layer lacks the spaces. The word-list test flags 18.5 (Voice of America) to 63.1 (Wikisource) word forms per 10,000 words; in Wikisource these are mostly old and dialect forms, not glue |
| URLs, e-mail addresses, `''`, `[[` | journals: 51 URLs in 17 articles, 2 e-mail addresses, 8 `''`; Voice of America 3 URLs, 6 `''`; Wikipedia 2 `[[` | 72 | Left in |
| Empty brackets "()" "[]" (a removed reference) | journals 30 in 3 articles (`healthecosoc_6082` 19, `healthecosoc_6081` 9, `hos_11624` 2); Voice of America 1 | 31 | Left in |
| Paragraphs that start with a closing mark | journals 104 in 33 articles (most are the low opening quotation mark typed as two commas ",,"); Wikisource 49 (ellipsis) | 162 | Not cut fragments. Left in |
| Formula sentences repeated across articles | Wikipedia: sentences of 4 words or more found 5 times or more | 20,947 words (0.08%) | Sentences that introduce a removed table ("ცხრილში შეტანილია ძეგლები ...") and stock sentences of series. Left in |
| Headings as paragraphs | Wikipedia: 135,665 body paragraphs under 3 words ("ბიოგრაფია" 14,347 times) | 288,115 words in paragraphs under 5 words (1.09%) | Kept on purpose by the cleaners (structure of the article) |
| Paragraphs not ending in sentence punctuation | Wikipedia 21.9% of paragraphs, 1.77% of words; journals 17.7% and 3.77%; Wikibooks 26.1% and 7.28%; Voice of America 4.2% and 1.72% | | Headings and list items. In journals also table remnants ("20 48 27 ადგილს") |
| Words in other scripts | Wikibooks 1.89%; journals 0.63%; Wikipedia 0.62%; Voice of America 0.18%; Wikisource 0.02% | 0.57% overall | Within the rule (names and terms). Wikibooks is highest: program names and code words |
| Other scripts inside kept paragraphs | Cyrillic 29,042 characters, Greek 6,042, Chinese 3,191, Arabic 2,686, Armenian 889, old Georgian alphabets 4,329 (Wikipedia, 105 articles) | | Quoted names and titles in paragraphs that pass the 90% rule |

No replacement character (U+FFFD), no wiki template braces, no paragraph that is only a page
number, and no legacy-font Georgian (Latin letters standing for Georgian ones; the 16 hits in 4
Wikipedia articles are Latin names) were found.

### Samples read by eye (15 documents per source)

- Wikipedia: clean prose with headings as own paragraphs. Small flaws: a sentence left ending
  in a colon where its list was removed (`410022`); a list item left as a fragment (`485191`).
- Journals: clean running text; abstracts, footnotes and reference lists are gone. One table
  remnant (`healthecosoc_6386`: "20 48 27 ადგილს").
- Voice of America: clean. Two photo captions left as last paragraph (`1927317`, `2842767`).
- Wikisource: poems keep their lines; prose reads continuous. Files have no title line.
- Wikibooks: the weakest source. Software and HTML manuals whose code was removed leave
  fragments ("Bg ფერი"), a navigation line ("მთავარი გვერდი | წიგნის სარჩევი", `5417`), recipes,
  visible typing errors. 124,343 words.
- Wikiquote: title, short introduction, one quotation per paragraph; no author names left on
  theme pages.

### Fixes recommended to the cleaners (not applied here)

- `textutil.tidy` (all cleaners): remove every format character (U+200E, U+200F, U+202A to
  U+202E, U+2066 to U+2069, not only U+200B to U+200D), private-use and control characters, and
  turn U+202F, U+2028 into a space. Then the post-filter here finds nothing.
- `clean_wikisource.py`: (1) join words broken at a line end where the wiki text has the line
  break (`ws_05362` 659, `ws_04878` 537); (2) close up letter-spaced emphasis, using the wider
  gap between words that the page has, or drop the 8 works' affected paragraphs (`ws_05813` 303,
  `ws_05334` 117); (3) remove backslash runs before quotation marks (`ws_05311`, `ws_06153`);
  (4) remove footnote numbers glued to words in `ws_04878`, `ws_05362`, `ws_05606`; (5) remove
  the line-end pipes of `ws_05813`; (6) split the very long paragraphs of `ws_06242` (11
  paragraphs for 73,859 words: the paragraph breaks of the work are lost).
- `clean_journals.py`: (1) map the symbol-font bullets (U+F0B7, U+F0D8, U+F0A7, U+F02D) to
  nothing and U+0011 after section numbers to a full stop; (2) drop or mark the Abkhaz examples
  in a private font (`icl_11806`, `icl_11814`, `icl_11802`); (3) drop paragraphs made of glued
  words (`healthecosoc_12102`, `healthecosoc_12119`); (4) remove empty brackets left by removed
  references; (5) remove the remaining URLs and the author e-mail lines of `philosophy_12282`.
- `clean_wikipedia.py`: (1) drop the sentence that introduces a removed table (20,947 words of
  repeated formula sentences are the upper bound); (2) remove leftover `|` of tables and piped
  links (355 in 181 articles); (3) for Wikibooks, drop navigation lines with ` | ` and
  paragraphs under 3 words left by removed code.
- `clean_voa.py`: drop a last paragraph that is only a name and a date (photo caption). Minor.

### Open points for the user

- Wikisource `ws_05813`, Platon Ioseliani (died 1875), "ცხოვრება მეფის გიორგის მეათცამეტისა",
  58,694 words: old-style language like the four excluded works, and the work with most debris
  (303 spaced-out runs, 154 pipes, 244 Cyrillic letters). The author was born in the 19th
  century, so the rule of 4 Dec 2026 does not cover it. In, pending a decision.
- Wikisource `ws_03580`, Iakob Gogebashvili, "ბიბლიური ისტორია", 30,322 words: a retelling of
  Bible stories by a Georgian author (compare the excluded retelling of Greek myths). In.
- Wikiquote keeps 1,124 words on the pages of six authors who died before 1800 (Rustaveli,
  Sulkhan-Saba Orbeliani, Guramishvili, Vakhushti, Demetre I, Queen Tamar): old language, the
  same kind as the excluded Wikisource bucket. In.
- Duplicate removal drops a unit when half of its 5-word sequences are in a kept document (the
  Tamil rule). Of the 556,452 removed words, 293,725 were dropped at a share of 0.8 or more and
  108,468 at a share under 0.6; in the last group up to half of the text was not a copy.

## Size and words per document (g)

| Source | Documents | Georgian words | min | 5% | 25% | median | 75% | 95% | max | mean | under 30 words | under 50 words |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| wikipedia | 110,569 | 26,441,066 | 30 | 37 | 62 | 112 | 240 | 733 | 19,518 | 239 | 0 | 17,011 |
| acts_ministers | 7,921 | 8,969,084 | 36 | 63 | 154 | 488 | 1122 | 3808 | 68,832 | 1132 | 0 | 82 |
| acts_government | 10,385 | 6,172,832 | 30 | 43 | 66 | 111 | 386 | 2473 | 142,231 | 594 | 0 | 1,005 |
| acts_municipal | 9,032 | 3,632,656 | 37 | 61 | 85 | 159 | 395 | 1478 | 18,046 | 402 | 0 | 48 |
| laws | 767 | 3,514,779 | 38 | 123 | 860 | 2035 | 5032 | 16432 | 69,096 | 4583 | 0 | 5 |
| journals | 1,067 | 2,667,180 | 160 | 651 | 1481 | 2197 | 3167 | 5413 | 13,478 | 2500 | 0 | 0 |
| voa | 4,126 | 2,632,055 | 44 | 221 | 429 | 553 | 735 | 1378 | 3,944 | 638 | 0 | 2 |
| acts_concourt | 1,073 | 2,020,309 | 61 | 204 | 563 | 1025 | 2483 | 6188 | 17,921 | 1883 | 0 | 0 |
| wikisource | 1,494 | 1,409,847 | 10 | 26 | 51 | 80 | 175 | 4052 | 62,233 | 944 | 93 | 347 |
| literature | 17 | 220,002 | 680 | 680 | 4976 | 9324 | 16223 | 55713 | 55,713 | 12941 | 0 | 0 |
| theses | 16 | 126,677 | 4834 | 4834 | 6675 | 7873 | 8829 | 14594 | 14,594 | 7917 | 0 | 0 |
| wikibooks | 357 | 124,343 | 30 | 40 | 70 | 136 | 299 | 1350 | 11,134 | 348 | 0 | 48 |
| geostat | 358 | 107,587 | 48 | 66 | 101 | 151 | 229 | 875 | 6,616 | 301 | 0 | 1 |
| wikiquote | 99 | 18,818 | 32 | 34 | 45 | 69 | 115 | 772 | 3,890 | 190 | 0 | 30 |

## Characters (a)

2,996 distinct characters; every one with its count per source is in `corpus_validation/char_inventory.tsv`. Characters by class (count of characters; documents that hold one):

| Class | Total | wikipedia | acts_ministers | acts_government | acts_municipal | laws | journals | voa | acts_concourt | wikisource | literature | theses | wikibooks | geostat | wikiquote |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Georgian letter (modern 33) | 441,453,811 | 191,193,003 (110,569) | 72,634,894 (7,921) | 50,509,838 (10,385) | 30,137,741 (9,032) | 28,701,021 (767) | 20,457,188 (1,067) | 18,790,050 (4,126) | 16,448,766 (1,073) | 8,418,298 (1,494) | 1,293,377 (17) | 989,872 (16) | 905,887 (357) | 859,036 (358) | 114,840 (99) |
| space, line break | 62,670,754 | 28,477,708 (110,569) | 9,858,251 (7,921) | 6,756,980 (10,385) | 4,020,115 (9,032) | 3,824,545 (767) | 2,768,839 (1,067) | 2,745,813 (4,126) | 2,100,883 (1,073) | 1,476,675 (1,494) | 232,402 (17) | 136,485 (16) | 132,610 (357) | 118,522 (358) | 20,926 (99) |
| punctuation, expected | 15,270,424 | 7,061,032 (110,569) | 2,412,606 (7,921) | 1,595,407 (10,385) | 1,006,953 (9,032) | 750,006 (767) | 676,326 (1,067) | 661,736 (4,126) | 453,260 (1,073) | 479,506 (1,494) | 82,478 (17) | 27,747 (16) | 29,232 (356) | 28,374 (358) | 5,761 (99) |
| digit | 7,016,325 | 4,361,153 (100,472) | 774,958 (7,815) | 631,446 (9,741) | 440,002 (8,736) | 266,628 (766) | 169,709 (1,056) | 139,262 (3,917) | 194,975 (1,073) | 2,010 (123) | 192 (13) | 8,168 (16) | 6,597 (237) | 20,225 (320) | 1,000 (29) |
| Latin letter (basic) | 1,411,204 | 1,062,099 (54,238) | 80,892 (3,433) | 79,260 (2,700) | 22,694 (2,746) | 19,064 (562) | 89,002 (922) | 20,743 (1,342) | 11,734 (646) | 496 (40) | 117 (9) | 11,349 (16) | 11,724 (272) | 2,023 (163) | 7 (4) |
| symbol, expected | 121,784 | 22,475 (7,709) | 29,050 (5,048) | 28,111 (4,943) | 18,760 (4,929) | 10,823 (562) | 2,324 (317) | 234 (124) | 8,635 (997) | 699 (30) | 88 (8) | 45 (7) | 483 (100) | 55 (21) | 2 (1) |
| number, not ASCII (raised digits, fractions, other digits) | 37,691 | 10,804 (6,637) | 4,893 (1,178) | 6,425 (1,784) | 1,554 (641) | 11,945 (419) | 20 (8) | 12 (8) | 2,030 (444) | 4 (3) | 0 | 0 | 0 | 4 (2) | 0 |
| letter, Cyrillic | 30,986 | 23,371 (2,081) | 1,022 (113) | 256 (68) | 48 (38) | 13 (4) | 4,380 (109) | 788 (72) | 5 (5) | 748 (17) | 317 (9) | 0 | 38 (12) | 0 | 0 |
| symbol, other | 9,234 | 1,057 (425) | 3,546 (98) | 1,408 (107) | 345 (29) | 496 (2) | 1,553 (141) | 1 (1) | 2 (1) | 1 (1) | 1 (1) | 730 (13) | 5 (5) | 5 (3) | 84 (42) |
| Georgian capital (Mtavruli) | 7,215 | 173 (79) | 0 | 0 | 0 | 0 | 6,342 (38) | 252 (74) | 0 | 0 | 2 (1) | 0 | 0 | 446 (2) | 0 |
| Latin letter (extended) | 6,642 | 5,323 (2,470) | 172 (21) | 193 (27) | 54 (12) | 0 | 838 (161) | 53 (14) | 4 (2) | 3 (3) | 0 | 2 (2) | 0 | 0 | 0 |
| letter, Greek | 6,310 | 5,220 (694) | 62 (20) | 135 (21) | 0 | 0 | 852 (31) | 1 (1) | 0 | 0 | 0 | 0 | 40 (9) | 0 | 0 |
| Georgian letter, old spelling (ჱ ჲ ჳ ჴ ჵ) | 5,838 | 4,835 (1,097) | 4 (2) | 0 | 2 (2) | 1 (1) | 931 (60) | 2 (1) | 0 | 39 (18) | 3 (2) | 0 | 20 (1) | 0 | 1 (1) |
| punctuation, other | 5,322 | 3,695 (2,002) | 193 (28) | 1,097 (262) | 24 (9) | 39 (10) | 61 (25) | 0 | 107 (43) | 91 (4) | 0 | 0 | 4 (1) | 1 (1) | 10 (9) |
| Georgian old alphabets (Asomtavruli, Nuskhuri) | 4,330 | 4,237 (105) | 0 | 0 | 1 (1) | 0 | 92 (4) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| letter, Cjk | 3,191 | 2,851 (499) | 0 | 0 | 0 | 0 | 340 (12) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| letter, Arabic | 2,686 | 1,975 (223) | 0 | 0 | 0 | 0 | 711 (19) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| letter, other script | 1,328 | 1,244 (306) | 26 (10) | 5 (3) | 0 | 0 | 52 (4) | 0 | 0 | 0 | 0 | 0 | 1 (1) | 0 | 0 |
| letter, Armenian | 889 | 862 (64) | 0 | 0 | 0 | 0 | 27 (2) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| combining mark | 727 | 699 (241) | 0 | 0 | 0 | 0 | 27 (6) | 1 (1) | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| letter, Hebrew | 408 | 386 (54) | 0 | 0 | 0 | 0 | 22 (1) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Georgian letter, sister languages | 352 | 255 (93) | 0 | 0 | 0 | 0 | 95 (12) | 0 | 0 | 2 (2) | 0 | 0 | 0 | 0 | 0 |
| Georgian sign (჻ ჼ) | 329 | 325 (13) | 0 | 0 | 0 | 0 | 4 (2) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| letter, Devanagari | 302 | 302 (75) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| letter, Hangul | 161 | 161 (50) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| letter, Hiragana | 145 | 132 (46) | 0 | 0 | 0 | 0 | 13 (1) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| letter, Katakana | 91 | 91 (24) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| BAD unassigned or surrogate | 5 | 0 | 0 | 0 | 0 | 0 | 5 (1) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

Unexpected classes: the characters, and the documents that hold most of them.

| Class | Source | Characters (count) | Documents with most (count) |
|---|---|---|---|
| letter, Cyrillic | wikipedia | U+0430 а (1692), U+043E о (1492), U+0438 и (1241), U+0435 е (1174), U+0440 р (1131), U+0421 С (1098), U+043D н (996), U+0441 с (866) ... | 47177 (228), 530790 (226), 882811 (190), 343531 (183) |
| letter, Cyrillic | acts_ministers | U+0421 С (64), U+043E о (64), U+0442 т (59), U+0430 а (58), U+0441 с (57), U+0440 р (50), U+0435 е (48), U+043D н (40) ... | 46768 (533), 52384 (64), 3980903 (38), 57148 (31) |
| letter, Cyrillic | acts_government | U+0421 С (74), U+0410 А (27), U+0413 Г (13), U+041E О (12), U+041D Н (10), U+0412 В (8), U+041C М (8), U+0431 б (8) ... | 2185967 (29), 4066649 (29), 2478024 (27), 34450 (20) |
| letter, Cyrillic | acts_municipal | U+044E ю (16), U+0431 б (10), U+0436 ж (8), U+0421 С (4), U+0415 Е (3), U+0410 А (1), U+0412 В (1), U+0416 Ж (1) ... | 1188947 (4), 1821545 (3), 2821681 (2), 3550704 (2) |
| letter, Cyrillic | laws | U+0421 С (6), U+0410 А (2), U+0413 Г (2), U+041C М (2), U+0431 б (1) | 14404 (8), 1659434 (2), 4280127 (2), 4697482 (1) |
| letter, Cyrillic | journals | U+0430 а (392), U+0438 и (375), U+043E о (364), U+0435 е (285), U+043D н (267), U+0440 р (256), U+0432 в (237), U+0441 с (209) ... | hos_7818 (253), kly_12184 (229), hos_9081 (221), hos_2840 (212) |
| letter, Cyrillic | voa | U+0430 а (68), U+043D н (43), U+043E о (42), U+0411 Б (41), U+0421 С (38), U+0440 р (33), U+0435 е (32), U+0438 и (32) ... | 3664476 (54), 7409975 (43), 6348568 (32), 4320708 (30) |
| letter, Cyrillic | acts_concourt | U+0431 б (2), U+0448 ш (1), U+044E ю (1), U+0451 ё (1) | 1945569 (1), 4252828 (1), 4390502 (1), 5877731 (1) |
| letter, Cyrillic | wikisource | U+0430 а (76), U+043E о (73), U+0435 е (62), U+0442 т (49), U+0440 р (47), U+0438 и (40), U+043D н (37), U+0432 в (34) ... | ws_04776 (222), ws_04125 (86), ws_03681 (62), ws_05885 (57) |
| letter, Cyrillic | literature | U+0438 и (38), U+0430 а (36), U+043E о (23), U+043B л (22), U+043D н (17), U+0440 р (17), U+043A к (16), U+0435 е (13) ... | dracor_eristavi-dava (105), eltec_GEO00022_Tsereteli (57), eltec_GEO00014_Lomtatidze (50), eltec_GEO00023_Tsereteli (42) |
| letter, Cyrillic | wikibooks | U+0417 З (11), U+0440 р (4), U+0443 у (3), U+0445 х (3), U+041C М (2), U+0421 С (2), U+0422 Т (2), U+0435 е (2) ... | 2174 (11), 2867 (4), 3267 (4), 3293 (4) |
| symbol, other | wikipedia | U+2192 → (215), U+2248 ≈ (99), U+266D ♭ (63), U+221E ∞ (60), U+2609 ☉ (45), U+2193 ↓ (35), U+02DC ˜ (32), U+2500 ─ (30) ... |  |
| symbol, other | acts_ministers | U+25CF ● (2905), U+25A1 □ (348), U+25CA ◊ (60), U+00A8 ¨ (47), U+25AA ▪ (36), U+25A0 ■ (32), U+2265 ≥ (22), U+2264 ≤ (18) ... |  |
| symbol, other | acts_government | U+25CF ● (766), U+25BA ► (207), U+221A √ (111), U+00A8 ¨ (74), U+25A1 □ (69), U+2265 ≥ (54), U+2264 ≤ (53), U+00AE ® (15) ... |  |
| symbol, other | acts_municipal | U+25CF ● (177), U+2610 ☐ (117), U+00A2 ¢ (12), U+00AC ¬ (12), U+221A √ (11), U+25A1 □ (5), U+25AA ▪ (4), U+00B8 ¸ (1) ... |  |
| symbol, other | laws | U+25CF ● (495), U+00A9 © (1) |  |
| symbol, other | journals | U+25CF ● (1113), U+2190 ← (120), U+2192 → (106), U+25AA ▪ (67), U+2500 ─ (30), U+2105 ℅ (25), U+27A2 ➢ (24), U+2217 ∗ (12) ... |  |
| symbol, other | voa | U+2264 ≤ (1) |  |
| symbol, other | acts_concourt | U+2500 ─ (2) |  |
| symbol, other | wikisource | U+1FC0 ῀ (1) |  |
| symbol, other | literature | U+2217 ∗ (1) |  |
| symbol, other | theses | U+25CF ● (703), U+25A1 □ (22), U+21D2 ⇒ (3), U+00AE ® (1), U+25AA ▪ (1) |  |
| symbol, other | wikibooks | U+2264 ≤ (3), U+00A9 © (1), U+221A √ (1) |  |
| symbol, other | geostat | U+00A9 © (1), U+2265 ≥ (1), U+2705 ✅ (1), U+1F4CA 📊 (1), U+1F4CB 📋 (1) |  |
| symbol, other | wikiquote | U+2500 ─ (83), U+2217 ∗ (1) |  |
| letter, Greek | wikipedia | U+03B1 α (501), U+03BF ο (369), U+03C2 ς (335), U+03C1 ρ (246), U+03BD ν (231), U+03B9 ι (204), U+03B3 γ (199), U+03BB λ (195) ... | 544709 (47), 66398 (46), 15223 (40), 12600 (35) |
| letter, Greek | acts_ministers | U+0394 Δ (9), U+03C0 π (7), U+03B8 θ (6), U+03BB λ (6), U+03C6 φ (6), U+03B1 α (4), U+03B2 β (4), U+03B3 γ (4) ... | 72334 (10), 52186 (8), 4072382 (5), 84406 (5) |
| letter, Greek | acts_government | U+03B1 α (59), U+03B2 β (41), U+0394 Δ (10), U+03BC μ (7), U+03B7 η (3), U+0399 Ι (2), U+03A3 Σ (2), U+03B4 δ (2) ... | 5822310 (34), 5401727 (26), 3429851 (23), 6374933 (11) |
| letter, Greek | journals | U+03BF ο (71), U+03B1 α (64), U+03B9 ι (63), U+03BA κ (45), U+03B5 ε (43), U+03BD ν (43), U+03C1 ρ (42), U+03C0 π (40) ... | dialogue_132 (151), dialogue_198 (119), dialogue_126 (56), interpretation_29 (54) |
| letter, Greek | voa | U+03BC μ (1) | 5478307 (1) |
| letter, Greek | wikibooks | U+03C3 σ (9), U+03C4 τ (9), U+03B8 θ (6), U+0394 Δ (5), U+03B1 α (3), U+03B7 η (2), U+03C6 φ (2), U+03C9 ω (2) ... | 4473 (8), 4565 (7), 4603 (7), 4542 (5) |
| punctuation, other | wikipedia | U+2015 ― (3152), U+2030 ‰ (173), U+2020 † (129), U+2011 ‑ (64), U+2012 ‒ (47), U+0F0B ་ (43), U+055C ՜ (10), U+2010 ‐ (10) ... |  |
| punctuation, other | acts_ministers | U+2012 ‒ (139), U+2010 ‐ (24), U+037E ; (13), U+2011 ‑ (11), U+055B ՛ (2), U+2020 † (2), U+05C3 ׃ (1), U+066D ٭ (1) |  |
| punctuation, other | acts_government | U+2011 ‑ (1081), U+037E ; (12), U+0387 · (2), U+2030 ‰ (2) |  |
| punctuation, other | acts_municipal | U+037E ; (17), U+2011 ‑ (4), U+2010 ‐ (3) |  |
| punctuation, other | laws | U+2012 ‒ (28), U+2011 ‑ (7), U+2010 ‐ (4) |  |
| punctuation, other | journals | U+2012 ‒ (21), U+FF08 （ (7), U+FF0C ， (7), U+060C ، (6), U+2020 † (6), U+201B ‛ (4), U+055C ՜ (3), U+FF09 ） (2) ... |  |
| punctuation, other | acts_concourt | U+2012 ‒ (102), U+2011 ‑ (5) |  |
| punctuation, other | wikisource | U+2016 ‖ (63), U+2015 ― (27), U+2017 ‗ (1) |  |
| punctuation, other | wikibooks | U+2015 ― (4) |  |
| punctuation, other | geostat | U+2030 ‰ (1) |  |
| punctuation, other | wikiquote | U+2015 ― (9), U+2020 † (1) |  |
| Georgian old alphabets (Asomtavruli, Nuskhuri) | wikipedia | U+10A0 Ⴀ (566), U+10B1 Ⴑ (401), U+10A4 Ⴄ (347), U+10A8 Ⴈ (320), U+10AB Ⴋ (295), U+10AC Ⴌ (207), U+10A3 Ⴃ (196), U+10B0 Ⴐ (181) ... | 544254 (602), 464551 (459), 464936 (433), 550984 (404) |
| Georgian old alphabets (Asomtavruli, Nuskhuri) | acts_municipal | U+10B1 Ⴑ (1) | 6750543 (1) |
| Georgian old alphabets (Asomtavruli, Nuskhuri) | journals | U+10CF   (57), U+10C7 Ⴧ (16), U+10C9   (9), U+10CC   (3), U+10C8   (2), U+10B0 Ⴐ (1), U+10B1 Ⴑ (1), U+10BD Ⴝ (1) ... | linguistics_11368 (89), adr_8339 (1), adr_8344 (1), dialogue_176 (1) |
| letter, Cjk | wikipedia | U+4E00 一 (811), U+5927 大 (29), U+502D 倭 (24), U+5B50 子 (22), U+5C71 山 (20), U+9053 道 (20), U+4EBA 人 (19), U+570B 國 (18) ... | 926570 (89), 926840 (49), 134892 (48), 926183 (42) |
| letter, Cjk | journals | U+56FD 国 (9), U+5A49 婉 (9), U+5B50 子 (8), U+59D4 委 (6), U+7F57 罗 (6), U+8BED 语 (6), U+4EE3 代 (5), U+9762 面 (5) ... | hos_9819 (74), hos_9092 (64), hos_12461 (46), hos_5937 (33) |
| letter, Arabic | wikipedia | U+0627 ا (305), U+0644 ل (153), U+0631 ر (137), U+0645 م (127), U+0646 ن (126), U+0648 و (111), U+064A ي (91), U+0628 ب (81) ... | 126403 (59), 126370 (53), 346969 (50), 4974 (36) |
| letter, Arabic | journals | U+0627 ا (107), U+0644 ل (75), U+0631 ر (49), U+0645 م (49), U+064A ي (38), U+0646 ن (31), U+0628 ب (23), U+06CC ی (23) ... | hos_11624 (166), hos_9810 (134), hos_9088 (107), kly_12192 (86) |
| letter, other script | wikipedia | U+02BB ʻ (76), U+00BA º (71), U+02D0 ː (50), U+0E32 า (30), U+0E23 ร (20), U+02C8 ˈ (15), U+0E19 น (15), U+0E07 ง (13) ... | 56011 (32), 452293 (29), 477589 (27), 451886 (22) |
| letter, other script | acts_ministers | U+00BA º (25), U+00B5 µ (1) | 57940 (8), 81658 (6), 52576 (3), 4532692 (2) |
| letter, other script | acts_government | U+00BA º (5) | 1289572 (2), 3429851 (2), 5215148 (1) |
| letter, other script | journals | U+13A2 Ꭲ (35), U+02E4 ˤ (15), U+00B5 µ (2) | linguistics_11368 (35), icl_11145 (15), healthecosoc_9259 (1), philosophy_12268 (1) |
| letter, other script | wikibooks | U+00BA º (1) | 6802 (1) |
| letter, Armenian | wikipedia | U+0561 ա (158), U+0576 ն (73), U+0580 ր (66), U+0565 ե (49), U+056B ի (47), U+0578 ո (44), U+0575 յ (32), U+057F տ (28) ... | 483844 (46), 573848 (42), 484814 (39), 484085 (38) |
| letter, Armenian | journals | U+0561 ա (6), U+057F տ (3), U+054D Ս (2), U+0565 ե (2), U+057A պ (2), U+0580 ր (2), U+0531 Ա (1), U+0562 բ (1) ... | dialogue_395 (23), lawandworld_306 (4) |
| combining mark | wikipedia | U+0302   (54), U+093E   (45), U+0301   (31), U+094D   (31), U+0342   (30), U+0308   (22), U+FE0E   (20), U+035C   (19) ... | 358446 (93), 924480 (17), 228055 (14), 925924 (10) |
| combining mark | journals | U+0336   (14), U+0361   (4), U+064F   (4), U+064E   (3), U+0301   (1), U+0305   (1) | hos_5932 (14), hos_6787 (6), icl_11812 (4), eugb_231 (1) |
| combining mark | voa | U+0301   (1) | 4364422 (1) |
| letter, Hebrew | wikipedia | U+05D9 י (46), U+05D5 ו (38), U+05DE מ (26), U+05DC ל (25), U+05D4 ה (24), U+05EA ת (24), U+05E8 ר (20), U+05D1 ב (18) ... | 9805 (29), 9254 (15), 521503 (14), 65562 (14) |
| letter, Hebrew | journals | U+05D0 א (5), U+05D8 ט (3), U+05DE מ (3), U+05D9 י (2), U+05E0 נ (2), U+05E1 ס (2), U+05E8 ר (2), U+05D5 ו (1) ... | dialogue_174 (22) |
| letter, Devanagari | wikipedia | U+0930 र (35), U+0924 त (31), U+092E म (28), U+0928 न (23), U+0938 स (17), U+0915 क (16), U+0932 ल (15), U+092F य (14) ... | 2703 (13), 927364 (13), 148815 (9), 520941 (9) |
| letter, Hangul | wikipedia | U+C0AC 사 (5), U+AD6D 국 (4), U+AE30 기 (4), U+AE40 김 (4), U+B3C4 도 (4), U+C774 이 (4), U+B300 대 (3), U+C120 선 (3) ... | 485400 (12), 24927 (11), 478480 (8), 357345 (7) |
| letter, Hiragana | wikipedia | U+304D き (13), U+308A り (10), U+306E の (9), U+3044 い (5), U+304A お (5), U+3081 め (5), U+30FC ー (5), U+3061 ち (4) ... | 924369 (13), 592843 (12), 925569 (8), 479820 (7) |
| letter, Hiragana | journals | U+3053 こ (2), U+3073 び (2), U+308F わ (2), U+3042 あ (1), U+3044 い (1), U+304D き (1), U+3055 さ (1), U+306E の (1) ... | hos_2836 (13) |
| letter, Katakana | wikipedia | U+30F3 ン (10), U+30E9 ラ (6), U+30A4 イ (4), U+30A2 ア (3), U+30B7 シ (3), U+30C8 ト (3), U+30E1 メ (3), U+30E3 ャ (3) ... | 19343 (9), 579291 (7), 61089 (7), 611653 (7) |
| BAD unassigned or surrogate | journals | U+0EEC   (5) | eugb_364 (5) |

## Checks on words, lines and leftover markup (b, c, d)

Per check and source: occurrences / documents / words affected (share of the source's words).

| Check | Total occurrences | Total words affected | wikipedia | acts_ministers | acts_government | acts_municipal | laws | journals | voa | acts_concourt | wikisource | literature | theses | wikibooks | geostat | wikiquote |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| wiki link brackets [[ ]] | 2 | 76 (0.000%) | 2 / 2 / 76 (0.000%) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| wiki template braces {{ }} | 0 | 0 (0.000%) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| wiki bold or italic quotes '' | 619 | 9,645 (0.017%) | 0 | 10 / 5 / 227 (0.003%) | 490 / 2 / 4,366 (0.071%) | 94 / 42 / 3,518 (0.097%) | 0 | 8 / 5 / 377 (0.014%) | 8 / 6 / 272 (0.010%) | 9 / 2 / 885 (0.044%) | 0 | 0 | 0 | 0 | 0 | 0 |
| pipe character | | 1,015 | 53,927 (0.093%) | 355 / 181 / 13,784 (0.052%) | 7 / 3 / 140 (0.002%) | 10 / 4 / 179 (0.003%) | 463 / 16 / 1,287 (0.035%) | 0 | 108 / 15 / 2,693 (0.101%) | 0 | 0 | 5 / 3 / 35,529 (2.520%) | 0 | 0 | 67 / 33 / 315 (0.253%) | 0 | 0 |
| <ref or other HTML tag | 3 | 564 (0.001%) | 0 | 0 | 0 | 0 | 0 | 3 / 1 / 564 (0.021%) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| HTML entity (&nbsp; &amp; &#160;) | 3 | 75 (0.000%) | 1 / 1 / 35 (0.000%) | 0 | 0 | 0 | 0 | 1 / 1 / 10 (0.000%) | 0 | 0 | 0 | 0 | 0 | 1 / 1 / 30 (0.024%) | 0 | 0 |
| URL (http, www) | 296 | 17,332 (0.030%) | 0 | 72 / 57 / 3,419 (0.038%) | 52 / 33 / 2,802 (0.045%) | 73 / 61 / 3,397 (0.094%) | 16 / 9 / 1,355 (0.039%) | 64 / 23 / 5,028 (0.189%) | 6 / 6 / 318 (0.012%) | 0 | 0 | 0 | 11 / 3 / 893 (0.705%) | 0 | 2 / 2 / 120 (0.112%) | 0 |
| e-mail address | 51 | 2,549 (0.004%) | 1 / 1 / 40 (0.000%) | 29 / 27 / 1,444 (0.016%) | 8 / 4 / 299 (0.005%) | 10 / 9 / 478 (0.013%) | 0 | 2 / 1 / 172 (0.006%) | 1 / 1 / 116 (0.004%) | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| DOI | 2 | 91 (0.000%) | 2 / 2 / 91 (0.000%) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| ISBN or ISSN | 23 | 927 (0.002%) | 17 / 15 / 747 (0.003%) | 4 / 1 / 58 (0.001%) | 0 | 0 | 0 | 2 / 1 / 122 (0.005%) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| reference number in brackets [12] | 144 | 5,306 (0.009%) | 3 / 2 / 109 (0.000%) | 57 / 15 / 1,598 (0.018%) | 76 / 29 / 3,381 (0.055%) | 5 / 3 / 130 (0.004%) | 0 | 0 | 1 / 1 / 33 (0.001%) | 2 / 2 / 55 (0.003%) | 0 | 0 | 0 | 0 | 0 | 0 |
| paragraph that is only a number (page number) | 0 | 0 (0.000%) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| digits glued to the end of a Georgian word (footnote number) | 2,209 | 139,607 (0.240%) | 879 / 583 / 39,536 (0.150%) | 347 / 152 / 7,665 (0.085%) | 371 / 113 / 9,012 (0.146%) | 303 / 162 / 8,976 (0.247%) | 21 / 10 / 371 (0.011%) | 56 / 29 / 4,351 (0.163%) | 100 / 57 / 3,911 (0.149%) | 6 / 5 / 607 (0.030%) | 48 / 6 / 62,786 (4.453%) | 8 / 1 / 481 (0.219%) | 16 / 3 / 868 (0.685%) | 26 / 9 / 333 (0.268%) | 28 / 6 / 710 (0.660%) | 0 |
| digits after closing punctuation (footnote number) | 1,054 | 87,830 (0.151%) | 558 / 491 / 20,821 (0.079%) | 82 / 36 / 1,549 (0.017%) | 207 / 24 / 5,278 (0.086%) | 70 / 38 / 3,177 (0.087%) | 72 / 40 / 1,070 (0.030%) | 32 / 24 / 3,215 (0.121%) | 6 / 6 / 393 (0.015%) | 0 | 15 / 6 / 51,895 (3.681%) | 1 / 1 / 20 (0.009%) | 1 / 1 / 49 (0.039%) | 9 / 4 / 315 (0.253%) | 1 / 1 / 48 (0.045%) | 0 |
| hyphen and space inside a word (line-break hyphenation) | 5,677 | 408,196 (0.703%) | 1,702 / 1,298 / 107,254 (0.406%) | 548 / 306 / 15,524 (0.173%) | 382 / 190 / 12,620 (0.204%) | 712 / 437 / 24,021 (0.661%) | 249 / 112 / 7,679 (0.218%) | 345 / 149 / 24,191 (0.907%) | 289 / 181 / 13,887 (0.528%) | 34 / 17 / 2,755 (0.136%) | 1,318 / 26 / 194,095 (13.767%) | 61 / 6 / 5,141 (2.337%) | 18 / 7 / 189 (0.149%) | 16 / 6 / 699 (0.562%) | 3 / 2 / 141 (0.131%) | 0 |
| letters spaced out (ს ა ქ ა რ თ ვ ე ლ ო) | 886 | 27,751 (0.048%) | 61 / 23 / 3,008 (0.011%) | 282 / 201 / 7,039 (0.078%) | 86 / 48 / 1,684 (0.027%) | 328 / 270 / 9,100 (0.251%) | 0 | 1 / 1 / 10 (0.000%) | 0 | 1 / 1 / 19 (0.001%) | 123 / 6 / 6,810 (0.483%) | 3 / 3 / 43 (0.020%) | 0 | 0 | 0 | 1 / 1 / 38 (0.202%) |
| same letter 4 or more times in a row | 58 | 18,864 (0.032%) | 11 / 10 / 864 (0.003%) | 29 / 6 / 488 (0.005%) | 2 / 1 / 8 (0.000%) | 0 | 0 | 0 | 1 / 1 / 32 (0.001%) | 0 | 11 / 8 / 17,429 (1.236%) | 4 / 1 / 43 (0.020%) | 0 | 0 | 0 | 0 |
| same punctuation mark 6 or more times in a row | 128 | 26,831 (0.046%) | 17 / 11 / 976 (0.004%) | 6 / 4 / 135 (0.002%) | 1 / 1 / 46 (0.001%) | 7 / 1 / 33 (0.001%) | 0 | 37 / 7 / 724 (0.027%) | 3 / 3 / 124 (0.005%) | 0 | 55 / 2 / 24,760 (1.756%) | 0 | 1 / 1 / 9 (0.007%) | 1 / 1 / 24 (0.019%) | 0 | 0 |
| Georgian word over 30 letters | 786 | 13,181 (0.023%) | 34 / 16 / 1,120 (0.004%) | 63 / 14 / 1,494 (0.017%) | 559 / 89 / 7,149 (0.116%) | 93 / 33 / 1,923 (0.053%) | 11 / 6 / 374 (0.011%) | 16 / 5 / 589 (0.022%) | 0 | 10 / 3 / 532 (0.026%) | 0 | 0 | 0 | 0 | 0 | 0 |
| unbroken string over 45 characters | 675 | 18,226 (0.031%) | 54 / 41 / 2,922 (0.011%) | 85 / 32 / 2,163 (0.024%) | 427 / 95 / 7,390 (0.120%) | 56 / 38 / 2,297 (0.063%) | 10 / 6 / 380 (0.011%) | 28 / 16 / 2,178 (0.082%) | 8 / 7 / 461 (0.018%) | 5 / 3 / 403 (0.020%) | 0 | 2 / 1 / 32 (0.015%) | 0 | 0 | 0 | 0 |
| paragraph starts with a closing mark (, . ; : ) cut fragment) | 1,855 | 42,881 (0.074%) | 8 / 7 / 116 (0.000%) | 657 / 592 / 15,180 (0.169%) | 660 / 622 / 11,297 (0.183%) | 309 / 295 / 8,205 (0.226%) | 3 / 3 / 53 (0.002%) | 124 / 40 / 4,274 (0.160%) | 17 / 14 / 646 (0.025%) | 1 / 1 / 12 (0.001%) | 49 / 16 / 1,641 (0.116%) | 13 / 3 / 835 (0.380%) | 11 / 5 / 587 (0.463%) | 1 / 1 / 3 (0.002%) | 2 / 2 / 32 (0.030%) | 0 |
| unbalanced or empty brackets ( ) [ ] () | 134 | 2,578 (0.004%) | 0 | 98 / 15 / 703 (0.008%) | 0 | 5 / 3 / 12 (0.000%) | 0 | 31 / 4 / 1,863 (0.070%) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| line of 30 or more characters with no space | 13 | 52 (0.000%) | 8 / 7 / 33 (0.000%) | 3 / 1 / 14 (0.000%) | 1 / 1 / 4 (0.000%) | 0 | 0 | 1 / 1 / 1 (0.000%) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Georgian and Latin letters in one word | 1,949 | 153,377 (0.264%) | 693 / 564 / 45,671 (0.173%) | 350 / 190 / 10,877 (0.121%) | 300 / 189 / 11,163 (0.181%) | 92 / 69 / 3,831 (0.105%) | 55 / 38 / 1,401 (0.040%) | 112 / 52 / 7,657 (0.287%) | 37 / 35 / 1,450 (0.055%) | 243 / 83 / 13,809 (0.684%) | 33 / 12 / 55,323 (3.924%) | 0 | 4 / 4 / 325 (0.257%) | 25 / 13 / 1,635 (1.315%) | 4 / 1 / 159 (0.148%) | 1 / 1 / 76 (0.404%) |
| Georgian and Cyrillic letters in one word | 171 | 7,672 (0.013%) | 68 / 56 / 3,963 (0.015%) | 44 / 31 / 1,221 (0.014%) | 7 / 6 / 196 (0.003%) | 26 / 23 / 556 (0.015%) | 1 / 1 / 37 (0.001%) | 4 / 3 / 398 (0.015%) | 6 / 2 / 96 (0.004%) | 3 / 3 / 358 (0.018%) | 11 / 3 / 766 (0.054%) | 1 / 1 / 81 (0.037%) | 0 | 0 | 0 | 0 |
| Georgian and another script or mark in one word | 198 | 8,946 (0.015%) | 145 / 97 / 7,551 (0.029%) | 2 / 2 / 47 (0.001%) | 0 | 0 | 0 | 51 / 5 / 1,348 (0.051%) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Georgian in a legacy font (3 or more Latin-coded words in a paragraph) | 16 | 406 (0.001%) | 16 / 4 / 406 (0.002%) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| glued words (word-list test) | 140,524 | 7,446,986 (12.827%) | 93,441 / 40,326 / 5,085,707 (19.234%) | 9,959 / 2,171 / 262,005 (2.921%) | 7,711 / 1,999 / 247,256 (4.006%) | 3,081 / 1,359 / 111,285 (3.063%) | 1,751 / 417 / 52,610 (1.497%) | 7,111 / 994 / 540,625 (20.270%) | 4,766 / 2,439 / 210,621 (8.002%) | 1,089 / 430 / 103,303 (5.113%) | 9,353 / 715 / 717,530 (50.894%) | 1,404 / 17 / 70,519 (32.054%) | 204 / 16 / 15,383 (12.143%) | 417 / 160 / 23,688 (19.051%) | 101 / 42 / 3,640 (3.383%) | 136 / 41 / 2,814 (14.954%) |
| short paragraph repeated 3 or more times in one document (running head, refrain) | 16,313 | 70,750 (0.122%) | 570 / 55 / 1,802 (0.007%) | 5,603 / 336 / 23,237 (0.259%) | 3,254 / 182 / 15,435 (0.250%) | 5,747 / 435 / 25,733 (0.708%) | 578 / 55 / 3,036 (0.086%) | 129 / 14 / 404 (0.015%) | 0 | 17 / 5 / 76 (0.004%) | 245 / 15 / 619 (0.044%) | 120 / 7 / 268 (0.122%) | 9 / 1 / 21 (0.017%) | 41 / 11 / 119 (0.096%) | 0 | 0 |

Examples (first three in file order) and the documents with most occurrences (count; words of the document):

**wiki link brackets [[ ]]**

- wikipedia: 279938: `748 [ძვ. სტ. 4 თებერვალი, 1747]] — გ. 6 ივნისი, 1832) — ინგლის`; 885348: ` პიკენსი (სამხრეთი კაროლინა), [[მასკოდი] (ოკლაჰომა), ბრუკინგსი`. Most: 279938 (1; 3,912 w), 885348 (1; 670 w)

**wiki bold or italic quotes ''**

- acts_ministers: 50812: `ილია ის ემიტანტები ფორმა ,,გაა''-დან რომელთა შემთხვევაშიც არსე`; 55408: `ი განმარტებების მნიშვნელობანი.''`; 84406: `38’94''E ნავთობტერმინალის მოლი №1, №2`. Most: 84406 (6; 19,732 w), 2349345 (1; 64 w), 3409362 (1; 630 w), 50812 (1; 11,426 w), 55408 (1; 1,355 w)
- acts_government: 1254497: `ართლის იურიდიული პირის შესახებ'' შესაბამისად და წარმოადგენს სა`; 2372203: `ა" შემოიფარგლება ერთი ან მეტი ''საიდუმლო პარამეტრის'' გამოყენე`; 2372203: `ზმები" (2) ნიშნავს მომჭერებს, ''მოქმედ ინსტრუმენტალურ ელემენტე`. Most: 2372203 (489; 40,210 w), 1254497 (1; 828 w)
- acts_municipal: 1128672: `ბრივი თვითმმართველობის შესახებ'' საქართველოს ორგანული კანონის,`; 1128672: `საც „საჯარო სამსახურის შესახებ'' საქართველოს კანონით დადგენილი`; 1263898: `ნაკვეთების დამტკიცების შესახებ'' ზესტაფონის მუნიციპალიტეტის სა`. Most: 1852706 (7; 291 w), 3127202 (7; 4,140 w), 4430912 (5; 2,037 w), 4859127 (5; 142 w), 5067195 (5; 592 w)
- journals: healthecosoc_6506: ` გამოსადეგობის მითითება (მაგ. ''სამარხვო'');`; hos_9092: `... (კონსტანტინე გამსახურდია, ''დიდოსტატის მარჯვენა'') (chines`; lawandworld_347: `ნებისყოფასა და აზროვნების „მეს'' გულისხმობს. ეს ფაქტორები ადამ`. Most: healthecosoc_6506 (2; 3,537 w), hos_9092 (2; 3,226 w), lawandworld_588 (2; 5,818 w), lawandworld_347 (1; 2,322 w), lawandworld_535 (1; 3,357 w)
- voa: 1455651: `ირებასა და ფიზიკურ შეტაკებაში.''`; 4420028: `''ჩემი თანამდებობა არცერთი ადამი`; 4420028: `აში ჩართვას, ისინი ჩაერთვებიან'' - განაცხადა პრემიერმა.`. Most: 4420028 (2; 826 w), 6927363 (2; 784 w), 1455651 (1; 579 w), 5189814 (1; 193 w), 7601630 (1; 913 w)
- acts_concourt: 1309814: `ბამოსილებას („პოლიციის შესახებ'' საქართველოს კანონის მე`; 1309814: `არო უსაფრთხოებას ან წესრიგს...'' (საკონსტიტუციო სასამართლოს 20`; 1309814: `მოძრაობის უსაფრთხოების შესახებ'' საქართველოს კანონის დებულებებ`. Most: 1309814 (8; 17,921 w), 1798356 (1; 1,671 w)

**pipe character |**

- wikipedia: 1122: `მოითქმოდა. ვ. ბარდაველიძეს ოჩი\|\|, ბოჩი მესაქონლეობის მფარველ `; 1360: ` წლის მოგზაურობა რაჭა-ლეჩხუმში\|მოგზაურობა რაჭა-ლეჩხუმში, გრან`; 2020: `ა \| ბ \| გ \| დ \| ე \| ვ \| ზ \| თ \| ი`. Most: 2020 (32; 36 w), 5165 (22; 346 w), 60454 (16; 546 w), 40623 (14; 452 w), 190914 (9; 583 w)
- acts_ministers: 48538: `ზის შექმნა და მოწყობა დაევალა \|ჩვენს დეპარტამენტს. აქედან გამ`; 87262: `ნახველი დიახ \| 1 \| არა \| 0 \| წონის დაკარგვა:`; 87262: `\| ქულების ჯამური რაოდენობა:`. Most: 87262 (5; 144 w), 113560 (1; 7,841 w), 48538 (1; 77 w)
- acts_government: 41890: `მისი რაიონის/ქალაქის გამგებლის\|მერის მეშვეობით) ) – მათ სამოქ`; 50296: `რომლის) მითითების შესაბამისად.\|`; 2185967: `გი პარამეტრები: წნევა 8-13 კგძ\|სმ2 (0,8-1,3 მპა), ტემპერატურა`. Most: 6374933 (6; 1,832 w), 2185967 (2; 50,187 w), 41890 (1; 287 w), 50296 (1; 15,829 w)
- acts_municipal: 1214105: `11. ს.კედიას \| ჩიხი მთლიანად`; 1214105: `11. ეგრისის \| შეს მთლიანად`; 1214105: `12. ეგრისის \|\| შეს მთლიანად`. Most: 1214105 (224; 1,309 w), 2751738 (135; 714 w), 4141954 (43; 111 w), 1595793 (19; 60 w), 2066130 (14; 209 w)
- journals: apk_11174: `ება“ ძირს > ქართ. ლიგ-ი, ლიგვ-\|\| ლიგ- : ზან. ლიგვ-ალ-ი, ლიგვ-`; apk_11174: `‘ცეც’, ნა-მ-ცეც-ი : ზან. ჩინჩ-\|\| ჩ ნჩ- < *ჩოჩ- : სვან. ჩჩ- \|\|`; apk_11174: `ით და იქვე შენიშნავს, რომ არი-\|\|ორე- ფუძეთა ძირი რ- უნდა იყოს`. Most: icl_11815 (32; 1,349 w), icl_11145 (16; 3,012 w), apk_11174 (10; 1,829 w), kly_9380 (10; 2,307 w), kly_9395 (8; 1,708 w)
- wikisource: ws_04878: `ნატკენად წარმოსთქვა გირგოლამ. \| - მმარი, მარი მეთქი!" - განიმ`; ws_04878: `გადაჰხდებოდათ. როცა იყო, გავახ\|ილე თვალი და ვითომ მაშინ მოვედ`; ws_05362: `იო, შა- ვის მიწისა, მზად იყო. \| გამოასვენეს წყნარად და მოკრძა`. Most: ws_04878 (3; 51,135 w), ws_05362 (1; 39,818 w), ws_07014 (1; 544 w)
- wikibooks: 1897: `იგის საზღვართან სანამ კურსორი \|\| ფორმას არ მიიღებს. შემდეგ გა`; 4380: `აბულეთი \| \| ძაგანი I მოდისტო დავით აღმა`; 4380: `თამარის დროს \|`. Most: 4380 (3; 76 w), 1897 (2; 971 w), 5348 (2; 141 w), 5349 (2; 130 w), 5355 (2; 242 w)

**<ref or other HTML tag**

- journals: dialogue_192: `რინდელი მოხმობა.“ ტექსტი იხ., <http://archive.org/stream/corpusscriptoru08wissgoog#page/n105/ mode/2up> [15.07.2022] გარდა იმისა, რომ`; dialogue_192: `olo battesimo, Firenze, 2018. <www.italianadventistuniversity.eu> [15.07.2022]`; dialogue_192: `ონატისტების წინააღმდეგ, შდრ., <https://www.augustinus.it/italiano/ sul_battesimo/index2.htm.> [15.07.2022]`. Most: dialogue_192 (3; 10,433 w)

**HTML entity (&nbsp; &amp; &#160;)**

- wikipedia: 174250: `ანდიელებმა ა. ვან არკელმა და ი&bsp;ბურმა 1925 წელს მიიღეს TiI4-ის`. Most: 174250 (1; 816 w)
- journals: icl_11795: `გიური საღამოს ხანის ჩანაწერები&nbsp;`. Most: icl_11795 (1; 899 w)
- wikibooks: 5421: `ოგვცემს, ამიტომ კოდში საჭიროა &nbsp; დაიწეროს, რაც ვებ-გვერდზე სას`. Most: 5421 (1; 170 w)

**URL (http, www)**

- acts_ministers: 88696: `გენტოს ოფიციალური ვებგვერდის (www.napr.gov.ge) შესაბამისი ბმულები`; 1368515: `მების განთავსება ვებგვერდზე – www.eauction.ge. გამოცხადებული ინტე`; 1562952: `სახურის ოფიციალურ ვებგვერდზე (www.fms.gov.ge) განთავსებული ვებპორ`. Most: 2020850 (3; 274 w), 6609606 (3; 1,725 w), 1717022 (2; 1,964 w), 2743273 (2; 1,721 w), 3433526 (2; 1,287 w)
- acts_government: 6700: `ის ოფიციალურ ინტერნეტგვერდზე (www.minenergy.gov.ge) განათავსებს გ`; 6700: `ოს ოფიციალურ ინტერნეტგვერდზე (www.minenergy.gov.ge).`; 6700: `ის ოფიციალურ ინტერნეტგვერდზე (www.minenergy.gov.ge) აქვეყნებს ინფ`. Most: 2510377 (7; 9,025 w), 1981264 (3; 6,394 w), 5005086 (3; 907 w), 6700 (3; 913 w), 2344612 (2; 14,124 w)
- acts_municipal: 1143921: `ვებ-გვერდი, რომლის მისამართია www.batumicc.ge. აღნიშნული ვებგვერდ`; 1143921: `ებულოს ოფიციალურ ვებ-გვერდზე: www.batumicc.ge.`; 1143921: `რებულოს ოფიციალურ ვებგვერდზე: www.batumicc.ge ან/და მათ ღიად განთ`. Most: 4426573 (4; 2,493 w), 1143921 (3; 9,156 w), 5053098 (3; 960 w), 2653840 (2; 3,772 w), 2697641 (2; 231 w)
- laws: 26824: `10 დღისა აქვეყნებს ვებგვერდზე www.eauction.ge. აღნიშნული ინფორმაც`; 28216: `აჯაროდ, ოფიციალურ ვებგვერდზე (http://www.rama.moh.gov.ge) გამოქვეყნ`; 28216: `აჯაროდ, ოფიციალურ ვებგვერდზე (http://www.rama.moh.gov.ge) ქვეყნდება`. Most: 28216 (4; 65,785 w), 3311504 (4; 12,882 w), 112588 (2; 11,136 w), 1972742 (1; 2,577 w), 2144522 (1; 11,966 w)
- journals: dialogue_192: `ინდელი მოხმობა.“ ტექსტი იხ., <http://archive.org/stream/corpusscrip`; dialogue_192: `lo battesimo, Firenze, 2018. <www.italianadventistuniversity.eu> `; dialogue_192: `ნატისტების წინააღმდეგ, შდრ., <https://www.augustinus.it/italiano/ su`. Most: hos_9081 (8; 1,948 w), kly_9395 (8; 1,708 w), hos_2750 (5; 1,660 w), dialogue_192 (4; 10,433 w), eugb_224 (4; 1,341 w)
- voa: 533719: `ტერნეტ-საიტმა „ჩეჩენ ცენტრმა“ http://chechencenter.info/ გაავრცელა,`; 533783: `ყიდვის საკითხი იწვევს. საიტზე www.boers.ge გამოქვეყნებული იყო იმ `; 535419: `„საქართველოს პოლიტპატიმრები“, www.politzek.ge, სადაც ასამდე პატიმ`. Most: 1441441 (1; 430 w), 3036259 (1; 547 w), 3305071 (1; 814 w), 533719 (1; 617 w), 533783 (1; 725 w)
- theses: btu_21699269: ` შექმნა და მისი განვითარება. (https://ethereum.org/ )`; btu_21699269: `ინფორმაცია საკუთარ ქონებაზე. (http://psh.gov.ge/main/menus/3, https`; btu_21699269: `მაცია რაც დაზღვევას შეეხება. (https://aldagi.ge/ka/)`. Most: btu_21699269 (7; 5,731 w), btu_21803028 (3; 9,642 w), btu_21869460 (1; 8,829 w)
- geostat: news_3329: `სებულია საქსტატის ვებ-გვერდზე https://census2024.geostat.ge/ka. აღნი`; news_3348: `ე შევიდეს საქსტატის ვებსაიტზე https://census2024.geostat.ge/ka გაიარ`. Most: news_3329 (1; 139 w), news_3348 (1; 281 w)

**e-mail address**

- wikipedia: 70654: `ტის მისამართს, ამ შემთხვევაში bob@b.org. @ ნიშნის მარცხენა ნაწილი არი`. Most: 70654 (1; 108 w)
- acts_ministers: 58288: `ლი ფოსტის შემდეგ მისამართზე: „str@fms.gov.ge”. საქართველოს ფინანსური მო`; 1057293: `ელექტრონული ფოსტის საშუალებით info@procurement.gov.ge. აღნიშნული შეტყობინების პა`; 1279790: ` სააგენტოს ელექტრონულ ფოსტაზე info@procurement.gov.ge.`. Most: 1948536 (3; 1,211 w), 1057293 (1; 2,980 w), 1279790 (1; 2,555 w), 1707588 (1; 272 w), 1726437 (1; 1,843 w)
- acts_government: 4302605: `ააგენტოს ელექტრონული ფოსტის – info@procurement.gov.ge მეშვეობით.`; 4436598: ` ელექტრონული ფოსტის მეშვეობით 1551@mof.ge მისამართზე და მომსახურების სა`; 4436598: ` ელექტრონული ფოსტის მეშვეობით 1551@mof.ge მისამართზე.`. Most: 4436598 (5; 1,570 w), 4302605 (1; 227 w), 4632413 (1; 1,124 w), 6320610 (1; 4,659 w)
- acts_municipal: 2047215: `იციალურ ელექტრონულ მისამართზე info@rustavi.ge ზემოთ ჩამოთვლილ განცხადებასთა`; 5253152: `ელექტრონული ფოსტის მეშვეობით (1399@msda.ge, ტელ:1399);`; 5272717: ` მერიის ელექტრონულ მისამართზე rustavi.municipality@rustavi.gov.ge გამოგზავნილი დოკუმენტების `. Most: 6952558 (2; 868 w), 2047215 (1; 494 w), 5253152 (1; 480 w), 5272717 (1; 1,415 w), 6034573 (1; 1,313 w)
- journals: philosophy_12282: `ელ. ფოსტა: lelaalexidze@hotmail.com მირიან ებანოიძე – აკაკი წერეთ`; philosophy_12282: `ელ. ფოსტა: kakha.ketsbaia@tsu.ge ბექა ძოწენიძე – ფილოსოფიის დო`. Most: philosophy_12282 (2; 1,731 w)
- voa: 521953: `ფოსტის საშუალებით, მისამართზე amerikisxma@voanews.com კონკურსში მონაწილეობის მსურვე`. Most: 521953 (1; 123 w)

**DOI**

- wikipedia: 462963: `DOI მიკუთვნება შეიძლება ყველა ობი`; 890950: `იექტის ციფრულ იდენტიფიკატორს (DOI) ანიჭებს.`. Most: 462963 (1; 42 w), 890950 (1; 861 w)

**ISBN or ISSN**

- wikipedia: 17627: `ბა „პეგასი“, თბ., 2011 წელი – ISBN 978-9941-9206-1-5).`; 21598: `ომრებით), კოდებისთვის (როგორც ISBN-ების შემთხვევაში) და ა.შ.`; 27043: `გნი ამჟამად მეხუთე რედაქციით (ISBN 1-55798-791-2). მას გამოსცემს`. Most: 41254 (2; 2,197 w), 580666 (2; 252 w), 170994 (1; 177 w), 17627 (1; 425 w), 21598 (1; 548 w)
- acts_ministers: 72334: `ი საზოგადოება, თბილისი, 2001. ISBN 99928-908-1-9.`; 72334: `ი საზოგადოება, თბილისი, 2001. ISBN 99928-908-0-0.`; 72334: `ი საზოგადოება, თბილისი, 2002. ISBN 99928-908-5-1.`. Most: 72334 (4; 51,961 w)
- journals: hos_7837: `მოსავლეთმცოდნეობის მაცნეს“ (E-ISSN 2720-8168; ISSN 2587-490X) სა`. Most: hos_7837 (2; 867 w)

**reference number in brackets [12]**

- wikipedia: 579904: `ინიუს) ან ძმისშვილი (ნეპოსი). [4] ამის საფუძველზე ზოგჯერ ვარაუდ`; 593322: `აღრმა წყალში, ასევე ხმელეთზე. [59] ამ პერიოდში, პირველად, ფოთლოვ`. Most: 593322 (2; 276 w), 579904 (1; 73 w)
- acts_ministers: 47350: `[2], საკუთრებისა და ორგანიზაციულ-`; 48208: `ელის, საცხოვრებელი ან სწავლის [1] ადგილის ზუსტი მითითებით. თუ მ`; 55390: `[1]: ნივთიერებები და პრეპარატები,`. Most: 3609817 (20; 9,980 w), 4725553 (16; 3,283 w), 56146 (5; 350 w), 55390 (3; 1,187 w), 4725511 (2; 261 w)
- acts_government: 1936749: `[1] - ახორციელებს ხარისხის სისტემ`; 1978972: ` ყოველწლიურად 1%-ით შემცირება [1];`; 1978972: `ებების რისკ‑ფაქტორების კვლევის[1] შედეგების მიხედვით, ამჟამად თ`. Most: 3825285 (17; 14,911 w), 2659790 (7; 2,061 w), 1981264 (6; 6,394 w), 1978972 (5; 4,093 w), 2667876 (3; 2,868 w)
- acts_municipal: 3956735: `2017 წლის განმავლობაში WMTR II[1] პროგრამის ფარგლებში დაჯარიმებ`; 3959762: `[1], წყალტუბოს მუნიციპალიტეტში მო`; 3959762: `[1], რომლის ფარგლებში 2016 წლის ნ`. Most: 3959762 (3; 5,757 w), 3956735 (1; 6,259 w), 5239303 (1; 1,802 w)
- voa: 7112092: `რალი ედება სსკ-ის 220-ე მუხლის[1] ორი (ე.წ. რეკლამის და მანქანი`. Most: 7112092 (1; 928 w)
- acts_concourt: 4252883: `[1], ასევე, დისკრიმინაციის დადგენ`; 4356285: `[1]. მოსარჩელის მითითებით, იმისათ`. Most: 4252883 (1; 7,065 w), 4356285 (1; 3,497 w)

**digits glued to the end of a Georgian word (footnote number)**

- wikipedia: 1376: `ერთაშორისო მნიშვნელობის გზები ს2 და ს12.`; 1421: `რიას კვეთს ორი ავტომაგისტრალი ს6 და ს7 ორივე სომხეთის მიმართულ`; 1629: `ორისო მნიშვნელობის მაგისტრალი ს8 და სახელმწიფოებრივი მნიშვნელო`. Most: 32210 (13; 500 w), 12720 (8; 3,723 w), 374003 (8; 857 w), 11910 (7; 7,688 w), 190043 (7; 4,992 w)
- acts_ministers: 46582: `სულ დასაბეგრი მოგება /სტრ8+სტრ9/ მოგების გადასახადის თან`; 46582: `წლის ზარალი (სვ5-სვ8).`; 47164: `ვით, მე-2 გრაფაში აღირიცხება 1მ3 წყლის გადაქაჩვაზე დახარჯული ე`. Most: 1971216 (35; 9,881 w), 1332907 (15; 1,972 w), 79642 (12; 1,329 w), 52384 (11; 33,878 w), 52630 (10; 25,327 w)
- acts_government: 5014: `ე.დ) გამოყენებული კ3-ის სიდიდეს და გამწვანების ფარ`; 49738: `ორტი, დადგენილი ფორმის (დანართი1);`; 56398: `ი, არაალებადი აირი, რომელშიც ლკ50 საშუალო-სასიკვდილო ნორმა არ ა`. Most: 2190165 (60; 9,671 w), 2185967 (35; 50,187 w), 2546526 (18; 205 w), 2577024 (14; 243 w), 2372203 (13; 40,210 w)
- acts_municipal: 1002402: `რების სამსახურის დებულება მუხლი1. ზოგადი დებულება`; 1017440: ` განაშენიანების კოეფიციენტის (კ1-ის) მიხედვით (ასე მაგალითად: `; 1017440: `2-ში – 250 კვ.მ-ის ჩათვლით – სზ3 და სზ5-ში– 200 კვ.მ-ის ჩათვლი`. Most: 3960541 (29; 4,107 w), 1603774 (10; 305 w), 1979777 (9; 707 w), 5653608 (8; 5,452 w), 1017440 (7; 9,050 w)
- laws: 16426: `3. ამ მუხლის მე2 ნაწილით გათვალისწინებული ქმედ`; 20206: `რო განხილვა (ხოლო ამ კანონის მე4 მუხლის მე-3 პუნქტით გათვალისწ`; 23050: `ლის შევსება ხდება ამ კანონის მე9 მუხლით დადგენილი წესით, მხარე`. Most: 28948 (11; 1,956 w), 23230 (2; 10,389 w), 16426 (1; 36,433 w), 20206 (1; 3,721 w), 23050 (1; 3,994 w)
- journals: adr_7714: ` 186-ე მუხლის 1-ელი ნაწილის ,,ბ3“ ქვეპუნქტის თანახმად, მოსამარ`; constcourt_journal-2022-1_05: `სს 71-ე მუხლის პირველ ნაწილს „გ1“ ქვეპუნქტი დაემატა 2006 წლის `; dialogue_130: `ფიის საწყისები“. ნაწილი 1. თავი14.18.20. „მეტაფიზიკური მედიტაცი`. Most: healthecosoc_8219 (8; 5,756 w), hos_7363 (7; 2,247 w), kly_9395 (5; 1,708 w), healthecosoc_7873 (4; 5,965 w), dialogue_130 (3; 2,300 w)
- voa: 522214: `ანძღვა... ამ ბოლო დროს “რუსთავი2” –ში გარკვეული ცვლილებები ნამ`; 532726: `რიშვილიც. ტელეკომპანია „რუსთავი2“-ის ყოფილი მეპატრონე, მან ლომ`; 535512: `არი მისცა ტელეკომპანია „რუსთავი2“-ის მეპატრონე ქიბარ ხალვაშს დ`. Most: 5013730 (15; 537 w), 5807955 (9; 559 w), 5713443 (6; 636 w), 5633228 (4; 434 w), 5612503 (3; 885 w)
- acts_concourt: 3369882: `რიშებული გატარების ფასი (ლარი/მ3).W - ქსელის მფლობელის მიერ სა`; 3750851: `ენის გარეშე, გაიმართა 2017 წლის12 ივლისს.`; 4767579: `ა იწვევდეს მათი კონსტიტუციის მე18 მუხლის მე-4 პუნქტით დაცული უფ`. Most: 3369882 (2; 503 w), 3750851 (1; 595 w), 4767579 (1; 1,126 w), 6198545 (1; 5,119 w), 6305715 (1; 497 w)
- wikisource: ws_00058: `ი უმეგობრობის. / ძვირფას კლავდიას21 საფლავთან ვდგევარ / და მაგონდებ`; ws_04068: `კი ოხვრით და მწუხარებით გაატარო7 - ვეცდები - დავივიწყო... - ვე`; ws_04878: `ენც იქ გადმოდით. - შე დალოცვილო1 ამ ყელის-ჭრა მუშაობაში მოგვაც`. Most: ws_04878 (19; 51,135 w), ws_05362 (17; 39,818 w), ws_05606 (9; 6,747 w), ws_00058 (1; 49 w), ws_04068 (1; 6,717 w)
- literature: eltec_GEO00019_Tatarishvili: `ად წარუმართე ყოველ საქმეში მაფა1 სოლომონს. მაგას კი ვენაცვალე.`; eltec_GEO00019_Tatarishvili: `ოჯალეში სამიქელ-გაბრიო ლაგვანში1 მაქვს ჩასხმული. დაილოცა მისი `; eltec_GEO00019_Tatarishvili: ` იმ შარშანდელ ხრესილის ბრძოლაში1 იყავი? - დაეკითხა მოხუცი.`. Most: eltec_GEO00019_Tatarishvili (8; 23,102 w)
- theses: btu_21699424: `შესავალი1`; btu_21699424: `ამეცნიერო ლიტერატურის მიმოხილვა3 მეთოდოლოგია14`; btu_21699424: `შედეგები21`. Most: btu_21802721 (8; 8,631 w), btu_21699424 (7; 5,396 w), btu_21769667 (1; 6,675 w)
- wikibooks: 4473: `ური ზედაპირული დაწნევით 1ტ/30სმ2-ზე უროსათვის 60%-ანი თავისუფა`; 4554: `ნახ20. მაქსიმალურიაჩქარების კოეფიცი`; 4565: `ცხრილი9. რეკომენდებული 1 ტიპის დრეკად`. Most: 5255 (11; 180 w), 6784 (7; 441 w), 4565 (2; 911 w), 4473 (1; 1,434 w), 4554 (1; 1,081 w)
- geostat: file_13637: `სტუდენტთა რიცხოვნობა1) უმაღლეს საგანმანათლებლო დაწე`; file_13637: `კურსდამთავრებულების რიცხოვნობა1) პროგრამების მიხედვით 2014/20`; file_13637: `ექტორში დასაქმებულთა რიცხოვნობა1) ეკონომიკური საქმიანობების სა`. Most: file_32441 (11; 6,353 w), file_75350 (9; 869 w), file_13637 (5; 1,175 w), file_13640 (1; 3,859 w), file_38262 (1; 2,129 w)

**digits after closing punctuation (footnote number)**

- wikipedia: 1641: ` სექტემბერი, 1877, ჰარბორნი — გ.20 ნოემბერი, 1945, კემბრიჯი) — ი`; 1844: ` ავსტრიის ჯარი შეიჭრა პიემონტში.3 მაისს ნაპოლეონ III-მ სამოკავშ`; 3445: `ნიკოლოზ (ნიკა) გილაური (დ.14 თებერვალი, 1975, თბილისი) — ქ`. Most: 586747 (7; 1,518 w), 422294 (4; 533 w), 149316 (3; 445 w), 215722 (3; 651 w), 357994 (3; 226 w)
- acts_ministers: 46582: `სულ დასაბეგრი მოგება სტრ.8+სტრ.9 მოგების გადასახადის თანხა (სტ`; 46582: `ით საბაზრო გარიგების თანხა /სტრ.2 X./……`; 46852: `რჩენ ღირებულებას და მისი 1994 წ.1 იანვრის მდგომარეობით აშშ-ის დ`. Most: 1831782 (13; 7,728 w), 1011496 (6; 15,771 w), 56830 (6; 5,181 w), 6291805 (5; 3,053 w), 1032469 (3; 3,623 w)
- acts_government: 113026: `სახალხო დამცველის შესახებ 1999წ.27 სექტემბერი სახალხო დამცველის `; 113506: `დროპარკი ქ.სოხუმი, ჭავჭავაძის ქ.20 ქ.სოხუმი, ჭავჭავაძის ქ.20 ქ.ს`; 113506: `ბა ქ.თბილისი, პ, მელიქიშვილის ქ.10`. Most: 6057321 (56; 15,732 w), 2909716 (48; 12,920 w), 2886996 (35; 15,007 w), 2938617 (34; 9,787 w), 113506 (12; 789 w)
- acts_municipal: 1724456: `ტურა, ქ. ახალქალაქი, ჩარენცის ქ.30 ;`; 1724456: `, ქ. ახალქალაქი, აღმაშენებლის ქ.5 (მათ შორის, სასაზღვრო პოლიციი`; 1811979: `მზარეული, 1 მზარეულის თანაშემწე,1 დისტრიბუტორი და 2 დამლაგებელი`. Most: 1968330 (23; 1,520 w), 6329202 (3; 992 w), 6717601 (3; 1,074 w), 1724456 (2; 63 w), 4735242 (2; 1,212 w)
- laws: 646: `ებანი №21-22, 14.06.1998 წ., გვ.5 საქართველოს პრეზიდენტი ე. შევ`; 646: `ებანი №21-22, 31.05.1997 წ., გვ.8`; 646: `ებანი №13-14, 08.04.1998 წ., გვ.28`. Most: 30328 (5; 8,080 w), 33286 (5; 8,093 w), 28216 (4; 65,785 w), 30352 (4; 743 w), 32548 (4; 1,886 w)
- journals: adr_8344: `იტრალურობასა და მიუკერძოებლობას.69 გულისხმობს კი აღნიშნული იმას,`; adr_8344: `ემყარება ან ორმხრივ გამარჯვებას,70 ან შეთანხმებას იმაზე, რომ მხა`; apk_11175: `გალითისთვის მას მოჰყავს A904, ფ.163 ერთ-ერთი ხელნაწერის მინაწერი:`. Most: adr_8344 (2; 6,179 w), healthecosoc_6378 (2; 2,190 w), hos_7353 (2; 2,742 w), lawandworld_148 (2; 3,457 w), lawandworld_185 (2; 2,678 w)
- voa: 1441441: `ნებულა წინასწარ სხდომის შესახებ.117 შუამდგომლობიდან, როდესაც ბრალ`; 3302903: `ეს.ქალებში ვერცხლის მედალს აიღო,29 წლის ესტერ სტამმმა, ჰოლანდიურ`; 4192586: `მირა პავლენკომსასტუმრო „ქართლში“27 წელი გაატარა. ისერთ ოთახიან ბ`. Most: 1441441 (1; 430 w), 3302903 (1; 502 w), 4192586 (1; 561 w), 5288858 (1; 622 w), 5813039 (1; 324 w)
- wikisource: ws_00062: `ველი, / ეს ისევ კამოს სავადმყოფოა.8`; ws_04878: `დუმალებით დაიწყო: - გველეთიდგან!1 ქისტები გახლავან. - რაო? - გა`; ws_04878: `თხარ, რაი გინდა?... თუ "ოჩხარის"1 გაკეთებას აპირობ, მითხარ. და `. Most: ws_04878 (5; 51,135 w), ws_05606 (3; 6,747 w), ws_07111 (3; 16,192 w), ws_05362 (2; 39,818 w), ws_00062 (1; 70 w)
- literature: dracor_antonovi_tivit_mogzauroba: `კომ სე ჟოლი, ლე ჟარდენ ალ ანტურ.3 (თარგმანი: მშვენიერად უხდება `. Most: dracor_antonovi_tivit_mogzauroba (1; 6,316 w)
- theses: btu_21699533: `მხოლოდ ერთი არ იხარჯება საერთოდ,1 პიროვნება საკმარისზე ცოტა ენე`. Most: btu_21699533 (1; 7,916 w)
- wikibooks: 4554: `ნახ.12 ფსევდო-სტატიკური ანგარიშის მე`; 4554: `ნახ.15 ფერდობის ფსევდო-სტატიკური მდგ`; 4565: `ინატაზე, რომლებიც მოცემულია ნახ.24 და 25-ზე /29/. ამ პარამეტრის `. Most: 7904 (4; 448 w), 4554 (2; 1,081 w), 6013 (2; 3,021 w), 4565 (1; 911 w)
- geostat: news_2807: `ს ინდიკატორები, კერძოდ: SDG 5.ა.1 ა) სოფლად მცხოვრები იმ მოსახლ`. Most: news_2807 (1; 129 w)

**hyphen and space inside a word (line-break hyphenation)**

- wikipedia: 604: `რ იაროსლავ ბრძენის I ხარისხის ორდენი- ქართველ და უკრაინელ ხალხებს შორის ტრა`; 1159: `ლებმა არ შემოგვინახა ელვის და ჭექა- ქუხილის უძველესი ღვთაებების სახელები,`; 1159: `ი ტლეფში). აფხაზები სამჭედლოს ჭექა- ქუხილის ღმერთის - აფის ნამსხვრევად თვ`. Most: 279457 (20; 7,039 w), 343485 (10; 5,563 w), 479346 (9; 396 w), 487693 (8; 271 w), 55837 (8; 211 w)
- acts_ministers: 3832: `3.4. მასალები- კოსმეტიკური, პარფიუმერული საქონელი და პრე`; 4114: `ს წიაღით სარგებლობის ძირითადი ტექნიკურ- ეკონომიკური პარამეტრები: მიწის მინაკუთვნი`; 46636: `5.4.2. მოსახლეობის სატრანსპორტო- საექსპედიციო მომსახურება / ძირითადი სახის `. Most: 72334 (24; 51,961 w), 70018 (17; 29,087 w), 52642 (12; 13,920 w), 56290 (11; 540 w), 6649290 (10; 722 w)
- acts_government: 2164: `ძლო ზარალის ანალიზი. დერეფნის ტვირთ- და მგზავრთნაკადების ოპტიმალური მ`; 2296: `) დაგეგმილი საქმიანობის მოკლე ტექნიკურ- ეკონომიკური დახასიათება;`; 3004: `პალიტეტში პანკისის ხეობისა და ზემო- და ქვემო ალვანის სკოლებში:`. Most: 4631795 (38; 14,756 w), 2993918 (17; 13,128 w), 2372203 (13; 40,210 w), 56398 (11; 22,940 w), 1291035 (9; 30,939 w)
- acts_municipal: 1002385: `მუხლი 7. საფინანსო- საბიუჯეტო სამსახურის უფროსი`; 1017440: `დ) ჰიდრო-, თბო- და ატომურ ელექტროსადგურებზე; აგრ`; 1039354: `მდებლობის დარღვევით აშენებული შენობა- ნაგებობების მთლიანად ან ნაწილობრივი დემონ`. Most: 3637681 (29; 1,403 w), 1143841 (15; 3,526 w), 1652457 (9; 723 w), 2400801 (9; 342 w), 4421431 (9; 433 w)
- laws: 1960: `ინისტრაციის პერსონალის ავტო-, მოტო- და საჰაერო სატრანსპორტო საშუალებ`; 11968: ` დაწესებულებაში მოთავსებამდე. ოპერატიულ- სამძებრო საქმიანობას ახორციელებს სასჯე`; 11968: `ადი რადიომიმღები, ტელევიზორი, ვიდეო- ან აუდიო მაგნიტოფონი, საბეჭდი სა`. Most: 31882 (14; 67,387 w), 2047533 (12; 10,152 w), 1043717 (10; 57,776 w), 112594 (10; 13,258 w), 23230 (7; 10,389 w)
- journals: apk_11174: `იქსირებულ ფორმებში დასტურდება ლიგ- ძირი; მეგრულ ლექსიკონებსა და ქეგლშ`; apk_11174: ` ფუძე ენის დონეზე აღდგენილია *გულ- არქეტიპი, რომელსაც მეგრულ-ლაზურში კანო`; apk_11174: `საინტერესოა, რომ გულ-: გურ- ძირებისაგან მრავალი ფუძეა ნაწარმოები სალი`. Most: interpretation_38 (18; 1,620 w), linguistics_11357 (15; 2,120 w), apk_11174 (14; 1,829 w), hos_2848 (14; 3,624 w), hos_8299 (14; 2,696 w)
- voa: 521618: `საქართველოს პრეზიდენტი- თბილისი გაყინული კონფლიქტების არსებობ`; 521664: `რაც საბოლოოს ჯამში კომპრომისს ართულებს- ამბობს ჩარლზ კუპჩანი და აგრძელებს, რ`; 529838: `ანებული ჯავახკის ახალგაზრდული მოძრაობის- ჯემის აქტივისტების ნაწილი წარმოადგე`. Most: 7901177 (9; 1,011 w), 7901175 (6; 1,301 w), 7909126 (6; 1,353 w), 7909131 (6; 1,518 w), 7916446 (6; 919 w)
- acts_concourt: 1404703: `სარჩელე მიიჩნევს, რომ მშობელს სისხლის- სამართლებრივი პასუხისმგებლობა (ჯარიმა) ეკის`; 1607590: ` ფარული ვიდეო და აუდიოჩაწერა, კინო- და ფოტოგადაღება, ელექტრული თვალყ`; 1640006: `ული პირი, რომელიც ახორციელებს ტელე- ან რადიოპროგრამების გავრცელებას `. Most: 3272778 (9; 7,981 w), 1640006 (6; 5,392 w), 6320021 (5; 2,068 w), 1404703 (1; 4,186 w), 1607590 (1; 4,665 w)
- wikisource: ws_03338: `წვილი ვიყავი, შეღერებული, ესე თერთმეტ- თორმეტი წლისა. ფეხმარდი, მარჯვე. ციყვ`; ws_03545: `ხმას არ იღებდა, ბოლოს – თითქო გამოერკვაო- წაილაპარაკა: ეს რა გავიგონე?! მიწამ შემომ`; ws_03778: `ილს მითმობდნენ... ხედავ, ახლა რამ- სიშორეზე არიან ჩემგან და ისიც ჭვარტლია`. Most: ws_05362 (659; 39,818 w), ws_04878 (537; 51,135 w), ws_06391 (41; 22,318 w), ws_07111 (19; 16,192 w), ws_04776 (16; 16,592 w)
- literature: dracor_eristavi-gaqra: `ისევ ვარშავაში ყოფილიყო და... საკვირვე- ლი ეს არის, იქ რომ ვიყავ, საქართ`; dracor_eristavi-gaqra: `შეისმენთ რომელთამე უსწავლელთა წყენა- წყრომას მე დავწერე იმაზედა, ვინც ზნეო`; eltec_GEO00003_Kazbegi: `იხვეოდა და, თითქოს მანქანება, თვალ- წინიდგან მოსტაცებდა.`. Most: eltec_GEO00023_Tsereteli (47; 55,713 w), dracor_eristavi-gaqra (6; 4,976 w), eltec_GEO00011_Mgaloblishvili (4; 19,400 w), eltec_GEO00012_Mgaloblishvili (2; 18,816 w), eltec_GEO00003_Kazbegi (1; 1,777 w)
- theses: btu_21699055: `ახის მომსახურებას: შეფასებითი ნაწილი- აუდიტი და კონკრეტული პროცესების დანე`; btu_21699269: `● ქსელი- ბლოქჩეინს ქსელი შედგება კვანძებისგან. თ`; btu_21699269: `● განაწილება- ყოველი შემდგომი ბლოკი მოიცავს წინას `. Most: btu_21699269 (11; 5,731 w), btu_21699533 (2; 7,916 w), btu_21699055 (1; 14,594 w), btu_21699368 (1; 7,619 w), btu_21715038 (1; 6,857 w)
- wikibooks: 3129: `შოკოლადი- ეს არომატთა დედოფალი - მრავალი ტ`; 3129: `ფორასტერო- ამ სახელით მრავალი ველური და კულ`; 3129: `ტრინიტარიო- ეს არის კრიოლოსა და ფორესტეროს ნ`. Most: 6784 (9; 441 w), 3129 (3; 353 w), 4080 (1; 49 w), 4603 (1; 2,667 w), 6013 (1; 3,021 w)
- geostat: file_32441: `თვა და ადმინისტრირება მოიცავს სასოფლო- სამეურნეო სამუშაოების დაგეგმვას, ფინანს`; news_3031: `, რომელიც 13-15 დეკემბერს, ქ. კუალა- ლუმპურში (მალაიზია) იმართება.`. Most: file_32441 (2; 6,353 w), news_3031 (1; 180 w)

**letters spaced out (ს ა ქ ა რ თ ვ ე ლ ო)**

- wikipedia: 4718: ` ადგილიანს რგვალ ფარზედ თეთრი გ ი ო რ გ ი ოქროს ჩლიქებიან თეთრს ცხენზედ`; 16921: `ა დაადგინა ფონეტიკური ნიშნები კ ლ ე ო პ ა ტ რ ა. ამ აღმოჩენიდან და ასევე, უ`; 37673: `ოფა ნეიტრონებით დასხივებისას. ა ვ ს ტ რ ი ე ლ მ ა ფიზიკოსმა ლ. მაიტნერმა და ო. `. Most: 37673 (10; 5,152 w), 429898 (10; 2,019 w), 292833 (9; 520 w), 202101 (6; 188 w), 315714 (5; 153 w)
- acts_ministers: 46582: `დანართი №11 მ ა გ ა ლ ი თ ი ორმაგი დაბეგვრის არიდების მიზ`; 46582: `დანართი №12 მ ა გ ა ლ ი თ ი საწარმოს ზარალის დაფარვის შეს`; 46654: `7 დადგენილების შესასრულებლად. ვ ბ რ ძ ა ნ ე ბ:`. Most: 1356107 (18; 10,774 w), 5897875 (7; 18,154 w), 6279363 (7; 2,971 w), 53788 (6; 2,036 w), 46954 (4; 815 w)
- acts_government: 3784: `ი მინისტრი კ. ზალდასტანიშვილი დ ე ბ უ ლ ე ბ ა საქონლის ექსპორტის, იმპორტისა`; 5062: `დანართი №2 დ ა ს ა ხ ე ლ ე ბ ა საანგარიშო პერიოდის ფაქტობრივ`; 5062: `დანართი №3 დ ა ს ა ხ ე ლ ე ბ ა საანგარიშო პერიოდის ფაქტობრივ`. Most: 114682 (25; 6,969 w), 1279085 (5; 3,266 w), 95404 (4; 3,135 w), 113602 (3; 1,581 w), 5062 (3; 110 w)
- acts_municipal: 1002368: `ის ადმინისტრაციული სამსახურის დ ე ბ უ ლ ე ბ ა`; 1002429: `ხალგაზრდულ საქმეთა სამსახურის დ ე ბ უ ლ ე ბ ა`; 1002445: `ა სოციალური დაცვის სამსახურის დ ე ბ უ ლ ე ბ ა`. Most: 1116561 (4; 472 w), 1127403 (4; 142 w), 1156854 (4; 426 w), 1159395 (4; 186 w), 1521992 (4; 137 w)
- journals: hos_7834: `ალბერტ მენთეშაშვილი - მ ო გ ო ნ ე ბ ა`. Most: hos_7834 (1; 619 w)
- acts_concourt: 1110069: ` სასამართლოს პირველი კოლეგიის გ ა დ ა წ ყ ვ ე ტ ი ლ ე ბ ა N1/5/193`. Most: 1110069 (1; 75 w)
- wikisource: ws_03681: `ე პ ი ლ ო გ ი`; ws_05334: ` ჩვენმა პატივცემულმა მოღვაწემ პ ე ტ რ ე უ მ ი კ ა შ ვ ი ლ მ ა უფრო ვრცლად დაიწყო ამ საგანზე`; ws_05334: `ხვდა აწ განსვენებული თ. დავით ე რ ი ს თ ა ვ ი და თავისებურად ფიცხად მკითხა:`. Most: ws_05334 (117; 11,911 w), ws_05401 (2; 9,901 w), ws_03681 (1; 17,294 w), ws_05885 (1; 6,713 w), ws_05940 (1; 113 w)
- literature: dracor_antonovi_tivit_mogzauroba: `გ ა მ ო ს ვ ლ ა მ ე ო თ ხ ე`; dracor_eristavi-dzuntsi: `(მ ს ა ხ უ რ ი გავა.)`; dracor_eristavi-gaqra: `ლი მაქვს, ერთი კაბაც ჩამაცვი. მ ი კ ი რ ტ უ მ – კარგი, კაბაც ჩაგაცმევ.`. Most: dracor_antonovi_tivit_mogzauroba (1; 6,316 w), dracor_eristavi-dzuntsi (1; 4,933 w), dracor_eristavi-gaqra (1; 4,976 w)
- wikiquote: 6695: `„გიყვარდეთ კ ა ც ნ ო, ე რ თ მ ა ნ ე რ თ ი! [...] პირველი მცნება ეს უნ`. Most: 6695 (1; 84 w)

**same letter 4 or more times in a row**

- wikipedia: 10822: `თაყვანისმცემლობის თავიდან აცილფფფფფების. მუსტაფა ქემალს სჯეროდა, `; 12402: `შენება, იმისათვის, რომ დაცული დდდდდა ერთიანად სტაბილიზებულიყო მთე`; 49883: ` გახდა შეძახილები "საქმე!", "აუუუუ", "მუზიკააანტ" — რომელიც მაში`. Most: 465500 (2; 34 w), 10822 (1; 11,987 w), 12402 (1; 3,285 w), 152955 (1; 998 w), 157392 (1; 87 w)
- acts_ministers: 57112: `სსსს – საავიაციო-სასოფლო-სამეურნეო`; 57112: `ო და ტექნიკური შემადგენლობები სსსს-ზე დაიშვება ექსპლუატანტის ხელ`; 57112: `2. ექსპლუატანტს ეკრძალება სსსს-ზე სამუშაოდ დაუშვას:`. Most: 57112 (23; 5,287 w), 1360389 (2; 598 w), 1354612 (1; 3,603 w), 1364135 (1; 1,429 w), 2692106 (1; 4,394 w)
- acts_government: 116482: `დდთთ წწწწსსსკ, სადაც:`; 116482: `გ) წწწწ არის დაბადების წელი;`. Most: 116482 (2; 3,064 w)
- voa: 7078964: `ლი სავარაუდო სამიზნეებიდან გადაააადგილეს. რუსეთმა ვერ მოახერხა, `. Most: 7078964 (1; 1,669 w)
- wikisource: ws_03883: `- ჰო, მართლა, ეეეეი, შენი ჭირიმე, ღმერთო, რა უდი`; ws_03883: `- ჰაი, და-და-და-და, უუუუ, დაა-დაადაა!.. - უეცრივ გაისმ`; ws_04776: `ლავ ხრიალებენ: - ჰასაან!.. ჰასაააან!.. თეზ ელა, - დააჩქარე! – უყ`. Most: ws_03883 (2; 13,011 w), ws_05755 (2; 1,989 w), ws_06153 (2; 24,318 w), ws_04776 (1; 16,592 w), ws_05334 (1; 11,911 w)
- literature: eltec_GEO00019_Tatarishvili: `- “და სულისაცა შენისა თაააანა”, - გაისმა ბავშვის წკრიალა `; eltec_GEO00019_Tatarishvili: `ცი... ქუ... ლისა... საკით... ხაააავი”, - ჩააგალობა ბავშვმა.`; eltec_GEO00019_Tatarishvili: `- “ძმაააანოო! გიხა...როდენ... მარა...დი`. Most: eltec_GEO00019_Tatarishvili (4; 23,102 w)

**same punctuation mark 6 or more times in a row**

- wikipedia: 10683: `. კრებდა ჲ (ანუ 60): ... (12) ......... ჲ (ანუ 60) და ....... (ყოველი`; 14839: `დრული წარწერაა მოთავსებული. “1......... 2........ 3.ხელმწიფისა ალექ [`; 35218: `”...........ის ძალები, რომლებიც ახლა იაპონ`. Most: 10683 (3; 3,011 w), 35218 (3; 3,192 w), 107163 (2; 1,823 w), 14839 (2; 2,557 w), 146374 (1; 823 w)
- acts_ministers: 49246: `ად ჩანაწერი ციფრის ან ტექსტის ?????? ხაზის გადაშლით და მასზედ ზემო`; 49246: ` მასალების გაცემის და მიღების ??????? ფ.`; 53788: `================================================================ მარეგულირებელი წესების მუხლი `. Most: 49246 (2; 3,537 w), 53788 (2; 2,036 w), 4348153 (1; 548 w), 64528 (1; 6,220 w)
- acts_government: 6645572: ` და სუვენირების საწარმოო ბაზა „„„„„„„„„„„„„მინისტრთა კაბინეტი შინაგან საქ`. Most: 6645572 (1; 233 w)
- acts_municipal: 4121213: `ილი II (საჯარიმო ქვითრის ყუა) −−−−−−−−−−−−−−−−−−−−−−−−−−−−−−−−−−−−−−−−−− (გადამხდელის სახელი, გვარი) −`; 4121213: `გ) −−−−−−−−−−−−−−−−−−−−−−−−−−−−−−− (სახელი, გვარი) ბანკის კოდი: `. Most: 4121213 (7; 160 w)
- journals: dialogue_198: `კე და სამოციქულო ეკლესიის მიერ....... ანათემა!`; healthecosoc_6500: `უფრო ბედნიერად ვიგრძნობდი, რომ...... იყო შემდეგი პასუხები: “ვხედავ`; hos_7362: `...... მილები`. Most: kly_4680 (30; 3,256 w), lawandworld_37 (2; 1,899 w), dialogue_198 (1; 4,140 w), healthecosoc_6500 (1; 1,363 w), hos_12487 (1; 2,689 w)
- voa: 1669573: `რ არ დაიბენი და როგორ მოკალი?!................. შენ მოკალი დანარჩენი ორი ხო?!`; 7659329: `იდერია, ოღონდ ბირთვული იარაღით........დიახ ეს განსხვავებული მოცემულო`; 7693542: `ო მომავალი წლების განმავლობაში....... ეს არაა მხოლოდ მაღალი ინფლაცი`. Most: 1669573 (1; 657 w), 7659329 (1; 1,582 w), 7693542 (1; 1,493 w)
- wikisource: ws_05311: `\\\\\\\"ალბათ შეჩვეული ალაგი წავართვი`; ws_05311: `\\\\\\\"აზრი რამ თუ აქვს აკვიატებული\`; ws_05311: `კუთხეს მივეფარე და გავიფიქრე: \\\\\\\"კვიატი რამ აედევნა. ბალღობას `. Most: ws_05311 (50; 5,205 w), ws_06153 (5; 24,318 w)
- theses: btu_21699269: `ების საერთაშორის პერსპექტივები--------------- 8 1.3ბლოქჩეინი საბანკო და ფინ`. Most: btu_21699269 (1; 5,731 w)
- wikibooks: 5242: `ებას, ესაჭიროება გარკვეული დრო...............`. Most: 5242 (1; 2,573 w)

**Georgian word over 30 letters**

- wikipedia: 67349: `ეხურებიანი ჯვარი. შესასვლელის ზემოთჰორიზონტალურგადანაკეცებიანი სათაურით და ორნამენტით მ ორთუ`; 90291: `ნოზინტრიფოსფორმჟავას (ატფ) და ნიკოტინამიდადენინდინუკლეოტიდფოსფატის აღდგენილი ფორმის (ნადფ. H) შე`; 90291: `ლა) გადასცემს. ეს უკანასკნელი ნიკოტინამიდადენინდინუკლეოტიდფოსფატს (ნადფ) აღადგენს ნადფ-H-ად. აქ`. Most: 343632 (12; 3,819 w), 238018 (4; 67 w), 398211 (3; 34 w), 145872 (2; 35 w), 90291 (2; 1,474 w)
- acts_ministers: 52384: `93. 1,2-ბის-მეთოქსიკარბონილთიოურეიდობენზოლი (ტოპსინი) ზდკ ორგ.გემო`; 52384: `210. დიიზოოქტილთიოგლიკოლატდიბუტილკალა ზდკ ს.-ტ.`; 52384: `973. სილოქსანჰექსამეთილპოლიდიმეთილპოლიმეთილ (ზდკ ორგ.აპკი`. Most: 6812091 (19; 2,751 w), 3358653 (18; 7,772 w), 52384 (6; 33,878 w), 70600 (4; 68,832 w), 72334 (4; 51,961 w)
- acts_government: 1812665: `გ) ინკურაბელურპაციენტთამედიკამენტებითუზრუნველყოფა, მათშორის დ)ინკურაბელური პაცი`; 2019189: `1. „სასარგებლოწიაღისეულისმოპოვებისლიცენზიისგაცემისწესისადაპირობებისშესახებდებულებისდამტკიცებისთაობაზე“ საქართველოსმთავრობის2005წლის`; 2024404: ` შედარებით დადებითიდინამიკაა, რაცნიშნავსრომგრძელვადიანპერსპექტივაში,რეგიონშიმზარდიმოსახლეობისსოცი`. Most: 2024404 (98; 9,916 w), 2024564 (97; 7,413 w), 2702520 (94; 6,160 w), 2364618 (58; 337 w), 2892015 (11; 142 w)
- acts_municipal: 1163065: `სამოქმედო სფეროში საქართველოს ადმინისტრაციულსამართალდარღვევათა კოდექსის დამრღვევი ფიზიკური ა`; 2429794: `მიზანია პროფესიონალიკადრების, სპეციალისტებისმომზადებასოფლისმეურნეობისათვის.`; 2550453: `მუხლი 4 დადგენილებაამოქმედდესგამოქვეყნებისთანავე.`. Most: 2640691 (15; 4,902 w), 6041121 (15; 1,468 w), 5647872 (13; 6,168 w), 3934750 (6; 723 w), 2669099 (4; 327 w)
- laws: 16426: `ს გარეშე, ასეთი ქმედებისათვის ადმინისტრაციულსახდელშეფარდებული პირის მიერ ან ამ დანაშაულისათ`; 16426: `ის გარეშე ასეთი ქმედებისათვის ადმინისტრაციულსახდელშეფარდებული პირის მიერ − ისჯება ჯარიმით ა`; 16426: `საბამისად ასეთი ქმედებისათვის ადმინისტრაციულსახდელშეფარდებული პირის მიერ, − ისჯება ჯარიმით `. Most: 16426 (3; 36,433 w), 32830 (3; 28,088 w), 31702 (2; 69,096 w), 28216 (1; 65,785 w), 5827850 (1; 11,186 w)
- journals: healthecosoc_12102: `ოობას, მიზნობრივ გამოყენებას, თანამშრომელთაუფლებებისდაცვასადამიზეზობრივიკავშირებისსწორინტერპრეტაციას.`; healthecosoc_12102: `ა ფსიქოსოციალური კეთილდღეობა, მაგრამჯანდაცვაშიდამატებითარსებობსპირდაპირიკავშირიპერსონალის რაოდენობას, კომპეტენციებსა და`; healthecosoc_12102: `ინ სწავლება ამცირებსქაღალდის, ოფისურირესურსებისადაგარკვეულისახისმგზავრობისსაჭიროებას.`. Most: interpretation_60 (5; 1,410 w), healthecosoc_12102 (4; 3,048 w), healthecosoc_12119 (4; 1,570 w), interpretation_16 (2; 2,164 w), kly_12179 (1; 1,458 w)
- acts_concourt: 3055763: ` ასევე დანიშვნითი თანამდებობა დაადგენსსახელმწიფოსამსახურისგანხორციელებისკონსტიტუციურსაფუძვლებს. იმავდროულად, საქართველოს კონ`; 3055763: `მუხლისახელმწიფოსავალდებულებს, დაადგინოსსახელმწიფოთანამდებობაზესაქმიანობისგონივრულიპირობებიდაგაუმართლებლადარშეზღუდოსმოქალაქისუფლება, მონაწილეობამიიღოსსახელმწიფომ`; 3055763: ` გათვალისწინებით, ვინაიდან„...განსაზღვრულიტიპისსახელმწიფოთანამდებობა, მისიშინაარსითდადანიშნულებითგ`. Most: 3055763 (6; 5,837 w), 3410281 (2; 1,096 w), 3504738 (2; 1,256 w)

**unbroken string over 45 characters**

- wikipedia: 8910: `ელჩობის მარშრუტი იყო შემდეგი: რიგა-კენიგსბერგი-ჰოლანდია-ინგლისი-ჰოლანდია-ვენა.`; 11236: `ჟულია-აუგუსტა-პია-ბარსინოს ან კოლონია-ფავენიტა-ჟულია-აუგუსტა-პატერნა-ბარსინოს უწოდებდნენ. მას რაიონის პატარ`; 16143: `არშრუტი იყო: თბილისი-დასავლეთ საქართველო-ყირიმი-კონსტანტინოპოლი-ალექსანდრია-კაირო-იერუსალიმი-კ. კვიპროსი-თარსუსი-კაისერი-არზრ`. Most: 343632 (8; 3,819 w), 238018 (4; 67 w), 16143 (2; 224 w), 200042 (2; 152 w), 343655 (2; 5,168 w)
- acts_ministers: 52384: `2,3,4,10,10-ჰექსაქლორ-1,4,4ა, 5,8,8ა-ჰექსაჰიდრო-1,4-ენდო-ეკზო-5,8-დიმეთანონაფტალინი 1,4,4ა,5,8,8ა-ჰექსა-ჰიდრო-1,2`; 52384: `ი ქრიზანტემის მჟავა, მარილები 2,2-დიმეთილ-3-პროპენილ-1-ციკლოპროპა-ანკარბონის მჟავა, მარილი; 3-იზობუ-ტენილ-`; 52384: `ბი ალიციკლური ჩამნაცვლებლებით 3-(ჰექსაჰიდრო-4,7-მეთანინდან-5-ილ)-1,1-დიმეთილშარდოვანა ჰერბანი`. Most: 52384 (22; 33,878 w), 4242018 (8; 1,884 w), 6812091 (7; 2,751 w), 4840014 (6; 10,006 w), 78868 (5; 2,768 w)
- acts_government: 55744: `რად ყოველ ერთეულზე: ნედლეულის ღირებულება+ტრანსპორტირება+მუშა–ხელი+ადმინისტრაციული ხარჯები +ენერგია+დღგ); გამოშვ`; 108370: `მცხადებელი ავსებს რეკვიზიტებს 1,2,3,4,5,6,7,9,10,11,12,13,14,15,16,17,19,20,21.`; 113662: `563. „საქგვირაბსპეცმშენი“(თელავ.სპ.სამშ.სამონტა-ჟო“სამმართ.)`. Most: 2024564 (79; 7,413 w), 2024404 (63; 9,916 w), 2702520 (59; 6,160 w), 2364618 (46; 337 w), 2196749 (10; 1,100 w)
- acts_municipal: 1221230: `რე ტერიტორიას - XII მ/რაიონი: 1,2,3,4,5,6,7,8,9,31,32,33,34,35,36,37,38,23,24,20,21,19,18,17.`; 1266384: `რიშსწორების ფორმით შესაბამისი დაწესებულების(საავადმყოფო,პოლიკლინიკა,ამბულატორია) საბანკო ანგარიშზე, ამ დაწესებ`; 1457727: `ი, 127¹ მუხლის მეხუთე ნაწილი, 145,146¹,148-ე,150-ე,150¹,151-ე,152-ე,152²,153 4,159-ე,159¹ მუხლები.`. Most: 5647872 (6; 6,168 w), 2669099 (3; 327 w), 3934750 (3; 723 w), 5668042 (3; 3,475 w), 6041121 (3; 1,468 w)
- laws: 32968: `ქტრონული ქსელებისა და არხების მშენებლობისთვის/დემონტაჟისთვის/ფუნქციონირებისთვის ან ამისთვის საჭირო საპროექტო `; 91612: `კანონით დადგენილი მოთხოვნების დარღვევისკენ/არეულობისკენ/დაუმორჩილებლობისკენ, აგრეთვე უკანონო ფორმით პენიტე`; 2244429: `ლი სხვა საკითხები, მათ შორის, დამფუძნებლების/პარტნიორების/აქციონერების/წევრების მიერ გადაწყვეტილების მიღების `. Most: 3452780 (4; 11,202 w), 2244429 (2; 28,219 w), 32968 (1; 5,032 w), 3311504 (1; 12,882 w), 4874066 (1; 11,946 w)
- journals: dialogue_192: `რინდელი მოხმობა.“ ტექსტი იხ., <http://archive.org/stream/corpusscriptoru08wissgoog#page/n105/ mode/2up> [15.07.2022] გარდა `; eugb_202: `ქტი 3,02%-დან 0,60%-მდე დაეცა (http://ictsd.org/i/news/bridgesrussiandigest/69878).`; healthecosoc_6721: `ებსაც უპირისპირებს ერთმანეთს. ჩრდილოეთი/განვითარებული/მოწინავე/მაღალშემოსავლიანი/მდიდარი და ა.შ კატეგორიაში მყოფი ქვეყ`. Most: healthecosoc_12102 (4; 3,048 w), healthecosoc_12119 (3; 1,570 w), interpretation_60 (3; 1,410 w), kly_4680 (3; 3,256 w), hos_2784 (2; 558 w)
- voa: 1441441: `ს ევროკომისიის რეკომენდაციებს http://ec.europa.eu/world/enp/docs/2012_enp_pack/progress_report_georgia_en.pdf ეყრდნობოდა საქართველოსთან მიმ`; 3101954: `-ს რკინიგზის სახელით ცნობილი: ჩუნცინი-დოსტიკი-მოსკოვი-ბრესტი-ლოძი-დუისბურგის მარშრუტი, რომელსაც ასევე „ახა`; 3101954: `-ევროპა) რომელიც, ბუნებრივია, ჩუნცინი-დოსტიკი-მოსკოვი-ბრესტი-ლოძი-დუისბურგის მარშრუტის მთავარი კონკურენტი `. Most: 3101954 (2; 575 w), 1441441 (1; 430 w), 3332010 (1; 512 w), 3817044 (1; 588 w), 3877746 (1; 941 w)
- acts_concourt: 3055763: ` ასევე დანიშვნითი თანამდებობა დაადგენსსახელმწიფოსამსახურისგანხორციელებისკონსტიტუციურსაფუძვლებს. იმავდროულად, საქართველოს კონს`; 3055763: `მუხლისახელმწიფოსავალდებულებს, დაადგინოსსახელმწიფოთანამდებობაზესაქმიანობისგონივრულიპირობებიდაგაუმართლებლადარშეზღუდოსმოქალაქისუფლება, მონაწილეობამიიღოსსახელმწიფომა`; 3055763: `მნიშვნელობის გათვალისწინებით, ვინაიდან„...განსაზღვრულიტიპისსახელმწიფოთანამდებობა, მისიშინაარსითდადანიშნულებითგა`. Most: 3055763 (3; 5,837 w), 3272778 (1; 7,981 w), 3750757 (1; 808 w)
- literature: dracor_antonovi_tivit_mogzauroba: `იასაული. ვაი,_რო_მე_ტკბილი_კაცი_ვარ_და_სხვა_იასაულებივით__არა_ვარ,_თორე,_თუ_ოთხიოთ_სხვილი_მათრახი_აგაყვანინე_მაგ_ზურგში,_მალე__გაშოვინებ_მე_შენ_სპირტსა"`; dracor_antonovi_tivit_mogzauroba: `ტასია. ძალიან_საუცხოოა,_გამზდელო._მოგცეს_იმათ_წიგნი?"`. Most: dracor_antonovi_tivit_mogzauroba (2; 6,316 w)

**paragraph starts with a closing mark (, . ; : ) cut fragment)**

- wikipedia: 111252: `? = ოსორკონ II ინველოთი სმენდეს`; 111252: `? = შოშენქ III? = ოსორკონ III`; 118397: `] სმარტფონებს გარკვეული განმასხ`. Most: 111252 (2; 70 w), 118397 (1; 1,122 w), 148867 (1; 308 w), 184419 (1; 482 w), 274073 (1; 279 w)
- acts_ministers: 3862: `,, პროკურატურის შესახებ“ საქართ`; 50266: `,,სახელმწიფოს საკუთრებაში არსებ`; 52984: `,,საქართველოს აღმასრულებელი ხელ`. Most: 1324933 (2; 70 w), 1341603 (2; 1,175 w), 1348772 (2; 1,430 w), 1358079 (2; 1,486 w), 1359620 (2; 1,256 w)
- acts_government: 622: `,,გ. ბეჟუაშვილისათვის უფლებამოს`; 640: `,,მ. უკლებასათვის უფლებამოსილებ`; 820: `,,გ. მჟავანაძისათვის უფლებამოსი`. Most: 10084 (2; 78 w), 102364 (2; 215 w), 10354 (2; 154 w), 104584 (2; 165 w), 104614 (2; 70 w)
- acts_municipal: 1037788: `,,ადგილობრივი თვითმმართველობის `; 1037803: `,,ადგილობრივი თვითმმართველობის `; 1037818: `,,ადგილობრივი თვითმმართველობის `. Most: 1478271 (2; 120 w), 1823934 (2; 57 w), 1823950 (2; 61 w), 1833173 (2; 66 w), 1878391 (2; 50 w)
- laws: 29914: `. საქართველოს 2010 წლის 28 ოქტო`; 32584: `. ამ კანონის მე-3 პუნქტით გათვა`; 33004: `. 1996 წლის 8 მარტის ხელშეკრულე`. Most: 29914 (1; 1,149 w), 32584 (1; 304 w), 33004 (1; 555 w)
- journals: adr_7713: `,,მედიაციის შესახებ“ საქართველო`; adr_7713: `,,ბათილია გარიგება, რომელიც არღ`; adr_7714: `,,ხელი შეუშალეთ სამართალწარმოებ`. Most: hos_2785 (17; 779 w), icl_11810 (12; 3,775 w), dialogue_394 (11; 5,350 w), adr_7714 (10; 13,478 w), interpretation_49 (9; 3,906 w)
- voa: 534095: `.ანუ, პრაქტიკულად, ის ავტოკრატი`; 1418380: `. „ეს შენ გეხებას“ კამპანიის მო`; 1796864: `... ნეტა შევხვედროდი ამ ადამიან`. Most: 1796864 (2; 3,656 w), 3792282 (2; 616 w), 7659329 (2; 1,582 w), 1418380 (1; 482 w), 1938013 (1; 820 w)
- acts_concourt: 1996918: `,,საქართველოს ახალგაზრდა იურისტ`. Most: 1996918 (1; 5,838 w)
- wikisource: ws_03442: `...წვიმა ნაღვლიანად შემომსისინე`; ws_03455: `... და როგორც პულსი მომაკვდავ კ`; ws_03634: `... იყო და არა იყო რა, აბა, ღვთ`. Most: ws_06391 (12; 22,318 w), ws_03634 (11; 51,264 w), ws_06526 (9; 260 w), ws_05625 (5; 1,695 w), ws_03442 (1; 1,474 w)
- literature: eltec_GEO00013_Lomtatidze: `... მე ვამბობ, მე საჯაროდ ვაცხა`; eltec_GEO00013_Lomtatidze: `...ყველაფერი ეს თურმე ჩამიწერია`; eltec_GEO00013_Lomtatidze: `...რაღაც სიმღერა მოვისმინე ამ წ`. Most: eltec_GEO00013_Lomtatidze (7; 16,223 w), eltec_GEO00014_Lomtatidze (5; 10,534 w), eltec_GEO00023_Tsereteli (1; 55,713 w)
- theses: btu_21699055: `,,სერვისის სასიცოცხლო ციკლი“ წა`; btu_21699424: `,,გუგლ მითი“, ლექტორების თანხმო`; btu_21699533: `,,Team building“ აქტივობები ხში`. Most: btu_21802967 (5; 7,873 w), btu_21802721 (3; 8,631 w), btu_21699055 (1; 14,594 w), btu_21699424 (1; 5,396 w), btu_21699533 (1; 7,916 w)
- wikibooks: 4713: `...სხვა ობიექტით შეცვლა`. Most: 4713 (1; 107 w)
- geostat: news_2756: `,,რეგიონული და მუნიციპალური პორ`; news_3315: `,,ოფიციალური სტატისტიკის შესახე`. Most: news_2756 (1; 310 w), news_3315 (1; 237 w)

**unbalanced or empty brackets ( ) [ ] ()**

- acts_ministers: 54790: `უტური სიმაღლის მნიშვნელობებში ( ) იმ პირობით, რომ არ არის გათვა`; 55282: `თველი ორგანოს წარმომადგენელი: ( )`; 55282: `გისტრაციის სამსახურის უფროსი: ( )`. Most: 82840 (35; 2,252 w), 1011258 (15; 6,176 w), 77938 (12; 1,338 w), 75322 (7; 2,380 w), 81658 (6; 1,607 w)
- acts_municipal: 1146192: `() ლარი ლიკვიდაციის შედეგი:`; 1857751: `[ ] შეესაბამება [ ] არ შეესაბამებ`; 6901383: `[ ] ძაღლი [ ] კატა პასუხისმგებელი`. Most: 1857751 (2; 638 w), 6901383 (2; 810 w), 1146192 (1; 313 w)
- journals: eugb_365: `ე მოთხოვნას (Henderson, 2005) []. ამასთან, გარკვეულ სპეციალიზე`; healthecosoc_6081: `აოდ მნიშვნელოვანი კომპონენტია (). თუმცა, ასევე მრავალფეროვანი `; healthecosoc_6081: `ებებთან გამკლავების საშუალება []. თუმცა, ამ მოსაზრების მართებუ`. Most: healthecosoc_6082 (19; 5,413 w), healthecosoc_6081 (9; 1,939 w), hos_11624 (2; 3,315 w), eugb_365 (1; 3,196 w)

**line of 30 or more characters with no space**

- wikipedia: 39306: `ნაცრისფერი=(წითელი+მწვანე+ცისფერი)/3`; 42959: `ნოე>>იაფეთი>>იოვანი>>თარში>>თარგამოსი.`; 42959: `ნოე>>იაფეთი>>ღამერი>>თარში>>თარგამოსი.`. Most: 42959 (2; 967 w), 122338 (1; 57 w), 145872 (1; 35 w), 151965 (1; 61 w), 238018 (1; 67 w)
- acts_ministers: 6274670: `-თბილისი-ზუგდიდი-სოხუმი-ზუგდიდი-თბილისი.`; 6274670: `-თბილისი-გურჯაანი-თელავი-გურჯაანი-თბილისი.`; 6274670: `-თბილისი-ხაშური-ახალციხე-თბილისი.`. Most: 6274670 (3; 599 w)
- acts_government: 2024564: `რეგიონს,ასევე,გააჩნიაქვანახშირისმარაგებივალე-ახალციხისაუზში.`. Most: 2024564 (1; 7,413 w)
- journals: healthecosoc_12102: `მდგრადიციფრულიადამიანურირესურსებისმართვისშემოთავაზებულიჩარჩო`. Most: healthecosoc_12102 (1; 3,048 w)

**Georgian and Latin letters in one word**

- wikipedia: 1167: `Iა`; 1418: `Cმდე`; 2881: `Aაქედან`. Most: 141386 (11; 12,146 w), 40333 (6; 938 w), 192943 (5; 553 w), 98097 (5; 628 w), 117573 (4; 926 w)
- acts_ministers: 46648: `მXკ`; 46648: `XმXკX`; 47188: `Cფ`. Most: 1450628 (12; 20,397 w), 1015607 (9; 4,796 w), 47188 (7; 1,255 w), 49876 (7; 979 w), 52384 (7; 33,878 w)
- acts_government: 2902: `IIს`; 35614: `UNDჩP`; 38530: `Iს`. Most: 5523053 (15; 6,118 w), 3744739 (7; 6,264 w), 3176389 (6; 142,231 w), 1018754 (5; 832 w), 3187388 (5; 363 w)
- acts_municipal: 1145091: `ტექნოლოგიებისa`; 1147189: `გXრ`; 1147222: `dაურთოს`. Most: 3960541 (6; 4,107 w), 1805698 (4; 1,285 w), 2619168 (4; 887 w), 5326451 (3; 1,486 w), 1478206 (2; 617 w)
- laws: 11896: `IIს`; 12610: `სსმI სსმI`; 14728: `Iს`. Most: 5506726 (6; 986 w), 4334842 (5; 7,292 w), 30328 (4; 8,080 w), 12610 (2; 3,322 w), 1618592 (2; 8,124 w)
- journals: constcourt_JCL-Vol1-2018_02: `Nას`; constcourt_journal-2022-1_02: `dictaაღნიშნავს`; constcourt_journal-2023-1_06: `IIს`. Most: hos_4076 (18; 2,422 w), lawandworld_84 (10; 1,697 w), hos_7355 (8; 3,227 w), kly_12179 (7; 1,458 w), eugb_231 (5; 2,531 w)
- voa: 521345: `pირველ`; 521345: `eს`; 521607: `Dა`. Most: 521345 (2; 192 w), 537011 (2; 594 w), 1208253 (1; 445 w), 1208439 (1; 528 w), 1531895 (1; 498 w)
- acts_concourt: 1093155: `Aეს Aაქედან`; 1093155: `თუU`; 1093155: `Eეს`. Most: 3808762 (26; 3,236 w), 3027926 (21; 5,966 w), 5611042 (14; 5,355 w), 5396245 (10; 1,611 w), 1093155 (9; 8,678 w)
- wikisource: ws_03545: `ჩAვკლათ`; ws_04676: `ბაVშვი`; ws_04776: `ჩადრებშI Aადრევაც Uკვირდა იშვიათI ტოXლიშვილი`. Most: ws_04776 (11; 16,592 w), ws_06307 (6; 8,831 w), ws_05334 (5; 11,911 w), ws_05915 (2; 8,839 w), ws_06391 (2; 22,318 w)
- theses: btu_21699055: `ITდეპარტამენტთან`; btu_21699368: `ხეLმძღვანელობას`; btu_21769804: `ღoნისძიებისთვის`. Most: btu_21699055 (1; 14,594 w), btu_21699368 (1; 7,619 w), btu_21769804 (1; 6,116 w), btu_22247874 (1; 10,667 w)
- wikibooks: 1857: `Undoან`; 3036: `ROMი`; 3036: `DVDც ROMი`. Most: 7981 (6; 11,134 w), 4603 (4; 2,667 w), 3036 (3; 1,369 w), 4473 (2; 1,434 w), 7843 (2; 213 w)
- geostat: file_13640: `Fფრინველების`; file_13640: `XIVს XVIIIს XVIIIს`. Most: file_13640 (4; 3,859 w)
- wikiquote: 6959: `მიგვაჩNია`. Most: 6959 (1; 289 w)

**Georgian and Cyrillic letters in one word**

- wikipedia: 3284: `ვოლфიუსისა`; 14142: `пსტიპენდიებს`; 14654: `ანტიციკლონებიы`. Most: 62383 (5; 327 w), 611388 (4; 509 w), 131278 (2; 4,067 w), 313168 (2; 224 w), 534077 (2; 235 w)
- acts_ministers: 52384: `ანტრაქინონისС`; 52612: `მონოქლორამინიб`; 52630: `фკონტროლებს`. Most: 2673636 (4; 4,311 w), 6793579 (4; 10,265 w), 6812166 (3; 776 w), 1971216 (2; 9,881 w), 1973305 (2; 488 w)
- acts_government: 2187143: `განთავსებულШ`; 2196468: `შю`; 2196468: `დაკავშшრებული`. Most: 2196468 (2; 2,811 w), 2187143 (1; 1,688 w), 2601783 (1; 532 w), 2886996 (1; 15,007 w), 4356724 (1; 3,010 w)
- acts_municipal: 1002683: `გამგებელიю`; 1819965: `შესაბამისადб`; 1821545: `შესაბამისადю`. Most: 1821545 (2; 150 w), 2821681 (2; 328 w), 3591574 (2; 693 w), 1002683 (1; 1,065 w), 1819965 (1; 86 w)
- laws: 4697482: `ვალდებულებებისათვისб`. Most: 4697482 (1; 1,615 w)
- journals: civres_11587: `Фრანციცული`; civres_11587: `როზბიфი`; icl_11802: `ხენთხლрლ`. Most: civres_11587 (2; 6,045 w), icl_11802 (1; 2,289 w), icl_11812 (1; 2,392 w)
- voa: 536409: `გარდაცვдილია`; 1504789: `აპატიმრებენю მიზეზითб`; 1504789: `ჩაერთოю რაცб ზეწოლითб`. Most: 1504789 (5; 654 w), 536409 (1; 597 w)
- acts_concourt: 4252828: `თავისუფლებასю`; 5877731: `ნორმისб`; 6856510: `პირшს`. Most: 4252828 (1; 3,480 w), 5877731 (1; 5,730 w), 6856510 (1; 1,290 w)
- wikisource: ws_03681: `შერცხვენილо`; ws_05606: `ჟоხჭк соხჭк ნет кусჭй ნет`; ws_07186: `фალუს фალუს`. Most: ws_05606 (8; 6,747 w), ws_07186 (2; 49,978 w), ws_03681 (1; 17,294 w)
- literature: eltec_GEO00012_Mgaloblishvili: `შიმშсლით`. Most: eltec_GEO00012_Mgaloblishvili (1; 18,816 w)

**Georgian and another script or mark in one word**

- wikipedia: 3284: `Φისიკა`; 4977: `დʿმტის`; 11853: `दრალიზებულ`. Most: 450698 (12; 432 w), 56011 (10; 8,127 w), 543171 (5; 2,383 w), 109519 (3; 800 w), 248897 (3; 256 w)
- acts_ministers: 56920: `ეº`; 86554: `ºჩ`. Most: 56920 (1; 29,387 w), 86554 (1; 6,749 w)
- journals: civres_11587: `ტელეგრაφის`; hos_2785: `ۥთან ۥში`; icl_11145: `ბოყˤ`. Most: linguistics_11368 (34; 2,468 w), icl_11145 (13; 3,012 w), hos_2785 (2; 779 w), civres_11587 (1; 6,045 w), icl_11797 (1; 1,781 w)

**Georgian in a legacy font (3 or more Latin-coded words in a paragraph)**

- wikipedia: 290330: `iTunes iTunes iTunes`; 336063: `TalkRadar TalkRadar iTunes TalkRadar`; 489757: `StageCraft StageCraft StageCraft StageCraft StageCraft StageCraft`. Most: 489757 (6; 3,183 w), 336063 (4; 206 w), 290330 (3; 60 w), 891736 (3; 355 w)

**glued words (word-list test)**

- wikipedia: 604: `ახალმიღებული`; 823: `სოციოპოლიტიკურად`; 823: `ჭაობიანობის`. Most: 55865 (60; 9,547 w), 899727 (60; 8,453 w), 141386 (56; 12,146 w), 35249 (56; 10,974 w), 1368 (53; 12,900 w)
- acts_ministers: 3832: `შინიონების`; 3832: `წინამდარე ორგანოპლასტიკური`; 3844: `დამოწმებებისათვის`. Most: 70600 (567; 68,832 w), 1369185 (161; 60,882 w), 52384 (156; 33,878 w), 72334 (151; 51,961 w), 1099016 (145; 26,701 w)
- acts_government: 1108: `ნიკოლეიშვილისათვის`; 1294: `ლილუაშვილისათვის`; 1492: `ამანათიძეს`. Most: 3176389 (460; 142,231 w), 2372203 (220; 40,210 w), 2185967 (154; 50,187 w), 55156 (144; 51,739 w), 2024564 (116; 7,413 w)
- acts_municipal: 1000097: `აუქციონებისათვის`; 1001098: `პრესმდივნისა`; 1001098: `პრესმდივანის`. Most: 5287492 (47; 1,796 w), 2640691 (45; 4,902 w), 5647872 (30; 6,168 w), 2208196 (27; 9,607 w), 4508064 (25; 10,283 w)
- laws: 646: `ქვეკომიტეტებს`; 652: `ანაგარიში`; 652: `უარისას`. Most: 31702 (67; 69,096 w), 31882 (38; 67,387 w), 32866 (37; 21,755 w), 28216 (34; 65,785 w), 1043717 (33; 57,776 w)
- journals: adr_7713: `მედიაციაუნარიანობა`; adr_7713: `მორიგებისთვის აღსრულებაუნარიანი`; adr_7713: `აღსრულებაუნარიანი`. Most: dialogue_192 (49; 10,433 w), hos_8299 (41; 2,696 w), dialogue_394 (40; 5,350 w), hos_2839 (40; 3,951 w), civres_11592 (38; 4,086 w)
- voa: 520608: `ბიზნესწრეები`; 520608: `შრომაზეა`; 520608: `მაკბარნი`. Most: 4411333 (70; 495 w), 5832682 (26; 647 w), 5312602 (15; 1,501 w), 7409975 (15; 2,472 w), 7441738 (13; 3,550 w)
- acts_concourt: 1093155: `გათანაბრებულები`; 1093155: `ადამიანისვე`; 1093155: `ნორმისთვისაც`. Most: 6191618 (24; 12,213 w), 1367934 (20; 6,792 w), 3982960 (17; 10,953 w), 5003418 (17; 7,456 w), 1309814 (15; 17,921 w)
- wikisource: ws_00032: `ხევსურისამ`; ws_00032: `ასახელად`; ws_00032: `თმაშეღებილი`. Most: ws_06242 (603; 62,233 w), ws_05362 (343; 39,818 w), ws_04878 (270; 51,135 w), ws_05280 (267; 37,894 w), ws_04896 (258; 34,782 w)
- literature: dracor_antonov_solar_eclipse: `დაგეცათ`; dracor_antonov_solar_eclipse: `ვინმეებისთვის`; dracor_antonov_solar_eclipse: `გაგიტან`. Most: eltec_GEO00023_Tsereteli (334; 55,713 w), eltec_GEO00012_Mgaloblishvili (175; 18,816 w), eltec_GEO00019_Tatarishvili (124; 23,102 w), eltec_GEO00011_Mgaloblishvili (117; 19,400 w), eltec_GEO00028_Lortqipanidze (91; 14,118 w)
- theses: btu_21699055: `ქვეპროცესი`; btu_21699055: `თანხვედრისათვის`; btu_21699055: `თვითორგანიზებულობა`. Most: btu_21802721 (33; 8,631 w), btu_21699269 (22; 5,731 w), btu_22247874 (20; 10,667 w), btu_21715038 (13; 6,857 w), btu_21869460 (13; 8,829 w)
- wikibooks: 1819: `ვიდეომეხსიერებაში`; 1819: `ვიდეომეხსიერების`; 1819: `ვიდეომეხსიერების`. Most: 7981 (36; 11,134 w), 3043 (14; 4,131 w), 5818 (13; 2,980 w), 5242 (11; 2,573 w), 7767 (11; 567 w)
- geostat: file_13617: `კოეფიციენტისაგან`; file_13617: `დანაზოგებისათვის`; file_13617: `არაკორპორაციული`. Most: file_13640 (13; 3,859 w), file_27463 (9; 6,616 w), file_32441 (7; 6,353 w), file_44384 (6; 2,604 w), file_51751 (6; 1,219 w)
- wikiquote: 1747: `ტკბილიაო`; 1747: `გემრიელიაო`; 1747: `მამასახლისობას`. Most: 1747 (41; 3,890 w), 2018 (26; 2,193 w), 3393 (9; 977 w), 3721 (6; 1,077 w), 6370 (5; 688 w)

**short paragraph repeated 3 or more times in one document (running head, refrain)**

- wikipedia: 3370: `რბილი: არ არსებობს. (x10)`; 4628: `საგარეო პოლიტიკა (x3)`; 11155: `საქართველოს კპ ცკ-ის მდივანი ჯ. პატიაშვილი (x3)`. Most: 49135 (113; 1,316 w), 88219 (46; 305 w), 270682 (35; 669 w), 360071 (31; 811 w), 46681 (30; 197 w)
- acts_ministers: 47848: `საპატრულო-საგუშაგო სამსახურის განწესებები მოვალენი არიან: (x3)`; 48964: `ორგანიზაციის ხელმძღვანელი მთავარი ბუღალტერი ბ. ა. (x3)`; 49486: `დანართი 3) შესაბამისად. (x6)`. Most: 70600 (1079; 68,832 w), 72334 (282; 51,961 w), 1033317 (189; 21,034 w), 1388586 (175; 18,702 w), 1010076 (86; 9,690 w)
- acts_government: 3004: `ბ) პროფესიულ უმაღლეს საგანმანათლებლო პროგრამაზე – 10 სტუდენტს. (x3)`; 5014: `ა) ტერიტორიის ფოტოებს; (x5)`; 6100: `დიზელში, ბენზინში, ნავთში, რეაქტიულ საწვავში, ზეთებში, ნავთობში, მაზუთ (x4)`. Most: 1291035 (293; 30,939 w), 2521948 (240; 5,144 w), 5263611 (171; 9,512 w), 2702520 (149; 6,160 w), 1208699 (110; 9,479 w)
- acts_municipal: 1001098: `3. კანონმდებლობით გათვალისწინებული სხვა უფლება-მოვალეობების განხორციელ (x3)`; 1004543: `დ) გამგებლის დავალებით სხვა უფლებამოსილებათა განხორციელება. (x4)`; 1017440: `ბ) ტერიტორიების გამოყენებისა და განაშენიანების დასაშვები სახეობები, რო (x7)`. Most: 1145100 (333; 6,732 w), 1537319 (166; 3,250 w), 4437314 (87; 3,280 w), 3117627 (81; 3,677 w), 3506786 (78; 5,694 w)
- laws: 1960: `ზ) უმოტორო ტრანსპორტით გადაადგილება სამენეჯმენტო გეგმით გათვალისწინებუ (x3)`; 13660: `ე) გაცემული მოწმობის სერია და ნომერი. (x4)`; 14752: `ბ) საგანმანათლებლო საქმიანობა; (x3)`. Most: 16426 (136; 36,433 w), 16492 (42; 20,912 w), 29962 (32; 46,248 w), 90676 (28; 20,230 w), 15622 (27; 38,549 w)
- journals: adr_8344: `ტყემალაძე ს., მედიაცია საქართველოში: ტრადიციიდან თანამედროვეობამდე, თბ (x3)`; constcourt_journal-2021-1_03: `ჯონ ლოკი (x3)`; constcourt_journal-2024-1_05: `ფაქტობრივი გარემოებები (x5)`. Most: healthecosoc_7457 (26; 6,798 w), healthecosoc_6805 (18; 3,882 w), icl_11144 (18; 1,288 w), kly_4680 (13; 3,256 w), orbeliani_253 (10; 3,586 w)
- acts_concourt: 1309814: `ე მუხლთან მიმართებით. (x3)`; 2549051: `42-ემუხლის პირველ პუნქტთან მიმართებით. (x3)`; 5877716: `დანართი №2-ის (x5)`. Most: 5877716 (5; 1,914 w), 1309814 (3; 17,921 w), 2549051 (3; 15,160 w), 6172043 (3; 2,651 w), 6454194 (3; 736 w)
- wikisource: ws_03548: `ლუხუმი (ლელას) (x4)`; ws_03634: `- ამ წამს აქ იყო!.. (x3)`; ws_03767: `მეორე ქალი (x3)`. Most: ws_07093 (49; 12,514 w), ws_05885 (41; 6,713 w), ws_05779 (40; 9,085 w), ws_05346 (37; 11,208 w), ws_04275 (24; 7,572 w)
- literature: dracor_antonov_solar_eclipse: `გამოსვლა მეექვსე (x3)`; dracor_eristavi-dava: `გამოსვლა მეექვსე (x5)`; dracor_eristavi-dzuntsi: `კარაპეტა. მერე? (x3)`. Most: dracor_eristavi-dava (63; 6,648 w), dracor_antonov_solar_eclipse (18; 8,197 w), dracor_eristavi-gaqra (12; 4,976 w), dracor_tsereteli_dzvelsa_da_axals_shoris (12; 9,324 w), eltec_GEO00013_Lomtatidze (9; 16,223 w)
- theses: btu_21803163: `● არ შეცვლილა (x6)`. Most: btu_21803163 (9; 8,361 w)
- wikibooks: 2058: `ანალოგიურად იუღლებიან: (x3)`; 3036: `საკონტროლო კითხვები და დავალებები: (x3)`; 3043: `საკონტროლო კითხვები და დავალებები: (x5)`. Most: 7402 (6; 40 w), 3043 (5; 4,131 w), 3093 (4; 41 w), 4308 (4; 846 w), 5418 (4; 213 w)

Most frequent mixed-script words:

- wikipedia: `კვადრანტებიː` (18), `Iის` (7), `tლღ` (6), `IIს` (4), `Iს` (4), `XIIIს` (4), `XXს` (4), `tდუღ` (4), `ǂხომანის` (4), `თამაზII` (4), `მაშIნ` (4), `ოფშI` (4), `BAFTAს` (3), `Cში` (3), `IIა` (3), `IIბ` (3), `IVს` (3), `VIIIს` (3), `VIს` (3), `XIIსს` (3), `XVს` (3), `აღნიშNული` (3), `ბერძNული` (3), `მX` (3), `ყურძNის` (3)
- acts_ministers: `IIს` (30), `Iს` (24), `დბA` (11), `IIბ` (9), `Xმპ` (8), `iს` (8), `სმX` (7), `XIIIმს` (6), `მმX` (6), `შორისб` (5), `Bსრ` (5), `იქნуს` (4), `Cფ` (4), `IIა` (4), `IIკვ` (4), `IVა` (4), `Iა` (4), `Kა` (4), `XIმპ` (4), `Bაცილლუს` (3), `IIIა` (3), `IIIკვ` (3), `IIმს` (3), `Xსვ` (3), `ინიციшრება` (2)
- acts_government: `IIს` (63), `Iს` (57), `XIმპ` (20), `IIმს` (11), `Xმპ` (11), `IVმს` (6), `Nო` (5), `დბA` (5), `XIIრს` (4), `ბარიXლიტრს` (4), `გათვალისწინებულi` (4), `IIIა` (3), `Pშ` (3), `XIVმს` (3), `XIმს` (3), `ჩPA` (3), `Aმ` (2), `IIIბ` (2), `IIIკვარტალები` (2), `IშO` (2), `Nგ` (2), `Pბალ` (2), `Pნ` (2), `VIმს` (2), `Vმს` (2)
- acts_municipal: `ლX` (6), `ქN` (5), `სანიტარiული` (4), `შესაბამისადб` (3), `შესაბამისადю` (3), `IIს` (3), `Dდახმარების` (2), `IVმს` (2), `XIმპ` (2), `Xმპ` (2), `თავიI` (2), `სანიტარiულ` (2), `ფN` (2), `აკადემიაж` (1), `ასიგნებიდანж` (1), `ბოдო` (1), `გამგებელიю` (1), `დარეგისტრირებულიж` (1), `დაფინანსებასю` (1), `დაცვაж` (1), `დოკუმენტიж` (1), `იქნуს` (1), `კოდიЖ` (1), `საფუძველზეб` (1), `სსმб` (1)
- laws: `Iს` (27), `IIს` (17), `სსმI` (4), `ვალდებულებებისათვისб` (1), `XIმს` (1), `Xმპ` (1), `დაკავშირებულi` (1), `კგCO` (1), `მX` (1), `რადიოსxიშირული` (1), `როmლითაც` (1)
- journals: `ყˤ` (6), `Nას` (5), `Pსაშ` (3), `თამÀმ` (3), `კაÁ` (3), `XIXს` (2), `Áა` (2), `ზეÁდან` (2), `ინტელექტიs` (2), `რასათÂსმე` (2), `თᎢრგლეზერ` (2), `თᎢრიგზელ` (2), `თᎢრიგლეზერ` (2), `უსურმᎢნ` (2), `შიშლᎢგ` (2), `ჰᎢლ` (2), `Фრანციცული` (1), `фუქირისთეი` (1), `როზბიфი` (1), `ხენთხლрლ` (1), `Aსუფიქსი` (1), `IIს` (1), `IVკლასის` (1), `Pუხარისხო` (1), `Pხარისხიანი` (1)
- voa: `აპატიმრებენю` (1), `გარდაცვдილია` (1), `ზეწოლითб` (1), `მიზეზითб` (1), `რაცб` (1), `ჩაერთოю` (1), `Dა` (1), `eს` (1), `hქონდათ` (1), `pირველ` (1), `tაიმსის` (1), `აზერბაიჯaნის` (1), `განსახიlველ` (1), `გენeralur` (1), `დარბაzში` (1), `დიდებაშიc` (1), `ეკონომიკuრი` (1), `ეკონტრoლებინათ` (1), `თავmჯდომარე` (1), `კადiროვმა` (1), `კოლექტიურიIT` (1), `მარტიs` (1), `მნiშვნელოვანია` (1), `ნაღმსაწინააღმდეგოN` (1), `პაNOრამა` (1)
- acts_concourt: `Iს` (65), `IIს` (52), `Xმპ` (40), `IVმს` (10), `VIIIმს` (10), `VIIრს` (7), `XIმპ` (6), `Nას` (4), `IIმს` (3), `IXმს` (3), `Vრს` (3), `XIIIმს` (3), `XIმს` (3), `Eეს` (2), `VIმს` (2), `Xს` (2), `სსმI` (2), `თავისუფლებასю` (1), `ნორმისб` (1), `პირшს` (1), `Aამ` (1), `Aამასთან` (1), `Aამდენად` (1), `Aამიტომ` (1), `Aაქედან` (1)
- wikisource: `кусჭй` (2), `фალუს` (2), `ნет` (2), `соხჭк` (1), `ბჭрჭн` (1), `ჟоხჭк` (1), `შერცხვენილо` (1), `ხჭрჭн` (1), `Aადრევაც` (1), `Aლბად` (1), `Aრა` (1), `Dფიტ` (1), `Fანჯარა` (1), `Gგარედგან` (1), `Hბიტკმტ` (1), `Lდტ` (1), `Lორი` (1), `Mაგრამ` (1), `Mე` (1), `Uკვირდა` (1), `Uჰფლჯყფხფკმყბრ` (1), `Çფ` (1), `Ïათასში` (1), `ათIოდე` (1), `ამგებeლნიც` (1)
- literature: `შიმშсლით` (1)
- theses: `COBITარ` (1), `ITდეპარტამენტთან` (1), `ღoნისძიებისთვის` (1), `ხეLმძღვანელობას` (1)
- wikibooks: `Mმოჩარჩოებული` (3), `ROMი` (2), `Aამ` (1), `Aარმატურის` (1), `Aახალი` (1), `DVDც` (1), `Explorerში` (1), `Eეს` (1), `Fფაქტიურად` (1), `Gგანმტკიცების` (1), `Kკოიტერის` (1), `Mმაშინ` (1), `Nკრიტ` (1), `Undoან` (1), `Uუდიდესი` (1), `Wordpadი` (1), `errorMessageფუნქცია` (1), `qახორცილეებს` (1), `qმართავს` (1), `მf` (1), `ნორმეBით` (1), `შPთ` (1)
- geostat: `XVIIIს` (2), `Fფრინველების` (1), `XIVს` (1)
- wikiquote: `მიგვაჩNია` (1)

Glued-word test: 114,011 word forms of the corpus are flagged. Georgian builds long compounds, so part of these are real words; the rate per source is what matters.

| Source | Flagged occurrences | per 10,000 words | Documents |
|---|---|---|---|
| wikipedia | 93,441 | 35.34 | 40,326 |
| acts_ministers | 9,959 | 11.10 | 2,171 |
| acts_government | 7,711 | 12.49 | 1,999 |
| acts_municipal | 3,081 | 8.48 | 1,359 |
| laws | 1,751 | 4.98 | 417 |
| journals | 7,111 | 26.66 | 994 |
| voa | 4,766 | 18.11 | 2,439 |
| acts_concourt | 1,089 | 5.39 | 430 |
| wikisource | 9,353 | 66.34 | 715 |
| literature | 1,404 | 63.82 | 17 |
| theses | 204 | 16.10 | 16 |
| wikibooks | 417 | 33.54 | 160 |
| geostat | 101 | 9.39 | 42 |
| wikiquote | 136 | 72.27 | 41 |

## Paragraphs (e)

The first paragraph of a document (its title, where the cleaner writes one) is not counted here.

| Source | Body paragraphs | Not ending in sentence punctuation | Words in them | Under 3 words | Under 5 words | Words in paragraphs under 5 words | With line breaks (verse) |
|---|---|---|---|---|---|---|---|
| wikipedia | 772,254 | 169,028 (21.888%) | 467,382 (1.768%) | 135,493 (17.545%) | 166,629 (21.577%) | 287,601 (1.088%) | 1,110 |
| acts_ministers | 559,876 | 56,327 (10.061%) | 356,918 (3.979%) | 12,383 (2.212%) | 83,225 (14.865%) | 269,003 (2.999%) | 0 |
| acts_government | 330,196 | 30,049 (9.100%) | 204,310 (3.310%) | 5,693 (1.724%) | 42,226 (12.788%) | 137,176 (2.222%) | 0 |
| acts_municipal | 227,645 | 24,816 (10.901%) | 171,270 (4.715%) | 4,345 (1.909%) | 35,437 (15.567%) | 117,545 (3.236%) | 0 |
| laws | 186,633 | 28,120 (15.067%) | 178,407 (5.076%) | 2,966 (1.589%) | 19,817 (10.618%) | 64,384 (1.832%) | 0 |
| journals | 51,959 | 9,114 (17.541%) | 101,378 (3.801%) | 2,097 (4.036%) | 5,687 (10.945%) | 16,035 (0.601%) | 0 |
| voa | 70,773 | 4,012 (5.669%) | 59,091 (2.245%) | 0 (0.000%) | 1,822 (2.574%) | 6,493 (0.247%) | 0 |
| acts_concourt | 29,981 | 679 (2.265%) | 11,702 (0.579%) | 28 (0.093%) | 584 (1.948%) | 1,916 (0.095%) | 0 |
| wikisource | 40,393 | 3,478 (8.610%) | 28,765 (2.040%) | 4,397 (10.886%) | 7,628 (18.884%) | 17,246 (1.223%) | 5,175 |
| literature | 8,821 | 282 (3.197%) | 1,377 (0.626%) | 564 (6.394%) | 1,510 (17.118%) | 4,368 (1.985%) | 0 |
| theses | 4,291 | 1,375 (32.044%) | 9,863 (7.786%) | 454 (10.580%) | 864 (20.135%) | 2,120 (1.674%) | 0 |
| wikibooks | 4,852 | 1,266 (26.092%) | 9,056 (7.283%) | 568 (11.707%) | 1,058 (21.805%) | 2,622 (2.109%) | 185 |
| geostat | 3,977 | 158 (3.973%) | 437 (0.406%) | 85 (2.137%) | 138 (3.470%) | 324 (0.301%) | 0 |
| wikiquote | 1,634 | 819 (50.122%) | 5,326 (28.303%) | 86 (5.263%) | 372 (22.766%) | 1,197 (6.361%) | 134 |

## Most frequent paragraphs and lines (f)

Most frequent paragraphs (up to 300 characters). Those found 20 times or more: 1,041 distinct, 118,184 occurrences, 225,831 words (0.389%).

| Count | Words in all | By source | Text |
|---|---|---|---|
| 14,347 | 14,347 | wikipedia 14347 | ბიოგრაფია |
| 12,403 | 12,403 | wikipedia 12401, wikibooks 1, wikiquote 1 | ისტორია |
| 2,899 | 2,899 | wikipedia 2899 | დემოგრაფია |
| 2,683 | 2,683 | wikipedia 2683 | გეოგრაფია |
| 2,361 | 2,361 | wikipedia 2361 | კარიერა |
| 2,018 | 4,036 | wikipedia 2018 | პირადი ცხოვრება |
| 1,654 | 1,654 | wikipedia 1654 | სიუჟეტი |
| 1,573 | 3,146 | wikipedia 1573 | ადრეული ცხოვრება |
| 1,310 | 3,930 | acts_ministers 722, acts_government 288, acts_municipal 295, laws 5 | მუხლი 1. ზოგადი დებულებები |
| 1,262 | 5,048 | acts_ministers 15, acts_government 435, acts_municipal 812 | მუხლი 2 დადგენილება ამოქმედდეს გამოქვეყნებისთანავე. |
| 1,188 | 1,188 | wikipedia 1188 | აღწერა |
| 1,146 | 1,146 | wikipedia 1146 | ეკონომიკა |
| 1,140 | 1,140 | wikipedia 1140 | მოსახლეობა |
| 1,055 | 3,165 | acts_ministers 504, acts_government 277, acts_municipal 256, laws 18 | მუხლი 1. ზოგადი დებულებანი |
| 1,027 | 2,054 | wikipedia 1027 | ადრეული წლები |
| 916 | 916 | wikipedia 914, wikibooks 2 | არქიტექტურა |
| 754 | 754 | wikipedia 754 | ოჯახი |
| 753 | 753 | wikipedia 753 | კლიმატი |
| 745 | 745 | wikipedia 743, geostat 1, wikiquote 1 | განათლება |
| 728 | 728 | wikipedia 727, geostat 1 | გარდაცვალება |
| 728 | 2,184 | acts_ministers 330, acts_government 196, acts_municipal 122, laws 80 | მუხლი 2. ტერმინთა განმარტება |
| 723 | 723 | wikipedia 723 | ეტიმოლოგია |
| 687 | 687 | wikipedia 687 | ჯილდოები |
| 681 | 2,724 | acts_ministers 2, acts_government 302, acts_municipal 377 | მუხლი 3 დადგენილება ამოქმედდეს გამოქვეყნებისთანავე. |
| 631 | 1,262 | wikipedia 631 | საკლუბო კარიერა |
| 572 | 1,716 | acts_ministers 230, acts_government 111, acts_municipal 101, laws 130 | თავი I ზოგადი დებულებანი |
| 568 | 1,136 | wikipedia 568 | პოლიტიკური კარიერა |
| 554 | 1,662 | acts_ministers 295, acts_government 99, acts_municipal 107, laws 53 | თავი I ზოგადი დებულებები |
| 535 | 535 | wikipedia 535 | სახელწოდება |
| 533 | 533 | wikipedia 533 | შვილები |
| 524 | 524 | wikipedia 524 | ღირსშესანიშნაობები |
| 501 | 1,002 | wikipedia 501 | ბოტანიკური აღწერა |
| 497 | 497 | wikipedia 497 | შემოქმედება |
| 494 | 988 | wikipedia 494 | სანაკრებო კარიერა |
| 486 | 486 | wikipedia 486 | ხსოვნა |
| 484 | 968 | wikipedia 484 | ადმინისტრაციული დაყოფა |
| 444 | 444 | wikipedia 443, wikiquote 1 | ცხოვრება |
| 438 | 438 | wikipedia 438 | მემკვიდრეობა |
| 435 | 1,740 | wikipedia 435 | ადრეული ცხოვრება და განათლება |
| 421 | 421 | wikipedia 421 | რეზოლუცია |
| 417 | 417 | wikipedia 416, wikibooks 1 | კულტურა |
| 413 | 413 | wikipedia 413 | ტრანსპორტი |
| 400 | 2,000 | acts_ministers 395, acts_government 2, acts_municipal 3 | მუხლი 2 ეს ბრძანება ამოქმედდეს გამოქვეყნებისთანავე. |
| 397 | 1,191 | acts_ministers 377, acts_government 13, acts_municipal 7 | 2. ბრძანება ამოქმედდეს გამოქვეყნებისთანავე. |
| 389 | 389 | wikipedia 387, wikibooks 1, wikiquote 1 | რელიგია |
| 355 | 710 | acts_ministers 37, acts_government 8, acts_municipal 307, laws 3 | ა) განცხადება; |
| 355 | 1,065 | acts_municipal 355 | შედეგების შეფასების ინდიკატორები: |
| 349 | 349 | wikipedia 346, journals 3 | შედეგები |
| 345 | 1,035 | acts_ministers 1, acts_government 336, laws 8 | საქართველოს პარლამენტი ადგენს: |
| 336 | 1,008 | acts_ministers 183, acts_government 90, acts_municipal 62, laws 1 | მუხლი 1. რეგულირების სფერო |
| 330 | 330 | wikipedia 330 | მდებარეობა |
| 327 | 654 | acts_ministers 327 | ა) მუშები; |
| 320 | 320 | wikipedia 316, wikibooks 4 | გამოყენება |
| 301 | 1,204 | acts_ministers 292, acts_government 7, acts_municipal 2 | 2. ეს ბრძანება ამოქმედდეს გამოქვეყნებისთანავე. |
| 300 | 300 | wikipedia 297, wikibooks 3 | შინაარსი |
| 294 | 882 | acts_ministers 81, acts_government 37, acts_municipal 16, laws 160 | თავი I. ზოგადი დებულებანი |
| 292 | 584 | wikipedia 292 | სიმღერების სია |
| 284 | 1,136 | acts_ministers 284 | ბ) ინჟინერ-ტექნიკური პერსონალი. |
| 270 | 270 | wikipedia 270 | ტურიზმი |
| 266 | 266 | wikipedia 266 | დაკვირვებები |
| 264 | 264 | wikipedia 263, geostat 1 | ქორწინება |
| 257 | 257 | wikipedia 257 | სპორტი |
| 251 | 1,757 | wikipedia 251 | დაკრძალულია მწერალთა და საზოგადო მოღვაწეთა დიდუბის პანთეონში. |
| 246 | 246 | wikipedia 245, journals 1 | წარმოშობა |
| 242 | 726 | acts_ministers 119, acts_government 94, acts_municipal 28, laws 1 | მუხლი 2. ტერმინთა განმარტებები |
| 238 | 1,190 | acts_ministers 1, acts_municipal 237 | ბ) განმცხადებლის პირადობის მოწმობის ასლი; |
| 229 | 229 | wikipedia 229 | სტრუქტურა |
| 223 | 892 | acts_government 93, acts_municipal 130 | მუხლი 4 დადგენილება ამოქმედდეს გამოქვეყნებისთანავე. |
| 221 | 221 | wikipedia 219, journals 2 | მიმოხილვა |
| 219 | 219 | wikipedia 219 | მახასიათებლები |

Most frequent lines inside paragraphs with line breaks. Those found 20 times or more: 1 distinct, 31 occurrences, 124 words (0.000%).

| Count | Words in all | By source | Text |
|---|---|---|---|
| 31 | 124 | wikibooks 31 | მთავარი გვერდი \| წიგნის სარჩევი |
| 12 | 36 | wikisource 12 | ვინ არის იგი? |
| 11 | 22 | wikipedia 11 | რობერტ სკოტი |
| 10 | 60 | wikipedia 10 | ლა ილ-ლაჰა ილლა 'ლ-ლაჰ! |
| 10 | 30 | wikisource 10 | მზევ, შინ შემოდიო! |
| 10 | 20 | wikisource 10 | ხინიკო, ხინკიკო! |
| 9 | 18 | wikisource 9 | და მალარია. |
| 9 | 27 | wikisource 9 | ჩემო პირველო მაისო, |
| 8 | 16 | wikibooks 8 | პირველი ნაბიჯები |
| 7 | 28 | wikisource 7 | გულს ვარდმან სხივი დაისო. |
| 7 | 21 | wikisource 7 | დიპლიპიტო დაჰკარ-დაარაკუნეთ! |
| 7 | 21 | wikisource 7 | ნანა, შვილო, ნანინა! |
| 7 | 21 | wikisource 7 | სალომესთან სადილად მეძახიან! |
| 6 | 30 | wikisource 6 | თვალთ ავახელ, ზედ წამწამზედ მიზიხარ! |
| 6 | 36 | wikisource 6 | იავ-ნანა, ვარდო-ნანა, იავ-ნანინაო!... |
| 6 | 12 | wikibooks 6 | მაგალითის ახსნა: |
| 6 | 36 | wikibooks 6 | მოგესალმებით! ეს ჩემი პირველი ვებ-გვერდია! |
| 6 | 12 | wikisource 6 | პოეტი არის |
| 6 | 24 | wikisource 6 | საყვარელის თუ საკუთარ ბედზე |
| 6 | 18 | wikisource 6 | ჩვენ ოქრო ვეძებთ. |
| 6 | 18 | wikisource 6 | “ოდელა-დელა-დელაო!” |
| 5 | 20 | wikisource 5 | და მთვარიანი თეთრი ღამეა. |
| 5 | 15 | wikisource 5 | ნანაო, ვარდო, ნანაო! |
| 5 | 15 | wikisource 5 | ნანინა, იავ, ნანინა, |
| 5 | 10 | wikipedia 5 | საჭადრაკო ოლიმპიადა: |
| 5 | 15 | wikisource 5 | ქარი დასტირის ბნელასა! |
| 5 | 25 | wikisource 5 | ჩემო გულო, ტკბილად არ გიძგერია, |
| 5 | 25 | wikisource 5 | ჩემო თავო, ბედი არ გიწერია! |
| 5 | 25 | wikisource 5 | ჩემო ჩანგო, ეშხით არ გიჟღერია! |
| 4 | 12 | wikisource 4 | ბაღს მდუმარება იცავს. |

## Samples read by eye (h)

15 documents per source, chosen with a fixed seed, as head / middle / tail excerpts: `corpus_validation/samples_<source>.txt`.

- wikipedia: 12869, 85320, 104115, 126572, 134008, 164782, 207189, 215687, 259136, 316438, 345834, 375452, 410548, 485345, 807402
- acts_ministers: 50218, 68686, 74092, 75940, 83746, 1024024, 1058554, 1284083, 1356107, 1413177, 1562952, 2523208, 4923974, 6239003, 6321069
- acts_government: 21838, 110650, 114088, 115330, 1239778, 1255570, 1725477, 2315362, 2365481, 2626942, 2966639, 3167334, 3314631, 3571482, 5947149
- acts_municipal: 1143827, 2063144, 2414193, 2436008, 2534735, 2564339, 2888617, 3504285, 3616946, 3937597, 4313441, 4501934, 4982845, 5431296, 6034534
- laws: 12604, 18070, 19210, 20092, 22420, 23302, 28330, 30034, 30352, 31822, 33352, 91252, 101044, 1541247, 4571144
- journals: constcourt_journal-2020-2_04, healthecosoc_6512, healthecosoc_8342, healthecosoc_9479, hos_2787, hos_2847, hos_8298, interpretation_9, interpretation_41, kly_12193, lawandworld_147, lawandworld_186, lawandworld_280, lawandworld_388, orbeliani_250
- voa: 533674, 2960251, 3262661, 3363722, 3677890, 3775821, 4280908, 4889588, 5002712, 5437348, 5836859, 6377202, 6767618, 7205278, 7865403
- acts_concourt: 2947465, 3982847, 4252828, 4300974, 4533024, 4587747, 4899861, 5260706, 5390552, 5621594, 5893083, 6020870, 6227383, 6445996, 6678541
- wikisource: ws_00155, ws_03810, ws_03925, ws_03952, ws_04068, ws_04102, ws_04306, ws_04715, ws_04796, ws_05165, ws_05410, ws_05676, ws_05808, ws_06010, ws_06511
- literature: dracor_antonov_solar_eclipse, dracor_antonovi_tivit_mogzauroba, dracor_eristavi-dava, dracor_eristavi-dzuntsi, dracor_eristavi-gaqra, dracor_tsereteli_dzvelsa_da_axals_shoris, eltec_GEO00003_Kazbegi, eltec_GEO00011_Mgaloblishvili, eltec_GEO00012_Mgaloblishvili, eltec_GEO00013_Lomtatidze, eltec_GEO00014_Lomtatidze, eltec_GEO00019_Tatarishvili, eltec_GEO00023_Tsereteli, eltec_GEO00026_Barnovi, eltec_GEO00028_Lortqipanidze
- theses: btu_21699055, btu_21699269, btu_21699368, btu_21699424, btu_21699533, btu_21715038, btu_21769667, btu_21769804, btu_21802721, btu_21802967, btu_21803028, btu_21834534, btu_21835907, btu_21869460, btu_22247874
- wikibooks: 2035, 2990, 3122, 3130, 3406, 3439, 3708, 4046, 4062, 4380, 4941, 5253, 5350, 5417, 6217
- geostat: file_27454, file_51161, file_51995, file_52621, file_54286, file_54791, file_60626, file_72549, file_75350, file_82369, news_2767, news_2851, news_2956, news_3106, news_3562
- wikiquote: 2457, 5406, 5580, 5798, 6472, 6473, 6598, 6641, 6662, 6669, 6679, 6692, 6699, 6723, 6803

