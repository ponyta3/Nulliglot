# Validation of the assembled Georgian corpus

Written by `scripts/corpus_validate.py` from `data/final/`: 118,420 documents, 36,646,173 Georgian words, 1,301,310 distinct word forms. Independent of the cleaners: it reads only the final text.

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
| wikipedia | 110,606 | 26,455,012 | 30 | 37 | 62 | 112 | 240 | 733 | 19,518 | 239 | 0 | 17,015 |
| laws | 768 | 3,511,641 | 38 | 127 | 861 | 2035 | 5032 | 16369 | 69,096 | 4572 | 0 | 5 |
| voa | 4,126 | 2,632,055 | 44 | 221 | 429 | 553 | 735 | 1378 | 3,944 | 638 | 0 | 2 |
| journals | 970 | 2,494,457 | 160 | 629 | 1556 | 2307 | 3248 | 5498 | 13,478 | 2572 | 0 | 0 |
| wikisource | 1,494 | 1,409,847 | 10 | 26 | 51 | 80 | 175 | 4052 | 62,233 | 944 | 93 | 347 |
| wikibooks | 357 | 124,343 | 30 | 40 | 70 | 136 | 299 | 1350 | 11,134 | 348 | 0 | 48 |
| wikiquote | 99 | 18,818 | 32 | 34 | 45 | 69 | 115 | 772 | 3,890 | 190 | 0 | 30 |

## Characters (a)

2,971 distinct characters; every one with its count per source is in `corpus_validation/char_inventory.tsv`. Characters by class (count of characters; documents that hold one):

| Class | Total | wikipedia | laws | voa | journals | wikisource | wikibooks | wikiquote |
|---|---|---|---|---|---|---|---|---|
| Georgian letter (modern 33) | 267,372,467 | 191,305,922 (110,606) | 28,675,204 (768) | 18,790,050 (4,126) | 19,162,266 (970) | 8,418,298 (1,494) | 905,887 (357) | 114,840 (99) |
| space, line break | 39,278,313 | 28,492,556 (110,606) | 3,821,011 (768) | 2,745,813 (4,126) | 2,588,722 (970) | 1,476,675 (1,494) | 132,610 (357) | 20,926 (99) |
| punctuation, expected | 9,618,435 | 7,064,198 (110,606) | 748,953 (768) | 661,736 (4,126) | 629,049 (970) | 479,506 (1,494) | 29,232 (356) | 5,761 (99) |
| digit | 4,935,177 | 4,361,956 (100,504) | 265,821 (767) | 139,262 (3,917) | 158,531 (959) | 2,010 (123) | 6,597 (237) | 1,000 (29) |
| Latin letter (basic) | 1,194,503 | 1,062,270 (54,260) | 19,037 (564) | 20,743 (1,342) | 80,226 (837) | 496 (40) | 11,724 (272) | 7 (4) |
| symbol, expected | 36,827 | 22,506 (7,727) | 10,754 (562) | 234 (124) | 2,149 (298) | 699 (30) | 483 (100) | 2 (1) |
| letter, Cyrillic | 28,895 | 23,372 (2,081) | 13 (4) | 788 (72) | 3,936 (94) | 748 (17) | 38 (12) | 0 |
| number, not ASCII (raised digits, fractions, other digits) | 22,764 | 10,805 (6,638) | 11,924 (419) | 12 (8) | 19 (7) | 4 (3) | 0 | 0 |
| Georgian capital (Mtavruli) | 6,767 | 173 (79) | 0 | 252 (74) | 6,342 (38) | 0 | 0 | 0 |
| Latin letter (extended) | 6,180 | 5,323 (2,470) | 0 | 53 (14) | 801 (146) | 3 (3) | 0 | 0 |
| letter, Greek | 6,042 | 5,220 (694) | 0 | 1 (1) | 781 (27) | 0 | 40 (9) | 0 |
| Georgian letter, old spelling (ჱ ჲ ჳ ჴ ჵ) | 5,829 | 4,835 (1,097) | 1 (1) | 2 (1) | 931 (60) | 39 (18) | 20 (1) | 1 (1) |
| Georgian old alphabets (Asomtavruli, Nuskhuri) | 4,329 | 4,237 (105) | 0 | 0 | 92 (4) | 0 | 0 | 0 |
| punctuation, other | 3,900 | 3,695 (2,002) | 39 (10) | 0 | 61 (25) | 91 (4) | 4 (1) | 10 (9) |
| letter, Cjk | 3,191 | 2,851 (499) | 0 | 0 | 340 (12) | 0 | 0 | 0 |
| symbol, other | 3,171 | 1,057 (425) | 496 (2) | 1 (1) | 1,527 (139) | 1 (1) | 5 (5) | 84 (42) |
| letter, Arabic | 2,686 | 1,975 (223) | 0 | 0 | 711 (19) | 0 | 0 | 0 |
| letter, other script | 1,297 | 1,244 (306) | 0 | 0 | 52 (4) | 0 | 1 (1) | 0 |
| letter, Armenian | 889 | 862 (64) | 0 | 0 | 27 (2) | 0 | 0 | 0 |
| combining mark | 726 | 699 (241) | 0 | 1 (1) | 26 (5) | 0 | 0 | 0 |
| letter, Hebrew | 408 | 386 (54) | 0 | 0 | 22 (1) | 0 | 0 | 0 |
| Georgian letter, sister languages | 352 | 255 (93) | 0 | 0 | 95 (12) | 2 (2) | 0 | 0 |
| Georgian sign (჻ ჼ) | 329 | 325 (13) | 0 | 0 | 4 (2) | 0 | 0 | 0 |
| letter, Devanagari | 302 | 302 (75) | 0 | 0 | 0 | 0 | 0 | 0 |
| letter, Hangul | 161 | 161 (50) | 0 | 0 | 0 | 0 | 0 | 0 |
| letter, Hiragana | 145 | 132 (46) | 0 | 0 | 13 (1) | 0 | 0 | 0 |
| BAD replacement character U+FFFD | 102 | 0 | 102 (2) | 0 | 0 | 0 | 0 | 0 |
| letter, Katakana | 91 | 91 (24) | 0 | 0 | 0 | 0 | 0 | 0 |

Unexpected classes: the characters, and the documents that hold most of them.

| Class | Source | Characters (count) | Documents with most (count) |
|---|---|---|---|
| letter, Cyrillic | wikipedia | U+0430 а (1692), U+043E о (1492), U+0438 и (1241), U+0435 е (1174), U+0440 р (1131), U+0421 С (1098), U+043D н (996), U+0441 с (866) ... | 47177 (228), 530790 (226), 882811 (190), 343531 (183) |
| letter, Cyrillic | laws | U+0421 С (6), U+0410 А (2), U+0413 Г (2), U+041C М (2), U+0431 б (1) | 14404 (8), 1659434 (2), 4280127 (2), 4697482 (1) |
| letter, Cyrillic | voa | U+0430 а (68), U+043D н (43), U+043E о (42), U+0411 Б (41), U+0421 С (38), U+0440 р (33), U+0435 е (32), U+0438 и (32) ... | 3664476 (54), 7409975 (43), 6348568 (32), 4320708 (30) |
| letter, Cyrillic | journals | U+0430 а (352), U+0438 и (338), U+043E о (323), U+0435 е (258), U+043D н (243), U+0440 р (232), U+0432 в (220), U+0441 с (184) ... | hos_7818 (253), kly_12184 (229), hos_9081 (221), hos_2840 (212) |
| letter, Cyrillic | wikisource | U+0430 а (76), U+043E о (73), U+0435 е (62), U+0442 т (49), U+0440 р (47), U+0438 и (40), U+043D н (37), U+0432 в (34) ... | ws_04776 (222), ws_04125 (86), ws_03681 (62), ws_05885 (57) |
| letter, Cyrillic | wikibooks | U+0417 З (11), U+0440 р (4), U+0443 у (3), U+0445 х (3), U+041C М (2), U+0421 С (2), U+0422 Т (2), U+0435 е (2) ... | 2174 (11), 2867 (4), 3267 (4), 3293 (4) |
| letter, Greek | wikipedia | U+03B1 α (501), U+03BF ο (369), U+03C2 ς (335), U+03C1 ρ (246), U+03BD ν (231), U+03B9 ι (204), U+03B3 γ (199), U+03BB λ (195) ... | 544709 (47), 66398 (46), 15223 (40), 12600 (35) |
| letter, Greek | voa | U+03BC μ (1) | 5478307 (1) |
| letter, Greek | journals | U+03BF ο (67), U+03B1 α (57), U+03B9 ι (57), U+03BA κ (45), U+03B5 ε (42), U+03C1 ρ (41), U+03BD ν (40), U+03C4 τ (38) ... | dialogue_132 (151), dialogue_198 (119), dialogue_126 (56), linguistics_11368 (54) |
| letter, Greek | wikibooks | U+03C3 σ (9), U+03C4 τ (9), U+03B8 θ (6), U+0394 Δ (5), U+03B1 α (3), U+03B7 η (2), U+03C6 φ (2), U+03C9 ω (2) ... | 4473 (8), 4565 (7), 4603 (7), 4542 (5) |
| Georgian old alphabets (Asomtavruli, Nuskhuri) | wikipedia | U+10A0 Ⴀ (566), U+10B1 Ⴑ (401), U+10A4 Ⴄ (347), U+10A8 Ⴈ (320), U+10AB Ⴋ (295), U+10AC Ⴌ (207), U+10A3 Ⴃ (196), U+10B0 Ⴐ (181) ... | 544254 (602), 464551 (459), 464936 (433), 550984 (404) |
| Georgian old alphabets (Asomtavruli, Nuskhuri) | journals | U+10CF   (57), U+10C7 Ⴧ (16), U+10C9   (9), U+10CC   (3), U+10C8   (2), U+10B0 Ⴐ (1), U+10B1 Ⴑ (1), U+10BD Ⴝ (1) ... | linguistics_11368 (89), adr_8339 (1), adr_8344 (1), dialogue_176 (1) |
| punctuation, other | wikipedia | U+2015 ― (3152), U+2030 ‰ (173), U+2020 † (129), U+2011 ‑ (64), U+2012 ‒ (47), U+0F0B ་ (43), U+055C ՜ (10), U+2010 ‐ (10) ... |  |
| punctuation, other | laws | U+2012 ‒ (28), U+2011 ‑ (7), U+2010 ‐ (4) |  |
| punctuation, other | journals | U+2012 ‒ (21), U+FF08 （ (7), U+FF0C ， (7), U+060C ، (6), U+2020 † (6), U+201B ‛ (4), U+055C ՜ (3), U+FF09 ） (2) ... |  |
| punctuation, other | wikisource | U+2016 ‖ (63), U+2015 ― (27), U+2017 ‗ (1) |  |
| punctuation, other | wikibooks | U+2015 ― (4) |  |
| punctuation, other | wikiquote | U+2015 ― (9), U+2020 † (1) |  |
| letter, Cjk | wikipedia | U+4E00 一 (811), U+5927 大 (29), U+502D 倭 (24), U+5B50 子 (22), U+5C71 山 (20), U+9053 道 (20), U+4EBA 人 (19), U+570B 國 (18) ... | 926570 (89), 926840 (49), 134892 (48), 926183 (42) |
| letter, Cjk | journals | U+56FD 国 (9), U+5A49 婉 (9), U+5B50 子 (8), U+59D4 委 (6), U+7F57 罗 (6), U+8BED 语 (6), U+4EE3 代 (5), U+9762 面 (5) ... | hos_9819 (74), hos_9092 (64), hos_12461 (46), hos_5937 (33) |
| symbol, other | wikipedia | U+2192 → (215), U+2248 ≈ (99), U+266D ♭ (63), U+221E ∞ (60), U+2609 ☉ (45), U+2193 ↓ (35), U+02DC ˜ (32), U+2500 ─ (30) ... |  |
| symbol, other | laws | U+25CF ● (495), U+00A9 © (1) |  |
| symbol, other | voa | U+2264 ≤ (1) |  |
| symbol, other | journals | U+25CF ● (1101), U+2190 ← (120), U+2192 → (106), U+25AA ▪ (53), U+2500 ─ (30), U+2105 ℅ (25), U+27A2 ➢ (24), U+2217 ∗ (12) ... |  |
| symbol, other | wikisource | U+1FC0 ῀ (1) |  |
| symbol, other | wikibooks | U+2264 ≤ (3), U+00A9 © (1), U+221A √ (1) |  |
| symbol, other | wikiquote | U+2500 ─ (83), U+2217 ∗ (1) |  |
| letter, Arabic | wikipedia | U+0627 ا (305), U+0644 ل (153), U+0631 ر (137), U+0645 م (127), U+0646 ن (126), U+0648 و (111), U+064A ي (91), U+0628 ب (81) ... | 126403 (59), 126370 (53), 346969 (50), 4974 (36) |
| letter, Arabic | journals | U+0627 ا (107), U+0644 ل (75), U+0631 ر (49), U+0645 م (49), U+064A ي (38), U+0646 ن (31), U+0628 ب (23), U+06CC ی (23) ... | hos_11624 (166), hos_9810 (134), hos_9088 (107), kly_12192 (86) |
| letter, other script | wikipedia | U+02BB ʻ (76), U+00BA º (71), U+02D0 ː (50), U+0E32 า (30), U+0E23 ร (20), U+02C8 ˈ (15), U+0E19 น (15), U+0E07 ง (13) ... | 56011 (32), 452293 (29), 477589 (27), 451886 (22) |
| letter, other script | journals | U+13A2 Ꭲ (35), U+02E4 ˤ (15), U+00B5 µ (2) | linguistics_11368 (35), icl_11145 (15), healthecosoc_9259 (1), philosophy_12268 (1) |
| letter, other script | wikibooks | U+00BA º (1) | 6802 (1) |
| letter, Armenian | wikipedia | U+0561 ա (158), U+0576 ն (73), U+0580 ր (66), U+0565 ե (49), U+056B ի (47), U+0578 ո (44), U+0575 յ (32), U+057F տ (28) ... | 483844 (46), 573848 (42), 484814 (39), 484085 (38) |
| letter, Armenian | journals | U+0561 ա (6), U+057F տ (3), U+054D Ս (2), U+0565 ե (2), U+057A պ (2), U+0580 ր (2), U+0531 Ա (1), U+0562 բ (1) ... | dialogue_395 (23), lawandworld_306 (4) |
| combining mark | wikipedia | U+0302   (54), U+093E   (45), U+0301   (31), U+094D   (31), U+0342   (30), U+0308   (22), U+FE0E   (20), U+035C   (19) ... | 358446 (93), 924480 (17), 228055 (14), 925924 (10) |
| combining mark | voa | U+0301   (1) | 4364422 (1) |
| combining mark | journals | U+0336   (14), U+0361   (4), U+064F   (4), U+064E   (3), U+0301   (1) | hos_5932 (14), hos_6787 (6), icl_11812 (4), hos_11624 (1) |
| letter, Hebrew | wikipedia | U+05D9 י (46), U+05D5 ו (38), U+05DE מ (26), U+05DC ל (25), U+05D4 ה (24), U+05EA ת (24), U+05E8 ר (20), U+05D1 ב (18) ... | 9805 (29), 9254 (15), 521503 (14), 65562 (14) |
| letter, Hebrew | journals | U+05D0 א (5), U+05D8 ט (3), U+05DE מ (3), U+05D9 י (2), U+05E0 נ (2), U+05E1 ס (2), U+05E8 ר (2), U+05D5 ו (1) ... | dialogue_174 (22) |
| letter, Devanagari | wikipedia | U+0930 र (35), U+0924 त (31), U+092E म (28), U+0928 न (23), U+0938 स (17), U+0915 क (16), U+0932 ल (15), U+092F य (14) ... | 2703 (13), 927364 (13), 148815 (9), 520941 (9) |
| letter, Hangul | wikipedia | U+C0AC 사 (5), U+AD6D 국 (4), U+AE30 기 (4), U+AE40 김 (4), U+B3C4 도 (4), U+C774 이 (4), U+B300 대 (3), U+C120 선 (3) ... | 485400 (12), 24927 (11), 478480 (8), 357345 (7) |
| letter, Hiragana | wikipedia | U+304D き (13), U+308A り (10), U+306E の (9), U+3044 い (5), U+304A お (5), U+3081 め (5), U+30FC ー (5), U+3061 ち (4) ... | 924369 (13), 592843 (12), 925569 (8), 479820 (7) |
| letter, Hiragana | journals | U+3053 こ (2), U+3073 び (2), U+308F わ (2), U+3042 あ (1), U+3044 い (1), U+304D き (1), U+3055 さ (1), U+306E の (1) ... | hos_2836 (13) |
| BAD replacement character U+FFFD | laws | U+FFFD � (102) | 20278 (61), 20260 (41) |
| letter, Katakana | wikipedia | U+30F3 ン (10), U+30E9 ラ (6), U+30A4 イ (4), U+30A2 ア (3), U+30B7 シ (3), U+30C8 ト (3), U+30E1 メ (3), U+30E3 ャ (3) ... | 19343 (9), 579291 (7), 61089 (7), 611653 (7) |

## Checks on words, lines and leftover markup (b, c, d)

Per check and source: occurrences / documents / words affected (share of the source's words).

| Check | Total occurrences | Total words affected | wikipedia | laws | voa | journals | wikisource | wikibooks | wikiquote |
|---|---|---|---|---|---|---|---|---|---|
| wiki link brackets [[ ]] | 2 | 76 (0.000%) | 2 / 2 / 76 (0.000%) | 0 | 0 | 0 | 0 | 0 | 0 |
| wiki template braces {{ }} | 0 | 0 (0.000%) | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| wiki bold or italic quotes '' | 16 | 649 (0.002%) | 0 | 0 | 8 / 6 / 272 (0.010%) | 8 / 5 / 377 (0.015%) | 0 | 0 | 0 |
| pipe character | | 535 | 52,321 (0.143%) | 355 / 181 / 13,784 (0.052%) | 0 | 0 | 108 / 15 / 2,693 (0.108%) | 5 / 3 / 35,529 (2.520%) | 67 / 33 / 315 (0.253%) | 0 |
| <ref or other HTML tag | 3 | 564 (0.002%) | 0 | 0 | 0 | 3 / 1 / 564 (0.023%) | 0 | 0 | 0 |
| HTML entity (&nbsp; &amp; &#160;) | 3 | 75 (0.000%) | 1 / 1 / 35 (0.000%) | 0 | 0 | 1 / 1 / 10 (0.000%) | 0 | 1 / 1 / 30 (0.024%) | 0 |
| URL (http, www) | 73 | 6,007 (0.016%) | 0 | 16 / 9 / 1,355 (0.039%) | 6 / 6 / 318 (0.012%) | 51 / 17 / 4,334 (0.174%) | 0 | 0 | 0 |
| e-mail address | 4 | 328 (0.001%) | 1 / 1 / 40 (0.000%) | 0 | 1 / 1 / 116 (0.004%) | 2 / 1 / 172 (0.007%) | 0 | 0 | 0 |
| DOI | 2 | 91 (0.000%) | 2 / 2 / 91 (0.000%) | 0 | 0 | 0 | 0 | 0 | 0 |
| ISBN or ISSN | 19 | 869 (0.002%) | 17 / 15 / 747 (0.003%) | 0 | 0 | 2 / 1 / 122 (0.005%) | 0 | 0 | 0 |
| reference number in brackets [12] | 4 | 142 (0.000%) | 3 / 2 / 109 (0.000%) | 0 | 1 / 1 / 33 (0.001%) | 0 | 0 | 0 | 0 |
| paragraph that is only a number (page number) | 0 | 0 (0.000%) | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| digits glued to the end of a Georgian word (footnote number) | 1,128 | 111,123 (0.303%) | 879 / 583 / 39,536 (0.149%) | 21 / 10 / 371 (0.011%) | 100 / 57 / 3,911 (0.149%) | 54 / 27 / 4,186 (0.168%) | 48 / 6 / 62,786 (4.453%) | 26 / 9 / 333 (0.268%) | 0 |
| digits after closing punctuation (footnote number) | 691 | 77,704 (0.212%) | 558 / 491 / 20,821 (0.079%) | 72 / 40 / 1,070 (0.030%) | 6 / 6 / 393 (0.015%) | 31 / 23 / 3,210 (0.129%) | 15 / 6 / 51,895 (3.681%) | 9 / 4 / 315 (0.253%) | 0 |
| hyphen and space inside a word (line-break hyphenation) | 3,882 | 345,216 (0.942%) | 1,705 / 1,301 / 107,393 (0.406%) | 249 / 112 / 7,679 (0.219%) | 289 / 181 / 13,887 (0.528%) | 305 / 137 / 21,463 (0.860%) | 1,318 / 26 / 194,095 (13.767%) | 16 / 6 / 699 (0.562%) | 0 |
| letters spaced out (ს ა ქ ა რ თ ვ ე ლ ო) | 186 | 9,866 (0.027%) | 61 / 23 / 3,008 (0.011%) | 0 | 0 | 1 / 1 / 10 (0.000%) | 123 / 6 / 6,810 (0.483%) | 0 | 1 / 1 / 38 (0.202%) |
| same letter 4 or more times in a row | 23 | 18,325 (0.050%) | 11 / 10 / 864 (0.003%) | 0 | 1 / 1 / 32 (0.001%) | 0 | 11 / 8 / 17,429 (1.236%) | 0 | 0 |
| same punctuation mark 6 or more times in a row | 113 | 26,608 (0.073%) | 17 / 11 / 976 (0.004%) | 0 | 3 / 3 / 124 (0.005%) | 37 / 7 / 724 (0.029%) | 55 / 2 / 24,760 (1.756%) | 1 / 1 / 24 (0.019%) | 0 |
| Georgian word over 30 letters | 54 | 1,866 (0.005%) | 34 / 16 / 1,120 (0.004%) | 11 / 6 / 374 (0.011%) | 0 | 9 / 3 / 372 (0.015%) | 0 | 0 | 0 |
| unbroken string over 45 characters | 94 | 5,595 (0.015%) | 54 / 41 / 2,922 (0.011%) | 10 / 6 / 380 (0.011%) | 8 / 7 / 461 (0.018%) | 22 / 12 / 1,832 (0.073%) | 0 | 0 | 0 |
| paragraph starts with a closing mark (, . ; : ) cut fragment) | 182 | 5,679 (0.015%) | 8 / 7 / 116 (0.000%) | 3 / 3 / 53 (0.002%) | 17 / 14 / 646 (0.025%) | 104 / 33 / 3,220 (0.129%) | 49 / 16 / 1,641 (0.116%) | 1 / 1 / 3 (0.002%) | 0 |
| unbalanced or empty brackets ( ) [ ] () | 30 | 1,822 (0.005%) | 0 | 0 | 0 | 30 / 3 / 1,822 (0.073%) | 0 | 0 | 0 |
| line of 30 or more characters with no space | 9 | 34 (0.000%) | 8 / 7 / 33 (0.000%) | 0 | 0 | 1 / 1 / 1 (0.000%) | 0 | 0 | 0 |
| Georgian and Latin letters in one word | 949 | 112,824 (0.308%) | 693 / 564 / 45,671 (0.173%) | 54 / 38 / 1,362 (0.039%) | 37 / 35 / 1,450 (0.055%) | 106 / 50 / 7,307 (0.293%) | 33 / 12 / 55,323 (3.924%) | 25 / 13 / 1,635 (1.315%) | 1 / 1 / 76 (0.404%) |
| Georgian and Cyrillic letters in one word | 88 | 5,178 (0.014%) | 68 / 56 / 3,963 (0.015%) | 1 / 1 / 37 (0.001%) | 6 / 2 / 96 (0.004%) | 2 / 2 / 316 (0.013%) | 11 / 3 / 766 (0.054%) | 0 | 0 |
| Georgian and another script or mark in one word | 195 | 8,825 (0.024%) | 145 / 97 / 7,551 (0.029%) | 0 | 0 | 50 / 4 / 1,274 (0.051%) | 0 | 0 | 0 |
| Georgian in a legacy font (3 or more Latin-coded words in a paragraph) | 16 | 406 (0.001%) | 16 / 4 / 406 (0.002%) | 0 | 0 | 0 | 0 | 0 | 0 |
| glued words (word-list test) | 109,876 | 6,287,317 (17.157%) | 87,360 / 38,765 / 4,800,859 (18.147%) | 2,526 / 488 / 78,474 (2.235%) | 4,601 / 2,388 / 204,725 (7.778%) | 6,200 / 919 / 476,752 (19.112%) | 8,652 / 679 / 700,162 (49.662%) | 406 / 156 / 23,604 (18.983%) | 131 / 41 / 2,741 (14.566%) |
| short paragraph repeated 3 or more times in one document (running head, refrain) | 1,566 | 5,989 (0.016%) | 574 / 56 / 1,818 (0.007%) | 577 / 55 / 3,029 (0.086%) | 0 | 129 / 14 / 404 (0.016%) | 245 / 15 / 619 (0.044%) | 41 / 11 / 119 (0.096%) | 0 |

Examples (first three in file order) and the documents with most occurrences (count; words of the document):

**wiki link brackets [[ ]]**

- wikipedia: 279938: `748 [ძვ. სტ. 4 თებერვალი, 1747]] — გ. 6 ივნისი, 1832) — ინგლის`; 885348: ` პიკენსი (სამხრეთი კაროლინა), [[მასკოდი] (ოკლაჰომა), ბრუკინგსი`. Most: 279938 (1; 3,912 w), 885348 (1; 670 w)

**wiki bold or italic quotes ''**

- voa: 1455651: `ირებასა და ფიზიკურ შეტაკებაში.''`; 4420028: `''ჩემი თანამდებობა არცერთი ადამი`; 4420028: `აში ჩართვას, ისინი ჩაერთვებიან'' - განაცხადა პრემიერმა.`. Most: 4420028 (2; 826 w), 6927363 (2; 784 w), 1455651 (1; 579 w), 5189814 (1; 193 w), 7601630 (1; 913 w)
- journals: healthecosoc_6506: ` გამოსადეგობის მითითება (მაგ. ''სამარხვო'');`; hos_9092: `... (კონსტანტინე გამსახურდია, ''დიდოსტატის მარჯვენა'') (chines`; lawandworld_347: `ნებისყოფასა და აზროვნების „მეს'' გულისხმობს. ეს ფაქტორები ადამ`. Most: healthecosoc_6506 (2; 3,537 w), hos_9092 (2; 3,226 w), lawandworld_588 (2; 5,818 w), lawandworld_347 (1; 2,322 w), lawandworld_535 (1; 3,357 w)

**pipe character |**

- wikipedia: 1122: `მოითქმოდა. ვ. ბარდაველიძეს ოჩი\|\|, ბოჩი მესაქონლეობის მფარველ `; 1360: ` წლის მოგზაურობა რაჭა-ლეჩხუმში\|მოგზაურობა რაჭა-ლეჩხუმში, გრან`; 2020: `ა \| ბ \| გ \| დ \| ე \| ვ \| ზ \| თ \| ი`. Most: 2020 (32; 36 w), 5165 (22; 346 w), 60454 (16; 546 w), 40623 (14; 452 w), 190914 (9; 583 w)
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

- laws: 26824: `10 დღისა აქვეყნებს ვებგვერდზე www.eauction.ge. აღნიშნული ინფორმაც`; 28216: `აჯაროდ, ოფიციალურ ვებგვერდზე (http://www.rama.moh.gov.ge) გამოქვეყნ`; 28216: `აჯაროდ, ოფიციალურ ვებგვერდზე (http://www.rama.moh.gov.ge) ქვეყნდება`. Most: 28216 (4; 65,785 w), 3311504 (4; 12,943 w), 112588 (2; 11,136 w), 1972742 (1; 2,577 w), 2144522 (1; 11,966 w)
- voa: 533719: `ტერნეტ-საიტმა „ჩეჩენ ცენტრმა“ http://chechencenter.info/ გაავრცელა,`; 533783: `ყიდვის საკითხი იწვევს. საიტზე www.boers.ge გამოქვეყნებული იყო იმ `; 535419: `„საქართველოს პოლიტპატიმრები“, www.politzek.ge, სადაც ასამდე პატიმ`. Most: 1441441 (1; 430 w), 3036259 (1; 547 w), 3305071 (1; 814 w), 533719 (1; 617 w), 533783 (1; 725 w)
- journals: dialogue_192: `ინდელი მოხმობა.“ ტექსტი იხ., <http://archive.org/stream/corpusscrip`; dialogue_192: `lo battesimo, Firenze, 2018. <www.italianadventistuniversity.eu> `; dialogue_192: `ნატისტების წინააღმდეგ, შდრ., <https://www.augustinus.it/italiano/ su`. Most: hos_9081 (8; 1,948 w), kly_9395 (8; 1,708 w), hos_2750 (5; 1,660 w), dialogue_192 (4; 10,433 w), hos_7797 (4; 3,844 w)

**e-mail address**

- wikipedia: 70654: `ტის მისამართს, ამ შემთხვევაში bob@b.org. @ ნიშნის მარცხენა ნაწილი არი`. Most: 70654 (1; 108 w)
- voa: 521953: `ფოსტის საშუალებით, მისამართზე amerikisxma@voanews.com კონკურსში მონაწილეობის მსურვე`. Most: 521953 (1; 123 w)
- journals: philosophy_12282: `ელ. ფოსტა: lelaalexidze@hotmail.com მირიან ებანოიძე – აკაკი წერეთ`; philosophy_12282: `ელ. ფოსტა: kakha.ketsbaia@tsu.ge ბექა ძოწენიძე – ფილოსოფიის დო`. Most: philosophy_12282 (2; 1,731 w)

**DOI**

- wikipedia: 462963: `DOI მიკუთვნება შეიძლება ყველა ობი`; 890950: `იექტის ციფრულ იდენტიფიკატორს (DOI) ანიჭებს.`. Most: 462963 (1; 42 w), 890950 (1; 861 w)

**ISBN or ISSN**

- wikipedia: 17627: `ბა „პეგასი“, თბ., 2011 წელი – ISBN 978-9941-9206-1-5).`; 21598: `ომრებით), კოდებისთვის (როგორც ISBN-ების შემთხვევაში) და ა.შ.`; 27043: `გნი ამჟამად მეხუთე რედაქციით (ISBN 1-55798-791-2). მას გამოსცემს`. Most: 41254 (2; 2,197 w), 580666 (2; 252 w), 170994 (1; 177 w), 17627 (1; 425 w), 21598 (1; 548 w)
- journals: hos_7837: `მოსავლეთმცოდნეობის მაცნეს“ (E-ISSN 2720-8168; ISSN 2587-490X) სა`. Most: hos_7837 (2; 867 w)

**reference number in brackets [12]**

- wikipedia: 579904: `ინიუს) ან ძმისშვილი (ნეპოსი). [4] ამის საფუძველზე ზოგჯერ ვარაუდ`; 593322: `აღრმა წყალში, ასევე ხმელეთზე. [59] ამ პერიოდში, პირველად, ფოთლოვ`. Most: 593322 (2; 276 w), 579904 (1; 73 w)
- voa: 7112092: `რალი ედება სსკ-ის 220-ე მუხლის[1] ორი (ე.წ. რეკლამის და მანქანი`. Most: 7112092 (1; 928 w)

**digits glued to the end of a Georgian word (footnote number)**

- wikipedia: 1376: `ერთაშორისო მნიშვნელობის გზები ს2 და ს12.`; 1421: `რიას კვეთს ორი ავტომაგისტრალი ს6 და ს7 ორივე სომხეთის მიმართულ`; 1629: `ორისო მნიშვნელობის მაგისტრალი ს8 და სახელმწიფოებრივი მნიშვნელო`. Most: 32210 (13; 500 w), 12720 (8; 3,723 w), 374003 (8; 857 w), 11910 (7; 7,688 w), 190043 (7; 4,992 w)
- laws: 16426: `3. ამ მუხლის მე2 ნაწილით გათვალისწინებული ქმედ`; 20206: `რო განხილვა (ხოლო ამ კანონის მე4 მუხლის მე-3 პუნქტით გათვალისწ`; 23050: `ლის შევსება ხდება ამ კანონის მე9 მუხლით დადგენილი წესით, მხარე`. Most: 28948 (11; 1,956 w), 23230 (2; 10,389 w), 16426 (1; 36,433 w), 20206 (1; 3,721 w), 23050 (1; 3,994 w)
- voa: 522214: `ანძღვა... ამ ბოლო დროს “რუსთავი2” –ში გარკვეული ცვლილებები ნამ`; 532726: `რიშვილიც. ტელეკომპანია „რუსთავი2“-ის ყოფილი მეპატრონე, მან ლომ`; 535512: `არი მისცა ტელეკომპანია „რუსთავი2“-ის მეპატრონე ქიბარ ხალვაშს დ`. Most: 5013730 (15; 537 w), 5807955 (9; 559 w), 5713443 (6; 636 w), 5633228 (4; 434 w), 5612503 (3; 885 w)
- journals: adr_7714: ` 186-ე მუხლის 1-ელი ნაწილის ,,ბ3“ ქვეპუნქტის თანახმად, მოსამარ`; constcourt_journal-2022-1_05: `სს 71-ე მუხლის პირველ ნაწილს „გ1“ ქვეპუნქტი დაემატა 2006 წლის `; dialogue_130: `ფიის საწყისები“. ნაწილი 1. თავი14.18.20. „მეტაფიზიკური მედიტაცი`. Most: healthecosoc_8219 (8; 5,756 w), hos_7363 (7; 2,247 w), kly_9395 (5; 1,708 w), healthecosoc_7873 (4; 5,965 w), dialogue_130 (3; 2,300 w)
- wikisource: ws_00058: `ი უმეგობრობის. / ძვირფას კლავდიას21 საფლავთან ვდგევარ / და მაგონდებ`; ws_04068: `კი ოხვრით და მწუხარებით გაატარო7 - ვეცდები - დავივიწყო... - ვე`; ws_04878: `ენც იქ გადმოდით. - შე დალოცვილო1 ამ ყელის-ჭრა მუშაობაში მოგვაც`. Most: ws_04878 (19; 51,135 w), ws_05362 (17; 39,818 w), ws_05606 (9; 6,747 w), ws_00058 (1; 49 w), ws_04068 (1; 6,717 w)
- wikibooks: 4473: `ური ზედაპირული დაწნევით 1ტ/30სმ2-ზე უროსათვის 60%-ანი თავისუფა`; 4554: `ნახ20. მაქსიმალურიაჩქარების კოეფიცი`; 4565: `ცხრილი9. რეკომენდებული 1 ტიპის დრეკად`. Most: 5255 (11; 180 w), 6784 (7; 441 w), 4565 (2; 911 w), 4473 (1; 1,434 w), 4554 (1; 1,081 w)

**digits after closing punctuation (footnote number)**

- wikipedia: 1641: ` სექტემბერი, 1877, ჰარბორნი — გ.20 ნოემბერი, 1945, კემბრიჯი) — ი`; 1844: ` ავსტრიის ჯარი შეიჭრა პიემონტში.3 მაისს ნაპოლეონ III-მ სამოკავშ`; 3445: `ნიკოლოზ (ნიკა) გილაური (დ.14 თებერვალი, 1975, თბილისი) — ქ`. Most: 586747 (7; 1,518 w), 422294 (4; 533 w), 149316 (3; 445 w), 215722 (3; 651 w), 357994 (3; 226 w)
- laws: 646: `ებანი №21-22, 14.06.1998 წ., გვ.5 საქართველოს პრეზიდენტი ე. შევ`; 646: `ებანი №21-22, 31.05.1997 წ., გვ.8`; 646: `ებანი №13-14, 08.04.1998 წ., გვ.28`. Most: 30328 (5; 8,080 w), 33286 (5; 8,093 w), 28216 (4; 65,785 w), 30352 (4; 743 w), 32548 (4; 1,886 w)
- voa: 1441441: `ნებულა წინასწარ სხდომის შესახებ.117 შუამდგომლობიდან, როდესაც ბრალ`; 3302903: `ეს.ქალებში ვერცხლის მედალს აიღო,29 წლის ესტერ სტამმმა, ჰოლანდიურ`; 4192586: `მირა პავლენკომსასტუმრო „ქართლში“27 წელი გაატარა. ისერთ ოთახიან ბ`. Most: 1441441 (1; 430 w), 3302903 (1; 502 w), 4192586 (1; 561 w), 5288858 (1; 622 w), 5813039 (1; 324 w)
- journals: adr_8344: `იტრალურობასა და მიუკერძოებლობას.69 გულისხმობს კი აღნიშნული იმას,`; adr_8344: `ემყარება ან ორმხრივ გამარჯვებას,70 ან შეთანხმებას იმაზე, რომ მხა`; apk_11175: `გალითისთვის მას მოჰყავს A904, ფ.163 ერთ-ერთი ხელნაწერის მინაწერი:`. Most: adr_8344 (2; 6,179 w), healthecosoc_6378 (2; 2,345 w), hos_7353 (2; 2,742 w), lawandworld_148 (2; 3,457 w), lawandworld_185 (2; 2,678 w)
- wikisource: ws_00062: `ველი, / ეს ისევ კამოს სავადმყოფოა.8`; ws_04878: `დუმალებით დაიწყო: - გველეთიდგან!1 ქისტები გახლავან. - რაო? - გა`; ws_04878: `თხარ, რაი გინდა?... თუ "ოჩხარის"1 გაკეთებას აპირობ, მითხარ. და `. Most: ws_04878 (5; 51,135 w), ws_05606 (3; 6,747 w), ws_07111 (3; 16,192 w), ws_05362 (2; 39,818 w), ws_00062 (1; 70 w)
- wikibooks: 4554: `ნახ.12 ფსევდო-სტატიკური ანგარიშის მე`; 4554: `ნახ.15 ფერდობის ფსევდო-სტატიკური მდგ`; 4565: `ინატაზე, რომლებიც მოცემულია ნახ.24 და 25-ზე /29/. ამ პარამეტრის `. Most: 7904 (4; 448 w), 4554 (2; 1,081 w), 6013 (2; 3,021 w), 4565 (1; 911 w)

**hyphen and space inside a word (line-break hyphenation)**

- wikipedia: 604: `რ იაროსლავ ბრძენის I ხარისხის ორდენი- ქართველ და უკრაინელ ხალხებს შორის ტრა`; 1159: `ლებმა არ შემოგვინახა ელვის და ჭექა- ქუხილის უძველესი ღვთაებების სახელები,`; 1159: `ი ტლეფში). აფხაზები სამჭედლოს ჭექა- ქუხილის ღმერთის - აფის ნამსხვრევად თვ`. Most: 279457 (20; 7,039 w), 343485 (10; 5,563 w), 479346 (9; 396 w), 487693 (8; 271 w), 55837 (8; 211 w)
- laws: 1960: `ინისტრაციის პერსონალის ავტო-, მოტო- და საჰაერო სატრანსპორტო საშუალებ`; 11968: ` დაწესებულებაში მოთავსებამდე. ოპერატიულ- სამძებრო საქმიანობას ახორციელებს სასჯე`; 11968: `ადი რადიომიმღები, ტელევიზორი, ვიდეო- ან აუდიო მაგნიტოფონი, საბეჭდი სა`. Most: 31882 (14; 67,387 w), 2047533 (12; 10,152 w), 1043717 (10; 57,511 w), 112594 (10; 13,258 w), 23230 (7; 10,389 w)
- voa: 521618: `საქართველოს პრეზიდენტი- თბილისი გაყინული კონფლიქტების არსებობ`; 521664: `რაც საბოლოოს ჯამში კომპრომისს ართულებს- ამბობს ჩარლზ კუპჩანი და აგრძელებს, რ`; 529838: `ანებული ჯავახკის ახალგაზრდული მოძრაობის- ჯემის აქტივისტების ნაწილი წარმოადგე`. Most: 7901177 (9; 1,011 w), 7901175 (6; 1,301 w), 7909126 (6; 1,353 w), 7909131 (6; 1,518 w), 7916446 (6; 919 w)
- journals: apk_11174: `იქსირებულ ფორმებში დასტურდება ლიგ- ძირი; მეგრულ ლექსიკონებსა და ქეგლშ`; apk_11174: ` ფუძე ენის დონეზე აღდგენილია *გულ- არქეტიპი, რომელსაც მეგრულ-ლაზურში კანო`; apk_11174: `საინტერესოა, რომ გულ-: გურ- ძირებისაგან მრავალი ფუძეა ნაწარმოები სალი`. Most: linguistics_11357 (15; 2,120 w), apk_11174 (14; 1,829 w), hos_2848 (14; 3,624 w), hos_8299 (14; 2,696 w), kly_9390 (14; 1,500 w)
- wikisource: ws_03338: `წვილი ვიყავი, შეღერებული, ესე თერთმეტ- თორმეტი წლისა. ფეხმარდი, მარჯვე. ციყვ`; ws_03545: `ხმას არ იღებდა, ბოლოს – თითქო გამოერკვაო- წაილაპარაკა: ეს რა გავიგონე?! მიწამ შემომ`; ws_03778: `ილს მითმობდნენ... ხედავ, ახლა რამ- სიშორეზე არიან ჩემგან და ისიც ჭვარტლია`. Most: ws_05362 (659; 39,818 w), ws_04878 (537; 51,135 w), ws_06391 (41; 22,318 w), ws_07111 (19; 16,192 w), ws_04776 (16; 16,592 w)
- wikibooks: 3129: `შოკოლადი- ეს არომატთა დედოფალი - მრავალი ტ`; 3129: `ფორასტერო- ამ სახელით მრავალი ველური და კულ`; 3129: `ტრინიტარიო- ეს არის კრიოლოსა და ფორესტეროს ნ`. Most: 6784 (9; 441 w), 3129 (3; 353 w), 4080 (1; 49 w), 4603 (1; 2,667 w), 6013 (1; 3,021 w)

**letters spaced out (ს ა ქ ა რ თ ვ ე ლ ო)**

- wikipedia: 4718: ` ადგილიანს რგვალ ფარზედ თეთრი გ ი ო რ გ ი ოქროს ჩლიქებიან თეთრს ცხენზედ`; 16921: `ა დაადგინა ფონეტიკური ნიშნები კ ლ ე ო პ ა ტ რ ა. ამ აღმოჩენიდან და ასევე, უ`; 37673: `ოფა ნეიტრონებით დასხივებისას. ა ვ ს ტ რ ი ე ლ მ ა ფიზიკოსმა ლ. მაიტნერმა და ო. `. Most: 37673 (10; 5,152 w), 429898 (10; 2,019 w), 292833 (9; 520 w), 202101 (6; 188 w), 315714 (5; 153 w)
- journals: hos_7834: `ალბერტ მენთეშაშვილი - მ ო გ ო ნ ე ბ ა`. Most: hos_7834 (1; 619 w)
- wikisource: ws_03681: `ე პ ი ლ ო გ ი`; ws_05334: ` ჩვენმა პატივცემულმა მოღვაწემ პ ე ტ რ ე უ მ ი კ ა შ ვ ი ლ მ ა უფრო ვრცლად დაიწყო ამ საგანზე`; ws_05334: `ხვდა აწ განსვენებული თ. დავით ე რ ი ს თ ა ვ ი და თავისებურად ფიცხად მკითხა:`. Most: ws_05334 (117; 11,911 w), ws_05401 (2; 9,901 w), ws_03681 (1; 17,294 w), ws_05885 (1; 6,713 w), ws_05940 (1; 113 w)
- wikiquote: 6695: `„გიყვარდეთ კ ა ც ნ ო, ე რ თ მ ა ნ ე რ თ ი! [...] პირველი მცნება ეს უნ`. Most: 6695 (1; 84 w)

**same letter 4 or more times in a row**

- wikipedia: 10822: `თაყვანისმცემლობის თავიდან აცილფფფფფების. მუსტაფა ქემალს სჯეროდა, `; 12402: `შენება, იმისათვის, რომ დაცული დდდდდა ერთიანად სტაბილიზებულიყო მთე`; 49883: ` გახდა შეძახილები "საქმე!", "აუუუუ", "მუზიკააანტ" — რომელიც მაში`. Most: 465500 (2; 34 w), 10822 (1; 11,987 w), 12402 (1; 3,285 w), 152955 (1; 998 w), 157392 (1; 87 w)
- voa: 7078964: `ლი სავარაუდო სამიზნეებიდან გადაააადგილეს. რუსეთმა ვერ მოახერხა, `. Most: 7078964 (1; 1,669 w)
- wikisource: ws_03883: `- ჰო, მართლა, ეეეეი, შენი ჭირიმე, ღმერთო, რა უდი`; ws_03883: `- ჰაი, და-და-და-და, უუუუ, დაა-დაადაა!.. - უეცრივ გაისმ`; ws_04776: `ლავ ხრიალებენ: - ჰასაან!.. ჰასაააან!.. თეზ ელა, - დააჩქარე! – უყ`. Most: ws_03883 (2; 13,011 w), ws_05755 (2; 1,989 w), ws_06153 (2; 24,318 w), ws_04776 (1; 16,592 w), ws_05334 (1; 11,911 w)

**same punctuation mark 6 or more times in a row**

- wikipedia: 10683: `. კრებდა ჲ (ანუ 60): ... (12) ......... ჲ (ანუ 60) და ....... (ყოველი`; 14839: `დრული წარწერაა მოთავსებული. “1......... 2........ 3.ხელმწიფისა ალექ [`; 35218: `”...........ის ძალები, რომლებიც ახლა იაპონ`. Most: 10683 (3; 3,011 w), 35218 (3; 3,192 w), 107163 (2; 1,823 w), 14839 (2; 2,557 w), 146374 (1; 823 w)
- voa: 1669573: `რ არ დაიბენი და როგორ მოკალი?!................. შენ მოკალი დანარჩენი ორი ხო?!`; 7659329: `იდერია, ოღონდ ბირთვული იარაღით........დიახ ეს განსხვავებული მოცემულო`; 7693542: `ო მომავალი წლების განმავლობაში....... ეს არაა მხოლოდ მაღალი ინფლაცი`. Most: 1669573 (1; 657 w), 7659329 (1; 1,582 w), 7693542 (1; 1,493 w)
- journals: dialogue_198: `კე და სამოციქულო ეკლესიის მიერ....... ანათემა!`; healthecosoc_6500: `უფრო ბედნიერად ვიგრძნობდი, რომ...... იყო შემდეგი პასუხები: “ვხედავ`; hos_7362: `...... მილები`. Most: kly_4680 (30; 3,256 w), lawandworld_37 (2; 1,899 w), dialogue_198 (1; 4,140 w), healthecosoc_6500 (1; 1,363 w), hos_12487 (1; 2,689 w)
- wikisource: ws_05311: `\\\\\\\"ალბათ შეჩვეული ალაგი წავართვი`; ws_05311: `\\\\\\\"აზრი რამ თუ აქვს აკვიატებული\`; ws_05311: `კუთხეს მივეფარე და გავიფიქრე: \\\\\\\"კვიატი რამ აედევნა. ბალღობას `. Most: ws_05311 (50; 5,205 w), ws_06153 (5; 24,318 w)
- wikibooks: 5242: `ებას, ესაჭიროება გარკვეული დრო...............`. Most: 5242 (1; 2,573 w)

**Georgian word over 30 letters**

- wikipedia: 67349: `ეხურებიანი ჯვარი. შესასვლელის ზემოთჰორიზონტალურგადანაკეცებიანი სათაურით და ორნამენტით მ ორთუ`; 90291: `ნოზინტრიფოსფორმჟავას (ატფ) და ნიკოტინამიდადენინდინუკლეოტიდფოსფატის აღდგენილი ფორმის (ნადფ. H) შე`; 90291: `ლა) გადასცემს. ეს უკანასკნელი ნიკოტინამიდადენინდინუკლეოტიდფოსფატს (ნადფ) აღადგენს ნადფ-H-ად. აქ`. Most: 343632 (12; 3,819 w), 238018 (4; 67 w), 398211 (3; 34 w), 145872 (2; 35 w), 90291 (2; 1,474 w)
- laws: 16426: `ს გარეშე, ასეთი ქმედებისათვის ადმინისტრაციულსახდელშეფარდებული პირის მიერ ან ამ დანაშაულისათ`; 16426: `ის გარეშე ასეთი ქმედებისათვის ადმინისტრაციულსახდელშეფარდებული პირის მიერ − ისჯება ჯარიმით ა`; 16426: `საბამისად ასეთი ქმედებისათვის ადმინისტრაციულსახდელშეფარდებული პირის მიერ, − ისჯება ჯარიმით `. Most: 16426 (3; 36,433 w), 32830 (3; 28,088 w), 31702 (2; 69,096 w), 28216 (1; 65,785 w), 5827850 (1; 11,186 w)
- journals: healthecosoc_12102: `ოობას, მიზნობრივ გამოყენებას, თანამშრომელთაუფლებებისდაცვასადამიზეზობრივიკავშირებისსწორინტერპრეტაციას.`; healthecosoc_12102: `ა ფსიქოსოციალური კეთილდღეობა, მაგრამჯანდაცვაშიდამატებითარსებობსპირდაპირიკავშირიპერსონალის რაოდენობას, კომპეტენციებსა და`; healthecosoc_12102: `ინ სწავლება ამცირებსქაღალდის, ოფისურირესურსებისადაგარკვეულისახისმგზავრობისსაჭიროებას.`. Most: healthecosoc_12102 (4; 3,048 w), healthecosoc_12119 (4; 1,570 w), kly_12179 (1; 1,458 w)

**unbroken string over 45 characters**

- wikipedia: 8910: `ელჩობის მარშრუტი იყო შემდეგი: რიგა-კენიგსბერგი-ჰოლანდია-ინგლისი-ჰოლანდია-ვენა.`; 11236: `ჟულია-აუგუსტა-პია-ბარსინოს ან კოლონია-ფავენიტა-ჟულია-აუგუსტა-პატერნა-ბარსინოს უწოდებდნენ. მას რაიონის პატარ`; 16143: `არშრუტი იყო: თბილისი-დასავლეთ საქართველო-ყირიმი-კონსტანტინოპოლი-ალექსანდრია-კაირო-იერუსალიმი-კ. კვიპროსი-თარსუსი-კაისერი-არზრ`. Most: 343632 (8; 3,819 w), 238018 (4; 67 w), 16143 (2; 224 w), 200042 (2; 152 w), 343655 (2; 5,168 w)
- laws: 32968: `ქტრონული ქსელებისა და არხების მშენებლობისთვის/დემონტაჟისთვის/ფუნქციონირებისთვის ან ამისთვის საჭირო საპროექტო `; 91612: `კანონით დადგენილი მოთხოვნების დარღვევისკენ/არეულობისკენ/დაუმორჩილებლობისკენ, აგრეთვე უკანონო ფორმით პენიტე`; 2244429: `ლი სხვა საკითხები, მათ შორის, დამფუძნებლების/პარტნიორების/აქციონერების/წევრების მიერ გადაწყვეტილების მიღების `. Most: 3452780 (4; 11,202 w), 2244429 (2; 28,150 w), 32968 (1; 5,032 w), 3311504 (1; 12,943 w), 4874066 (1; 11,946 w)
- voa: 1441441: `ს ევროკომისიის რეკომენდაციებს http://ec.europa.eu/world/enp/docs/2012_enp_pack/progress_report_georgia_en.pdf ეყრდნობოდა საქართველოსთან მიმ`; 3101954: `-ს რკინიგზის სახელით ცნობილი: ჩუნცინი-დოსტიკი-მოსკოვი-ბრესტი-ლოძი-დუისბურგის მარშრუტი, რომელსაც ასევე „ახა`; 3101954: `-ევროპა) რომელიც, ბუნებრივია, ჩუნცინი-დოსტიკი-მოსკოვი-ბრესტი-ლოძი-დუისბურგის მარშრუტის მთავარი კონკურენტი `. Most: 3101954 (2; 575 w), 1441441 (1; 430 w), 3332010 (1; 512 w), 3817044 (1; 588 w), 3877746 (1; 941 w)
- journals: dialogue_192: `რინდელი მოხმობა.“ ტექსტი იხ., <http://archive.org/stream/corpusscriptoru08wissgoog#page/n105/ mode/2up> [15.07.2022] გარდა `; healthecosoc_6721: `ებსაც უპირისპირებს ერთმანეთს. ჩრდილოეთი/განვითარებული/მოწინავე/მაღალშემოსავლიანი/მდიდარი და ა.შ კატეგორიაში მყოფი ქვეყ`; healthecosoc_12102: `ოობას, მიზნობრივ გამოყენებას, თანამშრომელთაუფლებებისდაცვასადამიზეზობრივიკავშირებისსწორინტერპრეტაციას.`. Most: healthecosoc_12102 (4; 3,048 w), healthecosoc_12119 (3; 1,570 w), kly_4680 (3; 3,256 w), hos_2784 (2; 558 w), hos_9800 (2; 2,286 w)

**paragraph starts with a closing mark (, . ; : ) cut fragment)**

- wikipedia: 111252: `? = ოსორკონ II ინველოთი სმენდეს`; 111252: `? = შოშენქ III? = ოსორკონ III`; 118397: `] სმარტფონებს გარკვეული განმასხ`. Most: 111252 (2; 70 w), 118397 (1; 1,122 w), 148867 (1; 308 w), 184419 (1; 482 w), 274073 (1; 279 w)
- laws: 29914: `. საქართველოს 2010 წლის 28 ოქტო`; 32584: `. ამ კანონის მე-3 პუნქტით გათვა`; 33004: `. 1996 წლის 8 მარტის ხელშეკრულე`. Most: 29914 (1; 1,149 w), 32584 (1; 304 w), 33004 (1; 555 w)
- voa: 534095: `.ანუ, პრაქტიკულად, ის ავტოკრატი`; 1418380: `. „ეს შენ გეხებას“ კამპანიის მო`; 1796864: `... ნეტა შევხვედროდი ამ ადამიან`. Most: 1796864 (2; 3,656 w), 3792282 (2; 616 w), 7659329 (2; 1,582 w), 1418380 (1; 482 w), 1938013 (1; 820 w)
- journals: adr_7713: `,,მედიაციის შესახებ“ საქართველო`; adr_7713: `,,ბათილია გარიგება, რომელიც არღ`; adr_7714: `,,ხელი შეუშალეთ სამართალწარმოებ`. Most: hos_2785 (17; 779 w), icl_11810 (12; 3,775 w), dialogue_394 (11; 5,350 w), adr_7714 (10; 13,478 w), healthecosoc_6802 (6; 5,622 w)
- wikisource: ws_03442: `...წვიმა ნაღვლიანად შემომსისინე`; ws_03455: `... და როგორც პულსი მომაკვდავ კ`; ws_03634: `... იყო და არა იყო რა, აბა, ღვთ`. Most: ws_06391 (12; 22,318 w), ws_03634 (11; 51,264 w), ws_06526 (9; 260 w), ws_05625 (5; 1,695 w), ws_03442 (1; 1,474 w)
- wikibooks: 4713: `...სხვა ობიექტით შეცვლა`. Most: 4713 (1; 107 w)

**unbalanced or empty brackets ( ) [ ] ()**

- journals: healthecosoc_6081: `აოდ მნიშვნელოვანი კომპონენტია (). თუმცა, ასევე მრავალფეროვანი `; healthecosoc_6081: `ებებთან გამკლავების საშუალება []. თუმცა, ამ მოსაზრების მართებუ`; healthecosoc_6081: `ოდის ტერფსა და კოჭის სახსარზე []. ამ პრობლემას ამწვავებს მათი `. Most: healthecosoc_6082 (19; 5,413 w), healthecosoc_6081 (9; 1,939 w), hos_11624 (2; 3,315 w)

**line of 30 or more characters with no space**

- wikipedia: 39306: `ნაცრისფერი=(წითელი+მწვანე+ცისფერი)/3`; 42959: `ნოე>>იაფეთი>>იოვანი>>თარში>>თარგამოსი.`; 42959: `ნოე>>იაფეთი>>ღამერი>>თარში>>თარგამოსი.`. Most: 42959 (2; 967 w), 122338 (1; 57 w), 145872 (1; 35 w), 151965 (1; 61 w), 238018 (1; 67 w)
- journals: healthecosoc_12102: `მდგრადიციფრულიადამიანურირესურსებისმართვისშემოთავაზებულიჩარჩო`. Most: healthecosoc_12102 (1; 3,048 w)

**Georgian and Latin letters in one word**

- wikipedia: 1167: `Iა`; 1418: `Cმდე`; 2881: `Aაქედან`. Most: 141386 (11; 12,146 w), 40333 (6; 938 w), 192943 (5; 553 w), 98097 (5; 628 w), 117573 (4; 926 w)
- laws: 11896: `IIს`; 12610: `სსმI სსმI`; 14728: `Iს`. Most: 5506726 (6; 986 w), 30328 (4; 8,080 w), 4334842 (4; 7,073 w), 12610 (2; 3,322 w), 1618592 (2; 8,124 w)
- voa: 521345: `pირველ`; 521345: `eს`; 521607: `Dა`. Most: 521345 (2; 192 w), 537011 (2; 594 w), 1208253 (1; 445 w), 1208439 (1; 528 w), 1531895 (1; 498 w)
- journals: constcourt_JCL-Vol1-2018_02: `Nას`; constcourt_journal-2022-1_02: `dictaაღნიშნავს`; constcourt_journal-2023-1_06: `IIს`. Most: hos_4076 (18; 2,422 w), lawandworld_84 (10; 1,697 w), hos_7355 (8; 3,227 w), kly_12179 (7; 1,458 w), lawandworld_86 (5; 3,235 w)
- wikisource: ws_03545: `ჩAვკლათ`; ws_04676: `ბაVშვი`; ws_04776: `ჩადრებშI Aადრევაც Uკვირდა იშვიათI ტოXლიშვილი`. Most: ws_04776 (11; 16,592 w), ws_06307 (6; 8,831 w), ws_05334 (5; 11,911 w), ws_05915 (2; 8,839 w), ws_06391 (2; 22,318 w)
- wikibooks: 1857: `Undoან`; 3036: `ROMი`; 3036: `DVDც ROMი`. Most: 7981 (6; 11,134 w), 4603 (4; 2,667 w), 3036 (3; 1,369 w), 4473 (2; 1,434 w), 7843 (2; 213 w)
- wikiquote: 6959: `მიგვაჩNია`. Most: 6959 (1; 289 w)

**Georgian and Cyrillic letters in one word**

- wikipedia: 3284: `ვოლфიუსისა`; 14142: `пსტიპენდიებს`; 14654: `ანტიციკლონებიы`. Most: 62383 (5; 327 w), 611388 (4; 509 w), 131278 (2; 4,067 w), 313168 (2; 224 w), 534077 (2; 235 w)
- laws: 4697482: `ვალდებულებებისათვისб`. Most: 4697482 (1; 1,615 w)
- voa: 536409: `გარდაცვдილია`; 1504789: `აპატიმრებენю მიზეზითб`; 1504789: `ჩაერთოю რაცб ზეწოლითб`. Most: 1504789 (5; 654 w), 536409 (1; 597 w)
- journals: icl_11802: `ხენთხლрლ`; icl_11812: `фუქირისთეი`. Most: icl_11802 (1; 2,289 w), icl_11812 (1; 2,392 w)
- wikisource: ws_03681: `შერცხვენილо`; ws_05606: `ჟоხჭк соხჭк ნет кусჭй ნет`; ws_07186: `фალუს фალუს`. Most: ws_05606 (8; 6,747 w), ws_07186 (2; 49,978 w), ws_03681 (1; 17,294 w)

**Georgian and another script or mark in one word**

- wikipedia: 3284: `Φისიკა`; 4977: `დʿმტის`; 11853: `दრალიზებულ`. Most: 450698 (12; 432 w), 56011 (10; 8,127 w), 543171 (5; 2,383 w), 109519 (3; 800 w), 248897 (3; 256 w)
- journals: hos_2785: `ۥთან ۥში`; icl_11145: `ბოყˤ`; icl_11145: `ბეღˤ`. Most: linguistics_11368 (34; 2,468 w), icl_11145 (13; 3,012 w), hos_2785 (2; 779 w), icl_11797 (1; 1,781 w)

**Georgian in a legacy font (3 or more Latin-coded words in a paragraph)**

- wikipedia: 290330: `iTunes iTunes iTunes`; 336063: `TalkRadar TalkRadar iTunes TalkRadar`; 489757: `StageCraft StageCraft StageCraft StageCraft StageCraft StageCraft`. Most: 489757 (6; 3,183 w), 336063 (4; 206 w), 290330 (3; 60 w), 891736 (3; 355 w)

**glued words (word-list test)**

- wikipedia: 604: `ახალმიღებული`; 823: `სოციოპოლიტიკურად`; 823: `ჭაობიანობის`. Most: 55865 (60; 9,547 w), 141386 (57; 12,146 w), 899727 (56; 8,453 w), 35249 (54; 10,974 w), 97594 (50; 10,101 w)
- laws: 646: `ქვეკომიტეტებს`; 652: `უარისას`; 652: `ზარალისაგან`. Most: 31702 (82; 69,096 w), 28216 (48; 65,785 w), 31882 (44; 67,387 w), 1043717 (41; 57,511 w), 32866 (37; 21,755 w)
- voa: 520608: `ბიზნესწრეები`; 520608: `შრომაზეა`; 520608: `სამჯერაც`. Most: 4411333 (69; 495 w), 5832682 (26; 647 w), 5312602 (15; 1,501 w), 7409975 (15; 2,472 w), 7441738 (13; 3,550 w)
- journals: adr_7713: `აღსრულებაუნარიანი`; adr_7713: `აღსრულებაუნარიანი`; adr_7713: `კანონშესაბამისობა`. Most: dialogue_192 (47; 10,433 w), hos_8299 (41; 2,696 w), hos_2839 (39; 3,951 w), dialogue_394 (37; 5,350 w), hos_6785 (36; 2,421 w)
- wikisource: ws_00032: `ხევსურისამ`; ws_00032: `ასახელად`; ws_00032: `თმაშეღებილი`. Most: ws_06242 (553; 62,233 w), ws_05362 (316; 39,818 w), ws_04878 (252; 51,135 w), ws_05280 (246; 37,894 w), ws_04896 (243; 34,782 w)
- wikibooks: 1819: `ვიდეომეხსიერებაში`; 1819: `ვიდეომეხსიერების`; 1819: `ვიდეომეხსიერების`. Most: 7981 (32; 11,134 w), 3043 (14; 4,131 w), 5818 (13; 2,980 w), 7767 (12; 567 w), 4473 (11; 1,434 w)
- wikiquote: 1747: `ტკბილიაო`; 1747: `გემრიელიაო`; 1747: `შერცხვება`. Most: 1747 (37; 3,890 w), 2018 (25; 2,193 w), 3393 (9; 977 w), 3721 (7; 1,077 w), 3017 (4; 494 w)

**short paragraph repeated 3 or more times in one document (running head, refrain)**

- wikipedia: 3370: `რბილი: არ არსებობს. (x10)`; 4628: `საგარეო პოლიტიკა (x3)`; 11155: `საქართველოს კპ ცკ-ის მდივანი ჯ. პატიაშვილი (x3)`. Most: 49135 (113; 1,316 w), 88219 (46; 305 w), 270682 (35; 669 w), 360071 (31; 811 w), 46681 (30; 197 w)
- laws: 1960: `ზ) უმოტორო ტრანსპორტით გადაადგილება სამენეჯმენტო გეგმით გათვალისწინებუ (x3)`; 13660: `ე) გაცემული მოწმობის სერია და ნომერი. (x4)`; 14752: `ბ) საგანმანათლებლო საქმიანობა; (x3)`. Most: 16426 (136; 36,433 w), 16492 (42; 20,912 w), 29962 (32; 46,186 w), 15622 (27; 38,549 w), 5502750 (27; 5,723 w)
- journals: adr_8344: `ტყემალაძე ს., მედიაცია საქართველოში: ტრადიციიდან თანამედროვეობამდე, თბ (x3)`; constcourt_journal-2021-1_03: `ჯონ ლოკი (x3)`; constcourt_journal-2024-1_05: `ფაქტობრივი გარემოებები (x5)`. Most: healthecosoc_7457 (26; 6,796 w), healthecosoc_6805 (18; 3,880 w), icl_11144 (18; 1,288 w), kly_4680 (13; 3,256 w), orbeliani_253 (10; 3,586 w)
- wikisource: ws_03548: `ლუხუმი (ლელას) (x4)`; ws_03634: `- ამ წამს აქ იყო!.. (x3)`; ws_03767: `მეორე ქალი (x3)`. Most: ws_07093 (49; 12,514 w), ws_05885 (41; 6,713 w), ws_05779 (40; 9,085 w), ws_05346 (37; 11,208 w), ws_04275 (24; 7,572 w)
- wikibooks: 2058: `ანალოგიურად იუღლებიან: (x3)`; 3036: `საკონტროლო კითხვები და დავალებები: (x3)`; 3043: `საკონტროლო კითხვები და დავალებები: (x5)`. Most: 7402 (6; 40 w), 3043 (5; 4,131 w), 3093 (4; 41 w), 4308 (4; 846 w), 5418 (4; 213 w)

Most frequent mixed-script words:

- wikipedia: `კვადრანტებიː` (18), `Iის` (7), `tლღ` (6), `IIს` (4), `Iს` (4), `XIIIს` (4), `XXს` (4), `tდუღ` (4), `ǂხომანის` (4), `თამაზII` (4), `მაშIნ` (4), `ოფშI` (4), `BAFTAს` (3), `Cში` (3), `IIა` (3), `IIბ` (3), `IVს` (3), `VIIIს` (3), `VIს` (3), `XIIსს` (3), `XVს` (3), `აღნიშNული` (3), `ბერძNული` (3), `მX` (3), `ყურძNის` (3)
- laws: `Iს` (26), `IIს` (17), `სსმI` (4), `ვალდებულებებისათვისб` (1), `XIმს` (1), `Xმპ` (1), `დაკავშირებულi` (1), `კგCO` (1), `მX` (1), `რადიოსxიშირული` (1), `როmლითაც` (1)
- voa: `აპატიმრებენю` (1), `გარდაცვдილია` (1), `ზეწოლითб` (1), `მიზეზითб` (1), `რაცб` (1), `ჩაერთოю` (1), `Dა` (1), `eს` (1), `hქონდათ` (1), `pირველ` (1), `tაიმსის` (1), `აზერბაიჯaნის` (1), `განსახიlველ` (1), `გენeralur` (1), `დარბაzში` (1), `დიდებაშიc` (1), `ეკონომიკuრი` (1), `ეკონტრoლებინათ` (1), `თავmჯდომარე` (1), `კადiროვმა` (1), `კოლექტიურიIT` (1), `მარტიs` (1), `მნiშვნელოვანია` (1), `ნაღმსაწინააღმდეგოN` (1), `პაNOრამა` (1)
- journals: `ყˤ` (6), `Nას` (5), `თამÀმ` (3), `კაÁ` (3), `XIXს` (2), `Áა` (2), `ზეÁდან` (2), `ინტელექტიs` (2), `რასათÂსმე` (2), `თᎢრგლეზერ` (2), `თᎢრიგზელ` (2), `თᎢრიგლეზერ` (2), `უსურმᎢნ` (2), `შიშლᎢგ` (2), `ჰᎢლ` (2), `фუქირისთეი` (1), `ხენთხლрლ` (1), `Aსუფიქსი` (1), `IIს` (1), `IVკლასის` (1), `VIს` (1), `Vს` (1), `XIXსაუკუნის` (1), `Xსს` (1), `bomoloჩოს` (1)
- wikisource: `кусჭй` (2), `фალუს` (2), `ნет` (2), `соხჭк` (1), `ბჭрჭн` (1), `ჟоხჭк` (1), `შერცხვენილо` (1), `ხჭрჭн` (1), `Aადრევაც` (1), `Aლბად` (1), `Aრა` (1), `Dფიტ` (1), `Fანჯარა` (1), `Gგარედგან` (1), `Hბიტკმტ` (1), `Lდტ` (1), `Lორი` (1), `Mაგრამ` (1), `Mე` (1), `Uკვირდა` (1), `Uჰფლჯყფხფკმყბრ` (1), `Çფ` (1), `Ïათასში` (1), `ათIოდე` (1), `ამგებeლნიც` (1)
- wikibooks: `Mმოჩარჩოებული` (3), `ROMი` (2), `Aამ` (1), `Aარმატურის` (1), `Aახალი` (1), `DVDც` (1), `Explorerში` (1), `Eეს` (1), `Fფაქტიურად` (1), `Gგანმტკიცების` (1), `Kკოიტერის` (1), `Mმაშინ` (1), `Nკრიტ` (1), `Undoან` (1), `Uუდიდესი` (1), `Wordpadი` (1), `errorMessageფუნქცია` (1), `qახორცილეებს` (1), `qმართავს` (1), `მf` (1), `ნორმეBით` (1), `შPთ` (1)
- wikiquote: `მიგვაჩNია` (1)

Glued-word test: 89,235 word forms of the corpus are flagged. Georgian builds long compounds, so part of these are real words; the rate per source is what matters.

| Source | Flagged occurrences | per 10,000 words | Documents |
|---|---|---|---|
| wikipedia | 87,360 | 33.02 | 38,765 |
| laws | 2,526 | 7.19 | 488 |
| voa | 4,601 | 17.48 | 2,388 |
| journals | 6,200 | 24.86 | 919 |
| wikisource | 8,652 | 61.37 | 679 |
| wikibooks | 406 | 32.65 | 156 |
| wikiquote | 131 | 69.61 | 41 |

## Paragraphs (e)

The first paragraph of a document (its title, where the cleaner writes one) is not counted here.

| Source | Body paragraphs | Not ending in sentence punctuation | Words in them | Under 3 words | Under 5 words | Words in paragraphs under 5 words | With line breaks (verse) |
|---|---|---|---|---|---|---|---|
| wikipedia | 772,814 | 169,140 (21.886%) | 467,660 (1.768%) | 135,585 (17.544%) | 166,748 (21.577%) | 287,812 (1.088%) | 1,112 |
| laws | 186,438 | 28,053 (15.047%) | 178,033 (5.070%) | 2,964 (1.590%) | 19,760 (10.599%) | 64,194 (1.828%) | 0 |
| voa | 70,773 | 4,012 (5.669%) | 59,091 (2.245%) | 0 (0.000%) | 1,822 (2.574%) | 6,493 (0.247%) | 0 |
| journals | 48,898 | 8,656 (17.702%) | 94,015 (3.769%) | 2,008 (4.107%) | 5,461 (11.168%) | 15,399 (0.617%) | 0 |
| wikisource | 40,393 | 3,478 (8.610%) | 28,765 (2.040%) | 4,397 (10.886%) | 7,628 (18.884%) | 17,246 (1.223%) | 5,175 |
| wikibooks | 4,852 | 1,266 (26.092%) | 9,056 (7.283%) | 568 (11.707%) | 1,058 (21.805%) | 2,622 (2.109%) | 185 |
| wikiquote | 1,634 | 819 (50.122%) | 5,326 (28.303%) | 86 (5.263%) | 372 (22.766%) | 1,197 (6.361%) | 134 |

## Most frequent paragraphs and lines (f)

Most frequent paragraphs (up to 300 characters). Those found 20 times or more: 672 distinct, 92,429 occurrences, 124,041 words (0.338%).

| Count | Words in all | By source | Text |
|---|---|---|---|
| 14,347 | 14,347 | wikipedia 14347 | ბიოგრაფია |
| 12,404 | 12,404 | wikipedia 12402, wikibooks 1, wikiquote 1 | ისტორია |
| 2,899 | 2,899 | wikipedia 2899 | დემოგრაფია |
| 2,684 | 2,684 | wikipedia 2684 | გეოგრაფია |
| 2,361 | 2,361 | wikipedia 2361 | კარიერა |
| 2,018 | 4,036 | wikipedia 2018 | პირადი ცხოვრება |
| 1,654 | 1,654 | wikipedia 1654 | სიუჟეტი |
| 1,573 | 3,146 | wikipedia 1573 | ადრეული ცხოვრება |
| 1,188 | 1,188 | wikipedia 1188 | აღწერა |
| 1,146 | 1,146 | wikipedia 1146 | ეკონომიკა |
| 1,141 | 1,141 | wikipedia 1141 | მოსახლეობა |
| 1,027 | 2,054 | wikipedia 1027 | ადრეული წლები |
| 916 | 916 | wikipedia 914, wikibooks 2 | არქიტექტურა |
| 754 | 754 | wikipedia 754 | კლიმატი |
| 754 | 754 | wikipedia 754 | ოჯახი |
| 745 | 745 | wikipedia 744, wikiquote 1 | განათლება |
| 727 | 727 | wikipedia 727 | გარდაცვალება |
| 723 | 723 | wikipedia 723 | ეტიმოლოგია |
| 688 | 688 | wikipedia 688 | ჯილდოები |
| 631 | 1,262 | wikipedia 631 | საკლუბო კარიერა |
| 568 | 1,136 | wikipedia 568 | პოლიტიკური კარიერა |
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
| 418 | 418 | wikipedia 417, wikibooks 1 | კულტურა |
| 413 | 413 | wikipedia 413 | ტრანსპორტი |
| 390 | 390 | wikipedia 388, wikibooks 1, wikiquote 1 | რელიგია |
| 348 | 348 | wikipedia 346, journals 2 | შედეგები |
| 330 | 330 | wikipedia 330 | მდებარეობა |
| 320 | 320 | wikipedia 316, wikibooks 4 | გამოყენება |
| 300 | 300 | wikipedia 297, wikibooks 3 | შინაარსი |
| 292 | 584 | wikipedia 292 | სიმღერების სია |
| 272 | 272 | wikipedia 272 | ტურიზმი |
| 266 | 266 | wikipedia 266 | დაკვირვებები |
| 263 | 263 | wikipedia 263 | ქორწინება |
| 257 | 257 | wikipedia 257 | სპორტი |
| 251 | 1,757 | wikipedia 251 | დაკრძალულია მწერალთა და საზოგადო მოღვაწეთა დიდუბის პანთეონში. |
| 246 | 246 | wikipedia 245, journals 1 | წარმოშობა |
| 231 | 231 | wikipedia 231 | სტრუქტურა |
| 221 | 221 | wikipedia 219, journals 2 | მიმოხილვა |
| 219 | 219 | wikipedia 219 | მახასიათებლები |
| 219 | 438 | wikipedia 219 | საინტერესო ფაქტები |
| 210 | 210 | wikipedia 210 | საკლუბო |
| 196 | 196 | wikipedia 196 | პრეზიდენტობა |
| 195 | 195 | wikipedia 195 | აღწერილობა |
| 194 | 194 | wikipedia 194 | გავრცელება |
| 190 | 570 | wikipedia 190 | ფლორა და ფაუნა |
| 185 | 185 | wikipedia 185 | მუსიკა |
| 185 | 185 | wikipedia 185 | წარმოება |
| 180 | 180 | wikipedia 180 | მიღწევები |
| 176 | 176 | wikipedia 175, wikiquote 1 | ბრძოლა |
| 175 | 175 | wikipedia 175 | მმართველობა |
| 170 | 170 | wikipedia 170 | მოღვაწეობა |
| 168 | 168 | wikipedia 168 | წინაპრები |
| 165 | 165 | wikipedia 165 | ბავშვობა |
| 162 | 162 | wikipedia 162 | ტიტულები |
| 161 | 322 | wikipedia 161 | ადრეული კარიერა |
| 160 | 480 | laws 160 | თავი I. ზოგადი დებულებანი |
| 159 | 159 | wikipedia 159 | აღმოჩენა |
| 152 | 152 | wikipedia 152 | პოლიტიკა |
| 149 | 596 | wikipedia 149 | ადრეული წლები და განათლება |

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

- wikipedia: 12869, 85316, 104112, 126536, 133989, 164764, 207104, 215550, 258872, 316355, 345714, 375121, 410051, 485242, 794082
- laws: 12604, 18070, 19210, 20092, 22228, 23098, 28312, 29998, 30328, 31780, 33316, 90988, 93874, 1531916, 4485977
- voa: 533674, 2960251, 3262661, 3363722, 3677890, 3775821, 4280908, 4889588, 5002712, 5437348, 5836859, 6377202, 6767618, 7205278, 7865403
- journals: constcourt_JCL-Vol1-2018_02, eeu_26, healthecosoc_6386, healthecosoc_6428, healthecosoc_6940, healthecosoc_11602, healthecosoc_12119, hos_2840, hos_7365, hos_9095, hos_12469, lawandworld_17, lawandworld_307, linguistics_11365, orbeliani_254
- wikisource: ws_00155, ws_03810, ws_03925, ws_03952, ws_04068, ws_04102, ws_04306, ws_04715, ws_04796, ws_05165, ws_05410, ws_05676, ws_05808, ws_06010, ws_06511
- wikibooks: 2035, 2990, 3122, 3130, 3406, 3439, 3708, 4046, 4062, 4380, 4941, 5253, 5350, 5417, 6217
- wikiquote: 2457, 5406, 5580, 5798, 6472, 6473, 6598, 6641, 6662, 6669, 6679, 6692, 6699, 6723, 6803

