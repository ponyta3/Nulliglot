# Validation of the assembled Telugu corpus

Written by `scripts/corpus_validate.py` from `data/final/`: 61,595 documents, 51,242,325 Telugu words, 6,694,280 distinct word forms. Independent of the cleaners: it reads only the final text.

"Words affected" = Telugu words of the paragraphs that hold the problem (for the glued-word test and the character classes: see the table). Shares are of the source's words.

## Judgments (written by hand, 16 December 2026)

The first run of this report (on the corpus before the repairs below) found five things; each was
fixed in `corpus_dedup.py` as a post-filter (counts in `data/final/postfilter_stats.tsv`):

1. **Condition 11 was applied at 80%, not 90%.** The cleaners were run with `--min-telugu 0.8`.
   The 90% rule (`textutil.is_telugu(p, 0.9)`) is now applied to every paragraph of the final
   corpus: 19,234 paragraphs, 497,325 Telugu words dropped (mostly Wikipedia and Wikisource
   paragraphs with English names or terms in brackets, and Factly). The 27 paragraphs this report
   still lists count words a little differently from `is_telugu` (Roman numerals, mixed words).
2. **౯ for the final n.** Old Telugu type prints the final n (nakara pollu) with a sign that looks
   like the digit nine, and the OCR readers and Wikisource typists entered it as ౯
   (సౌతాంప్ట౯ = సౌతాంప్టన్). Replaced by న్ when it follows a letter and no digit follows:
   23,840 times.
3. **0 or ౦ for the anusvara ం** (స౦ఘ౦ = సంఘం): 2,827 times; money written రు0-6-0 is left alone.
4. **Old-font letter sequences** that Telugu does not allow and whose meant letter is certain
   (విూద = మీద, మిూరు = మీరు, యెుక్క = యొక్క, హెూటలు = హోటలు): 2,984 times. The other such words (4,439 left,
   0.01% of the words) are OCR or typing errors under the bar of condition 5 and stay.
5. **Unicode NFC**: 1,372 paragraphs in 111 documents had their marks in another order.

Read and accepted as they are:

- **Words in Latin letters** are 0.22% of all words (Roman numerals apart), almost all names,
  terms and abbreviations in Wikipedia, Factly and the blog; the OCR sources have none (our readers
  write only Telugu). Words of other scripts: 0.35% of affected words, quotations in Wikipedia.
- **Few common Telugu words.** Classical verse, lists, tables of contents and variant readings in
  Wikisource and the OCR books use few of the common modern words; they are Telugu, not another
  language, and stay.
- **Glued-word test** does not suit Telugu: the language joins words by sandhi and adds its
  postpositions to the word, so half of all words are flagged. It is kept only for comparison
  between sources.
- **Rare word forms** are frequent in every source for the same reason; the shares compare sources,
  they do not mark bad documents.
- **Replacement character U+FFFD**: 9 in 4 documents (Wikipedia, Wikisource); left.
- Samples read (`samples_<source>.txt`): Telugu prose and verse throughout. One small page-picture
  document (`sets_1_2_wsun_0091756_Venkateswara_Satakamu_Tallapaka_Chinnann`, 93 words) has verse
  lines read across two columns; left, as OCR noise of the kind accepted under condition 5.

## Size and words per document (g)

| Source | Documents | Telugu words | min | 5% | 25% | median | 75% | 95% | max | mean | under 30 words | under 50 words |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| wikipedia | 52,786 | 20,129,909 | 1 | 67 | 114 | 191 | 372 | 1135 | 33,588 | 381 | 102 | 243 |
| wikisource | 809 | 11,880,969 | 62 | 166 | 1135 | 5396 | 18252 | 57561 | 236,548 | 14686 | 0 | 0 |
| ocr_books | 699 | 6,659,172 | 2 | 150 | 2349 | 6149 | 11622 | 34872 | 69,320 | 9527 | 7 | 16 |
| wikisource_unproofread | 320 | 3,002,967 | 12 | 41 | 1033 | 3643 | 8985 | 29808 | 581,518 | 9384 | 7 | 21 |
| wikisource_unproofread_pictures | 389 | 2,834,309 | 5 | 41 | 754 | 3209 | 9287 | 22931 | 159,314 | 7286 | 13 | 22 |
| assembly_proceedings | 327 | 1,199,459 | 80 | 445 | 1765 | 3480 | 4988 | 8403 | 13,036 | 3668 | 0 | 0 |
| auchithyam | 576 | 1,140,444 | 351 | 781 | 1310 | 1779 | 2401 | 3703 | 9,657 | 1980 | 0 | 0 |
| factly | 3,515 | 973,938 | 9 | 120 | 205 | 266 | 329 | 472 | 1,142 | 277 | 4 | 14 |
| assembly_debates | 218 | 913,706 | 304 | 1007 | 2624 | 4108 | 5569 | 7695 | 10,645 | 4191 | 0 | 0 |
| rxr | 5 | 574,519 | 30277 | 30277 | 41215 | 69418 | 73479 | 360130 | 360,130 | 114904 | 0 | 0 |
| oldfont_books | 19 | 459,189 | 1710 | 1710 | 10261 | 16158 | 35866 | 74877 | 74,877 | 24168 | 0 | 0 |
| oldfont_books_ocr | 18 | 350,420 | 151 | 151 | 2011 | 9032 | 21011 | 70749 | 70,749 | 19468 | 0 | 0 |
| ocr_books_drama | 81 | 336,772 | 30 | 96 | 1133 | 2830 | 6124 | 10811 | 18,970 | 4158 | 0 | 2 |
| wikibooks | 335 | 244,308 | 1 | 37 | 99 | 178 | 520 | 2771 | 48,792 | 729 | 1 | 30 |
| ammanudi | 14 | 210,237 | 1175 | 1175 | 16290 | 17029 | 17661 | 18992 | 18,992 | 15017 | 0 | 0 |
| wikiquote | 1,173 | 166,863 | 1 | 35 | 59 | 96 | 170 | 388 | 3,295 | 142 | 22 | 220 |
| sahithivani | 52 | 75,307 | 231 | 269 | 967 | 1442 | 1821 | 3311 | 4,585 | 1448 | 0 | 0 |
| xm3600 | 1 | 50,134 | 50134 | 50134 | 50134 | 50134 | 50134 | 50134 | 50,134 | 50134 | 0 | 0 |
| blogs | 258 | 39,703 | 8 | 62 | 88 | 123 | 183 | 352 | 851 | 154 | 2 | 4 |

## Characters (a)

2,429 distinct characters; every one with its count per source is in `corpus_validation/char_inventory.tsv`. Characters by class (count of characters; documents that hold one):

| Class | Total | wikipedia | wikisource | ocr_books | wikisource_unproofread | wikisource_unproofread_pictures | assembly_proceedings | auchithyam | factly | assembly_debates | rxr | oldfont_books | oldfont_books_ocr | ocr_books_drama | wikibooks | ammanudi | wikiquote | sahithivani | xm3600 | blogs |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Telugu letter or sign | 368,376,847 | 135,558,420 (52,786) | 89,941,810 (809) | 52,370,427 (699) | 22,428,213 (320) | 21,207,436 (389) | 8,884,673 (327) | 8,033,359 (576) | 6,198,421 (3,515) | 7,025,341 (218) | 3,400,285 (5) | 3,182,814 (19) | 2,355,432 (18) | 2,516,796 (81) | 1,650,464 (335) | 1,439,784 (14) | 1,112,600 (1,173) | 524,703 (52) | 289,478 (1) | 256,391 (258) |
| space, line break | 55,354,837 | 21,505,936 (52,786) | 12,778,856 (809) | 7,353,389 (699) | 3,428,859 (320) | 3,168,760 (389) | 1,277,580 (327) | 1,199,348 (576) | 1,009,357 (3,515) | 964,644 (218) | 585,017 (5) | 481,877 (19) | 371,116 (18) | 388,153 (81) | 271,678 (335) | 217,774 (14) | 183,011 (1,173) | 79,555 (52) | 50,135 (1) | 39,792 (258) |
| punctuation, expected | 11,938,779 | 4,634,412 (52,733) | 2,810,950 (809) | 1,707,663 (698) | 725,644 (316) | 651,374 (382) | 207,725 (327) | 279,779 (576) | 165,999 (3,514) | 154,733 (218) | 98,832 (5) | 97,551 (19) | 94,345 (18) | 121,013 (81) | 64,699 (334) | 52,291 (14) | 44,668 (1,170) | 18,355 (52) | 3,502 (1) | 5,244 (256) |
| digit | 4,165,182 | 2,880,486 (48,889) | 555,722 (750) | 139,856 (595) | 124,419 (274) | 148,885 (343) | 67,168 (325) | 50,326 (565) | 90,425 (3,092) | 33,428 (218) | 24 (4) | 25,274 (19) | 16,123 (18) | 3,644 (68) | 9,366 (192) | 7,065 (14) | 9,211 (669) | 2,407 (49) | 1 (1) | 1,352 (138) |
| old Telugu letter or half nasal (ఱ ఴ ౘ ౙ ౚ ఀ ఁ; older spelling) | 1,952,047 | 6,779 (1,205) | 843,454 (700) | 500,126 (658) | 349,730 (285) | 210,336 (342) | 491 (153) | 3,186 (188) | 0 | 612 (140) | 6 (2) | 55 (8) | 344 (5) | 32,671 (74) | 3,801 (30) | 82 (10) | 117 (26) | 255 (13) | 2 (1) | 0 |
| Latin letter (basic) | 585,593 | 376,914 (15,145) | 124,670 (451) | 0 | 0 | 0 | 0 | 14,472 (252) | 57,610 (2,496) | 0 | 8 (3) | 4,693 (16) | 0 | 0 | 2,300 (65) | 769 (11) | 1,903 (148) | 1,208 (14) | 0 | 1,046 (78) |
| zero-width joiner or non-joiner | 351,300 | 307,979 (33,541) | 14,650 (343) | 2,255 (288) | 1,398 (132) | 1,078 (113) | 16 (11) | 1,578 (158) | 18,352 (2,268) | 56 (24) | 5 (2) | 0 | 271 (1) | 91 (25) | 1,361 (73) | 0 | 613 (243) | 99 (14) | 0 | 1,498 (118) |
| symbol, expected | 176,817 | 22,234 (4,669) | 73,824 (461) | 25,591 (392) | 39,396 (187) | 11,636 (214) | 32 (22) | 1,723 (123) | 473 (134) | 78 (34) | 0 | 60 (11) | 239 (8) | 467 (51) | 545 (67) | 141 (5) | 169 (40) | 197 (18) | 0 | 12 (10) |
| Telugu digit | 130,664 | 1,199 (138) | 18,645 (215) | 41,807 (356) | 36,548 (153) | 31,748 (174) | 3 (3) | 50 (19) | 2 (1) | 46 (9) | 0 | 0 | 14 (3) | 567 (33) | 30 (4) | 0 | 1 (1) | 0 | 0 | 4 (1) |
| symbol, other | 57,919 | 1,476 (244) | 12,849 (109) | 23,709 (111) | 13,346 (51) | 3,721 (51) | 0 | 161 (11) | 31 (6) | 0 | 0 | 6 (1) | 0 | 2,401 (18) | 147 (14) | 0 | 64 (16) | 8 (1) | 0 | 0 |
| danda, double danda | 49,054 | 1,286 (154) | 28,411 (352) | 9,773 (251) | 1,676 (124) | 2,337 (140) | 47 (35) | 680 (90) | 0 | 36 (24) | 0 | 2,368 (18) | 1,435 (5) | 362 (39) | 263 (8) | 306 (12) | 7 (5) | 67 (11) | 0 | 0 |
| Telugu, other (fraction signs, rare signs) | 7,413 | 66 (40) | 4,628 (201) | 2,136 (159) | 411 (49) | 116 (38) | 0 | 36 (7) | 0 | 1 (1) | 0 | 0 | 1 (1) | 15 (5) | 1 (1) | 0 | 0 | 2 (1) | 0 | 0 |
| letter or sign, Arabic | 3,440 | 3,364 (332) | 46 (11) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 30 (5) | 0 | 0 | 0 |
| Devanagari letter or sign (not the danda) | 3,190 | 3,106 (396) | 52 (9) | 0 | 0 | 0 | 0 | 2 (2) | 28 (3) | 0 | 0 | 0 | 0 | 0 | 2 (2) | 0 | 0 | 0 | 0 | 0 |
| letter or sign, Cyrillic | 2,561 | 2,517 (132) | 19 (10) | 0 | 0 | 0 | 0 | 0 | 10 (1) | 0 | 0 | 0 | 0 | 0 | 3 (1) | 0 | 12 (2) | 0 | 0 | 0 |
| letter or sign, Greek | 2,522 | 2,333 (331) | 178 (12) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2 (1) | 9 (1) | 0 | 0 | 0 |
| Latin letter (extended) | 1,984 | 1,630 (564) | 306 (46) | 0 | 0 | 0 | 0 | 10 (4) | 16 (9) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 8 (3) | 14 (4) | 0 | 0 |
| letter or sign, Kannada | 1,729 | 605 (82) | 1,070 (38) | 0 | 0 | 0 | 0 | 0 | 6 (1) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 48 (3) | 0 | 0 | 0 |
| letter or sign, Tamil | 1,403 | 718 (113) | 681 (15) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 4 (2) | 0 | 0 | 0 |
| letter or sign, CJK | 960 | 940 (118) | 17 (13) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 3 (1) | 0 | 0 | 0 |
| letter, other script | 886 | 559 (169) | 162 (27) | 0 | 0 | 0 | 0 | 162 (5) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 3 (2) | 0 | 0 | 0 |
| letter or sign, Sinhala | 850 | 54 (14) | 791 (29) | 0 | 0 | 0 | 0 | 0 | 5 (1) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| letter or sign, Bengali | 597 | 560 (74) | 32 (7) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 5 (1) | 0 | 0 | 0 |
| number, not ASCII (raised digits, fractions, other digits) | 591 | 270 (134) | 254 (44) | 0 | 0 | 0 | 0 | 60 (7) | 1 (1) | 0 | 0 | 3 (1) | 0 | 0 | 3 (1) | 0 | 0 | 0 | 0 | 0 |
| punctuation, other | 444 | 101 (51) | 306 (37) | 0 | 0 | 0 | 0 | 24 (3) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 13 (8) | 0 | 0 | 0 |
| letter or sign, Malayalam | 426 | 394 (62) | 19 (6) | 0 | 0 | 0 | 0 | 0 | 13 (1) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| letter or sign, Hebrew | 255 | 186 (28) | 68 (14) | 0 | 0 | 0 | 0 | 1 (1) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| letter or sign, Thai | 248 | 247 (22) | 1 (1) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| letter or sign, Gurmukhi | 232 | 173 (20) | 59 (15) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| combining mark (not Telugu) | 174 | 131 (48) | 19 (14) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 18 (3) | 0 | 6 (3) | 0 | 0 | 0 |
| letter or sign, Oriya | 165 | 112 (16) | 53 (7) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| letter or sign, Gujarati | 151 | 89 (19) | 62 (9) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| letter or sign, Armenian | 126 | 98 (9) | 4 (4) | 0 | 0 | 0 | 0 | 21 (1) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 3 (1) | 0 | 0 | 0 |
| letter or sign, Hangul | 87 | 82 (15) | 4 (1) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 (1) | 0 | 0 | 0 |
| letter or sign, Katakana | 78 | 76 (22) | 2 (1) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| letter or sign, Georgian | 60 | 50 (7) | 10 (4) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| letter or sign, Hiragana | 35 | 16 (12) | 19 (10) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| letter or sign, Tibetan | 27 | 27 (6) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| BAD replacement character U+FFFD | 9 | 4 (3) | 5 (1) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| BAD unassigned or surrogate | 1 | 1 (1) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

Unexpected classes, and the classes counted as information (joiners, old Telugu letters): the characters, and the documents that hold most of them.

| Class | Source | Characters (count) | Documents with most (count) |
|---|---|---|---|
| old Telugu letter or half nasal (ఱ ఴ ౘ ౙ ౚ ఀ ఁ; older spelling) | wikipedia | U+0C01   (3612), U+0C31 ఱ (3067), U+0C34 ఴ (37), U+0C58 ౘ (32), U+0C59 ౙ (30), U+0C5A ౚ (1) | 34871 (309), 126771 (151), 168199 (88), 84572 (87) |
| old Telugu letter or half nasal (ఱ ఴ ౘ ౙ ౚ ఀ ఁ; older spelling) | wikisource | U+0C01   (695005), U+0C31 ఱ (148225), U+0C59 ౙ (127), U+0C58 ౘ (61), U+0C34 ఴ (36) | ws_00523 (31375), ws_00932 (15957), ws_00870 (13801), ws_00066 (13685) |
| old Telugu letter or half nasal (ఱ ఴ ౘ ౙ ౚ ఀ ఁ; older spelling) | ocr_books | U+0C01   (380909), U+0C31 ఱ (119207), U+0C34 ఴ (10) | in.ernet.dli.2015.333774 (8238), in.ernet.dli.2015.386192 (7107), in.ernet.dli.2015.331726 (6345), in.ernet.dli.2015.371095 (6181) |
| old Telugu letter or half nasal (ఱ ఴ ౘ ౙ ౚ ఀ ఁ; older spelling) | wikisource_unproofread | U+0C01   (301248), U+0C31 ఱ (48482) | wsun_0048890_Tallapaka_pada_sahityam (121329), wsun_0096088_2015_386215_kumaara_sanbhavamu (11698), wsun_0121359 (10310), wsun_0146432_1932 (8900) |
| old Telugu letter or half nasal (ఱ ఴ ౘ ౙ ౚ ఀ ఁ; older spelling) | wikisource_unproofread_pictures | U+0C01   (175983), U+0C31 ఱ (34353) | sets_8_wsun_0218238_Purva_Gadha_Lahari_Dictionary_Of_Puurani (17739), sets_6_wsun_0149937_5 (8175), sets_3_wsun_0149939_7 (6640), sets_6_wsun_0149936_4 (5709) |
| old Telugu letter or half nasal (ఱ ఴ ౘ ౙ ౚ ఀ ఁ; older spelling) | assembly_proceedings | U+0C31 ఱ (437), U+0C01   (54) | aplegislature.assembly.A.000089_29.11.1960 (25), aplegislature.assembly.A.000111.26.03.1962 (12), aplegislature.assembly.A.000053_12.03.1958 (10), aplegislature.assembly.A.000079_09.12.1959 (10) |
| old Telugu letter or half nasal (ఱ ఴ ౘ ౙ ౚ ఀ ఁ; older spelling) | auchithyam | U+0C01   (2027), U+0C31 ఱ (1154), U+0C59 ౙ (3), U+0C58 ౘ (2) | oct_2023_october23_02 (148), jan_2024_january24_12 (131), apr_2025_april25_06 (118), apr_2024_april24_07 (96) |
| old Telugu letter or half nasal (ఱ ఴ ౘ ౙ ౚ ఀ ఁ; older spelling) | assembly_debates | U+0C31 ఱ (589), U+0C01   (23) | in.ernet.dli.2015.442804 (28), in.ernet.dli.2015.442953 (21), in.ernet.dli.2015.442882 (20), in.ernet.dli.2015.442601 (15) |
| old Telugu letter or half nasal (ఱ ఴ ౘ ౙ ౚ ఀ ఁ; older spelling) | rxr | U+0C01   (5), U+0C31 ఱ (1) | rxr_train (5), rxr_test_standard (1) |
| old Telugu letter or half nasal (ఱ ఴ ౘ ౙ ౚ ఀ ఁ; older spelling) | oldfont_books | U+0C31 ఱ (55) | tslc_9a491d43 (23), tslc_b73b55ba (20), tslc_bb20e6e0 (4), auth_8608dee8 (3) |
| old Telugu letter or half nasal (ఱ ఴ ౘ ౙ ౚ ఀ ఁ; older spelling) | oldfont_books_ocr | U+0C31 ఱ (340), U+0C01   (4) | tslc_41606636 (222), tslc_0f49e401 (96), tslc_dd2ca877 (13), ia_20240407_20240407_0556 (9) |
| old Telugu letter or half nasal (ఱ ఴ ౘ ౙ ౚ ఀ ఁ; older spelling) | ocr_books_drama | U+0C01   (26367), U+0C31 ఱ (6304) | in.ernet.dli.2015.328669 (2029), in.ernet.dli.2015.392129 (1499), in.ernet.dli.2015.371642 (1498), in.ernet.dli.2015.333269 (1446) |
| old Telugu letter or half nasal (ఱ ఴ ౘ ౙ ౚ ఀ ఁ; older spelling) | wikibooks | U+0C01   (3234), U+0C31 ఱ (566), U+0C59 ౙ (1) | 3268 (1177), 3276 (538), 3254 (304), 3256 (277) |
| old Telugu letter or half nasal (ఱ ఴ ౘ ౙ ౚ ఀ ఁ; older spelling) | ammanudi | U+0C31 ఱ (82) | 2018_vol-4_issue-03 (25), 2018_vol-4_issue-12 (17), 2018_vol-4_issue-04 (11), 2019_vol-5_issue-02 (9) |
| old Telugu letter or half nasal (ఱ ఴ ౘ ౙ ౚ ఀ ఁ; older spelling) | wikiquote | U+0C01   (64), U+0C31 ఱ (53) | 1832 (18), 1874 (14), 1813 (11), 1880 (7) |
| old Telugu letter or half nasal (ఱ ఴ ౘ ౙ ౚ ఀ ఁ; older spelling) | sahithivani | U+0C01   (132), U+0C31 ఱ (123) | 4048 (123), 2974 (38), 1868 (32), 3664 (17) |
| old Telugu letter or half nasal (ఱ ఴ ౘ ౙ ౚ ఀ ఁ; older spelling) | xm3600 | U+0C31 ఱ (2) | captions (2) |
| zero-width joiner or non-joiner | wikipedia | U+200C   (307968), U+200D   (11) | 171239 (485), 488942 (473), 505432 (452), 462580 (444) |
| zero-width joiner or non-joiner | wikisource | U+200C   (14650) | ws_00451 (1323), ws_00541 (771), ws_00073 (481), ws_00449 (429) |
| zero-width joiner or non-joiner | ocr_books | U+200C   (2255) | in.ernet.dli.2015.330230 (122), in.ernet.dli.2015.372909 (117), in.ernet.dli.2015.333061 (115), in.ernet.dli.2015.330385 (94) |
| zero-width joiner or non-joiner | wikisource_unproofread | U+200C   (1398) | wsun_0089682_Shuudrakamalaakaramu (365), wsun_0163593_China_Viplavamu (174), wsun_0146432_1932 (75), wsun_0144417 (55) |
| zero-width joiner or non-joiner | wikisource_unproofread_pictures | U+200C   (1078) | sets_5_wsun_0156446 (214), sets_3_wsun_0085808_Mokshagunda_Ramayanamu_Talluri_Narayana1 (184), sets_7_wsun_0138693_GUNTURU_ZILLA_KAIFIYYATHULU_MAR_1990_VOL (102), sets_1_2_wsun_0087229_AndhraHarshaCharitramuByM_V_Ramanachari1 (73) |
| zero-width joiner or non-joiner | assembly_proceedings | U+200C   (16) | aplegislature.assembly.A.000120_14.03.1963 (4), aplegislature.assembly.A.000079_12.12.1959 (2), aplegislature.assembly.A.000137_03.12.1964 (2), aplegislature.assembly.A.000053_12.03.1958 (1) |
| zero-width joiner or non-joiner | auchithyam | U+200C   (1578) | dec_2025_december25_01 (108), jun_2024_june24_09 (89), sep_2025_september25_03 (88), oct_2024_october24_02 (60) |
| zero-width joiner or non-joiner | factly | U+200C   (18352) | 44681 (58), 85313 (58), 42954 (54), 52582 (49) |
| zero-width joiner or non-joiner | assembly_debates | U+200C   (56) | in.ernet.dli.2015.442777 (8), in.ernet.dli.2015.442897 (8), in.ernet.dli.2015.442882 (5), in.ernet.dli.2015.442629 (4) |
| zero-width joiner or non-joiner | rxr | U+200C   (5) | rxr_train (4), rxr_test_standard (1) |
| zero-width joiner or non-joiner | oldfont_books_ocr | U+200C   (271) | tslc_41606636 (271) |
| zero-width joiner or non-joiner | ocr_books_drama | U+200C   (91) | in.ernet.dli.2015.332227 (18), in.ernet.dli.2015.371890 (14), in.ernet.dli.2015.392432 (13), in.ernet.dli.2015.331002 (8) |
| zero-width joiner or non-joiner | wikibooks | U+200C   (1361) | 3458 (427), 3482 (280), 3459 (267), 3479 (59) |
| zero-width joiner or non-joiner | wikiquote | U+200C   (612), U+200D   (1) | 5502 (20), 5906 (17), 5608 (16), 5693 (12) |
| zero-width joiner or non-joiner | sahithivani | U+200C   (99) | 1832 (29), 3777 (21), 3679 (15), 3348 (13) |
| zero-width joiner or non-joiner | blogs | U+200C   (1498) | spveerapaneni_830685206348101360 (47), spveerapaneni_8478797375552643446 (46), spveerapaneni_2979928585374094661 (40), spveerapaneni_6287432040934649486 (38) |
| symbol, other | wikipedia | U+25CF ● (476), U+2192 → (166), U+00A5 ¥ (79), U+00A2 ¢ (69), U+2638 ☸ (69), U+2044 ⁄ (59), U+2640 ♀ (48), U+21D2 ⇒ (31) ... |  |
| symbol, other | wikisource | U+25C6 ◆ (8785), U+2666 ♦ (3603), U+2605 ★ (120), U+25CF ● (94), U+2206 ∆ (46), U+02D9 ˙ (33), U+2606 ☆ (20), U+275D ❝ (16) ... |  |
| symbol, other | ocr_books | U+2666 ♦ (23600), U+25C6 ◆ (109) |  |
| symbol, other | wikisource_unproofread | U+2666 ♦ (13122), U+25C6 ◆ (224) |  |
| symbol, other | wikisource_unproofread_pictures | U+2666 ♦ (3650), U+25C6 ◆ (71) |  |
| symbol, other | auchithyam | U+2192 → (156), U+00AC ¬ (2), U+2205 ∅ (2), U+00B8 ¸ (1) |  |
| symbol, other | factly | U+2713 ✓ (17), U+00AE ® (4), U+1F1F0 🇰 (1), U+1F1F5 🇵 (1), U+1F447 👇 (1), U+1F4AB 💫 (1), U+1F621 😡 (1), U+1F629 😩 (1) ... |  |
| symbol, other | oldfont_books | U+25B2 ▲ (6) |  |
| symbol, other | ocr_books_drama | U+2666 ♦ (2387), U+25C6 ◆ (14) |  |
| symbol, other | wikibooks | U+270D ✍ (15), U+1F35B 🍛 (15), U+1F4C5 📅 (15), U+1F4DC 📜 (15), U+1FA94 🪔 (15), U+2192 → (8), U+1F337 🌷 (8), U+1F389 🎉 (3) ... |  |
| symbol, other | wikiquote | U+2666 ♦ (19), U+2192 → (17), U+279D ➝ (10), U+1F539 🔹 (6), U+27A1 ➡ (2), U+1F9E0 🧠 (2), U+2712 ✒ (1), U+1F30D 🌍 (1) ... |  |
| symbol, other | sahithivani | U+2192 → (8) |  |
| Telugu, other (fraction signs, rare signs) | wikipedia | U+0C3D ఽ (23), U+0C79 ౹ (15), U+0C7C ౼ (11), U+0C7D ౽ (7), U+0C3C   (6), U+0C29   (1), U+0C49   (1), U+0C50   (1) ... | 137689 (10), 53265 (5), 13739 (3), 128111 (2) |
| Telugu, other (fraction signs, rare signs) | wikisource | U+0C79 ౹ (2356), U+0C7D ౽ (735), U+0C7C ౼ (536), U+0C5D ౝ (498), U+0C3D ఽ (219), U+0C7A ౺ (212), U+0C7B ౻ (61), U+0C78 ౸ (6) ... | ws_00481 (1134), ws_00261 (390), ws_00981 (301), ws_00259 (200) |
| Telugu, other (fraction signs, rare signs) | ocr_books | U+0C7D ౽ (2090), U+0C3D ఽ (46) | in.ernet.dli.2015.492270 (142), in.ernet.dli.2015.492264 (135), in.ernet.dli.2015.492263 (98), in.ernet.dli.2015.492262 (90) |
| Telugu, other (fraction signs, rare signs) | wikisource_unproofread | U+0C7D ౽ (372), U+0C3D ఽ (39) | wsun_0087705_Vratha_Ratnakaramu2 (66), wsun_0223918 (37), wsun_0200086 (29), wsun_0011058_Sri_Mahabagavathamu_Vol_1 (28) |
| Telugu, other (fraction signs, rare signs) | wikisource_unproofread_pictures | U+0C7D ౽ (105), U+0C3D ఽ (11) | sets_1_2_wsun_0213755 (25), sets_7_wsun_0178563 (23), sets_1_2_wsun_0220516 (12), sets_1_2_wsun_0213714 (7) |
| Telugu, other (fraction signs, rare signs) | auchithyam | U+0C79 ౹ (18), U+0C3D ఽ (14), U+0C7D ౽ (4) | may_2025_may25_04 (12), feb_2024_february24_08 (10), vol3_issue2_feb2022_drelchuri (5), apr_2025_april25_06 (4) |
| Telugu, other (fraction signs, rare signs) | assembly_debates | U+0C3D ఽ (1) | in.ernet.dli.2015.443056 (1) |
| Telugu, other (fraction signs, rare signs) | oldfont_books_ocr | U+0C7D ౽ (1) | tslc_41606636 (1) |
| Telugu, other (fraction signs, rare signs) | ocr_books_drama | U+0C7D ౽ (14), U+0C3D ఽ (1) | in.ernet.dli.2015.372967 (7), in.ernet.dli.2015.329855 (5), in.ernet.dli.2015.329401 (1), in.ernet.dli.2015.333112 (1) |
| Telugu, other (fraction signs, rare signs) | wikibooks | U+0C3D ఽ (1) | 3135 (1) |
| Telugu, other (fraction signs, rare signs) | sahithivani | U+0C79 ౹ (2) | 2063 (2) |
| letter or sign, Arabic | wikipedia | U+0627 ا (505), U+0644 ل (268), U+0631 ر (249), U+0645 م (230), U+0646 ن (202), U+064A ي (159), U+0648 و (156), U+0628 ب (149) ... | 90061 (77), 93088 (57), 73375 (45), 471549 (36) |
| letter or sign, Arabic | wikisource | U+0647 ه (6), U+0627 ا (5), U+0633 س (5), U+0631 ر (4), U+064A ي (4), U+0646 ن (3), U+0628 ب (2), U+062A ت (2) ... | ws_00396 (12), ws_00128 (9), ws_00402 (7), ws_00194 (4) |
| letter or sign, Arabic | wikiquote | U+064A ي (4), U+0641 ف (3), U+0644 ل (3), U+0631 ر (2), U+0645 م (2), U+0648 و (2), U+0626 ئ (1), U+0627 ا (1) ... | 5475 (12), 5587 (10), 6272 (3), 6324 (3) |
| Devanagari letter or sign (not the danda) | wikipedia | U+093E   (285), U+0930 र (249), U+094D   (227), U+093F   (144), U+0928 न (138), U+0924 त (118), U+092E म (118), U+0915 क (108) ... | 181943 (118), 334764 (63), 512274 (42), 165871 (37) |
| Devanagari letter or sign (not the danda) | wikisource | U+0968 २ (36), U+0970 ॰ (4), U+096A ४ (3), U+094D   (2), U+0924 त (1), U+092D भ (1), U+0930 र (1), U+0936 श (1) ... | ws_00261 (36), ws_00033 (4), ws_00224 (4), ws_00542 (2) |
| Devanagari letter or sign (not the danda) | auchithyam | U+0935 व (1), U+093D ऽ (1) | aug_2026_august26_03 (1), vol3_issue8_august2022_august22_01 (1) |
| Devanagari letter or sign (not the danda) | factly | U+092E म (5), U+0930 र (5), U+093E   (3), U+0902   (2), U+0935 व (2), U+0938 स (2), U+0947   (2), U+094D   (2) ... | 41171 (10), 39838 (9), 50189 (9) |
| Devanagari letter or sign (not the danda) | wikibooks | U+0915 क (1), U+093C   (1) | 3086 (1), 3458 (1) |
| letter or sign, Cyrillic | wikipedia | U+0438 и (285), U+0430 а (247), U+043D н (231), U+043E о (178), U+0440 р (162), U+043A к (133), U+0441 с (126), U+0435 е (122) ... | 508014 (82), 156615 (75), 507240 (66), 506937 (51) |
| letter or sign, Cyrillic | wikisource | U+041E О (3), U+043E о (3), U+0408 Ј (2), U+0444 ф (2), U+0417 З (1), U+0421 С (1), U+0424 Ф (1), U+042F Я (1) ... | ws_00224 (6), ws_00198 (5), ws_00190 (1), ws_00289 (1) |
| letter or sign, Cyrillic | factly | U+0435 е (2), U+0441 с (2), U+0412 В (1), U+0439 й (1), U+043B л (1), U+043E о (1), U+0440 р (1), U+0442 т (1) | 32649 (10) |
| letter or sign, Cyrillic | wikibooks | U+0435 е (1), U+043D н (1), U+043F п (1) | 3458 (3) |
| letter or sign, Cyrillic | wikiquote | U+043E о (4), U+0432 в (2), U+0436 ж (2), U+0440 р (2), U+0443 у (2) | 6305 (6), 6579 (6) |
| letter or sign, Greek | wikipedia | U+03B1 α (230), U+03BF ο (171), U+03C1 ρ (126), U+03BD ν (117), U+03B9 ι (116), U+03C2 ς (105), U+03C0 π (103), U+03BC μ (101) ... | 429055 (128), 355564 (67), 480030 (66), 454961 (49) |
| letter or sign, Greek | wikisource | U+03B8 θ (70), U+039F Ο (34), U+03C0 π (28), U+03A3 Σ (12), U+03BF ο (7), U+03B4 δ (5), U+03BB λ (4), U+03AD έ (2) ... | ws_00621 (73), ws_00224 (35), ws_00521 (28), ws_00109 (14) |
| letter or sign, Greek | ammanudi | U+03C0 π (2) | 2018_vol-4_issue-03 (2) |
| letter or sign, Greek | wikiquote | U+0395 Ε (1), U+03AF ί (1), U+03B4 δ (1), U+03B5 ε (1), U+03B7 η (1), U+03BA κ (1), U+03BB λ (1), U+03C2 ς (1) ... | 6193 (9) |
| letter or sign, Kannada | wikipedia | U+0CCD   (56), U+0CB0 ರ (48), U+0CBF   (46), U+0C97 ಗ (33), U+0CBE   (32), U+0CC1   (31), U+0CA8 ನ (26), U+0CB3 ಳ (26) ... | 79312 (25), 464792 (20), 79359 (20), 240068 (19) |
| letter or sign, Kannada | wikisource | U+0CCD   (171), U+0CBF   (154), U+0C9F ಟ (84), U+0CC1   (82), U+0CB2 ಲ (78), U+0CAC ಬ (55), U+0CA6 ದ (38), U+0CAE ಮ (34) ... | ws_00224 (262), ws_00193 (78), ws_00190 (66), ws_00394 (64) |
| letter or sign, Kannada | factly | U+0CB3 ಳ (2), U+0CA4 ತ (1), U+0CAC ಬ (1), U+0CB0 ರ (1), U+0CC1   (1) | 26119 (6) |
| letter or sign, Kannada | wikiquote | U+0CCD   (7), U+0C9F ಟ (6), U+0CC1   (5), U+0CBF   (4), U+0C85 ಅ (3), U+0C95 ಕ (3), U+0CA8 ನ (3), U+0CB6 ಶ (3) ... | 5486 (36), 5476 (10), 5615 (2) |
| letter or sign, Tamil | wikipedia | U+0BCD   (102), U+0BBF   (89), U+0BB4 ழ (81), U+0BBE   (37), U+0BC1   (37), U+0B95 க (36), U+0BAA ப (36), U+0BAE ம (34) ... | 59472 (38), 459482 (33), 293650 (19), 487527 (18) |
| letter or sign, Tamil | wikisource | U+0BB4 ழ (323), U+0BBF   (209), U+0BCD   (50), U+0BC1   (28), U+0B83 ஃ (11), U+0BB2 ல (8), U+0BC8   (7), U+0BB1 ற (6) ... | ws_00248 (612), ws_00202 (12), ws_00194 (8), ws_01028 (8) |
| letter or sign, Tamil | wikiquote | U+0BB0 ர (1), U+0BBE   (1), U+0BCB   (1), U+0BCD   (1) | 6666 (3), 6694 (1) |
| letter or sign, CJK | wikipedia | U+5927 大 (19), U+4E2D 中 (11), U+570B 國 (9), U+975E 非 (8), U+9AD8 高 (8), U+5BB6 家 (7), U+7121 無 (7), U+9053 道 (7) ... | 480214 (89), 480030 (53), 462805 (49), 467715 (48) |
| letter or sign, CJK | wikisource | U+7A93 窓 (2), U+4E00 一 (1), U+4EBA 人 (1), U+5C0A 尊 (1), U+5FC5 必 (1), U+5FD7 志 (1), U+6025 急 (1), U+606F 息 (1) ... | ws_00128 (2), ws_00192 (2), ws_00322 (2), ws_00396 (2) |
| letter or sign, CJK | wikiquote | U+592B 夫 (1), U+5B50 子 (1), U+5B54 孔 (1) | 5176 (3) |
| letter, other script | wikipedia | U+02C8 ˈ (97), U+02D0 ː (86), U+02BB ʻ (62), U+00BA º (18), U+02B2 ʲ (14), U+00B5 µ (13), U+02B0 ʰ (8), U+02BE ʾ (8) ... | 472672 (30), 467694 (25), 478148 (21), 455719 (14) |
| letter, other script | wikisource | U+02C8 ˈ (115), U+13C7 Ꮗ (9), U+02D0 ː (7), U+13CB Ꮛ (6), U+1D70B 𝜋 (4), U+0E95 ຕ (1), U+0E9E ພ (1), U+0EA7 ວ (1) ... | ws_00909 (81), ws_00224 (21), ws_01027 (9), ws_00033 (6) |
| letter, other script | auchithyam | U+02BC ʼ (162) | jul_2025_july25_05 (43), mar_2025_march25_12 (42), feb_2025_february25_05 (35), dec_2024_december24_02 (34) |
| letter, other script | wikiquote | U+02D0 ː (2), U+02C8 ˈ (1) | 5600 (2), 4908 (1) |
| letter or sign, Sinhala | wikipedia | U+0DCA   (10), U+0D9A ක (7), U+0DBB ර (4), U+0DC3 ස (4), U+0DBD ල (3), U+0DD2   (3), U+0D82   (2), U+0D91 එ (2) ... | 504272 (10), 209945 (5), 249729 (5), 493192 (5) |
| letter or sign, Sinhala | wikisource | U+0DD3   (90), U+0DD2   (67), U+0DCA   (64), U+0DBB ර (57), U+0DC2 ෂ (50), U+0DBA ය (45), U+0D9A ක (35), U+0DCF   (30) ... | ws_00189 (102), ws_00197 (75), ws_00196 (64), ws_00202 (63) |
| letter or sign, Sinhala | factly | U+0D82   (1), U+0D9C ග (1), U+0DB8 ම (1), U+0DBA ය (1), U+0DC3 ස (1) | 66870 (5) |
| letter or sign, Bengali | wikipedia | U+09BE   (70), U+09CD   (39), U+09B0 র (35), U+09AE ম (29), U+09A8 ন (28), U+09B2 ল (23), U+09BF   (23), U+09A6 দ (20) ... | 339729 (30), 34756 (18), 207712 (17), 504031 (17) |
| letter or sign, Bengali | wikisource | U+09CD   (5), U+0997 গ (3), U+09A4 ত (3), U+09C1   (3), U+09A3 ণ (2), U+09B8 স (2), U+09C7   (2), U+0983   (1) ... | ws_00202 (11), ws_00510 (6), ws_00421 (4), ws_00554 (4) |
| letter or sign, Bengali | wikiquote | U+0995 ক (1), U+09AA প (1), U+09B7 ষ (1), U+09C7   (1), U+09CD   (1) | 6516 (5) |
| punctuation, other | wikipedia | U+2020 † (31), U+2021 ‡ (12), U+2011 ‑ (11), U+2012 ‒ (8), U+0F0B ་ (6), U+FF0C ， (6), U+2030 ‰ (5), U+230B ⌋ (4) ... |  |
| punctuation, other | wikisource | U+2015 ― (154), U+2020 † (40), U+06D4 ۔ (18), U+00B6 ¶ (16), U+FF01 ！ (15), U+203D ‽ (14), U+104B ။ (10), U+2016 ‖ (9) ... |  |
| punctuation, other | auchithyam | U+055A ՚ (21), U+060C ، (2), U+00BF ¿ (1) |  |
| punctuation, other | wikiquote | U+2011 ‑ (13) |  |
| letter or sign, Malayalam | wikipedia | U+0D4D   (56), U+0D3E   (28), U+0D15 ക (26), U+0D24 ത (22), U+0D33 ള (22), U+0D41   (22), U+0D02   (20), U+0D3F   (18) ... | 484386 (41), 489840 (25), 114425 (16), 157689 (14) |
| letter or sign, Malayalam | wikisource | U+0D4D   (6), U+0D1C ജ (3), U+0D1F ട (2), U+0D3E   (2), U+0D02   (1), U+0D0B ഋ (1), U+0D20 ഠ (1), U+0D2C ബ (1) ... | ws_00192 (4), ws_00458 (4), ws_00606 (4), ws_00632 (3) |
| letter or sign, Malayalam | factly | U+0D3F   (3), U+0D24 ത (2), U+0D30 ര (2), U+0D4D   (2), U+0D12 ഒ (1), U+0D15 ക (1), U+0D28 ന (1), U+0D32 ല (1) | 30478 (13) |
| letter or sign, Hebrew | wikipedia | U+05D9 י (19), U+05E8 ר (17), U+05D4 ה (12), U+05DC ל (12), U+05E1 ס (12), U+05D5 ו (10), U+05D1 ב (9), U+05DF ן (9) ... | 432954 (22), 432968 (14), 514156 (14), 494917 (13) |
| letter or sign, Hebrew | wikisource | U+05E1 ס (26), U+05DB כ (10), U+05D7 ח (7), U+05D9 י (7), U+05D2 ג (4), U+05D4 ה (2), U+05D8 ט (2), U+05E0 נ (2) ... | ws_00606 (12), ws_00679 (10), ws_00224 (9), ws_00194 (6) |
| letter or sign, Hebrew | auchithyam | U+059E   (1) | jan_2024_january24_03 (1) |
| letter or sign, Thai | wikipedia | U+0E32 า (31), U+0E25 ล (20), U+0E23 ร (18), U+0E2D อ (11), U+0E34   (11), U+0E19 น (10), U+0E21 ม (10), U+0E22 ย (10) ... | 341064 (48), 338919 (40), 340029 (22), 495707 (22) |
| letter or sign, Thai | wikisource | U+0E22 ย (1) | ws_00289 (1) |
| letter or sign, Gurmukhi | wikipedia | U+0A3E   (25), U+0A30 ਰ (16), U+0A1C ਜ (12), U+0A3F   (11), U+0A32 ਲ (10), U+0A38 ਸ (8), U+0A70   (8), U+0A3C   (7) ... | 157994 (16), 226606 (16), 225619 (13), 157997 (12) |
| letter or sign, Gurmukhi | wikisource | U+0A47   (15), U+0A39 ਹ (12), U+0A15 ਕ (6), U+0A4B   (4), U+0A70   (4), U+0A02   (3), U+0A24 ਤ (2), U+0A28 ਨ (2) ... | ws_00195 (12), ws_00197 (11), ws_00659 (6), ws_00224 (5) |
| combining mark (not Telugu) | wikipedia | U+0308   (14), U+032A   (11), U+FE0F   (10), U+0301   (7), U+11435   (5), U+0303   (4), U+0312   (4), U+102C   (4) ... | 109073 (18), 486915 (15), 340951 (8), 495267 (7) |
| combining mark (not Telugu) | wikisource | U+0303   (8), U+0308   (2), U+033A   (2), U+030A   (1), U+0EBB   (1), U+102E   (1), U+103C   (1), U+17CA   (1) ... | ws_00224 (2), ws_00370 (2), ws_00410 (2), ws_00859 (2) |
| combining mark (not Telugu) | wikibooks | U+FE0F   (18) | 3578 (15), 3550 (2), 3579 (1) |
| combining mark (not Telugu) | wikiquote | U+FE0F   (6) | 6265 (2), 6426 (2), 6449 (2) |
| letter or sign, Oriya | wikipedia | U+0B3E   (12), U+0B3F   (10), U+0B4D   (10), U+0B30 ର (7), U+0B33 ଳ (6), U+0B26 ଦ (5), U+0B28 ନ (5), U+0B15 କ (4) ... | 136924 (15), 157775 (12), 501538 (10), 501390 (9) |
| letter or sign, Oriya | wikisource | U+0B4D   (15), U+0B30 ର (8), U+0B24 ତ (6), U+0B2C ବ (5), U+0B14 ଔ (4), U+0B23 ଣ (3), U+0B01   (2), U+0B1F ଟ (2) ... | ws_00195 (15), ws_00190 (9), ws_00197 (9), ws_00196 (8) |
| letter or sign, Gujarati | wikipedia | U+0AB0 ર (9), U+0AB5 વ (7), U+0ABE   (7), U+0ACB   (7), U+0A82   (5), U+0ABF   (5), U+0ACD   (5), U+0AB2 લ (4) ... | 24025 (13), 117418 (9), 359665 (8), 1889 (7) |
| letter or sign, Gujarati | wikisource | U+0A9B છ (9), U+0A82   (8), U+0AB9 હ (8), U+0AC8   (8), U+0AA0 ઠ (5), U+0AC7   (3), U+0ACD   (3), U+0A89 ઉ (2) ... | ws_00196 (15), ws_00224 (11), ws_01093 (9), ws_00194 (8) |
| letter or sign, Armenian | wikipedia | U+0561 ա (18), U+0580 ր (15), U+0576 ն (10), U+0565 ե (8), U+056F կ (6), U+056B ի (5), U+057F տ (5), U+0575 յ (3) ... | 259629 (30), 259701 (22), 494917 (14), 259684 (11) |
| letter or sign, Armenian | wikisource | U+0551 Ց (3), U+0544 Մ (1) | ws_00192 (1), ws_00195 (1), ws_00197 (1), ws_00224 (1) |
| letter or sign, Armenian | auchithyam | U+0559 ՙ (21) | jan_2024_january24_03 (21) |
| letter or sign, Armenian | wikiquote | U+0561 ա (1), U+0576 ն (1), U+0579 չ (1) | 5761 (3) |
| letter or sign, Hangul | wikipedia | U+BB34 무 (5), U+C120 선 (4), U+C870 조 (4), U+B3D9 동 (3), U+ACE0 고 (2), U+AD50 교 (2), U+B098 나 (2), U+B300 대 (2) ... | 488935 (10), 95907 (10), 488980 (9), 467715 (8) |
| letter or sign, Hangul | wikisource | U+C6D0 원 (2), U+C548 안 (1), U+C601 영 (1) | ws_00224 (4) |
| letter or sign, Hangul | wikiquote | U+C561 액 (1) | 5615 (1) |
| letter or sign, Katakana | wikipedia | U+30F3 ン (9), U+30A4 イ (6), U+30AF ク (4), U+30C3 ッ (4), U+30EA リ (4), U+30BF タ (3), U+30D3 ビ (3), U+30EB ル (3) ... | 494310 (8), 334146 (7), 494016 (7), 218125 (6) |
| letter or sign, Katakana | wikisource | U+30A8 エ (1), U+30E2 モ (1) | ws_01093 (2) |
| letter or sign, Georgian | wikipedia | U+10D0 ა (8), U+10D8 ი (8), U+10DC ნ (4), U+10DD ო (4), U+10D1 ბ (3), U+10DA ლ (3), U+10E0 რ (3), U+10D2 გ (2) ... | 379448 (17), 379482 (15), 84873 (10), 468927 (4) |
| letter or sign, Georgian | wikisource | U+10E2 ტ (2), U+10ED ჭ (2), U+10D2 გ (1), U+10D3 დ (1), U+10D8 ი (1), U+10DA ლ (1), U+10EC წ (1), U+10EF ჯ (1) | ws_00192 (3), ws_00194 (3), ws_00128 (2), ws_00197 (2) |
| letter or sign, Hiragana | wikipedia | U+30FC ー (9), U+306E の (2), U+3057 し (1), U+3060 だ (1), U+3068 と (1), U+308C れ (1), U+3093 ん (1) | 213931 (3), 467715 (2), 501633 (2), 218125 (1) |
| letter or sign, Hiragana | wikisource | U+304D き (5), U+3055 さ (4), U+30FC ー (2), U+3042 あ (1), U+3048 え (1), U+304E ぎ (1), U+3054 ご (1), U+3066 て (1) ... | ws_01093 (5), ws_00195 (4), ws_00475 (2), ws_00606 (2) |
| letter or sign, Tibetan | wikipedia | U+0F56 བ (3), U+0F42 ག (2), U+0F51 ད (2), U+0F60 འ (2), U+0F62 ར (2), U+0F63 ལ (2), U+0F66 ས (2), U+0F72   (2) ... | 294632 (7), 378889 (7), 157668 (5), 344647 (4) |
| BAD replacement character U+FFFD | wikipedia | U+FFFD � (4) | 209985 (2), 204874 (1), 509842 (1) |
| BAD replacement character U+FFFD | wikisource | U+FFFD � (5) | ws_00942 (5) |
| BAD unassigned or surrogate | wikipedia | U+0E5E   (1) | 341064 (1) |

## Words of other scripts and common Telugu words (b)

A word here is a run of letters with their signs. Share = of all words (Telugu and other). Roman numerals (XIX) are counted apart: the cleaners treat them as numbers.

| Source | Telugu words | Latin words | Share | of them Roman numerals | Latin without them | Share | Words of other scripts | By script |
|---|---|---|---|---|---|---|---|---|
| wikipedia | 20,129,909 | 82,134 | 0.406% | 7,897 | 74,237 | 0.367% | 3,140 (0.016%) | Arabic 696, Greek 637, Devanagari 514, CJK 324, Cyrillic 310, other script 155, Bengali 88, Tamil 78, Kannada 75, Hebrew 40, Gurmukhi 34, Hangul 32, Thai 30, Malayalam 27, Oriya 22, marks only 20, Gujarati 13, Katakana 13, Armenian 10, Tibetan 9, Sinhala 7, Georgian 5, Hiragana 1 |
| wikisource | 11,880,969 | 21,979 | 0.185% | 1,304 | 20,675 | 0.174% | 638 (0.005%) | Kannada 170, Sinhala 156, Greek 102, Tamil 28, other script 23, Gujarati 21, Gurmukhi 21, Hebrew 20, Arabic 16, Hiragana 15, CJK 13, marks only 11, Oriya 9, Cyrillic 8, Bengali 6, Malayalam 5, Hangul 4, Armenian 3, Devanagari 3, Georgian 3, Katakana 1 |
| ocr_books | 6,659,172 | 0 | 0.000% | 0 | 0 | 0.000% | 0 (0.000%) |  |
| wikisource_unproofread | 3,002,967 | 0 | 0.000% | 0 | 0 | 0.000% | 0 (0.000%) |  |
| wikisource_unproofread_pictures | 2,834,309 | 0 | 0.000% | 0 | 0 | 0.000% | 0 (0.000%) |  |
| assembly_proceedings | 1,199,459 | 0 | 0.000% | 0 | 0 | 0.000% | 0 (0.000%) |  |
| auchithyam | 1,140,444 | 2,465 | 0.216% | 118 | 2,347 | 0.205% | 8 (0.001%) | other script 8 |
| factly | 973,938 | 13,374 | 1.355% | 630 | 12,744 | 1.291% | 11 (0.001%) | Devanagari 6, Malayalam 2, Cyrillic 1, Kannada 1, Sinhala 1 |
| assembly_debates | 913,706 | 0 | 0.000% | 0 | 0 | 0.000% | 0 (0.000%) |  |
| rxr | 574,519 | 0 | 0.000% | 0 | 0 | 0.000% | 0 (0.000%) |  |
| oldfont_books | 459,189 | 879 | 0.191% | 9 | 870 | 0.189% | 0 (0.000%) |  |
| oldfont_books_ocr | 350,420 | 0 | 0.000% | 0 | 0 | 0.000% | 0 (0.000%) |  |
| ocr_books_drama | 336,772 | 0 | 0.000% | 0 | 0 | 0.000% | 0 (0.000%) |  |
| wikibooks | 244,308 | 443 | 0.181% | 20 | 423 | 0.173% | 18 (0.007%) | marks only 18 |
| ammanudi | 210,237 | 153 | 0.073% | 8 | 145 | 0.069% | 2 (0.001%) | Greek 2 |
| wikiquote | 166,863 | 357 | 0.213% | 10 | 347 | 0.207% | 23 (0.014%) | Kannada 8, Arabic 6, marks only 6, CJK 1, Greek 1, other script 1 |
| sahithivani | 75,307 | 184 | 0.244% | 7 | 177 | 0.234% | 0 (0.000%) |  |
| xm3600 | 50,134 | 0 | 0.000% | 0 | 0 | 0.000% | 0 (0.000%) |  |
| blogs | 39,703 | 275 | 0.688% | 9 | 266 | 0.665% | 0 (0.000%) |  |
| TOTAL | 51,242,325 | 122,243 | 0.238% | 10,012 | 112,231 | 0.218% | 3,840 (0.007%) | Greek 742, Arabic 718, Devanagari 523, CJK 338, Cyrillic 319, Kannada 254, other script 187, Sinhala 164, Tamil 106, Bengali 94, Hebrew 60, Gurmukhi 55, marks only 55, Hangul 36, Gujarati 34, Malayalam 34, Oriya 31, Thai 30, Hiragana 16, Katakana 14, Armenian 13, Tibetan 9, Georgian 8 |

Most frequent Latin words (all are in `corpus_validation/other_script_words.tsv`):

- wikipedia (29,257 distinct): `C` (1390), `I` (1248), `II` (1225), `US` (878), `A` (874), `of` (578), `B` (528), `S` (507), `III` (506), `D` (495), `F` (414), `M` (386), `X` (378), `x` (376), `T` (334), `E` (292), `N` (288), `R` (265), `U` (265), `H` (255), `V` (254), `The` (253), `K` (252), `c` (252), `CE` (250), `O` (250), `IV` (226), `s` (220), `UK` (193), `and` (193), `G` (189), `HPV` (181), `P` (177), `L` (164), `m` (164), `XI` (158), `DNA` (157), `a` (155), `the` (155), `AD` (154)
- wikisource (10,494 distinct): `of` (430), `AD` (356), `A` (345), `D` (233), `C` (171), `I` (171), `B` (140), `II` (130), `and` (118), `M` (116), `i` (113), `S` (112), `the` (105), `SII` (100), `X` (100), `a` (100), `ii` (88), `F` (79), `EI` (78), `s` (77), `The` (76), `III` (75), `P` (73), `x` (73), `Email` (69), `V` (66), `com` (65), `E` (62), `c` (62), `b` (60), `in` (59), `L` (58), `N` (56), `iii` (56), `IV` (55), `O` (51), `Cell` (50), `India` (50), `R` (48), `T` (48)
- auchithyam (1,517 distinct): `AI` (54), `of` (38), `I` (32), `M` (15), `The` (15), `https` (15), `S` (14), `a` (14), `org` (14), `A` (13), `B` (13), `NLP` (12), `Telugu` (12), `D` (11), `Language` (11), `ASR` (10), `NEP` (10), `and` (10), `com` (10), `Foucault` (9), `II` (9), `L` (9), `Michel` (9), `in` (9), `the` (9), `to` (9), `Anthropomorphism` (8), `India` (8), `P` (8), `C` (7), `Criticism` (7), `OJS` (7), `V` (7), `as` (7), `pp` (7), `Eco` (6), `Folk` (6), `Google` (6), `Nationalism` (6), `Nida` (6)
- factly (3,366 distinct): `News` (312), `FACTLY` (296), `AI` (217), `BJP` (198), `X` (193), `Way` (155), `RSS` (154), `TV` (139), `RBI` (135), `The` (134), `WHO` (118), `GST` (111), `FIR` (99), `G` (93), `A` (89), `India` (88), `YSRCP` (88), `ABN` (87), `SC` (84), `of` (79), `Times` (77), `V` (75), `PIB` (74), `Factly` (70), `ANI` (69), `NDA` (69), `CAA` (57), `NDTV` (57), `MLA` (54), `com` (52), `EVM` (51), `ST` (50), `UPA` (50), `BBC` (49), `IUML` (49), `NCRB` (49), `VAT` (49), `BRS` (48), `ECI` (48), `C` (47)
- oldfont_books (620 distinct): `c` (18), `of` (16), `The` (13), `Page` (12), `u` (9), `Ibid` (8), `the` (8), `Captain` (7), `Khan` (7), `e` (6), `page` (6), `History` (5), `India` (5), `in` (5), `salary` (5), `to` (5), `General` (4), `His` (4), `Major` (4), `S` (4), `State` (4), `Sydenham` (4), `Thomus` (4), `was` (4), `watch` (4), `A` (3), `Casamajor` (3), `Col` (3), `Conference` (3), `Coote` (3), `Deccan` (3), `Dr` (3), `Eyre` (3), `Freedom` (3), `G` (3), `Hodson` (3), `Holwell` (3), `Indian` (3), `Mujeeb` (3), `Railway` (3)
- wikibooks (331 distinct): `n` (19), `AI` (15), `D` (6), `HTML` (6), `PDF` (5), `PHP` (5), `A` (4), `G` (4), `GNU` (4), `B` (3), `CD` (3), `ID` (3), `ML` (3), `Open` (3), `Special` (3), `System` (3), `of` (3), `org` (3), `pdf` (3), `Access` (2), `Basic` (2), `C` (2), `Commons` (2), `Copy` (2), `GFDL` (2), `IBM` (2), `IIIT` (2), `INFLIBNET` (2), `IP` (2), `IT` (2), `Image` (2), `Information` (2), `NPOV` (2), `O` (2), `OS` (2), `Plagiarism` (2), `Preface` (2), `T` (2), `Translation` (2), `US` (2)
- ammanudi (138 distinct): `org` (4), `MSOO` (3), `u` (3), `IX` (2), `a` (2), `iconoclast` (2), `know` (2), `no` (2), `of` (2), `power` (2), `te` (2), `A` (1), `AGLP` (1), `ASER` (1), `AUGM` (1), `Additson` (1), `Alphabet` (1), `An` (1), `Annual` (1), `Apparatus` (1), `As` (1), `C` (1), `CLEAR` (1), `Charlotte` (1), `Cognate` (1), `Communication` (1), `Compara` (1), `During` (1), `E` (1), `ENE` (1), `Education` (1), `From` (1), `GRE` (1), `I` (1), `IPA` (1), `IPOL` (1), `IV` (1), `Intellectual` (1), `International` (1), `Joseph` (1)
- wikiquote (267 distinct): `w` (23), `SBI` (9), `BBS` (8), `Intro` (5), `Awards` (4), `of` (4), `p` (4), `Chief` (3), `I` (3), `IAS` (3), `NLD` (3), `S` (3), `TV` (3), `APJ` (2), `Ala` (2), `Arya` (2), `BRS` (2), `Britain` (2), `Bunny` (2), `Commander` (2), `D` (2), `Desamuduru` (2), `Filmfare` (2), `Gangotri` (2), `Ghajini` (2), `Got` (2), `Gurram` (2), `IMF` (2), `KCR` (2), `Patel` (2), `Proverbs` (2), `RBI` (2), `Race` (2), `State` (2), `Talent` (2), `U` (2), `Vaikunthapurramuloo` (2), `all` (2), `in` (2), `probationary` (2)
- sahithivani (147 distinct): `AI` (13), `Ego` (4), `Learning` (3), `A` (2), `ATR` (2), `Artificial` (2), `Automated` (2), `C` (2), `Computational` (2), `D` (2), `Deep` (2), `Digital` (2), `Father` (2), `Intelligence` (2), `Interdisciplinary` (2), `Mothers` (2), `OCR` (2), `Paleography` (2), `Restoration` (2), `Spiritual` (2), `Text` (2), `The` (2), `VI` (2), `AR` (1), `Analysis` (1), `Architecture` (1), `Augmented` (1), `B` (1), `Bangles` (1), `Beschi` (1), `Bitter` (1), `Character` (1), `Coffee` (1), `Collaboration` (1), `Conclusion` (1), `Cotton` (1), `Cry` (1), `Cuneiform` (1), `DARKY` (1), `Dakkali` (1)
- blogs (150 distinct): `apk` (12), `GB` (8), `Mi` (8), `D` (7), `G` (7), `www` (7), `QR` (6), `Xiaomi` (6), `XDA` (5), `e` (5), `mp` (5), `x` (5), `PDF` (4), `http` (4), `Add` (3), `F` (3), `FF` (3), `HTML` (3), `N` (3), `UPI` (3), `USB` (3), `ZTE` (3), `com` (3), `deb` (3), `in` (3), `m` (3), `org` (3), `BT` (2), `Btrfs` (2), `Create` (2), `EXT` (2), `FAT` (2), `File` (2), `IOK` (2), `IT` (2), `MB` (2), `SAA` (2), `Title` (2), `Ubuntu` (2), `XBMC` (2)

Most frequent words of other scripts:

- wikipedia: `α` (Greek, 84), `β` (Greek, 41), `π` (Greek, 41), `γ` (Greek, 29), `парк` (Cyrillic, 21), `º` (other script, 18), `محمد` (Arabic, 14), `μ` (Greek, 13), `रु` (Devanagari, 12), `μm` (Greek, 12), `जिला` (Devanagari, 11), `ω` (Greek, 11), `خان` (Arabic, 10), `натиональний` (Cyrillic, 9), `ॐ` (Devanagari, 8), `Ω` (Greek, 8), `μg` (Greek, 8), `️` (marks only, 8), `насиональний` (Cyrillic, 7), `область` (Cyrillic, 7), `натиональния` (Cyrillic, 6), `θ` (Greek, 6), `المسجد` (Arabic, 5), `شاه` (Arabic, 5), `ваповидник` (Cyrillic, 5)
- wikisource: `θ` (Greek, 46), `π` (Greek, 28), `ழ` (Tamil, 8), `ΟΟΟΟ` (Greek, 6), `ಬುದ್ಧಿ` (Kannada, 6), `હૈં` (Gujarati, 5), `き` (Hiragana, 5), `ඒක` (Sinhala, 5), `ෂධී` (Sinhala, 5), `ಇಟ್ಟಿ` (Kannada, 4), `ಬುದ್ದಿ` (Kannada, 4), `டு` (Tamil, 4), `𝜋` (other script, 4), `Ց` (Armenian, 3), `δ` (Greek, 3), `ಬಜ್ಜಿ` (Kannada, 3), `ಮಿಟ್ಟ` (Kannada, 3), `ඒජා` (Sinhala, 3), `ෂ` (Sinhala, 3), `ෂධි` (Sinhala, 3), `ෂීඨ` (Sinhala, 3), `மூ` (Tamil, 3), `ੇ` (marks only, 3), `গু` (Bengali, 2), `Ο` (Greek, 2)
- auchithyam: `ʼ` (other script, 8)
- factly: `राम` (Devanagari, 3), `Велесстрой` (Cyrillic, 1), `प्रेम` (Devanagari, 1), `मंदिर` (Devanagari, 1), `स्वयंसेवक` (Devanagari, 1), `ತರಳಬಳು` (Kannada, 1), `ഒരിത്തിരി` (Malayalam, 1), `കനല്` (Malayalam, 1), `සංගමය` (Sinhala, 1)
- wikibooks: `️` (marks only, 18)
- ammanudi: `π` (Greek, 2)
- wikiquote: `️` (marks only, 6), `ಅನುಷ್ಕ` (Kannada, 3), `ಶೆಟ್ಟಿ` (Kannada, 3), `بينظير` (Arabic, 1), `صرف` (Arabic, 1), `قلم` (Arabic, 1), `ملاله` (Arabic, 1), `يوسفزئي` (Arabic, 1), `ڀُٽو` (Arabic, 1), `孔夫子` (CJK, 1), `Εὐκλείδης` (Greek, 1), `ಮೂರ್ತಿ` (Kannada, 1), `ಸುಧಾ` (Kannada, 1), `ˈkɑːmələ` (other script, 1)

Common Telugu words (ఈ, ఆ, ఒక, అని, కూడా, ...: `TELUGU_WORDS` in this script) as a share of the Telugu words. Telugu joins its postpositions to the word, so the share is low even in running prose; what matters is a document far below its source. Flagged: under 4% and under 2%.

| Source | Share in the source | Documents under 4% | Words in them | Documents under 2% | Words in them | Lowest documents of 200 words or more (share; words) |
|---|---|---|---|---|---|---|
| wikipedia | 9.943% | 6,711 | 1,274,630 (6.332%) | 2,474 | 483,824 (2.404%) | 106910 (0.0%; 243 w), 113956 (0.0%; 465 w), 123998 (0.0%; 339 w), 130064 (0.0%; 200 w), 134418 (0.0%; 343 w), 152949 (0.0%; 333 w) |
| wikisource | 6.320% | 333 | 3,635,918 (30.603%) | 107 | 977,633 (8.229%) | ws_00487 (0.0%; 211 w), ws_00760 (0.0%; 305 w), ws_00923 (0.0%; 836 w), ws_00962 (0.0%; 666 w), ws_01016 (0.0%; 679 w), ws_00961 (0.2%; 1,721 w) |
| ocr_books | 5.392% | 361 | 2,691,332 (40.415%) | 113 | 391,957 (5.886%) | in.ernet.dli.2015.333005 (0.0%; 209 w), in.ernet.dli.2015.370862 (0.0%; 413 w), in.ernet.dli.2015.371176 (0.0%; 297 w), in.ernet.dli.2015.372846 (0.0%; 316 w), in.ernet.dli.2015.372988 (0.0%; 578 w), in.ernet.dli.2015.373082 (0.0%; 370 w) |
| wikisource_unproofread | 3.775% | 226 | 2,055,872 (68.461%) | 114 | 415,299 (13.830%) | wsun_0070361_Sumati_Shatakamu (0.0%; 385 w), wsun_0016903_RameshwaraMahatyamu (0.1%; 742 w), wsun_0184303 (0.3%; 3,153 w), wsun_0196465_by (0.5%; 1,578 w), wsun_0087437_Adhyatma_Ramayana_Keertanalu (0.6%; 3,328 w), wsun_0068732_Aandhra_vaang_maya_suuchika (0.7%; 19,876 w) |
| wikisource_unproofread_pictures | 5.739% | 224 | 1,243,268 (43.865%) | 122 | 389,257 (13.734%) | sets_4_wsun_0161734_Andhra_Sahityamlo_biruda_naamamulu (0.1%; 1,645 w), sets_1_2_wsun_0155365 (0.1%; 748 w), sets_8_wsun_0085942_Desinguraju_Katha_Ravuru_Venkatasubbayya (0.2%; 1,340 w), sets_1_2_wsun_0220516 (0.3%; 5,085 w), sets_5_wsun_0061521_Andhradathumala025862mbp (0.5%; 2,477 w), sets_7_wsun_0188377 (0.5%; 613 w) |
| assembly_proceedings | 12.119% | 0 | 0 (0.000%) | 0 | 0 (0.000%) | aplegislature.assembly.A.000085_20.02.1960 (4.9%; 2,792 w), aplegislature.assembly.A.000054_26.02.1958 (5.0%; 2,145 w), aplegislature.assembly.A.000063_20.02.1959 (5.9%; 879 w), aplegislature.assembly.A.000131_21.02.1964 (6.2%; 1,685 w), aplegislature.assembly.A.000112.22.06.1962 (7.8%; 4,343 w), aplegislature.assembly.A.000078_15.12.1959 (7.8%; 510 w) |
| auchithyam | 10.238% | 2 | 2,060 (0.181%) | 0 | 0 (0.000%) | aug_2024_august24_12 (3.4%; 1,050 w), vol3_issue4_april2022_drjmrkadkaruna (3.9%; 1,010 w), oct_2023_october23_02 (4.3%; 2,723 w), vol1_issue3_dec2020_drjmarkad (4.4%; 990 w), vol3_issue6_june2022_june22_01 (4.9%; 1,864 w), vol1_issue3_dec2020_druvsssastry (4.9%; 567 w) |
| factly | 13.639% | 3 | 710 (0.073%) | 0 | 0 (0.000%) | 44248 (3.9%; 306 w), 61894 (4.0%; 326 w), 39193 (4.2%; 287 w), 39350 (4.4%; 228 w), 64147 (4.6%; 438 w), 39820 (4.9%; 265 w) |
| assembly_debates | 12.785% | 0 | 0 (0.000%) | 0 | 0 (0.000%) | in.ernet.dli.2015.442858 (6.3%; 2,445 w), in.ernet.dli.2015.442805 (7.8%; 860 w), in.ernet.dli.2015.442804 (8.0%; 5,315 w), in.ernet.dli.2015.442868 (8.8%; 1,058 w), in.ernet.dli.2015.442976 (9.3%; 313 w), in.ernet.dli.2015.442563 (9.5%; 3,468 w) |
| rxr | 20.180% | 0 | 0 (0.000%) | 0 | 0 (0.000%) | rxr_train (20.0%; 360,130 w), rxr_test_standard (20.2%; 69,418 w), rxr_test_challenge (20.3%; 73,479 w), rxr_val_seen (20.7%; 30,277 w), rxr_val_unseen (21.0%; 41,215 w) |
| oldfont_books | 8.454% | 0 | 0 (0.000%) | 0 | 0 (0.000%) | tslc_3ac9febb (5.2%; 19,523 w), tslc_bb20e6e0 (5.3%; 9,531 w), tslc_45ded9e1 (6.0%; 11,240 w), tslc_c741736e (6.7%; 13,252 w), tslc_35a4f1e1 (6.7%; 23,923 w), tslc_3e6fbf57 (7.1%; 74,877 w) |
| oldfont_books_ocr | 10.712% | 0 | 0 (0.000%) | 0 | 0 (0.000%) | tslc_b3ab71c4 (5.2%; 9,032 w), auth_4109ff57 (5.4%; 4,477 w), tslc_da7dd40d (8.3%; 44,311 w), auth_1b47b1f5 (9.1%; 1,435 w), tslc_0f49e401 (9.2%; 65,889 w), tslc_dd2ca877 (9.4%; 69,357 w) |
| ocr_books_drama | 5.141% | 38 | 95,430 (28.337%) | 11 | 4,732 (1.405%) | in.ernet.dli.2015.332227 (0.1%; 730 w), in.ernet.dli.2015.333164 (1.2%; 337 w), in.ernet.dli.2015.333205 (1.3%; 1,631 w), andhranatakamila00ramasher (1.4%; 907 w), dli.ministry.30740 (1.7%; 543 w), in.ernet.dli.2015.372918 (1.7%; 288 w) |
| wikibooks | 10.465% | 43 | 20,799 (8.513%) | 21 | 3,399 (1.391%) | 3255 (1.5%; 728 w), 1830 (1.8%; 219 w), 3257 (1.9%; 1,037 w), 3259 (2.2%; 981 w), 1413 (2.4%; 582 w), 3261 (2.4%; 665 w) |
| ammanudi | 11.264% | 0 | 0 (0.000%) | 0 | 0 (0.000%) | 2019_vol-5_issue-04 (4.2%; 1,227 w), 2019_vol-5_issue-05 (9.7%; 18,992 w), 2019_vol-5_issue-01 (10.0%; 17,151 w), 2019_vol-5_issue-02 (10.7%; 16,290 w), 2019_vol-5_issue-11 (10.9%; 16,662 w), 2018_vol-4_issue-06 (11.1%; 17,661 w) |
| wikiquote | 14.360% | 60 | 5,551 (3.327%) | 15 | 1,274 (0.764%) | 4606 (1.4%; 509 w), 1840 (2.4%; 212 w), 3998 (2.7%; 486 w), 1863 (3.2%; 217 w), 5427 (3.3%; 276 w), 1848 (3.8%; 237 w) |
| sahithivani | 10.688% | 0 | 0 (0.000%) | 0 | 0 (0.000%) | 2025 (6.1%; 472 w), 2974 (6.4%; 1,569 w), 3664 (6.6%; 1,645 w), 2934 (6.7%; 609 w), 1850 (6.9%; 911 w), 3688 (7.6%; 1,529 w) |
| xm3600 | 17.248% | 0 | 0 (0.000%) | 0 | 0 (0.000%) | captions (17.2%; 50,134 w) |
| blogs | 12.871% | 4 | 173 (0.436%) | 4 | 173 (0.436%) | spveerapaneni_7065450076839804733 (8.0%; 213 w), spveerapaneni_2020024342634817541 (8.0%; 212 w), spveerapaneni_270790591492816577 (8.4%; 215 w), spveerapaneni_3959426121005411009 (9.2%; 251 w), spveerapaneni_8723170404580327376 (9.4%; 245 w), spveerapaneni_5061707446017413948 (9.4%; 255 w) |

All documents under 4%: `corpus_validation/low_function_word_documents.tsv`.

## Checks on words, lines and leftover markup (b, c, d)

Per check and source: occurrences / documents / words affected (share of the source's words).

| Check | Total occurrences | Total words affected | wikipedia | wikisource | ocr_books | wikisource_unproofread | wikisource_unproofread_pictures | assembly_proceedings | auchithyam | factly | assembly_debates | rxr | oldfont_books | oldfont_books_ocr | ocr_books_drama | wikibooks | ammanudi | wikiquote | sahithivani | xm3600 | blogs |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| wiki link brackets [[ ]] | 0 | 0 (0.000%) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| wiki template braces {{ }} | 0 | 0 (0.000%) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| wiki bold or italic quotes '' | 249 | 6,683 (0.013%) | 0 | 0 | 12 / 10 / 257 (0.004%) | 5 / 3 / 108 (0.004%) | 5 / 4 / 57 (0.002%) | 0 | 223 / 19 / 6,071 (0.532%) | 0 | 0 | 0 | 2 / 1 / 133 (0.029%) | 0 | 0 | 0 | 2 / 1 / 57 (0.027%) | 0 | 0 | 0 | 0 |
| pipe character | | 38,025 | 355,323 (0.693%) | 5,053 / 676 / 47,010 (0.234%) | 14,895 / 323 / 168,236 (1.416%) | 7,305 / 321 / 48,373 (0.726%) | 4,524 / 154 / 42,442 (1.413%) | 4,954 / 162 / 37,452 (1.321%) | 18 / 13 / 592 (0.049%) | 561 / 38 / 2,542 (0.223%) | 19 / 10 / 689 (0.071%) | 74 / 32 / 1,682 (0.184%) | 0 | 4 / 1 / 37 (0.008%) | 100 / 4 / 2,229 (0.636%) | 388 / 47 / 2,198 (0.653%) | 7 / 3 / 352 (0.144%) | 0 | 31 / 11 / 421 (0.252%) | 92 / 9 / 1,068 (1.418%) | 0 | 0 |
| <ref or other HTML tag | 0 | 0 (0.000%) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| HTML entity (&nbsp; &amp; &#160;) | 1 | 98 (0.000%) | 1 / 1 / 98 (0.000%) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| URL (http, www) | 39 | 3,023 (0.006%) | 0 | 0 | 0 | 0 | 0 | 0 | 18 / 11 / 1,635 (0.143%) | 9 / 8 / 655 (0.067%) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 12 / 8 / 733 (1.846%) |
| e-mail address | 60 | 5,390 (0.011%) | 4 / 3 / 759 (0.004%) | 56 / 1 / 4,631 (0.039%) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| DOI | 15 | 333 (0.001%) | 15 / 4 / 333 (0.002%) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| ISBN or ISSN | 166 | 3,729 (0.007%) | 163 / 72 / 3,467 (0.017%) | 0 | 0 | 0 | 0 | 0 | 3 / 1 / 262 (0.023%) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| reference number in brackets [12] | 2,108 | 67,231 (0.131%) | 1,395 / 497 / 51,408 (0.255%) | 216 / 12 / 4,213 (0.035%) | 31 / 13 / 338 (0.005%) | 155 / 10 / 1,309 (0.044%) | 13 / 6 / 101 (0.004%) | 0 | 284 / 13 / 9,372 (0.822%) | 0 | 0 | 0 | 0 | 0 | 2 / 2 / 59 (0.018%) | 1 / 1 / 3 (0.001%) | 0 | 11 / 9 / 428 (0.256%) | 0 | 0 | 0 |
| paragraph that is only a number (page number) | 154 | 154 (0.000%) | 1 / 1 / 1 (0.000%) | 4 / 4 / 4 (0.000%) | 33 / 10 / 33 (0.000%) | 108 / 15 / 108 (0.004%) | 8 / 3 / 8 (0.000%) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| digits glued to the end of a Telugu word (footnote number) | 7,011 | 294,272 (0.574%) | 4,930 / 2,199 / 195,812 (0.973%) | 998 / 189 / 65,076 (0.548%) | 129 / 70 / 2,487 (0.037%) | 149 / 39 / 2,933 (0.098%) | 206 / 93 / 4,280 (0.151%) | 18 / 17 / 521 (0.043%) | 270 / 92 / 11,907 (1.044%) | 99 / 63 / 3,889 (0.399%) | 21 / 20 / 710 (0.078%) | 0 | 40 / 9 / 2,226 (0.485%) | 35 / 4 / 983 (0.281%) | 5 / 5 / 46 (0.014%) | 65 / 19 / 927 (0.379%) | 11 / 7 / 897 (0.427%) | 4 / 4 / 120 (0.072%) | 13 / 4 / 891 (1.183%) | 0 | 18 / 9 / 567 (1.428%) |
| digits after closing punctuation (footnote number) | 4,872 | 204,776 (0.400%) | 1,987 / 1,303 / 102,986 (0.512%) | 1,217 / 150 / 49,993 (0.421%) | 299 / 96 / 4,223 (0.063%) | 227 / 61 / 3,837 (0.128%) | 252 / 86 / 5,994 (0.211%) | 14 / 12 / 584 (0.049%) | 624 / 125 / 27,576 (2.418%) | 130 / 59 / 5,775 (0.593%) | 5 / 5 / 161 (0.018%) | 0 | 16 / 9 / 773 (0.168%) | 70 / 3 / 1,650 (0.471%) | 2 / 2 / 12 (0.004%) | 5 / 5 / 87 (0.036%) | 8 / 6 / 633 (0.301%) | 8 / 6 / 226 (0.135%) | 7 / 2 / 207 (0.275%) | 0 | 1 / 1 / 59 (0.149%) |
| hyphen and space inside a word (line-break hyphenation) | 36,770 | 874,487 (1.707%) | 4,505 / 2,299 / 201,242 (1.000%) | 4,869 / 339 / 252,483 (2.125%) | 13,787 / 446 / 181,170 (2.721%) | 4,443 / 164 / 56,348 (1.876%) | 4,131 / 202 / 63,759 (2.250%) | 717 / 230 / 24,169 (2.015%) | 751 / 265 / 32,136 (2.818%) | 157 / 89 / 6,974 (0.716%) | 220 / 110 / 8,278 (0.906%) | 0 | 26 / 3 / 1,451 (0.316%) | 166 / 10 / 9,103 (2.598%) | 2,836 / 66 / 28,511 (8.466%) | 32 / 15 / 4,137 (1.693%) | 44 / 11 / 2,320 (1.104%) | 21 / 17 / 492 (0.295%) | 63 / 14 / 1,769 (2.349%) | 0 | 2 / 1 / 145 (0.365%) |
| letters spaced out (భా ర త దే శం) | 1,805 | 31,755 (0.062%) | 107 / 55 / 1,893 (0.009%) | 225 / 50 / 4,164 (0.035%) | 804 / 190 / 13,785 (0.207%) | 243 / 91 / 4,906 (0.163%) | 242 / 83 / 4,377 (0.154%) | 6 / 6 / 193 (0.016%) | 3 / 2 / 54 (0.005%) | 0 | 12 / 10 / 350 (0.038%) | 0 | 0 | 16 / 1 / 314 (0.090%) | 122 / 23 / 1,270 (0.377%) | 25 / 8 / 449 (0.184%) | 0 | 0 | 0 | 0 | 0 |
| same letter 4 or more times in a row | 193 | 3,178 (0.006%) | 35 / 22 / 1,384 (0.007%) | 84 / 16 / 1,217 (0.010%) | 15 / 12 / 142 (0.002%) | 16 / 8 / 93 (0.003%) | 8 / 2 / 28 (0.001%) | 0 | 3 / 2 / 10 (0.001%) | 0 | 0 | 0 | 0 | 24 / 1 / 290 (0.083%) | 0 | 8 / 1 / 14 (0.006%) | 0 | 0 | 0 | 0 | 0 |
| same punctuation mark 6 or more times in a row | 8,471 | 234,530 (0.458%) | 787 / 266 / 41,408 (0.206%) | 4,297 / 296 / 135,103 (1.137%) | 1,040 / 162 / 17,213 (0.258%) | 1,139 / 57 / 21,287 (0.709%) | 291 / 67 / 4,531 (0.160%) | 48 / 38 / 918 (0.077%) | 187 / 48 / 2,643 (0.232%) | 0 | 31 / 25 / 579 (0.063%) | 0 | 118 / 10 / 2,873 (0.626%) | 181 / 1 / 1,166 (0.333%) | 40 / 10 / 506 (0.150%) | 96 / 30 / 4,126 (1.689%) | 4 / 4 / 148 (0.070%) | 211 / 32 / 1,925 (1.154%) | 0 | 0 | 1 / 1 / 104 (0.262%) |
| Telugu word over 30 characters | 15,286 | 366,947 (0.716%) | 160 / 88 / 7,388 (0.037%) | 5,596 / 390 / 250,993 (2.113%) | 4,430 / 438 / 58,749 (0.882%) | 2,085 / 169 / 23,062 (0.768%) | 2,077 / 184 / 19,832 (0.700%) | 8 / 7 / 269 (0.022%) | 70 / 34 / 1,446 (0.127%) | 0 | 32 / 23 / 1,152 (0.126%) | 0 | 4 / 1 / 25 (0.005%) | 143 / 2 / 832 (0.237%) | 165 / 48 / 1,581 (0.469%) | 514 / 62 / 1,583 (0.648%) | 0 | 1 / 1 / 16 (0.010%) | 1 / 1 / 19 (0.025%) | 0 | 0 |
| unbroken string over 45 characters | 2,397 | 73,579 (0.144%) | 207 / 134 / 13,841 (0.069%) | 1,018 / 173 / 44,879 (0.378%) | 371 / 138 / 4,807 (0.072%) | 202 / 65 / 2,459 (0.082%) | 184 / 67 / 1,527 (0.054%) | 0 | 10 / 10 / 551 (0.048%) | 1 / 1 / 74 (0.008%) | 3 / 3 / 196 (0.021%) | 0 | 7 / 5 / 272 (0.059%) | 336 / 2 / 4,224 (1.205%) | 24 / 15 / 228 (0.068%) | 30 / 14 / 234 (0.096%) | 0 | 0 | 3 / 2 / 173 (0.230%) | 0 | 1 / 1 / 114 (0.287%) |
| paragraph starts with a closing mark (, . ; : ) । cut fragment) | 4,554 | 47,239 (0.092%) | 946 / 399 / 14,530 (0.072%) | 2,389 / 164 / 17,447 (0.147%) | 513 / 238 / 6,231 (0.094%) | 234 / 104 / 2,440 (0.081%) | 242 / 109 / 2,339 (0.083%) | 12 / 12 / 247 (0.021%) | 43 / 20 / 664 (0.058%) | 10 / 10 / 291 (0.030%) | 6 / 6 / 124 (0.014%) | 0 | 100 / 6 / 1,738 (0.378%) | 9 / 6 / 527 (0.150%) | 25 / 18 / 233 (0.069%) | 5 / 4 / 125 (0.051%) | 4 / 4 / 56 (0.027%) | 15 / 7 / 244 (0.146%) | 1 / 1 / 3 (0.004%) | 0 | 0 |
| unbalanced or empty brackets ( ) [ ] () | 1,556 | 40,442 (0.079%) | 1,480 / 518 / 38,277 (0.190%) | 21 / 13 / 767 (0.006%) | 9 / 7 / 101 (0.002%) | 23 / 12 / 528 (0.018%) | 12 / 9 / 274 (0.010%) | 2 / 2 / 26 (0.002%) | 0 | 0 | 0 | 0 | 0 | 3 / 2 / 200 (0.057%) | 1 / 1 / 2 (0.001%) | 1 / 1 / 12 (0.005%) | 4 / 1 / 255 (0.121%) | 0 | 0 | 0 | 0 |
| joiner (ZWJ, ZWNJ) not between a virama and a consonant | 169 | 527 (0.001%) | 169 / 144 / 527 (0.003%) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| old letter ఱ ఴ ౘ ౙ ౚ or half nasal ఁ (older spelling; information) | 1,952,047 | 11,904,510 (23.232%) | 6,779 / 1,205 / 109,933 (0.546%) | 843,454 / 700 / 5,651,593 (47.568%) | 500,126 / 658 / 3,080,311 (46.257%) | 349,730 / 285 / 1,686,149 (56.149%) | 210,336 / 342 / 1,041,415 (36.743%) | 491 / 153 / 9,259 (0.772%) | 3,186 / 188 / 35,344 (3.099%) | 0 | 612 / 140 / 12,749 (1.395%) | 6 / 2 / 388 (0.068%) | 55 / 8 / 2,101 (0.458%) | 344 / 5 / 10,492 (2.994%) | 32,671 / 74 / 154,484 (45.872%) | 3,801 / 30 / 53,452 (21.879%) | 82 / 10 / 2,566 (1.221%) | 117 / 26 / 1,102 (0.660%) | 255 / 13 / 3,038 (4.034%) | 2 / 1 / 50,134 (100.000%) | 0 |
| line of 30 or more characters with no space | 4,656 | 49,635 (0.097%) | 141 / 67 / 1,242 (0.006%) | 1,773 / 201 / 39,118 (0.329%) | 858 / 195 / 2,930 (0.044%) | 397 / 90 / 1,221 (0.041%) | 439 / 98 / 874 (0.031%) | 0 | 17 / 13 / 18 (0.002%) | 0 | 0 | 0 | 7 / 3 / 179 (0.039%) | 515 / 1 / 3,067 (0.875%) | 71 / 21 / 286 (0.085%) | 438 / 56 / 700 (0.287%) | 0 | 0 | 0 | 0 | 0 |
| Telugu and Latin letters in one word | 5,895 | 383,264 (0.748%) | 3,046 / 1,929 / 183,631 (0.912%) | 1,788 / 195 / 151,931 (1.279%) | 0 | 0 | 0 | 0 | 276 / 73 / 13,461 (1.180%) | 712 / 322 / 26,737 (2.745%) | 0 | 8 / 3 / 522 (0.091%) | 5 / 4 / 358 (0.078%) | 0 | 0 | 25 / 10 / 3,922 (1.605%) | 2 / 2 / 183 (0.087%) | 15 / 12 / 1,348 (0.808%) | 15 / 5 / 899 (1.194%) | 0 | 3 / 3 / 272 (0.685%) |
| Telugu and another Indic script in one word | 781 | 31,747 (0.062%) | 415 / 226 / 19,674 (0.098%) | 359 / 24 / 11,679 (0.098%) | 0 | 0 | 0 | 0 | 2 / 2 / 139 (0.012%) | 0 | 0 | 0 | 0 | 0 | 0 | 1 / 1 / 9 (0.004%) | 0 | 4 / 4 / 246 (0.147%) | 0 | 0 | 0 |
| Telugu and another script or stray mark in one word | 677 | 32,053 (0.063%) | 232 / 123 / 12,432 (0.062%) | 274 / 39 / 14,842 (0.125%) | 0 | 0 | 0 | 0 | 165 / 6 / 4,388 (0.385%) | 0 | 0 | 0 | 0 | 0 | 0 | 1 / 1 / 39 (0.016%) | 0 | 5 / 5 / 352 (0.211%) | 0 | 0 | 0 |
| word in Latin letters | 122,243 | 3,407,058 (6.649%) | 82,134 / 14,717 / 2,278,412 (11.319%) | 21,979 / 409 / 689,024 (5.799%) | 0 | 0 | 0 | 0 | 2,465 / 218 / 65,907 (5.779%) | 13,374 / 2,463 / 314,699 (32.312%) | 0 | 0 | 879 / 15 / 20,357 (4.433%) | 0 | 0 | 443 / 63 / 14,158 (5.795%) | 153 / 11 / 4,359 (2.073%) | 357 / 140 / 9,019 (5.405%) | 184 / 13 / 3,777 (5.015%) | 0 | 275 / 78 / 7,346 (18.502%) |
| word in another script (not Telugu, not Latin) | 3,840 | 179,441 (0.350%) | 3,140 / 1,412 / 115,571 (0.574%) | 638 / 69 / 61,195 (0.515%) | 0 | 0 | 0 | 0 | 8 / 4 / 666 (0.058%) | 11 / 7 / 476 (0.049%) | 0 | 0 | 0 | 0 | 0 | 18 / 3 / 489 (0.200%) | 2 / 1 / 79 (0.038%) | 23 / 12 / 965 (0.578%) | 0 | 0 | 0 |
| paragraph with under 90% of its words in Telugu script (condition 11) | 27 | 215 (0.000%) | 8 / 3 / 97 (0.000%) | 2 / 2 / 17 (0.000%) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 15 / 2 / 86 (0.035%) | 0 | 2 / 2 / 15 (0.009%) | 0 | 0 | 0 |
| paragraph of 30 or more words with no common Telugu word (other language, Sanskrit verse, list) | 32,645 | 1,477,920 (2.884%) | 4,266 / 3,429 / 180,914 (0.899%) | 12,988 / 588 / 691,736 (5.822%) | 7,703 / 520 / 300,750 (4.516%) | 3,670 / 216 / 146,254 (4.870%) | 2,660 / 263 / 103,297 (3.645%) | 211 / 125 / 7,512 (0.626%) | 184 / 138 / 7,787 (0.683%) | 32 / 32 / 1,239 (0.127%) | 97 / 71 / 3,407 (0.373%) | 3 / 2 / 187 (0.033%) | 407 / 18 / 17,707 (3.856%) | 99 / 9 / 4,001 (1.142%) | 173 / 43 / 6,636 (1.970%) | 61 / 21 / 2,936 (1.202%) | 49 / 13 / 2,005 (0.954%) | 27 / 27 / 1,006 (0.603%) | 14 / 10 / 509 (0.676%) | 0 | 1 / 1 / 37 (0.093%) |
| word with a letter sequence Telugu does not allow (broken conversion, OCR) | 4,439 | 260,310 (0.508%) | 1,266 / 789 / 82,406 (0.409%) | 2,642 / 284 / 155,968 (1.313%) | 0 | 0 | 0 | 0 | 179 / 43 / 6,796 (0.596%) | 3 / 3 / 197 (0.020%) | 0 | 4 / 3 / 387 (0.067%) | 263 / 14 / 7,127 (1.552%) | 0 | 0 | 28 / 21 / 4,735 (1.938%) | 40 / 9 / 1,804 (0.858%) | 12 / 8 / 390 (0.234%) | 2 / 2 / 500 (0.664%) | 0 | 0 |
| document not in Unicode NFC | 0 | 0 (0.000%) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| glued words (word-list test) | 1,906,238 | 28,037,367 (54.715%) | 201,430 / 33,732 / 7,088,880 (35.216%) | 697,687 / 809 / 9,763,021 (82.174%) | 460,714 / 696 / 4,494,189 (67.489%) | 203,409 / 317 / 1,716,733 (57.168%) | 172,866 / 378 / 1,717,609 (60.601%) | 37,345 / 327 / 700,018 (58.361%) | 28,600 / 576 / 726,970 (63.744%) | 2,779 / 1,604 / 124,569 (12.790%) | 39,763 / 218 / 632,470 (69.220%) | 890 / 5 / 51,348 (8.938%) | 12,173 / 19 / 260,038 (56.630%) | 7,498 / 18 / 183,056 (52.239%) | 24,869 / 81 / 175,971 (52.252%) | 6,783 / 260 / 120,138 (49.175%) | 4,952 / 14 / 137,544 (65.423%) | 2,346 / 732 / 40,007 (23.976%) | 1,544 / 52 / 38,264 (50.811%) | 151 / 1 / 50,134 (100.000%) | 439 / 174 / 16,408 (41.327%) |
| hyphen and space inside a word, and the joined form is a known word (word-list test) | 101 | 7,274 (0.014%) | 4 / 4 / 392 (0.002%) | 87 / 14 / 6,435 (0.054%) | 2 / 2 / 16 (0.000%) | 2 / 1 / 40 (0.001%) | 1 / 1 / 5 (0.000%) | 1 / 1 / 53 (0.004%) | 2 / 2 / 302 (0.026%) | 0 | 0 | 0 | 0 | 0 | 2 / 2 / 31 (0.009%) | 0 | 0 | 0 | 0 | 0 | 0 |
| short paragraph repeated 3 or more times in one document (running head, refrain) | 8,683 | 25,181 (0.049%) | 1,540 / 141 / 4,578 (0.023%) | 3,330 / 169 / 8,350 (0.070%) | 1,103 / 119 / 3,186 (0.048%) | 952 / 48 / 3,535 (0.118%) | 884 / 54 / 2,521 (0.089%) | 191 / 11 / 646 (0.054%) | 124 / 17 / 473 (0.041%) | 3 / 1 / 9 (0.001%) | 42 / 3 / 240 (0.026%) | 0 | 9 / 3 / 36 (0.008%) | 328 / 5 / 1,095 (0.312%) | 116 / 22 / 340 (0.101%) | 42 / 8 / 103 (0.042%) | 0 | 19 / 4 / 69 (0.041%) | 0 | 0 | 0 |

Examples (first three in file order) and the documents with most occurrences (count; words of the document):

**wiki bold or italic quotes ''**

- ocr_books: in.ernet.dli.2015.333288: `ు దెమ్మనుమంతఁదీరెడున్. 'ఉద్యోగ''`; in.ernet.dli.2015.333288: `వులునుగొగ్గిపం డులునుగలిగి... ''నైషధము' లక్ష-క అక్షతలక్షతములనన`; in.ernet.dli.2015.371079: `్నుఁ బట్టుకొని యీడ్చుకొనిపోయి ''నగలనిమి త్తమయి మీముద్దులపట్టిప`. Most: in.ernet.dli.2015.333288 (2; 2,471 w), in.ernet.dli.2015.388247 (2; 27,323 w), in.ernet.dli.2015.371079 (1; 32,286 w), in.ernet.dli.2015.372017 (1; 7,325 w), in.ernet.dli.2015.373508 (1; 45,094 w)
- wikisource_unproofread: wsun_0171760_Viakarana_Parijathamu: `శాసనములో '' అనురీతిని జంద్రవంకను బోలి యున`; wsun_0171760_Viakarana_Parijathamu: `్రాయబడియున్నది. ఈ శాసనమునఁ గల '' అను నాకారమే నేఁటి`; wsun_0171760_Viakarana_Parijathamu: `''అనునది తర్వాతికాలమునందును లిఖి`. Most: wsun_0171760_Viakarana_Parijathamu (3; 36,569 w), wsun_0172160 (1; 50,605 w), wsun_0201914_by (1; 6,621 w)
- wikisource_unproofread_pictures: sets_1_2_wsun_0150150: `నిష్పత్తి '' ప్రవేశ్యత అని పిలువబడును. ఈ ప`; sets_3_wsun_0134487: `'' ప్రతి గద్యయిట్లున్నది.`; sets_7_wsun_0016718_BashaChaaritrakaVyasavali: `ుర్వార వీర్యబలయుతులగుటన్" / 44. ''బాఁకు' - ఇందులకు కవిత్రయ ప్రయో`. Most: sets_7_wsun_0016718_BashaChaaritrakaVyasavali (2; 16,553 w), sets_1_2_wsun_0150150 (1; 3,109 w), sets_3_wsun_0134487 (1; 3,193 w), sets_8_wsun_0035523 (1; 12,435 w)
- auchithyam: dec_2023_december23_01: `''ఒక ప్రమాణం ఆలంకారికుల చేత ఏర్ప`; dec_2023_december23_03: `టలకింత ధైర్యాన్ని వడిచిపట్టాలి'' (గాజు రెక్కల తూనీగ పుట. 43)`; dec_2023_december23_11: `సమస్త సాంస్కృతిక ఆధిపత్యాల మీద'' ప్రజలకు లభించిన 'ఒక సరికొత్త `. Most: jan_2026_january26_05 (77; 2,774 w), vol3_issue1_jan2022_bmohannaik (54; 4,700 w), vol2_issue2_july2021_drvsimmanna (30; 2,684 w), vol1_issue3_dec2020_drpsrinivas (14; 1,619 w), dec_2023_december23_11 (12; 2,122 w)
- oldfont_books: auth_8608dee8: `ంచిన చరిత్రకారులు ఆ వ్యవస్థను '' state with in the state '' గా`. Most: auth_8608dee8 (2; 57,836 w)
- ammanudi: 2019_vol-5_issue-02: `్ ని ఇష్టపడి తెలుగు అబ్బాయిలు ''uncon- ditional sincere'' గా ప`. Most: 2019_vol-5_issue-02 (2; 16,290 w)

**pipe character |**

- wikipedia: 808: `1966లోనే డా\|\| గాలి బాలసుందరరావు 'వైటమినులు`; 848: `్ఱాప్రెగ్గడయు, తెనిగించిరి. చూ\|\| తిక్కన.), ఈయన ఆంధ్రశబ్దచింతా`; 848: `్చిరాయ దధతో వక్షోముఖాంగేషు యే \|`. Most: 4337 (332; 1,354 w), 123998 (131; 339 w), 34871 (114; 5,835 w), 98543 (109; 1,275 w), 152949 (108; 333 w)
- wikisource: ws_00001: `్రమార్కుఁడనియు, ఈ యుద్ధము క్రీ\|\| శ 544 సం\|\|రములో జరిగియుండుటచ`; ws_00002: `ఖర సం\|\| వైశాఖ శు ౧ విశాఖపట్టణము.`; ws_00004: `విజయ సం\|\| కార్తీక బ\|\| అష్టమి శుక్రవాసర`. Most: ws_00551 (1532; 18,797 w), ws_00374 (1099; 6,523 w), ws_00248 (1031; 35,214 w), ws_01083 (771; 2,320 w), ws_00074 (660; 7,978 w)
- ocr_books: dli.language.2039: `శీలనశేషము ముగించితిని. 1914 సం\| నాఁడు వ్రాసిన యా నోటుబుక్కులు`; dli.language.2039: `ఠములగుర్తిస్తూ ఉండిరి. 1932 సం\|\| ఎండకాలపు సెలవులలో నేను వర్లా`; dli.language.2039: `లాలలితోత్సవ నిరతిశ \| యాలంకృత భాగ్య నుస్థిరాయుర్భాగ`. Most: in.ernet.dli.2015.370957 (531; 9,933 w), in.ernet.dli.2015.372582 (449; 8,520 w), in.ernet.dli.2015.497660 (318; 7,198 w), in.ernet.dli.2015.394874 (277; 4,986 w), in.ernet.dli.2015.390569 (241; 4,278 w)
- wikisource_unproofread: wsun_0000000: `కుటుంబమున బస ఏర్పఱుపవలయునని డా\|\| మెహతాగారును, దలపతరాం శుక్లాగ`; wsun_0011058_Sri_Mahabagavathamu_Vol_1: `రుని యాజ్ఞచే చాళుక్య విక్రమ సం\|\| ౪౭ కు సరియైన క్రీ. శ. 1124 ల`; wsun_0011760_Ganavidyavinodini: `విధుమం\| డ ల - రే ॥`. Most: wsun_0172160 (596; 50,605 w), wsun_0172535 (402; 19,212 w), wsun_0144417 (366; 12,517 w), wsun_0172159 (282; 49,460 w), wsun_0087437_Adhyatma_Ramayana_Keertanalu (272; 3,328 w)
- wikisource_unproofread_pictures: sets_1_2_wsun_0034718_Satya_harishchandriiyamu: `శ్వా-ఛీ ! పాపిష్ఠా! వసిష్ఠా! / ఉ\|\| ఒక్కనృపాధమాధము మ.దోద్ధతుఁ బే`; sets_1_2_wsun_0034718_Satya_harishchandriiyamu: `రూరవ్యాఘ్రమా ! నిలు నిలుము! / చం\|\| నిలువక నిర్మనుష్యధర ణీధరఘోరద`; sets_1_2_wsun_0034718_Satya_harishchandriiyamu: `శా\|\| అన్యాలోచనలేల? యిచ్చితి వివా `. Most: sets_8_wsun_0210249_3 (1494; 12,223 w), sets_4_wsun_0210251_4 (1034; 7,980 w), sets_5_wsun_0241394 (411; 16,031 w), sets_3_wsun_0085808_Mokshagunda_Ramayanamu_Talluri_Narayana1 (279; 10,783 w), sets_7_wsun_0214261_19280101_JyothishyaVidyaPrakashika_Telug (127; 8,587 w)
- assembly_proceedings: aplegislature.assembly.A.000053_12.03.1958: `్లిక్ సెక్టార్లోని వారికి 6 రు\| లు ఇస్తామని ప్రభుత్వము వారు చ`; aplegislature.assembly.A.000110.22.03.1962: `్చు బాధ్యత, భారంఉంది. 1947 సం॥\|లో స్వాతంత్ర్యం వచ్చింది. ఈ శా`; aplegislature.assembly.A.000112.26.06.1962: `వసరము ఉన్నదని వారువ్రాసినారు. \|ప్రభుత్వం రైతులపై రాళ్లు, గుమ్`. Most: aplegislature.assembly.A.000127_27.11.1963 (3; 2,548 w), aplegislature.assembly.A.000121_06.03.1963 (2; 13,036 w), aplegislature.assembly.A.000140.01.07.1964 (2; 2,596 w), aplegislature.assembly.A.000145_19.11.1965 (2; 3,600 w), aplegislature.assembly.A.000053_12.03.1958 (1; 4,988 w)
- auchithyam: apr_2026_april26_05: `్రాచీ, పూర్వా సంధ్యా ప్రవర్తతే\| రౌద్రే ముహూర్తే రక్షాంసి భవంత`; aug_2024_august24_04: `జంట వరుసలు – సస – రిరి – గగపప \|రిరిగగ పపదద \|\|`; aug_2024_august24_04: `సస పప గగ రిరి\|సస రిరి\| గగపప\|\|`. Most: vol4_issue3_march2023_march23_14 (155; 1,328 w), mar_2024_march24_09 (73; 1,958 w), aug_2025_august25_01 (49; 3,363 w), aug_2024_august24_04 (43; 1,293 w), vol3_issue9_september2022_september22_05 (33; 1,310 w)
- factly: 28101: ` 2019 నుండి ‘LASER LIGHT SHOW \|\| RAMNAVAMI \|\|2019’ అనే టైటిల్`; 57158: ` న అప్లోడు చేసిన “చాలీస్‌గావ్ \| పిడుగుపాటుకు రైతు తండ్రీ కొడు`; 60036: `్ హౌసులా కేకులు కట్ చేయడానికి \| మీర్జాపూర్ అలయశుద్ది పూజా’ ని`. Most: 28101 (4; 321 w), 76653 (4; 338 w), 89789 (3; 418 w), 89135 (2; 328 w), 57158 (1; 347 w)
- assembly_debates: in.ernet.dli.2015.442557: `సం\|\|రాల క్రితము ప్రయత్నించి విఫలమ`; in.ernet.dli.2015.442563: `ే విషయం కూడా ఆలోచనలో వుందని గౌ\| మంత్రిగారు చెప్పారు. ఆంధ్రరాష`; in.ernet.dli.2015.442563: `నారని మనకి తెలుస్తోంది ఈవేళ గౌ\| తిమ్మారెడ్డిగారు మాట్లాడుతూ ప`. Most: in.ernet.dli.2015.442919 (8; 3,745 w), in.ernet.dli.2015.442596 (4; 5,108 w), in.ernet.dli.2015.442858 (4; 2,445 w), in.ernet.dli.2015.442896 (4; 4,451 w), in.ernet.dli.2015.442909 (4; 6,726 w)
- oldfont_books: tslc_bf277f09: `కథా మూలం: సురవరం ప్రతాపరెడ్డి \| నాటకీకరణ : సిహెచ్. నటరాజ గోపా`; tslc_bf277f09: `బెంగాలీ మూలం : బాదల్ సర్కార్ \| తెలుగు అనువాదం : యం. వి. ఆదిల`; tslc_bf277f09: `ూల కథ: పెద్దింటి అశోక్ కుమార్ \| నాటకీకరణ మరియు దర్శకత్వం: చిర`. Most: tslc_bf277f09 (4; 23,159 w)
- oldfont_books_ocr: auth_0dd59c13: ` కాశీపట్నం సాహిత్యావలోకనం - సం\|\| రచనశాయి, కాళీపట్నం సుబ్బారావ`; tslc_0f49e401: `5 రచయిత రెండు గ్రంథాలను ఒకే సం\|\|లో ప్రచురించినపుడు / * మొదటి రచ`; tslc_0f49e401: ` చదివిన ప్రముఖ విమర్శకులు ప్రొ\|\| కె.వి.రమణారెడ్డి వీరికి ఈ వి`. Most: tslc_41606636 (86; 70,749 w), tslc_0f49e401 (8; 65,889 w), auth_0dd59c13 (4; 20,556 w), tslc_dd2ca877 (2; 69,357 w)
- ocr_books_drama: dli.ministry.27867: `"చం\|\| వదనమునందు భాసిలెడు వాలగు మీస`; dli.ministry.27867: ` నిన్నువదలి నేనెటు మనఁగలను. / సీ\|\| జ్యాకిణలాంఛనసారమై భుజగేంద్రు`; dli.ministry.27867: `చ\|\| అనవరతంబు క్రీహరిని నచ్యుతుని`. Most: in.ernet.dli.2015.333269 (53; 9,372 w), in.ernet.dli.2015.332227 (31; 730 w), in.ernet.dli.2015.328669 (30; 18,970 w), in.ernet.dli.2015.392432 (30; 1,601 w), in.ernet.dli.2015.371922 (28; 5,418 w)
- wikibooks: 2508: `. Image:Vitthala temple DK.jpg\|250px\|thumb\|right\|హంపీలోని విఠ`; 3155: `వానికేం తెలుసు గాడిదగుడ్డు" మొ\|\| (వ్యవ)`; 3574: `యన అవకాశాలు కల్పించడంలో సహాయం \|`. Most: 2508 (4; 9,742 w), 3155 (2; 1,992 w), 3574 (1; 57 w)
- wikiquote: 1826: `మెల్లంగ వస్తాది నాయెంకి\|`; 1841: `లేనమ్మ ఆకాశానికి ఎగురుతానందంట \| ఉట్టికెగరలేనమ్మ స్వర్గానికి ఎ`; 2046: `జాన్ మేనార్డ్ కీన్స్\|జాన్ మేనార్డ్ కీన్స్ బ్రిటన్‌క`. Most: 4652 (12; 245 w), 5492 (6; 284 w), 4335 (3; 479 w), 4646 (2; 391 w), 6200 (2; 66 w)
- sahithivani: 1831: `జ్యము భిన్నకుంభమున తో –\| యములట్టుల యధ్రువంబు లగు నివి `; 2774: `గుతూ ఉండేది ఆ చండాల బాలిక” (డా\|\| ఎండ్లూరి సుధాకర్, నల్లద్రాక్`; 2774: `నను వస్తువుగా చేసుకు న్నారు డా\|\|సుధాకర్.`. Most: 4048 (33; 3,322 w), 3234 (24; 1,758 w), 3292 (16; 1,668 w), 2774 (8; 1,067 w), 4046 (4; 1,680 w)

**HTML entity (&nbsp; &amp; &#160;)**

- wikipedia: 223982: `రైస్తవ విశ్వాసాన్ని రక్షించే /&nbsp; వివరించే వ్యక్తి ) యేసు ఈ ప్ర`. Most: 223982 (1; 6,537 w)

**URL (http, www)**

- auchithyam: aug_2025_august25_09: `ిగ్రహ లక్షణాలతో పోలి ఉన్నాయని https://www.indian-heritage.org/temple`; dec_2023_december23_02: `్వ కళాశాల, దుంపగడప గ్రంథాలయం, https://archive.org. నుండి స్వీకరించాన`; jan_2024_january24_08: ` కళాశాల గ్రంథాలయం నుండి మరియు https://archive.org నుండి స్వీకరించాను`. Most: jul_2025_july25_07 (5; 2,480 w), oct_2024_october24_02 (3; 2,255 w), aug_2025_august25_09 (2; 2,318 w), dec_2023_december23_02 (1; 2,624 w), jan_2024_january24_08 (1; 1,644 w)
- factly: 15894: `స్ ఇమేజ్ సెర్చ్ చెయ్యగా, అది “www.robertharding.com” అనే వెబ్సైటు`; 16828: `అభ్యర్థులు SCCLCIL వెబ్ సైట్ (http://scclcil.in) లో దరఖాస్తు చేసుకో`; 22945: `న ఆల్బమ్ ద్వారా తెలుస్తుంది. ‘www.sadhviji.org’ అనే వెబ్సైటు లో, `. Most: 87621 (2; 604 w), 15894 (1; 237 w), 16828 (1; 269 w), 22945 (1; 207 w), 30023 (1; 322 w)
- blogs: spveerapaneni_1011238696283612922: `రన ?m=1 అని ఇవ్వాలి. ఉధాహరణకు www.spveerapaneni.blogspot.com సైటు`; spveerapaneni_1614015054709736573: `, సేవలను అందరికీ అందచేయడానికి www.ildc.gov.in మరియుwww.ildc.in అన`; spveerapaneni_1688826357525977824: `లోడ్ చేసుకోవచ్చు. అంతేకాకుండా http://m.newshunt.com అన్న సైటుకి మన `. Most: spveerapaneni_1011238696283612922 (2; 203 w), spveerapaneni_1614015054709736573 (2; 125 w), spveerapaneni_3848623367555131151 (2; 149 w), spveerapaneni_8033674170138947216 (2; 193 w), spveerapaneni_1688826357525977824 (1; 111 w)

**e-mail address**

- wikipedia: 201820: `్చని ప్రకటనలో తెలిపింది. లేదా das@trai.gov. inకు మెయిల్ చేయాలని సూచించిం`; 336406: `పైసూచన గమనించి తమతమ వ్యాసాలను parisodhanatelugu@gmail.com, bhavaveenatelugu@gmail.com క`; 344475: `99, 98805 05905 నంబర్లకు లేదా info@helitaxii.com వెబ్‌సైట్‌ను సంప్రదించవచ్చు:`. Most: 336406 (2; 301 w), 201820 (1; 9,305 w), 344475 (1; 1,247 w)
- wikisource: ws_00682: `వాణి: 9885712400, 9441403359. email.adbulhuqs@gmail.com`; ws_00682: `786, దాూరవాణి: 232913, Email: abdulnoorbasha_nu@yahoo.co.in`; ws_00682: `ంచారవాణి: 98480 49486, Email: rahman@gainsolutions.com`. Most: ws_00682 (56; 33,129 w)

**DOI**

- wikipedia: 399696: `ఏషియన్ స్టడీస్ 78,3: 497-519. DOI:`; 401578: `సిన్ ప్రెస్. 35 (1): 136–155. doi:10.2307/1208739. JSTOR 120873`; 404760: ` లైఫ్ రైటింగ్, 14:3, 313–325, doi:10.1080/14484528.2017.1328298`. Most: 432690 (8; 587 w), 404760 (4; 594 w), 401578 (2; 1,430 w), 399696 (1; 595 w)

**ISBN or ISSN**

- wikipedia: 1848: `విన్ బుక్స్ ఆఫ్ ఇండియా, 2003) ISBN 0-14-027833-8`; 1848: `ిషింగ్ కంపెనీ లిమిటెడ్, 2004) ISBN 0-07-053154-4`; 1848: `వారీ (ఓరియంట్ లాంగ్మన్, 1999) ISBN 81-7371-146-1`. Most: 352429 (13; 358 w), 1848 (7; 1,668 w), 401952 (7; 609 w), 82007 (7; 3,778 w), 302831 (6; 451 w)
- auchithyam: dec_2025_december25_01: ` మొదటి పేజీలో శీర్షిక, రచయిత, ISSN, వాల్యూమ్, ఇష్యూ వంటి వివరాలు`; dec_2025_december25_01: `రీసెర్చి ఆర్టికల్ ఫార్మాట్‌లో ISSN, టైటిల్, రచయిత, అఫిలియేషన్, ర`; dec_2025_december25_01: `, నెల, సంవత్సరము, పేజీ పరిధి, ISSN తప్పనిసరిగా ఉండేలా టెంప్లేట్ల`. Most: dec_2025_december25_01 (3; 2,653 w)

**reference number in brackets [12]**

- wikipedia: 1511: ` sq mi) పెద్ద డ్రైనేజీ బేసిన్.[2] ఈ నదీ పరీవాహక ప్రాంతం దాదాపు `; 1538: `యం రు. ఆరులక్షలను అందించింది. [3] & [9]`; 1538: `ికి 17 ఎకరాల మాన్యంభూమి ఉంది. [4] & [10]`. Most: 72749 (96; 5,565 w), 165974 (71; 1,926 w), 103713 (47; 1,198 w), 65240 (35; 2,586 w), 342430 (34; 1,035 w)
- wikisource: ws_00033: `ఉదా:-[2] అప్పకవీయము. 4-584. సుగంధి. / [3`; ws_00033: `ొత్తము 80 మత్తేభమున కక్షరాలు. [4] సీసమున. షోడశదళపద్మము. కవులు వ`; ws_00066: `[6] ఒక వర్ణమును జేయునప్పడు దానికి`. Most: ws_01115 (97; 6,791 w), ws_00164 (74; 3,476 w), ws_00920 (14; 2,974 w), ws_00033 (11; 8,870 w), ws_00621 (9; 8,486 w)
- ocr_books: in.ernet.dli.2015.331251: `దావూ - [20] సునో, నీకీ సూస్తేహాడ్వాడ్, హి`; in.ernet.dli.2015.331251: `రామ-[24] అకటా !`; in.ernet.dli.2015.331708: `[4] - ౨౫ - / ఆపర్వతమునకును కోటకును `. Most: in.ernet.dli.2015.387239 (6; 793 w), in.ernet.dli.2015.392468 (6; 2,141 w), in.ernet.dli.2015.448431 (3; 17,089 w), in.ernet.dli.2015.331251 (2; 5,762 w), in.ernet.dli.2015.331708 (2; 5,324 w)
- wikisource_unproofread: wsun_0060800_Andhra_Natakamulu: `[2] వస్త్రాద్యలంకారములు.`; wsun_0088352_Ganita_Chandrika: `[1] 2 . 7 ఫర్లాంగులు అనగా ఎన్నిగజ`; wsun_0088352_Ganita_Chandrika: `[2] 4 . 5 రూపాయలు అనగా ఎంత ?`. Most: wsun_0109656_Ashoka_Chakravarti_Dharmashaashanamulu (130; 10,398 w), wsun_0170728 (12; 85,459 w), wsun_0214977 (3; 4,456 w), wsun_0088352_Ganita_Chandrika (2; 6,620 w), wsun_0146432_1932 (2; 82,878 w)
- wikisource_unproofread_pictures: sets_1_2_wsun_0149938_6: `గోత్రములు [౧౮]. ౧ అద్రాపి, ౧౦ శైవగన, / ౨ ఆగ్రా`; sets_1_2_wsun_0169873_Prajadhikaramulu: `ఆపాఠశాలలు మూసివేయించబడును. / [౭] అధికారులు ఖాన్గీబళ్ళకు సెలవియ`; sets_3_wsun_0149939_7: `వి. / బోధాయన సూత్రోక్తగోత్రములు [౧౮] ౧ కారీషి. ౧౦ మహోదర`. Most: sets_8_wsun_0035523 (6; 12,435 w), sets_5_wsun_0131389_01_1938 (3; 67,201 w), sets_1_2_wsun_0149938_6 (1; 5,102 w), sets_1_2_wsun_0169873_Prajadhikaramulu (1; 4,368 w), sets_3_wsun_0149939_7 (1; 49,432 w)
- auchithyam: apr_2024_april24_06: `్రీయ ఆలోచనా ధోరణి వ్యాపించింది[1]. దీనితో క్రైస్తవ మత ఆచార వ్యవ`; apr_2024_april24_06: `ిరంతరం స్ఫూర్తి పొందుతూ ఉంటారు[3].`; apr_2024_april24_06: `ు ప్రాథమిక గణితం బోధించేవాళ్లు[4]. బ్రాహ్మణులకు, వైశ్యులకు పరిమ`. Most: sep_2024_september24_05 (51; 2,616 w), feb_2024_february24_07 (43; 2,191 w), apr_2024_april24_06 (36; 2,986 w), nov_2023_spl_november23_spl_05 (35; 2,238 w), jan_2024_january24_09 (34; 1,850 w)
- ocr_books_drama: dli.ministry.29426: `[4]. ముందువ్రాయుమాటలు నాకు నైతమన్`; in.ernet.dli.2015.371603: `[2]. ఇదిమోదాంతనాటకమని నేనుడివెదను`. Most: dli.ministry.29426 (1; 1,497 w), in.ernet.dli.2015.371603 (1; 1,621 w)
- wikibooks: 3446: `[1]సర్వేచతురశీతిః స్యుర్మిలితాః ష`. Most: 3446 (1; 225 w)
- wikiquote: 2062: `.1 ర్యాంకు పొందిన క్రీడాకారిణి[2].[3] 2003 నుండి 2013లో సింగిల్`; 5469: `ియాంక చోప్రా (జ. 1982 జూలై 18)[1] భారతీయ నటి, మాజీ ప్రపంచ సుందర`; 5478: ` ఫోగట్ (జననం 15 డిసెంబరు 1988)[1] ప్రముఖ భారతీయ మహిళా కుస్తీ క్`. Most: 2062 (2; 198 w), 5979 (2; 124 w), 5469 (1; 459 w), 5478 (1; 221 w), 5597 (1; 163 w)

**paragraph that is only a number (page number)**

- wikipedia: 76158: `౧౯౩౦`. Most: 76158 (1; 66 w)
- wikisource: ws_00012: `౧౯౪౦`; ws_00059: `౧౯౪౧`; ws_00871: `౧౯౧౧.`. Most: ws_00012 (1; 3,184 w), ws_00059 (1; 929 w), ws_00871 (1; 27,830 w), ws_00967 (1; 10,596 w)
- ocr_books: in.ernet.dli.2015.332232: `౧౯౫`; in.ernet.dli.2015.371087: `౧౯౧౫`; in.ernet.dli.2015.371087: `౧౯౧౬`. Most: in.ernet.dli.2015.372037 (8; 14,961 w), in.ernet.dli.2015.371087 (7; 69,320 w), in.ernet.dli.2015.372780 (7; 161 w), in.ernet.dli.2015.387518 (3; 5,962 w), in.ernet.dli.2015.388407 (3; 11,027 w)
- wikisource_unproofread: wsun_0000000: `౨౪౬.`; wsun_0011784_Andhravijnanasarvasvamupart2: `(౧౯౩౧).`; wsun_0059700_2015_497290_chinnayasuuri_jiivitamu: `౧౭౨)`. Most: wsun_0068732_Aandhra_vaang_maya_suuchika (70; 19,876 w), wsun_0159923_Atma_Vicharamu_by_Addanki_Sitarama_Sastr (7; 71 w), wsun_0214574_Mahamadiya_Mahayugam (6; 18,278 w), wsun_0088795_TALANKA_NANDINI_PARINAYAMU (4; 1,179 w), wsun_0190695 (4; 5,833 w)
- wikisource_unproofread_pictures: sets_7_wsun_0149935_3: `౧౦౬`; sets_7_wsun_0149935_3: `౫౦౦`; sets_8_wsun_0035523: `౧౫౧౮`. Most: sets_8_wsun_0152575_Grandhalaya_Sarvasvamu_Vol_11_No_5_1937 (5; 5,413 w), sets_7_wsun_0149935_3 (2; 39,077 w), sets_8_wsun_0035523 (1; 12,435 w)

**digits glued to the end of a Telugu word (footnote number)**

- wikipedia: 863: `ష్టించారు. ప్రతీ సంవత్సరం జనవరి18 నుండి మూడు రోజులపాటు వేమన జయం`; 1119: ` కనిష్ఠ, గరిష్ఠ ఉత్సర్గ (Q – మీ3/సె):`; 1190: `ుచున్నారు. ఉత్పత్తి అయిన సొయాలో85-90%ను సోయానూనెను తీయుటకు విని`. Most: 379487 (70; 1,811 w), 489146 (56; 810 w), 130153 (44; 889 w), 348410 (41; 1,795 w), 508448 (31; 528 w)
- wikisource: ws_00005: `ిందని రాశాడు. ఈ విషయాలు 1858 మే9 నాటి టైంస్ పత్రికలో ఈ క్రింది`; ws_00005: `రచురణలు, హైదారాబాదు, 2001, పేజీ156).`; ws_00020: `గ్గి దానవునితో బొంకైనమాటాడి మూఁ56 / డడుగు ల్నేలను వేఁడఁగాఁ జనవు క`. Most: ws_00576 (81; 6,821 w), ws_00191 (44; 51,514 w), ws_00981 (41; 40,161 w), ws_00190 (36; 56,407 w), ws_00193 (35; 53,618 w)
- ocr_books: dli.language.2039: `రధమపాదమున తాళ్ళపాక అన్నమయ్య యను10`; in.ernet.dli.2015.329279: `+ ఇది బ్రహ్మపురాణము౭ ౭-వ యధ్యాయమునుండి గ్రహింపఁబడి`; in.ernet.dli.2015.329296: `చైవయుగాన్యేతాని కల్పయేత్- [వాయు57-52) కృతయుగమునకు శాస్త్రమనునది`. Most: in.ernet.dli.2015.371045 (23; 10,372 w), in.ernet.dli.2015.394874 (9; 4,986 w), in.ernet.dli.2015.330832 (5; 36,977 w), in.ernet.dli.2015.371527 (5; 10,541 w), in.ernet.dli.2015.371077 (4; 29,083 w)
- wikisource_unproofread: wsun_0000000: `ికోర్టులో ఒకపెద్దదావా కలదు. అది౪౦,౦౦౦ పవునుల దావా. అది చాలకాలము`; wsun_0000000: `ర్హస్థ్యమునందుసహిత మాచరించదగును౩ ౧౦;- అనగా`; wsun_0047714_Andhra_Pandita_Bhishakkula_Bhasa_Bhesaja: `ంచినారు. బలువునాడిగల వి. స. (పు708) లోను, చిలకమర్తి లక్ష్మీ`. Most: wsun_0069463_Shabda_Ratnakaram (37; 30,412 w), wsun_0146432_1932 (26; 82,878 w), wsun_0170728 (24; 85,459 w), wsun_0088352_Ganita_Chandrika (10; 6,620 w), wsun_0088795_TALANKA_NANDINI_PARINAYAMU (3; 1,179 w)
- wikisource_unproofread_pictures: sets_1_2_wsun_0035522: `మి తసుకవి నికరపాలనా విచక్షణా! ఆ౫ క. శ్రీహర్షముఖ్యసుకవిన`; sets_1_2_wsun_0074189_2016_17: `ూపాలి. 2016-17లో నాలుగు సంస్థలు26 తీసుకున్న ₹4,859.31 కోట్ల రుణ`; sets_1_2_wsun_0074189_2016_17: `లక్ష్యానికిగాను కేవలం19.3 కి.మీ. (21.93 శాతం)ను`. Most: sets_3_wsun_0220736 (29; 159,314 w), sets_8_wsun_0173627 (14; 9,221 w), sets_1_2_wsun_0074189_2016_17 (9; 10,465 w), sets_4_wsun_0231826_3 (7; 27,433 w), sets_4_wsun_0035521 (5; 14,888 w)
- assembly_proceedings: aplegislature.assembly.26.06.1964: `లో రామరాజ్యం అనివిన్నాం. కాని ఈ17 సంవత్సరాలు ఆయన చేసిన పరిపాలనన`; aplegislature.assembly.A.000031_03.02.1956: `ు. రాజగోపాలాచారి మంత్రివర్గం రూ50/- శిస్తు వారిని మినహాయిస్తూ న`; aplegislature.assembly.A.000054_26.02.1958: `దీ తరువాత రెండవ సంవత్సరము నుండి10`. Most: aplegislature.assembly.A.000031_03.02.1956 (2; 5,678 w), aplegislature.assembly.26.06.1964 (1; 3,939 w), aplegislature.assembly.A.000054_26.02.1958 (1; 2,145 w), aplegislature.assembly.A.000060.05.03.1959 (1; 2,255 w), aplegislature.assembly.A.000075_01.08.1959 (1; 1,943 w)
- auchithyam: apr_2024_april24_03: `క్షణాలను గురించి ”1. సంక్షిప్తత2. ఏకాంశం 3. నిర్భరత 4. స్వయం స`; apr_2024_april24_05: `ల అగ్రహారాన్ని బహుమతిగా ఇచ్చాడు2. సుగ్రీవవిజయము, నిరంకుశోపాఖ్య`; apr_2024_april24_05: `సుకొని దానిని కావ్యబద్ధం చేశాడు3. ఇది ఐదు ఆశ్వాసాలతో రాయబడిన మ`. Most: mar_2026_march26_01 (38; 1,937 w), sep_2023_september23_03 (17; 1,873 w), jul_2024_july24_13 (13; 2,922 w), apr_2025_april25_05 (12; 1,514 w), may_2025_may25_07 (11; 3,815 w)
- factly: 12122: ` Kid’ అని సెర్చ్ చేస్తే ‘ఫాక్స్10’ న్యూస్ ఛానల్ వారు 2016 లో పో`; 12563: `డు JNU నజీబ్ తల్లి ఫాతిమా నఫీజ్16 మార్చ్ 2019 న నరేంద్ర మోడీ ని`; 14855: `ధ్రజ్యోతి, 99టీవీ, News18, టీవీ9, మన తెలంగాణ, NTV ).`. Most: 35607 (9; 213 w), 19479 (7; 217 w), 18568 (6; 191 w), 32061 (4; 211 w), 15885 (2; 381 w)
- assembly_debates: in.ernet.dli.2015.442582: `అని అడుగుతున్నాను. ఈ రోజునవచ్చే40 లక్షల రూపాయల లాభం చాలా తక్కువ`; in.ernet.dli.2015.442596: `యో చెప్పలేము. అయిదు సంవత్సరాలలో25% అభివృద్ది కావాలి జీవిత పరిణా`; in.ernet.dli.2015.442610: `ుక, యీ ధరలను సమన్వయపరచడానికి రూ3,600 నుంచి 5,400 వరకు సీలింగు `. Most: in.ernet.dli.2015.442865 (2; 7,405 w), in.ernet.dli.2015.442582 (1; 6,129 w), in.ernet.dli.2015.442596 (1; 5,108 w), in.ernet.dli.2015.442610 (1; 2,027 w), in.ernet.dli.2015.442617 (1; 6,457 w)
- oldfont_books: auth_4522c494: `చింది. ఈ విషయాన్ని 1921, ఆగస్టు22 నాటి`; auth_4522c494: `ంపొందించిన షేక్ పీర్ షా (ఆగస్టు28, 1857), వ్యాసకర్తః డాక్టర్ జి`; auth_4522c494: `టించారు. (మన్యంలో విప్లవంః పేజి76)`. Most: auth_4522c494 (11; 67,988 w), auth_8608dee8 (10; 57,836 w), tslc_35a4f1e1 (6; 23,923 w), tslc_b73b55ba (5; 35,866 w), tslc_03cd84ea (3; 11,015 w)
- oldfont_books_ocr: tslc_0f49e401: `(పుట133). / 5. జానపద వ్యాస కదంబం: ఈ విభ`; tslc_0f49e401: `ికలు, ప్రత్యేక సంచికల్లో సుమారు20 వ్యాసాలు ప్రచరితమయ్యాయి. ఇందు`; tslc_0f49e401: `సత్యనారాయణ, విశ్వనాథ, 1965, పుట3.`. Most: tslc_41606636 (19; 70,749 w), tslc_0f49e401 (8; 65,889 w), tslc_dd2ca877 (6; 69,357 w), tslc_da7dd40d (2; 44,311 w)
- ocr_books_drama: dli.ministry.30642: `అనుబంధము25. / కళావతి.-`; in.ernet.dli.2015.333269: `్పులు. / మహార్తిం మహార్తిన్. / దలిప౯౯ దలిర్పన్.`; in.ernet.dli.2015.373418: `నారాయణరావుగారూ! మీరు భాషాచరిత్ర౧, వాఙ్మయచరిత్రం, దేశచరిత్రం, ర`. Most: dli.ministry.30642 (1; 2,569 w), in.ernet.dli.2015.333269 (1; 9,372 w), in.ernet.dli.2015.373418 (1; 3,223 w), in.ernet.dli.2015.390036 (1; 7,501 w), sriramavanavasan00shessher (1; 995 w)
- wikibooks: 1701: ` ప్రతి ప్రశ్నకి ముందు వెనక లారీ౮ దెబ్బలతో ఒళ్లు హూనం అయిపోతోంద`; 1701: ` ఎడమ కాలి మోకాలి చిప్ప మీద లారీ౮ దెబ్బ బలంగా పడింది. దెబ్బలు న`; 2156: `ి జాతకం తెలుసుకోవడానికి అతని పు12,5ట్టిన సమయం గుర్తుపెట్టుకోనవస`. Most: 3587 (14; 190 w), 3595 (10; 385 w), 3568 (7; 162 w), 3441 (6; 250 w), 2508 (4; 9,742 w)
- ammanudi: 2018_vol-4_issue-03: `నవంబరు1, 2002 : శ్రీకాకుళం...నేటి కృష`; 2018_vol-4_issue-04: `క్షరాస్యత 74 శాతం. అయినా అందులో52% మంది ప్రాధమిక విద్యవరకేపరిమి`; 2018_vol-4_issue-04: `ు – వెలుగు’ పేరున 1985 డిశెంబరు6,7,8 తేదీలలో జరిగిన యు.జి.సి. `. Most: 2018_vol-4_issue-04 (3; 16,242 w), 2019_vol-5_issue-05 (2; 18,992 w), 2019_vol-5_issue-10 (2; 17,029 w), 2018_vol-4_issue-03 (1; 16,974 w), 2019_vol-5_issue-01 (1; 17,151 w)
- wikiquote: 5427: `నేడు బహుజన సమాజము బహుజన87% శాతము భారత ప్రజా సమైక్యత తో `; 5796: `ుగుపెట్టి తెలుగులో టెంపర్, కిక్2, లోఫర్, ఊపిరి చిత్రాల్లో ఆడిప`; 6081: `శృతి నాథ్ కపూర్ ; 1924 డిసెంబరు14 - 1988 జూన్ 2) భారతీయ సినీ నట`. Most: 5427 (1; 276 w), 5796 (1; 152 w), 6081 (1; 97 w), 6944 (1; 65 w)
- sahithivani: 1832: `ావం, విషయం అనే అర్థాలు చెప్పారు2. అలాగే తెలుగు అకాడమీ వాళ్ళు ప`; 1868: `నేగానే” (ఆముక్తమాల్యద 1'16, పుట21.)`; 1868: `రుగాత. (ఆముక్తమాల్యద 1'3, పుటలు4,5)అని గరుత్మంతుని ప్రార్థించి`. Most: 3348 (9; 1,831 w), 1868 (2; 1,166 w), 1832 (1; 4,585 w), 3664 (1; 1,645 w)
- blogs: spveerapaneni_271609057611445346: `డేట్ ఎప్పుడుని చెప్పనప్పటికి జి2 మరియు జి3 కి తొదరలోనే విడుదల `; spveerapaneni_271609057611445346: `్రకటించ లేదు. అయితే ముందుగా ఎస్5, ఎస్4 మరియు కొత్తగాఈమద్య వచ్చ`; spveerapaneni_388959813669494321: `టులని వృధ్ది చేసారు. ప్రతి రోజు4,000,000 డౌన్లోడ్లతో ఎంతో మంది`. Most: spveerapaneni_2162852290205350185 (6; 118 w), spveerapaneni_271609057611445346 (4; 379 w), spveerapaneni_6407592810515466965 (2; 69 w), spveerapaneni_2334303779163558385 (1; 601 w), spveerapaneni_388959813669494321 (1; 89 w)

**digits after closing punctuation (footnote number)**

- wikipedia: 845: `ిలు లేదా కాలి బంట్లు, 2 ఏనుగులు,2 శకటాలు,2 గుర్రాలు,1 రాజు,1 మం`; 858: ` పనుల కోసం రాష్ట్ర ప్రభుత్వం రూ.14 కోట్లు మంజూరు చేసింది.`; 862: `మైండ్ పవర్ - నెం.1 అవటం ఎలా?`. Most: 501878 (17; 640 w), 7657 (14; 2,058 w), 201820 (13; 9,305 w), 296051 (12; 225 w), 142040 (11; 1,266 w)
- wikisource: ws_00005: `్ర సాధనలో ముస్లిం త్యాగాలు పేజి.19 )`; ws_00005: `నిందితులను పట్టుకున్న వారికి రూ.500 లు బహుమానాన్ని ప్రకటించినా, అ`; ws_00019: `్లభుని వితీర్ణిప్రౌడిన్ (క్రీడా.29 వ)`. Most: ws_00153 (254; 3,453 w), ws_00255 (191; 28,107 w), ws_00225 (104; 4,914 w), ws_00066 (52; 84,984 w), ws_00758 (51; 45,977 w)
- ocr_books: dli.language.2039: `డు దయాయత చిత్తతఁ బ్రోచుఁగావుతన్.౧౮ శా. అరీతిన్ భువనత్రయిన్ గలుగు`; in.ernet.dli.2015.328750: `రంగం.4`; in.ernet.dli.2015.328845: `కవిచంద్రులకున్ బొనరింతు మంజలుల్.2`. Most: in.ernet.dli.2015.395622 (19; 4,034 w), in.ernet.dli.2015.333153 (15; 13,615 w), in.ernet.dli.2015.386813 (15; 16,644 w), in.ernet.dli.2015.371077 (12; 29,083 w), in.ernet.dli.2015.372582 (12; 8,520 w)
- wikisource_unproofread: wsun_0011058_Sri_Mahabagavathamu_Vol_1: `ే మని చెప్పుదును గలంగెడి మనమున్.82 సీ. మునిజన ముఖపద్మములు ముకుళి`; wsun_0011058_Sri_Mahabagavathamu_Vol_1: `ఱింగింతు. దత్తావధానుండవై వినుము.196 క. 1వనజాక్ష యోగమాయా, జనితం బగ`; wsun_0011058_Sri_Mahabagavathamu_Vol_1: `థిత విశ్వ మపుడు దగఁ బుట్టించెన్.200 సీ. ధృతిఁబూని కాలచోదితము నవ్య`. Most: wsun_0172160 (32; 50,605 w), wsun_0170728 (22; 85,459 w), wsun_0172159 (16; 49,460 w), wsun_0011058_Sri_Mahabagavathamu_Vol_1 (15; 66,310 w), wsun_0081630_Uttara_Ramayanamu_Kankanti_Paparaju (9; 18,302 w)
- wikisource_unproofread_pictures: sets_1_2_wsun_0051353_Pachima_Godavari_Jillalo_Mahatmuni_sanch: `ా గ్రామ ప్రజలు ఖద్దరు నిధికి రూ.100 /-, రూ.140/-, రూ.516/- సమర్పి`; sets_1_2_wsun_0051353_Pachima_Godavari_Jillalo_Mahatmuni_sanch: ` గాంధీజీ కార్యకర్తలకు బోధించారు.14`; sets_1_2_wsun_0051353_Pachima_Godavari_Jillalo_Mahatmuni_sanch: `ున్నగు జిల్లా నాయకులు హాజరైనారు.7`. Most: sets_8_wsun_0231842_11 (15; 38,322 w), sets_7_wsun_0231838_9 (12; 32,022 w), sets_3_wsun_0166164 (9; 11,621 w), sets_6_wsun_0217496_Ammanudi_September_2016_Samala_Rameshbab (9; 14,513 w), sets_4_wsun_0231826_3 (8; 27,433 w)
- assembly_proceedings: aplegislature.assembly.A.000031_03.02.1956: ` అడుగుతున్నాను. సంవత్సరానికి రూ.150 కోట్లు ఇంగ్లాండుకు పోతూవున్నద`; aplegislature.assembly.A.000070_13.03.1959: ` భూమి ఉంటే ఆయనకు రు. 40 వేలో రు.50 వేలో అప్పు ఉంటుంది. ఆ అప్పులు`; aplegislature.assembly.A.000085_20.02.1960: `న్ని నిర్మించడానికి ప్రధమంగా రు.5`. Most: aplegislature.assembly.A.000112.22.06.1962 (3; 4,343 w), aplegislature.assembly.A.000031_03.02.1956 (1; 5,678 w), aplegislature.assembly.A.000070_13.03.1959 (1; 961 w), aplegislature.assembly.A.000085_20.02.1960 (1; 2,792 w), aplegislature.assembly.A.000107.23.03.1961 (1; 10,919 w)
- auchithyam: apr_2023_april23_06: `మై పోయేది." (రుక్కత్త, పేజి నెం.46 )`; apr_2023_april23_06: `మాటలు చర్చ జరగాలి” (పేజి నెం.99 చర్చ)`; apr_2024_april24_01: `ట్ల అని కూడా పిలుస్తారు. క్రీ.శ.12 శతాబ్దానికి చెందిన పాల్కురికి`. Most: may_2025_may25_08 (47; 3,251 w), nov_2024_november24_08 (26; 2,920 w), aug_2025_august25_09 (21; 2,318 w), dec_2023_december23_02 (19; 2,624 w), apr_2024_april24_04 (16; 1,842 w)
- factly: 13429: ` వీడియో లభించింది. అందులో 21 ని.30 సెకండ్ల నుండి చూసినట్లయితే అమ`; 19101: `తాన్యా అరోరా కి సంవత్సరానికి రూ.42 లక్షల ప్యాకేజీ తో మైక్రోసాఫ్ట`; 27948: `ింది మాత్రం 1987లోనే. 1987లో రూ.500 నోటుపై నవ్వుతున్న గాంధీ ఫోటోత`. Most: 85381 (8; 485 w), 82832 (7; 395 w), 33719 (6; 284 w), 47050 (6; 342 w), 61393 (6; 322 w)
- assembly_debates: in.ernet.dli.2015.442617: `్లున్నారు. వీరు రు 275-425 ఇ.బి.450 స్కేలులో ఉన్నారు. మొత్తంమీద 2`; in.ernet.dli.2015.442858: `ేంద్ర ప్రభుత్వంనుండి లభించిన రూ.3 లక్షల గ్రాంటుతో కార్పొరేషన్‌క`; in.ernet.dli.2015.442882: `కములక్రింద రూ 7,15,90,300 ల (రూ.715 910 లక్షల)కు మించని మొత్తమును`. Most: in.ernet.dli.2015.442617 (1; 6,457 w), in.ernet.dli.2015.442858 (1; 2,445 w), in.ernet.dli.2015.442882 (1; 8,019 w), in.ernet.dli.2015.442915 (1; 8,708 w), in.ernet.dli.2015.442967 (1; 7,485 w)
- oldfont_books: auth_4522c494: ` ఉద్యమం : మాదల వీరభద్రరావు,పేజి.163 )`; auth_4522c494: `ప్రజాశక్తి ప్రచురణలు, హైదరాబాదు,2 006, పేజి.99)`; auth_8608dee8: `ఎడ్ల ఏర్పాటు కలిగిన ఫిరంగుల దళం,50 వేల కాల్బలం, 18వేల అశ్విక దళా`. Most: tslc_22193938 (4; 16,158 w), auth_4522c494 (2; 67,988 w), auth_8608dee8 (2; 57,836 w), tslc_03cd84ea (2; 11,015 w), tslc_bb20e6e0 (2; 9,531 w)
- oldfont_books_ocr: tslc_0f49e401: `వెంకట సుబ్బారావు],విజయపిక్చర్స్,19 మార్చి 1951.`; tslc_0f49e401: `ని తెలుస్తోంది. భరతుడు (క్రీ.పూ.200 లేదా క్రీ.శ 200) నాట్యశాస్త్ర`; tslc_0f49e401: `ల్లా, 05-02-2017. 2. మడావి భీము,70 సంవత్సరాలు, ఎదులాపాడు, కొమురా`. Most: tslc_41606636 (62; 70,749 w), tslc_dd2ca877 (5; 69,357 w), tslc_0f49e401 (3; 65,889 w)
- ocr_books_drama: in.ernet.dli.2015.333197: `కులన్ నను వేఁడుతీ రిది చూడఁగాన్.౩౧`; in.ernet.dli.2015.388936: `వ్వఁడొ యనంతదురాచరితాద్రియో యనన్.27`. Most: in.ernet.dli.2015.333197 (1; 4,743 w), in.ernet.dli.2015.388936 (1; 7,261 w)
- wikibooks: 2316: `హైద్రాబాదు / తేది:12 ఏప్రిల్ 2011 / నుండి:ప్రసాద్ రే`; 3450: `స్వరములైన మూర్ఛనల సంఖ్య వచ్చును.1 చే 2 గుణింపగా 2 మాత్రమే. 2 చే`; 3481: `గులాబ్ జామూన్ ప్యాకెట్:1`. Most: 2316 (1; 179 w), 3450 (1; 419 w), 3481 (1; 102 w), 3485 (1; 72 w), 3572 (1; 113 w)
- ammanudi: 2018_vol-4_issue-04: `ఇది. 2016 ఫిబ్రవరినాటి జి.ఒ.నెం.14 తో ముఖ్యమంత్రిగారూ, ఆయన మార్గ`; 2018_vol-4_issue-04: ` గొంతులను సంతరించుకొంది. యు.పిఎ.2 ప్రభుత్వంలో మన్మోహన్సింగ్ మంత`; 2018_vol-4_issue-06: `ర్ట్ 4 – బి. అసాధారణ సంచిక) నెం.4 తేదీ 26.4.2017. ఈ రెండు సూచిక`. Most: 2018_vol-4_issue-04 (2; 16,242 w), 2019_vol-5_issue-02 (2; 16,290 w), 2018_vol-4_issue-06 (1; 17,661 w), 2018_vol-4_issue-09 (1; 18,517 w), 2019_vol-5_issue-01 (1; 17,151 w)
- wikiquote: 2062: `స్తుతం ఆమె మహిళల డబుల్స్ లో నెం.1 ర్యాంకు పొందిన క్రీడాకారిణి[2`; 5176: `అనుసరించి 28 సెప్టెంబర్ క్రీ.పూ.551 – క్రీ.పూ.479) చైనాకు చెందిన `; 5176: `పద్నాలుగవ అధ్యాయం:36`. Most: 2062 (2; 198 w), 5176 (2; 1,006 w), 5554 (1; 107 w), 5603 (1; 270 w), 5853 (1; 170 w)
- sahithivani: 1832: `ర్ధం, బండము అనే అర్థాల్నిచ్చారు.1 వస్తువుని ఆంగ్లంలో content అం`; 1832: `రూపం వచ్చేస్తుందని ఒక అభిప్రాయం.5 రచనలో ఉద్దేశించబడింది లేదా రచ`; 1832: ` పాపినేని శివశంకర్ పేర్కొన్నారు.6`. Most: 1832 (6; 4,585 w), 2786 (1; 1,703 w)
- blogs: spveerapaneni_4443739745698263260: `ిన ఈ మొబైల్ ఒయస్ హెచ్.టి.యం.యల్.5 ఆధారంగా తయారుచేయబడినది. తొదరల`. Most: spveerapaneni_4443739745698263260 (1; 114 w)

**hyphen and space inside a word (line-break hyphenation)**

- wikipedia: 792: `ఆటలు - సాఫ్ట్‌వేర్ - హార్డ్‌వేర్- చరిత్ర - ఇంటర్నెట్టు`; 792: `కొట్టు- జ్ణాపక విభాగం - మెమొరీ యూనిట్`; 802: `కూరలు, వడియము, వరుగు, పెరుగు, నెయ్యి- ఇవి వర్షాకాలపు వంటకాలు.)`. Most: 306255 (68; 571 w), 55092 (44; 5,983 w), 141926 (34; 606 w), 38861 (30; 405 w), 1525 (27; 9,348 w)
- wikisource: ws_00004: `ియెను. ఈమె నా పితామహుని జేష్ఠ దుహిత- ఈమె 1781వ సంవత్సరమందు జనించె. ప్ర`; ws_00005: `చేయూతనివ్వడమే కాకుండా, చక్కని సలహాలు- సూచనలనూ అందించిన ప్రతి ఒక్కరికీ నా హృ`; ws_00005: `ని ప్రధాన సాంఘిక జనసముదాయాలైన హిందూ- ముస్లింల మధ్య పటిష్టమైన ఐక్యత వ్యక్తమై`. Most: ws_00390 (1292; 31,520 w), ws_00581 (242; 51,682 w), ws_01035 (131; 13,514 w), ws_01118 (117; 236,548 w), ws_00650 (108; 35,034 w)
- ocr_books: dli.language.2003: `మధుమాలతి, పద్మావతి, చంద్రబదన్-ఔర్- మహెయార్, తోతీనామ ఇందులో పేర్కొనదగినవి`; dli.language.2003: `కారియైన అమీన్ఖాన్ తెలుగు భాషా పోషకుడు- మొట్టమొదటిసారి అచ్చతెనుగులో వ్రాసిన యయాతి చర`; dli.language.2039: ` ఆంధ్రవాఙ్మయము-పురాణయుగము 1-8 ఆంధ్రమహాభారతప్రశంస- భావగాంభీర్యము 1-15`. Most: in.ernet.dli.2015.333775 (658; 57,125 w), in.ernet.dli.2015.388247 (553; 27,323 w), in.ernet.dli.2015.497445 (472; 53,381 w), in.ernet.dli.2015.371713 (387; 5,168 w), in.ernet.dli.2015.392088 (346; 11,378 w)
- wikisource_unproofread: wsun_0000000: `రిమిటికాలము అయిదేండ్లు ముగియక మునుపే- అనఁగా ఇండియా చేరినతర్వాతనే ముగియునట`; wsun_0000000: `దియే సమస్త భారతవర్షము యొక్కయు మొహరు- ఈజ్ఞానము, ఈసంతోషము, ఎవరి కైనను తృప్తిక`; wsun_0000000: `డెన్స్-ఆక్టు- సాక్షివిధాన మంతయు ఫిరోజిషాగారికి జిహ్వాగ్`. Most: wsun_0047304_Tirupati_Venkata_Kavula_Natakamulu (798; 43,347 w), wsun_0016024_BalaRamayanamu (577; 18,575 w), wsun_0173625 (358; 42,456 w), wsun_0121359 (141; 73,156 w), wsun_0096088_2015_386215_kumaara_sanbhavamu (135; 84,673 w)
- wikisource_unproofread_pictures: sets_1_2_wsun_0034718_Satya_harishchandriiyamu: `జన్ జనుచుండిరి సర్వసాంఘికుల్. / సూత్ర- ఏమోయీ ! నేఁ డుదయంబునఁ జేసిన ప్రకటనమ`; sets_1_2_wsun_0034718_Satya_harishchandriiyamu: `వాదముగూడ నట్లే త్యజింపవలయును. / విశ్వా- ఔనోయీ! నీచవసిష్ఠదురభిమానీ! ఈలాటి నీ`; sets_1_2_wsun_0034718_Satya_harishchandriiyamu: `భా◆ప్తిన్ వెల్గునే నిత్యమున్. / విశ్వా- కేవల ధర్మస్వరూపుఁడవు నీవు భూమండలంబ`. Most: sets_8_wsun_0176698 (520; 11,922 w), sets_7_wsun_0149935_3 (338; 39,077 w), sets_5_wsun_0131389_01_1938 (336; 67,201 w), sets_6_wsun_0149937_5 (260; 59,805 w), sets_6_wsun_0149936_4 (241; 47,154 w)
- assembly_proceedings: aplegislature.assembly.26.06.1964: `స్తుంది. ఇంతేకాక, డెమొక్రసీకి కూడ- నిరోధమైన శక్తులు వున్నట్లయితే వాటివి త`; aplegislature.assembly.27.06.1964: `ేయవలసిన అవసరం లేదు. ఆ నాయకులు ఎటువంటివారు- ఆంధ్ర`; aplegislature.assembly.27.06.1964: `ముగ్గురు ఉన్నారు. 1. ఉత్పత్తిదారు- రైతు. ఈ రైతులు కూడ చిన్నరైతు అయితే`. Most: aplegislature.assembly.A.000137_03.12.1964 (17; 10,763 w), aplegislature.assembly.A.000152_17.03.1965 (17; 4,482 w), aplegislature.assembly.A.000135_14.07.1964 (12; 3,254 w), aplegislature.assembly.A.000153_22.03.1965 (11; 4,164 w), aplegislature.assembly.A.000122_02.03.1963 (10; 4,139 w)
- auchithyam: apr_2023_april23_01: `్ని, గురు-శివభక్తిపారమ్యాలను, కవితా- వైశిష్ట్యాన్ని, సోపపత్తికంగా చర్చించడం ఈ వ్య`; apr_2023_april23_05: `ు వెలుగుచూస్తూంటాయి. ఈ వ్యాసం సుప్రసిద్ధ- నవలారచయిత, వివిధ విశిష్టపురస్కారాల స్వీ`; apr_2023_april23_06: `పల్లిపట్టు- కవిత్వనేపథ్యం:`. Most: vol2_issue1_jan2021_chsrilakshmi (16; 1,325 w), nov_2023_november23_13 (15; 3,587 w), jan_2024_january24_01 (14; 4,315 w), jan_2024_january24_12 (14; 2,640 w), oct_2024_october24_03 (14; 3,218 w)
- factly: 12250: `.ఫాక్ట్ (నిజం): భారత్- చైనా సరిహద్దు వెంబడిగా ఉన్న గోడని `; 12250: `వీడియో యూట్యూబ్ లో లభించింది. భారత్- చైనా సరిహద్దు వెంబడిగా ఉన్న గోడని `; 17844: `): ఫోటో బీహార్ రాష్ట్రం లోని ‘భాఘల్పూర్- పిర్ పైంటి’ ప్రాంతాల మధ్య ఉన్న NH-`. Most: 42576 (9; 325 w), 31538 (6; 237 w), 44916 (5; 807 w), 26407 (4; 326 w), 36807 (4; 99 w)
- assembly_debates: in.ernet.dli.2015.442552: `కున్నాయి. ఇందులో ఆంధ్రప్రదేశ్ కు- పూర్వపు హైదరాబాద్ రాష్ట్రానికి- కృష్ణ`; in.ernet.dli.2015.442552: `ున్నది. నీటిపారుదల సౌకర్యములు కలిగించే- ఉద్దేశ్యములు రెండువిధాలుగా ఉంటవి. ఒకటి మనక`; in.ernet.dli.2015.442561: `్టాటిస్టికల్ ఆర్గనైజేషన్ చాలా పెంపుచేశారు- ఇప్పుడు ఇంకా పెంపుచేసుకొని వెళ్ళవలసిన`. Most: in.ernet.dli.2015.442794 (9; 3,792 w), in.ernet.dli.2015.442606 (7; 9,767 w), in.ernet.dli.2015.442561 (6; 5,946 w), in.ernet.dli.2015.442668 (6; 7,013 w), in.ernet.dli.2015.443101 (6; 3,661 w)
- oldfont_books: auth_8608dee8: `టం ఆయన డిక్షనరీలో లేకపోవటంతో, సహాయ- సహకారాల కోసం రాష్ట్రం నలు దిశల నుండి `; auth_8608dee8: `ని, కళారూపాలను రూపొందిస్తున్న కవులు- రచయితలు-కళాకారులకు చేయూతనిస్తున్నారు.`; auth_8608dee8: `్నట్టు పైకి కన్పిస్తుందో, ఆదే వర్గం- బ్రిటీషు సామ్రాజ్యవాదులు ‘ విభజించి-పా`. Most: tslc_9a491d43 (17; 38,338 w), auth_8608dee8 (7; 57,836 w), tslc_22193938 (2; 16,158 w)
- oldfont_books_ocr: auth_4109ff57: `నవంబరు 18, ఆంధ్రజ్యోతి- వివిధ; మరొకటి చిరునవ్వులనూ రాలుస్తా`; auth_4109ff57: `ంలో కలసి రచించిన దీర్ఘకావ్యం 'అతడు- ఎడారి గాలిని తింటున్న`; auth_4109ff57: `పాళీ - రాత, రుధిరం- చరిత`. Most: tslc_0f49e401 (75; 65,889 w), tslc_dd2ca877 (33; 69,357 w), ia_20240407_20240407_0556 (21; 9,112 w), tslc_41606636 (15; 70,749 w), ia_sila_silpam_nuvve_peddi_sambasivarao (7; 21,011 w)
- ocr_books_drama: dli.ministry.27867: `పిలిచితివి? జ్వాల- ఓరీ! నన్నీ గంగను దాఁటించెదరా?`; dli.ministry.27867: `డి గంగాదేవి వెడలి తీరముఁజేరి) / గంగ- ఓసీ! నీవెవతెవు? నన్ను దూషించితివే`; dli.ministry.27867: `నగరా? వినినవారు హేళనము సేయరా? / వలీల- అంతగాక! స్వేచ్ఛాను సారముగ విచ్చలవిడి`. Most: in.ernet.dli.2015.385642 (229; 9,946 w), in.ernet.dli.2015.388100 (196; 7,571 w), in.ernet.dli.2015.328669 (171; 18,970 w), in.ernet.dli.2015.371778 (166; 5,396 w), in.ernet.dli.2015.333269 (146; 9,372 w)
- wikibooks: 3021: `ers; మొదటినీరు (= సముద్రం) / -- మున్- అన్న ధాతువుకు ముందు, తొలి అన్న అర్`; 3107: `అందరూ శ్రీవైష్ణవులే- బుట్టెడు రొయ్యలు మాయ మయాయి.`; 3147: `ీ ప్రతి వ్యక్తి వయస్సు ఉడిగాక మరణిస్తాడు- రోగీ, వైద్యుడు, వాడి పెళ్ళాం కూడా`. Most: 3565 (12; 50 w), 3021 (4; 803 w), 3276 (3; 48,792 w), 3235 (2; 231 w), 3107 (1; 587 w)
- ammanudi: 2018_vol-4_issue-03: `ికి పలు పేర్లున్నాయి. తెలుగు, కన్నడం- యక్షగానం తమిళం- కుఱవంజి – మలయాళం - కథా`; 2018_vol-4_issue-04: `ుక్తేశ్వరరావుగారు తన ప్రభుత్వ సర్వీసులో- గ్రూపు-1 అధికారిగా, సిటిఓగా,డిప్యూటీ`; 2018_vol-4_issue-09: `ీదే కాక చదువు మీద కూడా ఆసక్తి సన్నగిల్లుతుంది- ప్రసిద్ధ విద్యావేత్త డి.యస్. కొఠారి.(త`. Most: 2019_vol-5_issue-11 (17; 16,662 w), 2019_vol-5_issue-05 (5; 18,992 w), 2019_vol-5_issue-09 (5; 18,147 w), 2019_vol-5_issue-01 (4; 17,151 w), 2018_vol-4_issue-12 (3; 17,391 w)
- wikiquote: 1814: `్రేమ ఇంద్రధనుస్సు అయితే ఆ ఏడు రంగులూ- ఆకర్షణ, అవగాహన, తాదాత్మ్యత, స్పర్శ, `; 1831: `ెండింటిలోని లక్షణాలు కొద్దిగా లేకపోలేదు- ఏవోకొలది అవలక్షణాలతో పాటు తెనుగు పొంది`; 1887: `ఆ లోకం లో కూడా ఆనందం అంటే.. - ఐక్యం- పువ్వుల వాసనలో.. రంగుల కాంతి తో ఐక్యం`. Most: 4962 (4; 114 w), 1887 (2; 760 w), 1814 (1; 190 w), 1831 (1; 488 w), 1891 (1; 139 w)
- sahithivani: 1832: `వచన కవిత్వం- వస్తు వైవిధ్యం (2001)- డా. పోల బాల `; 1832: `వచన కవిత – వస్తు వైవిధ్యం- సాహిత్యం- వస్తువు-శీతాకాలం రాత్రి- కొం`; 1832: `తర్లోకాలు, సామాజిక సంఘర్షణలు, ఉద్యమాలు- ఇటువంటివే ముఖ్య రచనా వస్తువులయ్యాయి.” (`. Most: 1832 (30; 4,585 w), 3776 (6; 1,454 w), 2063 (5; 2,011 w), 4089 (4; 2,440 w), 4141 (4; 1,442 w)
- blogs: spveerapaneni_3809541830502382825: `లోకి) కాపీ చేసుకోవాలి. తరువాత సెట్టింగ్స్- అబవుట్ ఫోన్- సిస్టం అప్‌డేట్ లోకి వె`. Most: spveerapaneni_3809541830502382825 (2; 267 w)

**letters spaced out (భా ర త దే శం)**

- wikipedia: 1129: `స భ ర న మ య వ`; 2764: `ని సులువుగా గుర్తుంచుకోవచ్చు. య మా తా రా జ భా న స ల గం యగణం కావాలంటే పై వాక్యంలో యతో`; 11566: `ఉదా: స రి గా మ ప ద ని స.`. Most: 91961 (9; 479 w), 294790 (8; 1,423 w), 430019 (7; 511 w), 106812 (2; 107 w), 108373 (2; 111 w)
- wikisource: ws_00019: `ును ఇవే మా ప్రణామశతసహస్రములు. వి ష య సూ చి క`; ws_00050: `ర ల అ త గ క న స`; ws_00050: `ర ల అ త గ క న`. Most: ws_00374 (85; 6,523 w), ws_00266 (12; 1,451 w), ws_00419 (12; 11,537 w), ws_00171 (11; 5,390 w), ws_00050 (9; 17,063 w)
- ocr_books: dli.language.2039: `భా గ వ త సా ర ము.`; in.ernet.dli.2015.328359: `భా గు రా య ణు ని ఆ లో చ న / చింతాకులబుద్ధియయ్యెను. "ఈ కొఱ`; in.ernet.dli.2015.328621: `ల వ ణ రా జు క ల / నిండుకొలువున లవణుడను రా`. Most: in.ernet.dli.2015.390929 (98; 20,542 w), in.ernet.dli.2015.373345 (68; 8,890 w), in.ernet.dli.2015.372216 (44; 1,071 w), in.ernet.dli.2015.497375 (33; 19,920 w), in.ernet.dli.2015.330408 (25; 802 w)
- wikisource_unproofread: wsun_0011058_Sri_Mahabagavathamu_Vol_1: `-: భ గో ళ వి ష య ము :- / ఆ. కమలజాండ మధ్యగతుఁ డైన సూ`; wsun_0011760_Ganavidyavinodini: `ఆరోహణము- స రి మ ప ద స`; wsun_0011760_Ganavidyavinodini: `అవరోహణము-స ని ప మ గ మ రి స`. Most: wsun_0174227 (27; 23,290 w), wsun_0170728 (22; 85,459 w), wsun_0171993 (10; 13,173 w), wsun_0201914_by (9; 6,621 w), wsun_0085680_Chaatu_Padya_Manimanjari_Vol_2 (8; 20,595 w)
- wikisource_unproofread_pictures: sets_1_2_wsun_0034718_Satya_harishchandriiyamu: `చ ల్లా రా మలిం గ య్య గా రి వి ర చి త ము`; sets_1_2_wsun_0035522: `-: మా దా నా య ని ఉ మా మ హే శ్వ ర శా స న ము :-`; sets_1_2_wsun_0035522: `కొ ల ని గ ణ ప తి దే వుఁ డు 247`. Most: sets_5_wsun_0171876_1972_750_P (26; 28,540 w), sets_4_wsun_0175271 (23; 24,327 w), sets_8_wsun_0135911 (13; 2,651 w), sets_1_2_wsun_0227330_Chandamama_1948_07_merged (9; 15,519 w), sets_3_wsun_0227328_Chandamama_1948_01_merged (8; 22,389 w)
- assembly_proceedings: aplegislature.assembly.A.000083_11.03.1960: `ేశాల మీద అహార పదార్థాలకు కూడా ఆ ధా ర ప డే జా తి గా బ్రతకడం ఈ భారతదేశానికి అంత గౌ`; aplegislature.assembly.A.000085_29.02.1960: `్ సిద్ధాంతము ఎట్లా ఉన్నదంటే - భా ర త దే శా ని కి రు. 4800 కోట్లనుంచి రు. 12 వే`; aplegislature.assembly.A.000116.30.07.1962: ` అంత బాగా రావటాని వీలువుండదు. చె రు వు లో ని నీ టి కి న ది లో ని నీ టి కి చాలా భేదం వుంటుంది. వీటి`. Most: aplegislature.assembly.A.000083_11.03.1960 (1; 2,195 w), aplegislature.assembly.A.000085_29.02.1960 (1; 2,828 w), aplegislature.assembly.A.000116.30.07.1962 (1; 6,958 w), aplegislature.assembly.A.000116.31.07.1962 (1; 8,790 w), aplegislature.assembly.A.000132_06.03.1964 (1; 4,761 w)
- auchithyam: apr_2026_april26_04: `ఖ ఙ జ ౙ ఞ ట ణ బ ఱ ల (సుబ్బారావు, సంజ్ఞ 15) అని సూ`; vol4_issue3_march2023_march23_14: `, స ససనిని ద మ \|\| మ స ని ద ద మ \|\| , మదానిదా మ గ \|\| రీ గ రి గ`; vol4_issue3_march2023_march23_14: `; , స గ రి ని ద ని \|\| ని స మ మా మ \|\| , మగామ ద ని`. Most: vol4_issue3_march2023_march23_14 (2; 1,328 w), apr_2026_april26_04 (1; 2,368 w)
- assembly_debates: in.ernet.dli.2015.442552: `గనుక, సిద్ధేశ్వరము ప్రాజెక్టు అ వ స ర మ నే వా రు`; in.ernet.dli.2015.442637: `ిలో ఉంచుకుంటున్నదా? లేదు. ప్ర జా వ స రా ల ను చూడకుండా ఎక్కడో వారికి కావలసి`; in.ernet.dli.2015.442654: `ఆం ధ్ర రా ష్ట్ర శా స న స భా కా ర్యా ల యం`. Most: in.ernet.dli.2015.442897 (3; 4,108 w), in.ernet.dli.2015.442552 (1; 9,294 w), in.ernet.dli.2015.442637 (1; 3,328 w), in.ernet.dli.2015.442654 (1; 4,318 w), in.ernet.dli.2015.442759 (1; 2,690 w)
- oldfont_books_ocr: tslc_41606636: `స భ ర న మ య వ - అనే గణాలతో ఉన్న మత్తేభ పద్య`; tslc_41606636: `మ స జ స త త గ`; tslc_41606636: `భ ర న భ భ ర వ గణాలతో పాదానికి 20 అక్షరాలతో `. Most: tslc_41606636 (16; 70,749 w)
- ocr_books_drama: dli.ministry.29426: `మా నా ప మా న నా ట క ము.`; dli.ministry.29426: `వి లా స ధ రు సి బి ర ము.`; dli.ministry.30740: `అ ను బ ర ధ ము 6. / రంభ:- బేహగురాగము - ఏకతాళము`. Most: in.ernet.dli.2015.392432 (67; 1,601 w), in.ernet.dli.2015.333269 (9; 9,372 w), in.ernet.dli.2015.329855 (8; 3,571 w), in.ernet.dli.2015.333197 (4; 4,743 w), in.ernet.dli.2015.371904 (4; 2,514 w)
- wikibooks: 3542: `సా రీ గా మా పా దా నీ సా`; 3549: `ఈ స్వరములే సంజ్ఞలతో స రి గ మ ప ద ని అని చెప్పబడతాయి. వాటి శుధ్ధత్`; 3567: `లు పూర్తిగా ఉచ్చరింపబడునవి. ( స రి గ మ ప ద ని ) / కార్మారవి,గాంధారపంచమి,షడ్జక`. Most: 3585 (8; 243 w), 3595 (8; 385 w), 3586 (3; 283 w), 3589 (2; 329 w), 3542 (1; 267 w)

**same letter 4 or more times in a row**

- wikipedia: 1343: `ెను శ్రీమంతులు). (ఆ నరసింహినుకిిిిి ఈ నరసింహ రాయలుు సాటి, ఈ నరసిం`; 55567: `డండూడిడౌడడడడా`; 55567: `డండడడడ డండడండ డం! డడ!! డండమ్!!!`. Most: 436988 (10; 411 w), 367777 (3; 578 w), 112720 (2; 209 w), 55567 (2; 179 w), 103647 (1; 1,366 w)
- wikisource: ws_00119: `స్రగ్ధర – సానానానాన నానా, ననన ననననా, నాన నానాన నానా`; ws_00266: `12. సససస - రిరిరిరి - గగగగ - మమమమ`; ws_00266: `పపపప - దదదద - నినినిని - సససస`. Most: ws_00266 (44; 1,451 w), ws_00398 (8; 7,773 w), ws_00683 (8; 8,337 w), ws_00622 (4; 116,649 w), ws_01027 (4; 4,707 w)
- ocr_books: in.ernet.dli.2015.329148: `గుణ - (హహహహ యని నవ్వి) ఆహా! చంచలా! నీవు ద`; in.ernet.dli.2015.330987: `" మనిశ్రుతితారకములోఁబడి నది. అహహహహహ! మాభారతమునకు గర్ణపర్వమే యారంభ`; in.ernet.dli.2015.333110: `వస మనఁగ నొప్పెం దలఁపన్. 82 చ. ననననకౌతుకంబున ఘనస్థితి నాఁ డొనరించ`. Most: in.ernet.dli.2015.333291 (4; 2,868 w), in.ernet.dli.2015.329148 (1; 6,952 w), in.ernet.dli.2015.330987 (1; 4,551 w), in.ernet.dli.2015.333110 (1; 7,547 w), in.ernet.dli.2015.370862 (1; 413 w)
- wikisource_unproofread: wsun_0011760_Ganavidyavinodini: `రెఎఎఎఎఎ`; wsun_0048890_Tallapaka_pada_sahityam: `లచంద్ర నేఁ డిదిగో నీమహిమ / చ.1: దదదద దదదద దశరథ తనయా`; wsun_0048890_Tallapaka_pada_sahityam: `పదపద పదపద పారరో పవుంజులూ / చ.2: మమమమ్మ మమమమ్మ మన్నించుఁడు కపులార`. Most: wsun_0048890_Tallapaka_pada_sahityam (6; 581,518 w), wsun_0146432_1932 (3; 82,878 w), wsun_0214362_19230101_SangeetagoloBakavali_Telugu_PDF (2; 2,648 w), wsun_0011760_Ganavidyavinodini (1; 174 w), wsun_0087377_Kanakthara (1; 8,001 w)
- wikisource_unproofread_pictures: sets_1_2_wsun_0177052: `మత్తయై. 103 సీ. "తతతతామరసాక్షి, తలపంతమాడకు;`; sets_1_2_wsun_0177052: `పపపపాటలగంధి, పాటపాడు మొకింత;`; sets_1_2_wsun_0177052: `ససససారసహస్త, సరిదానవా నీవు;`. Most: sets_1_2_wsun_0177052 (5; 10,901 w), sets_4_wsun_0175271 (3; 24,327 w)
- auchithyam: aug_2023_august23_10: `తత తత్తా తతతత్తిన్ / సతతము సంతసమొసంగు సత్యవ`; aug_2024_august24_04: `సససస – సరిరిగ – సససస – సరిరిగ`. Most: aug_2024_august24_04 (2; 1,293 w), aug_2023_august23_10 (1; 1,058 w)
- oldfont_books_ocr: tslc_41606636: `గగగగగన ప్రతిమనున్తు మఖండిత చారుమార్`; tslc_41606636: `నరుదుగ, వ్రెక్కం, టిమౌలి, కగగగగగగన్`; tslc_41606636: `గాగగగగగగగగగగరంద,`. Most: tslc_41606636 (24; 70,749 w)
- wikibooks: 3542: `సససస రిరిరిరి గగగగ మమమమ పపపప దదదద `; 3542: `స రిరి. గగగ మమమమ పపపపప దదదదదద నినినినినినిని`. Most: 3542 (8; 267 w)

**same punctuation mark 6 or more times in a row**

- wikipedia: 853: `ాల దు:ఖపడి చేపెరింగించు వారును................"`; 859: `ెందమున / పరమ సుగ్యాన సంపద పొదలంగ........."`; 859: `అని చింతించి......`. Most: 119269 (63; 19,277 w), 166734 (51; 2,477 w), 152401 (31; 337 w), 112334 (23; 12,715 w), 182143 (20; 241 w)
- wikisource: ws_00005: `ించిన ప్రస్తావన ఇలా సాగింది: '........................... తోడో గులామీకే జంజీరౌే, బర్‌సా`; ws_00005: `నియా వాలో హిందూస్థాన్ హమారాహై .................................... షురూహువాహై జంగ్ హమారా`; ws_00005: `్ ఉఠో యే హిందూస్థానీ జాగ్ ఉఠో / ...................................... / తుమ్ నా కిసీకే ఆగే ఝుక్‌నా / జర`. Most: ws_00464 (720; 39,905 w), ws_00870 (262; 48,321 w), ws_00679 (178; 6,044 w), ws_00676 (162; 16,691 w), ws_00138 (144; 66,143 w)
- ocr_books: dli.language.2039: `ఁ గాలచక్రమింకను దొరల వలయునేమో ------ నేఁటివఱకును నన్నిచోడకవికాలమున`; in.ernet.dli.2015.328385: `వుంటారు......డైరెక్టరు ఉషాదేవికి చెపుతుంటాడ`; in.ernet.dli.2015.328385: `సంతోషం వస్తుందేమో...... ఇంతకీ బాబెక్కడ? అరు : లేడూ...`. Most: in.ernet.dli.2015.373508 (190; 45,094 w), in.ernet.dli.2015.333557 (57; 13,057 w), in.ernet.dli.2015.370770 (40; 59,925 w), in.ernet.dli.2015.371713 (40; 5,168 w), in.ernet.dli.2015.372587 (39; 7,117 w)
- wikisource_unproofread: wsun_0000000: `నది. పెండ్లము, పైఁగా పిల్లఁడు .........`; wsun_0011058_Sri_Mahabagavathamu_Vol_1: `తెలతెలవాఱిన వనముల ...... దిగ్వితానము నిండెన్ 10-ఉ-998`; wsun_0011058_Sri_Mahabagavathamu_Vol_1: `అచ్చట విప్రసూనుఁడు...... 5-1-137`. Most: wsun_0172160 (591; 50,605 w), wsun_0172159 (136; 49,460 w), wsun_0171760_Viakarana_Parijathamu (79; 36,569 w), wsun_0172012 (57; 17,046 w), wsun_0171785 (30; 16,605 w)
- wikisource_unproofread_pictures: sets_1_2_wsun_0041332_Prastutha_Bhoosamasyalu_Hyderabad_Samsta: `గల ఉద్యోగములో ప్రవేశించవచ్చును.........ఉపయోగించువారలకు న్యాయమైన ధరయన `; sets_1_2_wsun_0070381_Chatu_Padya_Ratnakaramu_Deepala_Pichchay: `ప్రణయకుసుమము...............ఉపాధ్యాయ హరిహరుని కావ్యమువలె ద`; sets_1_2_wsun_0070381_Chatu_Padya_Ratnakaramu_Deepala_Pichchay: `ే వారికాజబ్బు నిమ్మళించవచ్చును.........ఆడపిల్లల నోములు,`. Most: sets_5_wsun_0213834 (100; 11,843 w), sets_3_wsun_0220736 (26; 159,314 w), sets_7_wsun_0138693_GUNTURU_ZILLA_KAIFIYYATHULU_MAR_1990_VOL (14; 7,473 w), sets_1_2_wsun_0213714 (12; 12,979 w), sets_1_2_wsun_0152574_Grandhalaya_Sarvasvamu_Vol_11_No_3_1937 (9; 5,369 w)
- assembly_proceedings: aplegislature.assembly.A.000066_01.12.1958: `ి ఒకే సభ్యుడు మాట్లాడారు. ఇంకా...............`; aplegislature.assembly.A.000075_31.07.1959: `10 వ పేజీలో) / ఇందులో కొంత భాగము.........అమ్మబడగలవు" తర్వాత ఈ క్రింది వ`; aplegislature.assembly.A.000077_14.12.1959: `్త్రీలకు హరిజనులకు ప్రత్యేకంగా...... పంచాయతీ ఎన్నికలలో ఏమి జరుగుతు`. Most: aplegislature.assembly.A.000088.08.12.1960 (3; 8,096 w), aplegislature.assembly.A.000134_16.03.1964 (3; 8,419 w), aplegislature.assembly.A.000135_14.07.1964 (3; 3,254 w), aplegislature.assembly.A.000090_12.07.1960 (2; 1,524 w), aplegislature.assembly.A.000108.14.03.1961 (2; 12,653 w)
- auchithyam: apr_2023_april23_06: `దుక్కమే ఏడుస్తుంటది”...... అంటూ వ్రాసిన “యాలై పూడ్సింది”`; apr_2025_april25_07: `హింసవాదం నేర్పర మాకూ సోదర భావం...... "(చంద్రబోస్ గీతాలు, 2005 : 88`; aug_2023_august23_02: `“........... సర్వాత్మకుడు మహావిభవుడు విష్ణ`. Most: vol3_issue7_july2022_july22_03 (90; 842 w), jul_2025_july25_02 (7; 2,601 w), jun_2024_june24_03 (7; 4,091 w), aug_2023_august23_02 (5; 2,922 w), jul_2023_july23_09 (5; 2,281 w)
- assembly_debates: in.ernet.dli.2015.442582: `ిషయంలో మంత్రిగారు ఏమి చెబుతారో...... / మిస్టర్ స్పీకర్ : మంత్రిగారు `; in.ernet.dli.2015.442601: `్ వాలా వంటి ప్రఖ్యాత రజాకార్లు......`; in.ernet.dli.2015.442604: `ింకా అనేకవిధాలుగా యీ హరిజనులకు...... / శ్రీ గోపిడి గంగారెడ్డి: 11 జి`. Most: in.ernet.dli.2015.442985 (3; 7,831 w), in.ernet.dli.2015.442604 (2; 7,510 w), in.ernet.dli.2015.442729 (2; 4,123 w), in.ernet.dli.2015.443027 (2; 4,744 w), in.ernet.dli.2015.443099 (2; 2,786 w)
- oldfont_books: auth_8608dee8: `నా ముస్లింలే సమరశీల శక్తులుగా(...........) అవతరిచారనీ చెప్పాడు. కనుకనే `; auth_8608dee8: `గూర్ రచించిన ‘ భారతీయ తీరాలు’(.........)అన్న విశిష్ట కవితను మననం చేసు`; tslc_3ac9febb: `ణ డా. వి. తివ్రేణి నా చిరునామా..........................................120`. Most: tslc_3e6fbf57 (80; 74,877 w), tslc_35a4f1e1 (12; 23,923 w), tslc_bf277f09 (7; 23,159 w), tslc_3ac9febb (6; 19,523 w), tslc_9a491d43 (4; 38,338 w)
- oldfont_books_ocr: tslc_41606636: `--------స్వదత్తం ప`; tslc_41606636: `------ జిత్వో పాన్తరమన్న`; tslc_41606636: `--------- సూను రస్య పరభూప ద`. Most: tslc_41606636 (181; 70,749 w)
- ocr_books_drama: dli.ministry.28667: `జాలక............ / ఈశ్వర:--ఏమాయెను? / నారద:- మహేశ్`; in.ernet.dli.2015.328669: `అదేంటి సెప్మా......`; in.ernet.dli.2015.328669: `వ్రాయించి తగువిప్రవరుల కావించి............... / తగుభంగిసారంగధరునకుఁ దగిన, చిగ`. Most: in.ernet.dli.2015.388100 (17; 7,571 w), in.ernet.dli.2015.328669 (5; 18,970 w), in.ernet.dli.2015.330219 (5; 4,114 w), in.ernet.dli.2015.390036 (5; 7,501 w), in.ernet.dli.2015.329698 (2; 2,947 w)
- wikibooks: 1699: `అనగనగా ఒక ఊళ్లో ఒకావిడ వుండేది......" అంటూ ప్రారంభించి, ఒక ప్లాట్ `; 2508: `ుటల సంఖ్యలను ఇవ్వడం జరిగింది. ....................... ఎల్లంకి భాస్కర నాయుడు.`; 2508: `తా మూర్తులు, ఎద్దు రూపం లోనిది.......నందీశ్వరుడు, కోతి రూపం లోనిది `. Most: 2508 (12; 9,742 w), 3181 (11; 6,549 w), 3095 (8; 5,557 w), 3116 (5; 679 w), 3135 (5; 2,109 w)
- ammanudi: 2018_vol-4_issue-03: `సు, లిక్షా రజస్సు, సర్షపం, యవం......`; 2018_vol-4_issue-09: `ఇంద్రియం +విషయం+ జ్ఞానం...... ఈ మూడింటి సంయోగమే స్పర్శ.`; 2019_vol-5_issue-08: `చే / గురువుల నుంచి విన్నాను కానీ......అప్పటి కాలంలో విరివిగా వస్తున్`. Most: 2018_vol-4_issue-03 (1; 16,974 w), 2018_vol-4_issue-09 (1; 18,517 w), 2019_vol-5_issue-08 (1; 16,779 w), 2019_vol-5_issue-10 (1; 17,029 w)
- wikiquote: 1787: `న్నట్లు తండ్రి అర్థం చేసుకోడు .............అస్కార్ వైల్డ్`; 1787: `తల్లిని తండ్రి గౌరవించు. ....................... బైబిల్`; 1787: `తల్లిని మించిన దైవము లేదు ................తెలుగు నానుడి`. Most: 5134 (37; 492 w), 4843 (23; 308 w), 5174 (17; 223 w), 4688 (13; 338 w), 4494 (11; 456 w)
- blogs: spveerapaneni_8337532955363648193: ` కార్యకలాపాలకి, స్కూలు విద్యకి.......మన దేశంలో చెప్పాలంటే, హైస్కూలు`. Most: spveerapaneni_8337532955363648193 (1; 684 w)

**Telugu word over 30 characters**

- wikipedia: 1163: `నలినీ బాంధవభానుతప్తరవికాంతస్యందినీహారకందళచూ:`; 1170: `అనవినివేటువ్రడ్డయురగాంగనయంవలెనేయివోయభ / గ్గన దరికొన్న హుతాశన కీల యనంగ`; 1328: `అమరేంద్రాశకుబూర్ణచంద్రుడుదితుండైనట్లునారాయణాం`. Most: 63700 (13; 465 w), 118887 (10; 1,570 w), 164656 (9; 2,164 w), 98234 (6; 1,331 w), 115439 (5; 126 w)
- wikisource: ws_00001: `ాళిదాసు తమవారని నిశ్చయించిరి. మహాష్ట్రురాలుఝొరావరీమనుష్యులగుటచే మహాకవి తమవాఁడేయని నిశ్చయించిర`; ws_00005: `్రికలను కాల్చివేశారు. పత్రికా కార్యాలయంలోవిధ్వంసాన్నిసృష్టించారు. మౌల్వీ బాఖర్ కుటుంబానికి చెం`; ws_00012: ` రమారమి ఇరువది యైదేండ్లక్రింద శ్రీరామలింగారెడ్డిగారీచిన్నపొత్తమును ప్రకటించుకొనునధికారమును ప్రీత`. Most: ws_00753 (275; 79,235 w), ws_01168 (200; 71,698 w), ws_00221 (195; 19,029 w), ws_00218 (189; 29,763 w), ws_00399 (186; 61,325 w)
- ocr_books: dli.language.2039: `దళవిలసన్మదీయకరతామరనద్వయయోజితాంజలిన్" / "అనుపమకార్ముకాదివివిధాయుధవిద`; dli.language.2039: `రను జనఘోషముచ్చరితమయ్యెమరుచ్చలితోచ్చవీచిని`; dli.language.2039: `నకతరలీలదాల్చెనరుణద్యుతినుద్యతమైత్రిశాఖమై`. Most: in.ernet.dli.2015.371077 (164; 29,083 w), in.ernet.dli.2015.388247 (156; 27,323 w), in.ernet.dli.2015.373268 (154; 9,112 w), in.ernet.dli.2015.371083 (147; 28,915 w), in.ernet.dli.2015.371076 (144; 32,559 w)
- wikisource_unproofread: wsun_0016024_BalaRamayanamu: `ాక. / మాయా- ఇదిగో ! పరశురాముఁడు సహహస్తాస్ఫాల్యమానమార్జనామనోహరంబగు`; wsun_0016024_BalaRamayanamu: `ించుఁజుమీ! / పర- (నవ్వి) అబ్బో! రాజుగారికింగలవర్ణాశ్రమధర్మవివేకము!`; wsun_0016024_BalaRamayanamu: `ధారానికృత్తజననీకంఠసీమా! మూర్ధాభిషిక్తమూర్ధరుధిరజలనివాపాంజలి తర్పిత`. Most: wsun_0081630_Uttara_Ramayanamu_Kankanti_Paparaju (138; 18,302 w), wsun_0170971 (100; 36,806 w), wsun_0069463_Shabda_Ratnakaram (94; 30,412 w), wsun_0161712 (64; 20,872 w), wsun_0172271 (53; 12,178 w)
- wikisource_unproofread_pictures: sets_1_2_wsun_0034718_Satya_harishchandriiyamu: ` / హరి- (పరికించి) సూతుఁడా! ఇది ప్రశాంతమైనమున్యాశ్రమోపాంతభూమియే. చూడు`; sets_1_2_wsun_0035522: `వారెవ్వరు నున్నట్లుగన్పట్టదు. రెడ్డిప్రభువులరాజ్యకాలపరిమాణమును దెలుపు చాటుసీసపద్యమొకటియున్నద`; sets_1_2_wsun_0035522: `డనవేమాధిపురాజ్యభారభరణవ్యాపారదక్షుండు పె`. Most: sets_3_wsun_0190826 (99; 734 w), sets_4_wsun_0178072 (95; 22,596 w), sets_8_wsun_0197711 (81; 6,405 w), sets_4_wsun_0191402 (78; 9,250 w), sets_5_wsun_0176282 (75; 5,908 w)
- assembly_proceedings: aplegislature.assembly.A.000066_01.12.1958: `వామ్యవిధానంలో జిల్లావోర్డులను పునరుద్ధరిద్దామనుకొంటున్నప్పటికీ, వాటికి ఒక కొత్తరూపాన్ని అంది`; aplegislature.assembly.A.000070_10.03.1959: `రావు గారిని అదేవిధముగా యీనాడు కోరవలసివచ్చిందేమోననిపిస్తున్నది. ఈ`; aplegislature.assembly.A.000116.30.07.1962: `ప్రభుత్వంతో సహకరించిచేయూతనిచ్చినందుకువారికిఅభినందనలు తెలుపుతున్నాను. మొదటిసమావేశంల`. Most: aplegislature.assembly.A.000122_27.02.1963 (2; 7,210 w), aplegislature.assembly.A.000066_01.12.1958 (1; 1,765 w), aplegislature.assembly.A.000070_10.03.1959 (1; 4,050 w), aplegislature.assembly.A.000116.30.07.1962 (1; 6,958 w), aplegislature.assembly.A.000118.17.12.1962 (1; 2,447 w)
- auchithyam: apr_2023_april23_01: `పశతకంలో ఈ కవివృషభుడు పోషించిన భాషాసాహిత్యరహస్యకళానిధిత్వాన్ని, గురు-శివభక్తిపారమ్యాలను, కవి`; apr_2025_april25_06: `పృథులశౌర్యుఁడుమేరుధైర్యుఁడునందితార్యుఁడుకందుకూరిజనార (సు.వి 3త్రిపుట)`; apr_2026_april26_03: `నీకుంబిడ్డఁడసుమ్ముజ్ఞాపకముగొంటే సూర్యనారాయణా॥ (సీతారామాచార్యు`. Most: vol3_issue11_october2022_october22_Special_Issue_02 (20; 1,961 w), apr_2026_april26_03 (3; 2,028 w), jan_2024_january24_01 (3; 4,315 w), jan_2024_january24_03 (3; 1,512 w), jul_2024_july24_03 (3; 4,913 w)
- assembly_debates: in.ernet.dli.2015.442552: `ంతా సస్యశ్యామలముగాఅభివృద్ధికి తెచ్చుకోడానికిఅవకాశములున్నప్పుడు ప్రభుత్వము కేంద్రప్రభుత్వమును`; in.ernet.dli.2015.442557: `ామికానికి విరుద్ధమైన పద్ధతిలో వ్యవహరిస్తున్నటువంటిప్రభుత్వంపైన కించిత్తయినా విశ్వాసం ప్రకటిం`; in.ernet.dli.2015.442557: `ున్నట్లు చెప్పుతున్నారు. కాని నేనుకొన్నినిదర్శనాలుచెప్పతున్నాను బందరుమునిసిపల్ ఎన్నికలలో, కాం`. Most: in.ernet.dli.2015.442557 (5; 9,018 w), in.ernet.dli.2015.442563 (2; 3,468 w), in.ernet.dli.2015.442691 (2; 1,174 w), in.ernet.dli.2015.442743 (2; 2,740 w), in.ernet.dli.2015.442763 (2; 5,826 w)
- oldfont_books: tslc_bf277f09: `ెను మేమే ఇంట్లో దాచుకొని నీతో అబద్దాలాడుతున్నామనుకొంటున్నావురా ఏంది?`; tslc_bf277f09: `అన్తల్నెఇంకొకఅబ్బాయ్తనఫ్రెండ్తోటి కలసి స్కూల్కివస్తూ`; tslc_bf277f09: `సార్కొడ్తరేమోసార్, నీయమ్మనిన్నసైన్మకిపోతిమిసదువుతానికి టైమ్లేకపాయే.... బోయ్ 2 బోయ్ 1`. Most: tslc_bf277f09 (4; 23,159 w)
- oldfont_books_ocr: tslc_41606636: `క్రమనఖరాయుధుండహితకంజవనోన్మదకుంజరుండుస`; tslc_41606636: `ద్విమలగుణాభిరాముడుపవిత్రచరిత్రుడుఘౌఘదూరుడు`; tslc_41606636: `విమతం శ్రీకాకతీబేతరసనసచివంవైజదండాధినాథః / సవరణలు : 1) నాల్గవ పాదంలో 'కా`. Most: tslc_41606636 (142; 70,749 w), tslc_dd2ca877 (1; 69,357 w)
- ocr_books_drama: dli.ministry.27867: `రాజకీయో ద్యోగిఁగనుండి, తర్వాత న్యాయవాదిపరీక్షలయందుత్తీర్ణుఁడై, బలారి`; dli.ministry.30642: `ఆబిబ్బోకవతియుబ్బినగబ్బిచనుగుబ్బలం జూచిఁ నిబ్బరము వీడి యబ్బురవడి`; dli.ministry.30740: `రాజకీయో ద్యోగిఁగనుండి, తర్వాత న్యాయవాదిపరీక్షలయందుత్తీర్ణుఁడై, బలారి పురవరమున న్యాయవాదిగ వఱ`. Most: in.ernet.dli.2015.332227 (27; 730 w), in.ernet.dli.2015.390036 (14; 7,501 w), in.ernet.dli.2015.329855 (8; 3,571 w), in.ernet.dli.2015.330011 (8; 1,753 w), in.ernet.dli.2015.333185 (7; 6,140 w)
- wikibooks: 3260: ` వారితో స్నేహభావమున మెలంగుము. భీష్మద్రోణకర్ణాశ్వత్థాములుండిరిగదా యని యుద్ధమునకు సిద్ధుడవగుచుంట`; 3268: `గ. / ఇది శ్రీ పరమేశ్వరకరుణాకలితకవితావిచిత్రకేసనమంత్రిపుత్ర సహజపాండిత్య పోతనామాత్య ప్రణీత`; 3268: `చక్రం। ఉతి ప్యసాంబుజకరంగిరిమా / హకృచ్ఛాన్నాలాయరాఖిలగురోభగవన్నమస్తే.`. Most: 3492 (44; 366 w), 3571 (20; 196 w), 3430 (19; 174 w), 3449 (19; 300 w), 3542 (19; 267 w)
- wikiquote: 5373: `ండు యొక్క గుజ్జు, పీచు, టెంక, అన్నియుఒకేవృక్షబీజమునుండికలుగునటుల, చేతనమును, జడమును, ఆధ్యాత్మకమ`. Most: 5373 (1; 39 w)
- sahithivani: 1832: `కవిలేదారచయితతీసుకునేవస్తువుస్థలకాలాలను, వయస్సును, ఇంద్రియానుభూతులను `. Most: 1832 (1; 4,585 w)

**unbroken string over 45 characters**

- wikipedia: 3335: `కు, కర్ణాటక సంగీతానికి ప్రధాన కేంద్రమైంది.sfn\|Vriddhagirisan\|1942\|pp=62–65రఘునాథ నాయకుడు శ్లేషాలంకారంలో దిట్ట.`; 4464: `హిత్యం వృద్ధి చెందింది.ఇందులో పదము,దరువు,జావళీలు,హెచ్చరిక,అర్థచంద్రికలు,అర్థపద్యములు,తిల్లానా రూపంలో సృజన చేశారు.`; 38417: `్పించాడు. మొదటి సినిమా తరువాత "తండ్రులు-కొడుకులు","కులగోత్రాలు","స్వర్ణగౌరి","మంచి మనిషి" మొదలగు చిత్రాలలో అవకాశ`. Most: 85246 (20; 432 w), 74150 (11; 4,291 w), 164656 (6; 2,164 w), 378629 (6; 333 w), 106870 (5; 1,561 w)
- wikisource: ws_00019: `్యదండియనుశాసన మిక్కడ నాగలేదు. / ---------------------------------------------------------------------- / *ఈ వాక్యముల నిట్లుగా చదువుడు:`; ws_00019: `బునుం, బురుషశూన్యంబును, వివాహ కాలోచితవృత్తస్తనభారవివిధనిలాసవిప్రవనకన్యాయసనాధంబును, విశ్రామస్థలంబును వైన యొక్క తమ`; ws_00025: `సికమతములకుఁ గలభేదము - కావ్యము సృష్టియేనా?—కవిబ్రహ్మ—కావ్యనిర్మాత—కావ్యకారుఁడు, రాజశేఖరకవిరాజుమతము - సహజ, ఆహా`. Most: ws_00753 (55; 79,235 w), ws_00967 (45; 10,596 w), ws_01125 (44; 17,171 w), ws_00248 (42; 35,214 w), ws_00237 (37; 43,086 w)
- ocr_books: in.ernet.dli.2015.328716: `్తులప్రవర్తన లర్థముగావు కాలమె / ట్లొరగునొ?బండ్లునోడలగునోడలుబండ్లగునొక్కొకప్పుడున్. నెయ్యెము, తియ్య మాసపడు నేర్పర`; in.ernet.dli.2015.328716: `భయసంభ్రమముల్ వెనుకాడనొద్దికల్ మున్నుగనేఁగుదెంచినృపుమ్రోలఁగరమ్ములుమోడ్చినిల్చెభూ భృన్నయనాగ్రముల్ వెలువరించిన వ`; in.ernet.dli.2015.328716: `ెతమముద్దున్ ముందు చెల్లింతురా వలెనంచున్‌బలుమాఱునొక్కిపలికెన్‌భ్రాతృప్రియుండాదటన్ అలవోకన్ దనతప్పు లొప్పుకొనిబ్ర`. Most: in.ernet.dli.2015.371083 (26; 28,915 w), in.ernet.dli.2015.371077 (25; 29,083 w), in.ernet.dli.2015.373268 (16; 9,112 w), in.ernet.dli.2015.373175 (13; 10,411 w), in.ernet.dli.2015.372372 (10; 28,697 w)
- wikisource_unproofread: wsun_0016024_BalaRamayanamu: `వలయంబునుననియంత్రితసారసారావకలితదిశాసీమాంతంబునగు హేమంతము రావ- ఆఁ ! హేమంతమా ! ద`; wsun_0016024_BalaRamayanamu: `తుహినసరణిసారణీపూర్యమాణమందాకినీచంద్రభాగాదినదీసార్థమంధరిత విస్తా`; wsun_0016099_Balavyakaranamu018417mbp: `అంగిరుఁడు-అంగిరసుఁడు-ఉగ్రశ్రవుఁడు-ఉగ్రశ్రవసుఁడు -`. Most: wsun_0089682_Shuudrakamalaakaramu (21; 10,667 w), wsun_0121359 (17; 73,156 w), wsun_0081630_Uttara_Ramayanamu_Kankanti_Paparaju (14; 18,302 w), wsun_0177056 (12; 5,716 w), wsun_0196457_by (11; 3,673 w)
- wikisource_unproofread_pictures: sets_1_2_wsun_0035522: `హరవిలాసమునందుశ్రీనాథునితోదిప్పయసెట్టిపలికినట్లున్న`; sets_1_2_wsun_0035522: `ునపహరింపవలయునని అల్లాయుద్దీన్ చ్రకవర్తికాలములోమహమ్మదీయులువరంగల్లుపైకిజరిపినదండయాత్ర లెనిమిదింటియందును, ప్రతాపరుద్`; sets_1_2_wsun_0089908: `ిశారదుండవైననీకుం బ్రాకారగోపుర ద్వారవేదికాప్రాకారప్రఘాణకుట్టిమహట్టసౌధవీథీవిటం కంబులం గావ్యగోష్ఠీపరిహాసకథాబి`. Most: sets_3_wsun_0190826 (32; 734 w), sets_5_wsun_0176282 (14; 5,908 w), sets_4_wsun_0085928_Tulasyupakhyanamu_Chilakapati_Venkataram (12; 4,018 w), sets_1_2_wsun_0194273 (8; 7,625 w), sets_4_wsun_0191402 (7; 9,250 w)
- auchithyam: apr_2025_april25_06: `పృథులశౌర్యుఁడుమేరుధైర్యుఁడునందితార్యుఁడుకందుకూరిజనార (సు.వి 3త్రిపుట)`; aug_2025_august25_09: `ిగ్రహ లక్షణాలతో పోలి ఉన్నాయని https://www.indian-heritage.org/temple/devunigutta.html పేర్కొంది.`; jan_2024_january24_03: `రాక్రమాలను వర్ణించే సందర్భంలో ՙకుఠారకృత్తరిపురాట్కంఠ-స్రుతాసృఙ్నదీజలసంసిక్తజయేందిరాస్యము మహాశౌర్యంబు సామాన్యమే՚ అనే సు`. Most: apr_2025_april25_06 (1; 3,642 w), aug_2025_august25_09 (1; 2,318 w), jan_2024_january24_03 (1; 1,512 w), jul_2024_july24_13 (1; 2,922 w), jul_2025_july25_07 (1; 2,480 w)
- factly: 30023: `క్ ని ప్రెస్ చేస్తే ఒక బ్లాగ్ (“https://registration-for-your-laptop.blogspot.com/”) ఓపెన్ అవుతుంది. ఒక వేల నిజంగా`. Most: 30023 (1; 322 w)
- assembly_debates: in.ernet.dli.2015.442557: `సంజీవయ్యగార్నిమద్రాసుఎసంబ్లీలో-రాజగోపాలాచారిగార్నిప్రశ్నవేస్తే ఆసంగతే తెలియలేదంటారు - అసలు క`; in.ernet.dli.2015.442919: `చి నటువంటిదికాదు. ప్రజల్లోనూ, రైతుల్లోనూదీనినిగురించిచాలావరకుతర్జనభర్జనలుజరిగాయి. కాని దీంట్లో వున్నవిషయం మనరాష`; in.ernet.dli.2015.442970: `్రశ్నయిది. దీనికి గౌరవనీయులైన మంత్రిగారుకొన్నిసూత్రాలుమట్టుకుమాకుచెబుతున్నారు. ఈసూత్రాలు నిన్న, మొన్న, గత మూ`. Most: in.ernet.dli.2015.442557 (1; 9,018 w), in.ernet.dli.2015.442919 (1; 3,745 w), in.ernet.dli.2015.442970 (1; 5,979 w)
- oldfont_books: tslc_3ac9febb: `్లి కృష్ణ డా. వి. తివ్రేణి నా చిరునామా..........................................120`; tslc_03cd84ea: `ఇలా ‘‘సమాజానికి–సాహిత్యానికి–వసంతానికి–కవిత్వానికి–ఉగాదికి’’ ఉన్న లంకె పరస్పర ఆధారితమే కాద`; tslc_3e6fbf57: `న్ని రోజులు నీ ఆటలు... నిన్ను / కట్టడి...చేసే..కోవాక్సిన్,కోవిషిల్డ్..మొదలగు..మందులు..ఎన్నో / వచ్చాయి..నీ..విన్యాసాలు / కట్టి`. Most: tslc_bf277f09 (3; 23,159 w), tslc_03cd84ea (1; 11,015 w), tslc_22193938 (1; 16,158 w), tslc_3ac9febb (1; 19,523 w), tslc_3e6fbf57 (1; 74,877 w)
- oldfont_books_ocr: ia_sila_silpam_nuvve_peddi_sambasivarao: `ఫిర్యాదులు/వాతావరణం/ప్రయాణం/ప్రభుత్వం/భాగస్వామి/పిల్లలు, తల్లిదండ్రులు, బంధువులు/పొడవై`; ia_sila_silpam_nuvve_peddi_sambasivarao: `ఘోరం/భయంకరం/క్షమించరానిది/నీచం/అసహ్యం/ఛండాలం/చావు వంటి వంటి పదాలను వేటినీ నీ నో`; ia_sila_silpam_nuvve_peddi_sambasivarao: `ఆశ్చర్యం/మేధస్సు/మంచిది/తెలివైనది/ఆలోచించదగింది/మేలైనది/వం టి మాటలు ఉపయోగించు. మనం ఇతరుల`. Most: tslc_41606636 (333; 70,749 w), ia_sila_silpam_nuvve_peddi_sambasivarao (3; 21,011 w)
- ocr_books_drama: harischandramaha00virasher: `ుల - గదియించిపాపంబుగట్టుకోదగు నె-పతియెట్టికష్టపుపనిజేసియైన-సతిబ్రోచుటిదిధర్మశాస్త్రసమ్మతము- యాలి నమ్మినకష్టుడనుచునెల్లెడల`; harischandramaha00virasher: `ర్చు- తపమనుధనమూలధనముప్రతిజ్ఞ, నెపమునజెడిపోయెనేడునాకకట-పాకశాసనుడేలప్రశ్నగావించె- నాక్రియమునులెల్లనట్లూరకుండ, బ`; in.ernet.dli.2015.328669: `విషయములుకొన్నిముచ్చటింపవలసివచ్చినాను[కూర్చుండును] రఘు-ఆలాగుననా? అయ్యో నా కిపు డ`. Most: in.ernet.dli.2015.332227 (4; 730 w), harischandramaha00virasher (3; 68 w), in.ernet.dli.2015.333185 (3; 6,140 w), in.ernet.dli.2015.333269 (2; 9,372 w), in.ernet.dli.2015.392432 (2; 1,601 w)
- wikibooks: 3348: `జావళీలు, పదములు (క్షేత్రయ్య,దాసుశ్రీరాములు,ధర్మపురి,పట్టాభిరామయ్య తదితరులు)`; 3449: `ప్రస్తారోఅథప్రసాదఃస్యాత్సప్తైతేస్థాయినిస్థితాః`; 3449: `మంద్రస్తారస్తుదీప్తఃస్యాన్మంద్రోబిందుశిరాభవేత్`. Most: 3493 (11; 167 w), 3522 (3; 241 w), 3449 (2; 300 w), 3450 (2; 419 w), 3491 (2; 152 w)
- sahithivani: 1832: `గా చూడకు దేన్నీ!కవితామయమేనోయ్ అన్నీ!రొట్టెముక్కా,అరటితొక్కా,బల్లచెక్కా-నీవైపే చూస్తూ ఉంటాయ్!తమ లోతు కనుక్కో`; 3708: ` కేవలం ఆయన నవలలను చదవడం కాదు. సాహిత్యం–చిత్రకళ–సినిమా–పత్రికారంగం–జాతీయోద్యమ చైతన్యం వంటి అనేక రంగాల పరస్ప`. Most: 1832 (2; 4,585 w), 3708 (1; 696 w)
- blogs: spveerapaneni_3904505151789151649: `న సమాచారం వరకు పోకొట్టుకునారు (http://news.bbc.co.uk/2/hi/technology/3154479.stm).`. Most: spveerapaneni_3904505151789151649 (1; 851 w)

**paragraph starts with a closing mark (, . ; : ) । cut fragment)**

- wikipedia: 1181: `] 1820 ఆగస్టులో కడపలో డిప్యూటీ `; 1210: `.....ఇలా సాగి పోతుంది`; 1258: `. చేతిలో వెన్న పట్టుకుని నెయ్యి`. Most: 128601 (57; 1,167 w), 370252 (57; 173 w), 500141 (44; 2,277 w), 513572 (32; 1,639 w), 451794 (31; 750 w)
- wikisource: ws_00005: `.. యూరపుకు చెందిన ఈ నీచ జాతికి `; ws_00019: `... ... ... ... ... .. ... .. .`; ws_00019: `.... .... .... నిమీలితాక్షియై 2`. Most: ws_00096 (1137; 33,871 w), ws_00152 (318; 12,476 w), ws_00084 (152; 7,055 w), ws_01055 (105; 51,529 w), ws_00083 (99; 8,456 w)
- ocr_books: in.ernet.dli.2015.328359: `; క్ష త్రి యు లర్జునసమాధికశూరుల`; in.ernet.dli.2015.328385: `: ఇందులో అర్ధం ఏముంది ? ఉషారాణీ`; in.ernet.dli.2015.328385: `... మన అమ్మ కడుపున పుట్టినవాళ్ళ`. Most: in.ernet.dli.2015.390210 (23; 52,380 w), in.ernet.dli.2015.371006 (11; 27,848 w), in.ernet.dli.2015.385598 (10; 38,632 w), in.ernet.dli.2015.370973 (9; 52,648 w), in.ernet.dli.2015.333355 (8; 4,663 w)
- wikisource_unproofread: wsun_0011058_Sri_Mahabagavathamu_Vol_1: `...వెలయు శబ్దవిదులకంటెను మఱిరూప`; wsun_0011058_Sri_Mahabagavathamu_Vol_1: `...ఇతి దైహ్యస్య సాక్షిణః`; wsun_0011058_Sri_Mahabagavathamu_Vol_1: `:- పృథుచక్రవర్తి యొద్దకు సనకాదు`. Most: wsun_0069966_Talli_Vinki (22; 13,562 w), wsun_0172235 (13; 3,119 w), wsun_0172160 (10; 50,605 w), wsun_0109656_Ashoka_Chakravarti_Dharmashaashanamulu (9; 10,398 w), wsun_0172159 (8; 49,460 w)
- wikisource_unproofread_pictures: sets_1_2_wsun_0035522: `. మది గనుంగొని పాయరానట్టి మోహ`; sets_1_2_wsun_0099131_Pranaya_Sarani_Rallapalli_Gopalakrishnas: `. తప్పక యట్లే చేసెద. ఇంతేకాక నా`; sets_1_2_wsun_0099131_Pranaya_Sarani_Rallapalli_Gopalakrishnas: `!! కాలగతి !!!`. Most: sets_6_wsun_0149937_5 (17; 59,805 w), sets_4_wsun_0235860 (13; 8,239 w), sets_3_wsun_0220736 (11; 159,314 w), sets_4_wsun_0013692_NavarasaTarangini (11; 7,055 w), sets_1_2_wsun_0149938_6 (10; 5,102 w)
- assembly_proceedings: aplegislature.assembly.A.000060.05.03.1959: `. ఈ రోజున గ్రామీణ స్త్రీలలో ఆరా`; aplegislature.assembly.A.000063_20.02.1959: `! రాష్ట్ర ప్రభుత్వం`; aplegislature.assembly.A.000079_10.12.1959: `. మిస్టర్ స్పీకర్ : ఏది చెప్పడా`. Most: aplegislature.assembly.A.000060.05.03.1959 (1; 2,255 w), aplegislature.assembly.A.000063_20.02.1959 (1; 879 w), aplegislature.assembly.A.000079_10.12.1959 (1; 1,627 w), aplegislature.assembly.A.000089_01.12.1960 (1; 7,511 w), aplegislature.assembly.A.000101.04.08.1965 (1; 4,663 w)
- auchithyam: apr_2025_april25_09: `.... సారసంబులకుం గరంబులు సాచుచు`; apr_2026_april26_05: `. "చక్రాసి చాప వజ్రాభా। రేఖాః క`; aug_2023_august23_01: `. . . . . . . . . నేక్రతుధ్వనుల`. Most: vol4_issue3_march2023_march23_14 (16; 1,328 w), aug_2023_august23_01 (3; 3,169 w), vol3_issue8_august2022_august22_02 (3; 1,021 w), jan_2026_january26_02 (2; 1,829 w), nov_2023_november23_13 (2; 3,587 w)
- factly: 12246: `.ఫాక్ట్ (నిజం): వీడియో లో కూలిప`; 12250: `.ఫాక్ట్ (నిజం): భారత్- చైనా సరి`; 12254: `.ఫాక్ట్ (నిజం): ఆ వీడియో శ్రీలం`. Most: 12246 (1; 154 w), 12250 (1; 157 w), 12254 (1; 133 w), 12619 (1; 186 w), 12626 (1; 219 w)
- assembly_debates: in.ernet.dli.2015.442617: `.విధంగా చేస్తున్నారేమో!`; in.ernet.dli.2015.442859: `. న్యాయానికికూడా ప్రాధాన్యత ఇవ్`; in.ernet.dli.2015.442973: `. బ్లాక్ డెవలెప్ మెంట్ కౌన్సిల్`. Most: in.ernet.dli.2015.442617 (1; 6,457 w), in.ernet.dli.2015.442859 (1; 5,998 w), in.ernet.dli.2015.442973 (1; 4,544 w), in.ernet.dli.2015.442985 (1; 7,831 w), in.ernet.dli.2015.443019 (1; 1,725 w)
- oldfont_books: tslc_3ac9febb: `।।జ।। తనువు లేకపోతె తపన లేదనుకో`; tslc_3ac9febb: `।।బతుకమ్మ।। ఒక్కేసి పువ్వేసి చం`; tslc_3ac9febb: `।।తంగేడా ఓ।। నిన్ను యాజ్జేసుకుం`. Most: tslc_bb20e6e0 (72; 9,531 w), tslc_bf277f09 (13; 23,159 w), tslc_3e6fbf57 (5; 74,877 w), tslc_35a4f1e1 (4; 23,923 w), tslc_3ac9febb (4; 19,523 w)
- oldfont_books_ocr: auth_4109ff57: `...వాళ్ళు రాశారు!`; auth_4109ff57: `..మనలోంచి తొంగిచూస్తాడు.`; ia_20240407_20240407_0556: `,అవతల బెంజ్ కారు కు ఈ ఎం ఐ వుంద`. Most: auth_4109ff57 (2; 4,477 w), ia_20240407_20240407_0556 (2; 9,112 w), tslc_0f49e401 (2; 65,889 w), ia_sila_silpam_nuvve_peddi_sambasivarao (1; 21,011 w), tslc_41606636 (1; 70,749 w)
- ocr_books_drama: dli.ministry.28667: `. ప్రణవాభిమందిర ప్రాసాదఖేలన`; dli.ministry.30740: `, కోలాచల, చిలకమర్తి, ద్రోణంరాజు`; in.ernet.dli.2015.328614: `? / నీల-జగంధరా! ఇట్లాడుటకా నీ విం`. Most: in.ernet.dli.2015.390036 (3; 7,501 w), in.ernet.dli.2015.328669 (2; 18,970 w), in.ernet.dli.2015.329401 (2; 9,459 w), in.ernet.dli.2015.333269 (2; 9,372 w), in.ernet.dli.2015.372320 (2; 11,664 w)
- wikibooks: 1701: `... గ్రామంలో... అనువాదం: డా్హ్హ`; 2057: `. ముందుగా మామిడికాయలను శుభ్రంగా`; 3275: `» తెలుగునాట ప్రముఖపాత్రికేయులు,`. Most: 3458 (2; 4,728 w), 1701 (1; 1,144 w), 2057 (1; 146 w), 3275 (1; 3,491 w)
- ammanudi: 2018_vol-4_issue-03: `.రెండుభాషలకూ వారధిలాగా ఉన్నదని`; 2018_vol-4_issue-06: `।।. అధికార భాషగా తెలుగు అమలు :`; 2018_vol-4_issue-09: `....చెట్లకు నా చిన్ననాటి జ్ఞాపక`. Most: 2018_vol-4_issue-03 (1; 16,974 w), 2018_vol-4_issue-06 (1; 17,661 w), 2018_vol-4_issue-09 (1; 18,517 w), 2019_vol-5_issue-01 (1; 17,151 w)
- wikiquote: 3813: `:::సీ.మంచి మందంచును♦సంచిలో నుంచ`; 4927: `.---నార్ల వెంకటేశ్వరరావు`; 5970: `... ప్రకృతి- విశ్వం విస్మయపరిచే`. Most: 6989 (9; 60 w), 3813 (1; 270 w), 4927 (1; 47 w), 5970 (1; 174 w), 5999 (1; 265 w)
- sahithivani: 3259: `.. భారతీయుడ నంచు రావేరా`. Most: 3259 (1; 797 w)

**unbalanced or empty brackets ( ) [ ] ()**

- wikipedia: 864: ` కుంచించుకుపోవడం లేదా పెరగడం" () అనే విషయానికి సారూప్యత ఉంది.`; 875: `్ట్రియన్ పాలకుడు "అగాథకిల్స్" () కృష్ణ బలరాములున్న నాణేలను ముద`; 1119: `్ట్రంలోని అత్యంత ఎత్తైన శిఖరం ().`. Most: 99332 (222; 4,597 w), 63083 (115; 354 w), 63772 (102; 2,365 w), 63082 (78; 464 w), 63771 (69; 2,820 w)
- wikisource: ws_00019: `71) / అదె దారువభూమి--ఇత్యాదిసీస ()191 ప.) మును / దాని తర్వాతిది. / '`; ws_00066: `త్న విశేషాల్ని, అధస్సూచికల్ని [ ] ఈ బ్రాకెట్లచే సూచించినాము.`; ws_00146: `యః క్షితి పోషదక్ష స్సదా స్వకె ()ర్మణి ధర్మమూతె / సుతస్సమాసీ దసమా`. Most: ws_00149 (6; 63,662 w), ws_00491 (3; 1,411 w), ws_00924 (2; 9,123 w), ws_00019 (1; 7,719 w), ws_00066 (1; 84,984 w)
- ocr_books: in.ernet.dli.2015.330832: `మహిమము ( ) సోమమంత్రీశ్వరుఁడున్." / "చం\|\| ఇ`; in.ernet.dli.2015.330832: `లరిపు భూములెల్లఁగొని గర్వముమై ( ) కాడిమండలీ`; in.ernet.dli.2015.332080: `రుగు టకై బందోబస్తు చేయవలయును. () ఎవరైన సంస్థానము`. Most: in.ernet.dli.2015.330832 (2; 36,977 w), in.ernet.dli.2015.386567 (2; 21,992 w), in.ernet.dli.2015.332080 (1; 13,674 w), in.ernet.dli.2015.371385 (1; 9,072 w), in.ernet.dli.2015.372176 (1; 10,550 w)
- wikisource_unproofread: wsun_0017961_VignanaChandhrikaMandali: `దను వర్ణించునది. / () వేదండము, శుండాలము, మాతాన్‌డుడ`; wsun_0068732_Aandhra_vaang_maya_suuchika: `భారతము () / భారతము (ఆనుశాసనిక) టీక భారతయు`; wsun_0089048_Sukavi_Manoranjanamu: `ిన పదాదులు వక్రరేఖా కుండలీకరణ ()ముతో చూపబడినవి. ఇట్లే, తా.ప. ప`. Most: wsun_0096088_2015_386215_kumaara_sanbhavamu (9; 84,673 w), wsun_0089048_Sukavi_Manoranjanamu (2; 6,793 w), wsun_0103190_Satee_Devi (2; 1,357 w), wsun_0213749 (2; 3,643 w), wsun_0017961_VignanaChandhrikaMandali (1; 702 w)
- wikisource_unproofread_pictures: sets_1_2_wsun_0217484_Ammanudi_April_2016_Samla_Rameshbabu: `. శకుంతలోపాఖ్యానం 4. ఏదీ కాదు ()`; sets_4_wsun_0175271: `() లక్షణశిరోమణియం దుదాహృత లక్షణగ`; sets_5_wsun_0131389_01_1938: ` సూక్ష్మ జీవులు ఇంగ్లీషు కామా () గను, ధనుర్వా తముం గల్గించు సూ`. Most: sets_5_wsun_0156446 (3; 9,304 w), sets_6_wsun_0197176 (2; 19,479 w), sets_1_2_wsun_0217484_Ammanudi_April_2016_Samla_Rameshbabu (1; 17,142 w), sets_4_wsun_0175271 (1; 24,327 w), sets_5_wsun_0131389_01_1938 (1; 67,201 w)
- assembly_proceedings: aplegislature.assembly.A.000124_22.07.1963: `శ్రీ కె. బి. నరసప్ప ( ) :- మన రాష్ట్రంలో తయారవుతున్న `; aplegislature.assembly.A.000151_11.03.1965: `() ప్రత్తి జిన్నింగు, ప్రెస్సింగ`. Most: aplegislature.assembly.A.000124_22.07.1963 (1; 864 w), aplegislature.assembly.A.000151_11.03.1965 (1; 3,827 w)
- oldfont_books_ocr: ia_20240407_20240407_0556: `్టుకొని మేమూ ఒక సెల్ఫీ దిగాము [] మీకు షేర్ చేస్తాను . చూద్దురు`; tslc_41606636: `రతృతెయ' అని ఉంది. అక్కడ ఋత్వం () బదులు క్రావడి యిచ్చి పురత్రిత`; tslc_41606636: `సూతఃసజ్జనప్రియ() - వీనిలో 31 అక్షరాలున్నాయి. అ`. Most: tslc_41606636 (2; 70,749 w), ia_20240407_20240407_0556 (1; 9,112 w)
- ocr_books_drama: in.ernet.dli.2015.372967: `భరత. ౫౫-( )`. Most: in.ernet.dli.2015.372967 (1; 2,386 w)
- wikibooks: 3459: `ప్రకటనలు () జోడించడం లేదా నిర్ధారించడం: ఉ`. Most: 3459 (1; 7,991 w)
- ammanudi: 2018_vol-4_issue-03: `లోని సున్న విడివడి కొమ్ములాగా ( ) వస్తుంది. దీనికి కారణం తెలుగు`; 2018_vol-4_issue-03: `ు ( ి) దాని దీర్ఘం ( ీ) ఏత్వం ( ) దాని దీర్ఘం ( ) తగిలించవచ్చు,`; 2018_vol-4_issue-03: `ఇ గుర్తు ( ి) ఒక చోట ఈ గుర్తు ( ) ఇంకొక చోట వచ్చినట్లు అవదూ, అం`. Most: 2018_vol-4_issue-03 (4; 16,974 w)

**joiner (ZWJ, ZWNJ) not between a virama and a consonant**

- wikipedia: 1356: `వైఎస్‌ఆర్ కడప జిల్లా`; 38788: `ఎం.ఆర్‌.రాధా`; 40320: `హెపటైటిస్‌-బి`. Most: 218875 (3; 561 w), 219971 (3; 263 w), 220064 (3; 230 w), 220236 (3; 304 w), 220367 (3; 232 w)

**old letter ఱ ఴ ౘ ౙ ౚ or half nasal ఁ (older spelling; information)**

- wikipedia: 802: `లెకరక్కాయయు, వాకల్వికాయయు, / :జిఱినెల్లికాయయు, జిల్లకాయ, / :కలబంద`; 802: ` / ::న్పొగ సొరకుండ నారికెడపుం బొఱియ ల్దగిలించి వండ న / ::య్యగవల మ`; 802: `మనంబులున్, / :బలుచని యంబళు, ల్చెఱకుపా, లెడనీళ్ళు, రసావళు, ల్ఫలం`. Most: 34871 (309; 5,835 w), 126771 (151; 4,656 w), 168199 (88; 531 w), 84572 (87; 1,597 w), 55589 (85; 373 w)
- wikisource: ws_00001: `దమునకు తమ గ్రంథరాజములచే నెంతయుఁ బాత్రులయిన బ్రహ్మశ్రీ చిలకమర్`; ws_00001: `ంతటినీ దమ కవితామృతమున చొక్కింపఁజేసిన కాళిదాసాది మహాకవుల వృత్త`; ws_00001: `కాళిదాసేకాలమువాఁడు ? అను విషయముగూర్చి పండితులు`. Most: ws_00523 (31375; 119,811 w), ws_00932 (15957; 62,106 w), ws_00870 (13801; 48,321 w), ws_00066 (13685; 84,984 w), ws_00753 (13463; 79,235 w)
- ocr_books: dli.language.2003: `ఎఱ్ఱన, నన్నయ, తిక్కనల కవితకు కలయ`; dli.language.2003: `ు రచింప బడగా, మధ్యగతశేషమును యెఱ్ఱన పూరించుటవలన 14 వ శతాబ్ది ప`; dli.language.2003: `ణగారి రచనలో సకలాంధ్ర దేశమును ఉఱ్ఱుతలూగించిన కావ్యము. కిన్నెరస`. Most: in.ernet.dli.2015.333774 (8238; 39,511 w), in.ernet.dli.2015.386192 (7107; 46,507 w), in.ernet.dli.2015.331726 (6345; 34,872 w), in.ernet.dli.2015.371095 (6181; 49,940 w), in.ernet.dli.2015.371076 (5621; 32,559 w)
- wikisource_unproofread: wsun_0000000: `మొదటి కూర్పు / గాంధిమహాత్ముఁడు "ఆత్మకథను" వ్రాయఁబూనుకొను`; wsun_0000000: `టకుఁగల కారణంబులను గ్రంథపీఠికయందు స`; wsun_0000000: `ోత్తరమైన ఆత్మకథను ఆంధ్రభాషయందుఁ బ్రచురించుటకు సాధనభూతు లైన శ్`. Most: wsun_0048890_Tallapaka_pada_sahityam (121329; 581,518 w), wsun_0096088_2015_386215_kumaara_sanbhavamu (11698; 84,673 w), wsun_0121359 (10310; 73,156 w), wsun_0146432_1932 (8900; 82,878 w), wsun_0011058_Sri_Mahabagavathamu_Vol_1 (7063; 66,310 w)
- wikisource_unproofread_pictures: sets_1_2_wsun_0034718_Satya_harishchandriiyamu: `అట్టి సత్యంబె యందఱ ♦ నాశ్రయించు.`; sets_1_2_wsun_0034718_Satya_harishchandriiyamu: `్వసాంఘికుల్. / సూత్ర- ఏమోయీ ! నేఁ డుదయంబునఁ జేసిన ప్రకటనము నీ వ`; sets_1_2_wsun_0034718_Satya_harishchandriiyamu: `సూత్ర-ఏ మనియా? ఆంధ్రదేశమునఁ జాలకాలము పేరు ప్రఖ్యాతి గాంచి`. Most: sets_8_wsun_0218238_Purva_Gadha_Lahari_Dictionary_Of_Puurani (17739; 83,903 w), sets_6_wsun_0149937_5 (8175; 59,805 w), sets_3_wsun_0149939_7 (6640; 49,432 w), sets_6_wsun_0149936_4 (5709; 47,154 w), sets_7_wsun_0149935_3 (4617; 39,077 w)
- assembly_proceedings: aplegislature.assembly.26.06.1964: `ష్ట్యా హిందూ ముస్లీము ఐక్యత కొఱకు అస్పృశ్యతానివారణకొరకు కృషిచ`; aplegislature.assembly.27.06.1964: `ాత్రను ఇక్కడ కంటే ద్విగుణీ కృతఁగా నిర్వహిస్తారనడంలో సందేహంలేద`; aplegislature.assembly.A.000021_13.07.1955: `తరువాత మన రాష్ట్రంలో వైద్యంకొఱకు డబ్బు 82,93,900 రూపాయలు`. Most: aplegislature.assembly.A.000089_29.11.1960 (25; 4,843 w), aplegislature.assembly.A.000111.26.03.1962 (12; 8,290 w), aplegislature.assembly.A.000053_12.03.1958 (10; 4,988 w), aplegislature.assembly.A.000079_09.12.1959 (10; 2,170 w), aplegislature.assembly.A.000144.18.08.1965 (10; 3,776 w)
- auchithyam: apr_2023_april23_01: `‘బసవఁడు ప్రీతిమైఁ గొనియె భక్తిమెయి `; apr_2023_april23_01: `‘నా యొడయుండ, నావిభుఁడ, నా హృదయేశ్వర, నామనోరమా,`; apr_2023_april23_01: `నా యధినాథ, నా వరుఁడ, నన్నుఁగృపామతి బ్రోవుమయ్య దే`. Most: oct_2023_october23_02 (148; 2,723 w), jan_2024_january24_12 (131; 2,640 w), apr_2025_april25_06 (118; 3,642 w), apr_2024_april24_07 (96; 2,220 w), jan_2025_january25_02 (88; 6,409 w)
- assembly_debates: in.ernet.dli.2015.442552: `ం లేనందువల్ల అన్ని సమస్యలను గుఱించి చెప్పజాలకపోతున్నాను. ఇంతట`; in.ernet.dli.2015.442552: `ం. ప్రతి పల్లెలో ప్రతి చిన్నచెఱువుకూడా మరమ్మత్తు అయితే ఎంత బా`; in.ernet.dli.2015.442557: `ున్నాము. మిగతాజిల్లాలలో ఉండేవాఱికి పదివేల రూపాయల వరకు యిస్తున`. Most: in.ernet.dli.2015.442804 (28; 5,315 w), in.ernet.dli.2015.442953 (21; 5,221 w), in.ernet.dli.2015.442882 (20; 8,019 w), in.ernet.dli.2015.442601 (15; 7,695 w), in.ernet.dli.2015.442878 (14; 4,462 w)
- rxr: rxr_test_standard: `ఎదురుగా ఉన్న స్తంభం పై విగ్రహాఁ వద్దకు చేరుకొని, మీ కుడివైపుక`; rxr_train: `న్ పక్కన ఉన్న ద్వారం వైపు మొహాఁ పెట్టి ఉన్నారు. ఉన్న చోటు నుం`; rxr_train: `ిగి మీ ముందర ఉన్న చిన్న బల్లనుఁ చేరుకోండి ఉన్న ద్వారముచే లోని`. Most: rxr_train (5; 360,130 w), rxr_test_standard (1; 69,418 w)
- oldfont_books: auth_4522c494: `ిస్తూ, సభామందిర ద్వారమెపుడు తెఱిచి యుండు పూత చరిత్రులై యుండు `; auth_8608dee8: ` దాడిలో తీవ్రంగా గాయపడింది. గుఱ్ఱం మీద నుండి కిందపడిపోయింది. `; auth_8608dee8: `సి, తిరుగుబాటు, కుట్రల నేరారోపఱలు చేసి 1858 ఫిబ్రవరి 22న ఉరిత`. Most: tslc_9a491d43 (23; 38,338 w), tslc_b73b55ba (20; 35,866 w), tslc_bb20e6e0 (4; 9,531 w), auth_8608dee8 (3; 57,836 w), tslc_c741736e (2; 13,252 w)
- oldfont_books_ocr: ia_20240407_20240407_0556: `ికి అని రాజు గారు ఒక రెక్కల గుఱ్ఱము జన్మించేటట్లు చేసి - దాని`; ia_20240407_20240407_0556: `తులు కరువైనాయి / చూసారా? ఈవాదననుఁ ఆమె అత్తకు 'వర్తింప / చేయలేక పో`; tslc_0f49e401: `"అందంగ రానటువంటి సుఖంబులకు అఱ్ఱులు చాచదు మా కులము"`. Most: tslc_41606636 (222; 70,749 w), tslc_0f49e401 (96; 65,889 w), tslc_dd2ca877 (13; 69,357 w), ia_20240407_20240407_0556 (9; 9,112 w), tslc_b3ab71c4 (4; 9,032 w)
- ocr_books_drama: andhranatakamila00ramasher: `రచియింపఁబడి / మదరాసు కోపు-వెంకటాచలయ్య`; andhranatakamila00ramasher: `ు సరియేకదా. ఆ రెండవ రూపపటమిందుఁబొందింపఁబడుటకుఁ గారణము చెప్పవల`; andhranatakamila00ramasher: `ము చెప్పుచువచ్చిరిగాని నాటకములఁ బ్రకటించినవారుకారు. వారి నాటక`. Most: in.ernet.dli.2015.328669 (2029; 18,970 w), in.ernet.dli.2015.392129 (1499; 10,372 w), in.ernet.dli.2015.371642 (1498; 8,982 w), in.ernet.dli.2015.333269 (1446; 9,372 w), in.ernet.dli.2015.329241 (1311; 9,500 w)
- wikibooks: 1413: `ిజయమ హా నిపుణు లవార్యవీర్యు లనఁ దగువారిన్ సేనాధ్యక్షులఁ జేసి.`; 1413: `చ. కడుఁ జనువాఁడు నై పురుషకారియ దక్షుఁ`; 1413: `క. సారమతిఁ జేసి మానస శారీరరుజావలులకు సతత`. Most: 3268 (1177; 8,589 w), 3276 (538; 48,792 w), 3254 (304; 1,184 w), 3256 (277; 1,393 w), 3257 (199; 1,037 w)
- ammanudi: 2018_vol-4_issue-03: `9వ అంశం : ఱ. తెలుగు అంటే మాట్లాడేది పత్రి`; 2018_vol-4_issue-03: `ుబాటు ఉండాలి కదా? నిజానికి ర, ఱ లను నేడు ఉచ్చారణలో తేడా లేదని`; 2018_vol-4_issue-03: `ఏది యేమైనా ఈ కాలపు రచయితలు ర, ఱ లను వేరుగా వ్రాయటం వదిలి వేశా`. Most: 2018_vol-4_issue-03 (25; 16,974 w), 2018_vol-4_issue-12 (17; 17,391 w), 2018_vol-4_issue-04 (11; 16,242 w), 2019_vol-5_issue-02 (9; 16,290 w), 2019_vol-5_issue-09 (7; 18,147 w)
- wikiquote: 1813: `వెఱ్ఱి! వెఱ్ఱి! నిజవేవిటి, అబద్ధవ`; 1813: `పే శైలి. వ్యాఖ్య విశ్లేషణ: “వెఱ్ఱి! వెఱ్ఱి! నిజవేవిటి, అబద్ధవ`; 1813: `నాయడు : అల్లుణ్ణి హతవాఁరిస్తే, కూతురు డబ్బిల్ వెధవౌతు`. Most: 1832 (18; 180 w), 1874 (14; 895 w), 1813 (11; 1,210 w), 1880 (7; 198 w), 1835 (6; 275 w)
- sahithivani: 1831: ` – పావను నశుచి వని యెట్లు పలుకఁగ నగు? న….’’ – (శ్రీమదాంధ్రమహా`; 1831: `‘‘ప్రల్లదుఁ డైన యొక్కకులపాంసను చేసినదానఁ `; 1831: `‘‘క్రోధమ తపముం జెఱుచును; –గ్రోధమ యణిమాదు లైన గుణ`. Most: 4048 (123; 3,322 w), 2974 (38; 1,569 w), 1868 (32; 1,166 w), 3664 (17; 1,645 w), 2926 (12; 1,612 w)
- xm3600: captions: `ల చిత్రం / పట్టణ ప్రాంతంలో గల గుఱ్ఱపుబొమ్మ పై ఉన్న వ్యక్తి విగ్`. Most: captions (2; 50,134 w)

**line of 30 or more characters with no space**

- wikipedia: 1170: `అనవినివేటువ్రడ్డయురగాంగనయంవలెనేయివోయభ`; 1328: `అమరేంద్రాశకుబూర్ణచంద్రుడుదితుండైనట్లునారాయణాం`; 3562: `హరులు,తరులును,గిరులును,దరువులొకట`. Most: 166734 (32; 2,477 w), 178228 (15; 379 w), 63700 (11; 465 w), 1170 (5; 268 w), 118887 (4; 1,570 w)
- wikisource: ws_00005: `......................................`; ws_00019: `జ్వాలాజాలజటాలజాజ్గలతటీనిష్కూలకోయన్టయ:;`; ws_00019: `'అఖండలదిశావేదండకంఠగ్రైవేయఘంటికాటంకారంబు`. Most: ws_00753 (169; 79,235 w), ws_00221 (132; 19,029 w), ws_01125 (73; 17,171 w), ws_00870 (68; 48,321 w), ws_01098 (68; 38,423 w)
- ocr_books: dli.language.2039: `దళవిలసన్మదీయకరతామరనద్వయయోజితాంజలిన్"`; dli.language.2039: `నకతరలీలదాల్చెనరుణద్యుతినుద్యతమైత్రిశాఖమై`; dli.language.2039: `పన్నితురంగమంబునకుఁబక్కెరవెట్టినవార్తచారుచే`. Most: in.ernet.dli.2015.371077 (51; 29,083 w), in.ernet.dli.2015.371076 (40; 32,559 w), in.ernet.dli.2015.372552 (37; 122 w), in.ernet.dli.2015.373268 (35; 9,112 w), in.ernet.dli.2015.333774 (26; 39,511 w)
- wikisource_unproofread: wsun_0016099_Balavyakaranamu018417mbp: `అలరుఁబోఁడి-ననఁబోఁడి-పూఁబోఁడి-విరిఁబోఁడి.`; wsun_0016099_Balavyakaranamu018417mbp: `మాత్రపితలు-మాతాపితలు-ఇత్యాదులు.`; wsun_0016099_Balavyakaranamu018417mbp: `ఆకర్ణింపుదురు-దంపుదురు-చింపుదురు.`. Most: wsun_0069463_Shabda_Ratnakaram (35; 30,412 w), wsun_0087634_Ravu_vamsha_Muktavali (20; 7,088 w), wsun_0172271 (19; 12,178 w), wsun_0048890_Tallapaka_pada_sahityam (18; 581,518 w), wsun_0174227 (17; 23,290 w)
- wikisource_unproofread_pictures: sets_1_2_wsun_0035522: `హరవిలాసమునందుశ్రీనాథునితోదిప్పయసెట్టిపలికినట్లున్న`; sets_1_2_wsun_0035522: `తన్నామ్నావిదితాహ్వయాంహరిహరాంబాంచారుమగ్రాహయ`; sets_1_2_wsun_0035522: `జిజ్ఞాసావిభవప్రదాయకములక్ష్మీకారణంబూర్జితో`. Most: sets_3_wsun_0190826 (53; 734 w), sets_7_wsun_0214261_19280101_JyothishyaVidyaPrakashika_Telug (27; 8,587 w), sets_1_2_wsun_0194273 (25; 7,625 w), sets_6_wsun_0176875 (21; 8,250 w), sets_4_wsun_0178072 (19; 22,596 w)
- auchithyam: feb_2024_february24_08: `రమ్యచ్ఛాయాన్తరస్పర్శాత్తదలఙ్కర్తుమీశ్వరః॥`; feb_2026_february26_05: `లోకోత్తరతిరస్కారశ్లాఘ్యోత్కర్షాభిధిత్సయా,`; jan_2024_january24_01: `"ఉన్మిషన్నలినరజస్సుంగధియమునాహ్రద`. Most: vol3_issue11_october2022_october22_Special_Issue_02 (4; 1,961 w), jan_2024_january24_12 (2; 2,640 w), feb_2024_february24_08 (1; 1,723 w), feb_2026_february26_05 (1; 1,887 w), jan_2024_january24_01 (1; 4,315 w)
- oldfont_books: tslc_3e6fbf57: `ప్రేమిస్తూనో,అదిరిస్తూనో,బెదిరిస్తూనో`; tslc_3e6fbf57: `కట్టడి...చేసే..కోవాక్సిన్,కోవిషిల్డ్..మొదలగు..మందులు..ఎన్నో`; tslc_35a4f1e1: `ఉరకలై....ఉషస్సులై......ఉద్వేగమై`. Most: tslc_35a4f1e1 (3; 23,923 w), tslc_3e6fbf57 (3; 74,877 w), tslc_bb20e6e0 (1; 9,531 w)
- oldfont_books_ocr: tslc_41606636: `క్రమనఖరాయుధుండహితకంజవనోన్మదకుంజరుండుస`; tslc_41606636: `ద్విమలగుణాభిరాముడుపవిత్రచరిత్రుడుఘౌఘదూరుడు`; tslc_41606636: `యోయాజ్ఞవల్కిగ(పు)టాన్వయనిమ్మళోద్య`. Most: tslc_41606636 (515; 70,749 w)
- ocr_books_drama: andhranatakamila00ramasher: `ధర్మవరం-రామకృష్ణమాచార్యులుగారిచే`; dli.ministry.27867: `అవలీల-సుకుంతల-సువాల-విశాల-శకుంతల.)`; harischandramaha00virasher: `జనవరయీలలనలరీతిజెందుమిహాయినొందుమి\|\|జన॥`. Most: in.ernet.dli.2015.333269 (22; 9,372 w), in.ernet.dli.2015.330011 (10; 1,753 w), in.ernet.dli.2015.371886 (10; 2,299 w), in.ernet.dli.2015.328614 (3; 2,024 w), in.ernet.dli.2015.333316 (3; 4,828 w)
- wikibooks: 3268: `వాచిస్వతంత్ర్యామురుదామ్నిబద్ధా॥`; 3268: `హకృచ్ఛాన్నాలాయరాఖిలగురోభగవన్నమస్తే.`; 3268: `తస్యసాధోరపాపస్యభ్రూణస్యబ్రహ్మవాదినః.`. Most: 3492 (45; 366 w), 3430 (18; 174 w), 3449 (18; 300 w), 3422 (17; 184 w), 3542 (17; 267 w)

**Telugu and Latin letters in one word**

- wikipedia: 1357: `Cకు`; 1473: `JJYని`; 1473: `URLకి`. Most: 153283 (59; 1,681 w), 303229 (42; 6,750 w), 62187 (25; 8,496 w), 471447 (21; 3,293 w), 506707 (19; 3,254 w)
- wikisource: ws_00001: `క్రీII పూII క్రీII సంll క్రీII`; ws_00001: `కాళిదాసోక్కcడుకాఁడు`; ws_00005: `Iconsని`. Most: ws_00224 (439; 165,273 w), ws_00066 (411; 84,984 w), ws_00444 (144; 19,532 w), ws_00657 (93; 30,268 w), ws_00402 (65; 7,414 w)
- auchithyam: apr_2023_april23_13: `శాశ్వతోsస్తు`; aug_2024_august24_08: `Paradoxగా`; aug_2025_august25_02: `ఆలయoను`. Most: mar_2024_march24_09 (79; 1,958 w), vol3_issue8_august2022_august22_03 (16; 955 w), may_2024_may24_05 (9; 2,901 w), oct_2024_october24_07 (9; 2,192 w), aug_2025_august25_05 (8; 1,247 w)
- factly: 12563: `అదృశ్యo`; 14855: `ABNఆంధ్రజ్యోతి`; 15864: `RSSకి`. Most: 69080 (18; 499 w), 65515 (17; 278 w), 78188 (17; 394 w), 79383 (16; 453 w), 63870 (15; 281 w)
- rxr: rxr_test_challenge: `గమ్యo`; rxr_test_challenge: `వృత్తాకారo`; rxr_test_standard: `ద్వారాo`. Most: rxr_train (4; 360,130 w), rxr_test_challenge (2; 73,479 w), rxr_test_standard (2; 69,418 w)
- oldfont_books: auth_4522c494: `Collegeలో`; auth_8608dee8: `consciousnessఉండటం`; tslc_3e6fbf57: `eTట్గిార్లీఊ`. Most: tslc_33e0dba5 (2; 2,667 w), auth_4522c494 (1; 67,988 w), auth_8608dee8 (1; 57,836 w), tslc_3e6fbf57 (1; 74,877 w)
- wikibooks: 2101: `schoolకి`; 2156: `pubbaజన్మ`; 3086: `Ranganadh़రంగనాధ్`. Most: 3482 (12; 5,932 w), 3276 (3; 48,792 w), 3379 (2; 241 w), 3458 (2; 4,728 w), 2101 (1; 186 w)
- ammanudi: 2018_vol-4_issue-03: `ఉచ్చారణలున్నాయిbut`; 2019_vol-5_issue-11: `Pచ్చోడు`. Most: 2018_vol-4_issue-03 (1; 16,974 w), 2019_vol-5_issue-11 (1; 16,662 w)
- wikiquote: 1813: `NGOలు`; 2295: `FDRగా`; 2361: `మరణించాru`. Most: 5502 (3; 611 w), 5608 (2; 573 w), 1813 (1; 1,210 w), 2295 (1; 36 w), 2361 (1; 95 w)
- sahithivani: 2025: `సమÖహమంతటి`; 2025: `గ్రంథసమÖహమునకు`; 2025: `నిత్యదీపారాధŠనకై`. Most: 2026 (7; 1,383 w), 2025 (3; 472 w), 3782 (3; 1,512 w), 2926 (1; 1,612 w), 3351 (1; 1,198 w)
- blogs: spveerapaneni_1614015054709736573: `మరియుwww`; spveerapaneni_2100394588719637186: `LGలు`; spveerapaneni_8017001395781528010: `Xiaomiని`. Most: spveerapaneni_1614015054709736573 (1; 125 w), spveerapaneni_2100394588719637186 (1; 73 w), spveerapaneni_8017001395781528010 (1; 352 w)

**Telugu and another Indic script in one word**

- wikipedia: 1477: `పునःప్రారంభమైంది`; 4337: `దిశోஉను`; 4337: `యేஉన உముల్లోకం`. Most: 484386 (12; 2,354 w), 185521 (11; 299 w), 88016 (11; 1,000 w), 4337 (10; 1,354 w), 89614 (9; 2,329 w)
- wikisource: ws_00083: `ಜల్లు`; ws_00084: `ಜల్లు`; ws_00189: `స్త్రీನಿ`. Most: ws_00248 (326; 35,214 w), ws_00224 (5; 165,273 w), ws_00189 (3; 60,844 w), ws_00192 (2; 48,303 w), ws_00195 (2; 46,862 w)
- auchithyam: aug_2026_august26_03: `భాवించవచ్చు`; vol3_issue8_august2022_august22_01: `జగద్భాసయతేऽఖిలమ్యచ్చంద్రమసి`. Most: aug_2026_august26_03 (1; 2,082 w), vol3_issue8_august2022_august22_01 (1; 833 w)
- wikibooks: 3458: `ప్రాజెक్ట్స్‌పై`. Most: 3458 (1; 4,728 w)
- wikiquote: 5615: `తెಲುగు`; 6516: `హస్తক্ষেপకి`; 6666: `ఆక్రమిస్తుందంటார்`. Most: 5615 (1; 338 w), 6516 (1; 62 w), 6666 (1; 54 w), 6694 (1; 54 w)

**Telugu and another script or stray mark in one word**

- wikipedia: 10177: `عقربఅక్రుబ్`; 39031: `నారది̲`; 53708: `నిʻఇహౌ`. Most: 492791 (18; 3,825 w), 467694 (17; 3,426 w), 109073 (13; 330 w), 455719 (13; 8,550 w), 53708 (8; 11,928 w)
- wikisource: ws_00005: `ప్రయతాﬂలలో`; ws_00005: `ఉజ్జﬁలమైన ఆశ్చర్యచకితులిﬂ`; ws_00005: `సﬁరాజ్య`. Most: ws_00909 (75; 57,533 w), ws_01116 (42; 13,133 w), ws_00682 (28; 33,129 w), ws_00621 (24; 8,486 w), ws_00957 (18; 45,697 w)
- auchithyam: dec_2024_december24_02: `ʼపర్వʼ ʼయాజ్ఞసేని ఆత్మకథʼ ʼఉత్తరాకాండʼ`; dec_2024_december24_02: `ʼయాజ్ఞసేని ఆత్మకథʼ`; dec_2024_december24_02: `ʼఅమెకున్న చేస్తాయిʼ`. Most: mar_2025_march25_12 (41; 1,735 w), jul_2025_july25_05 (37; 1,916 w), dec_2024_december24_02 (30; 1,875 w), feb_2025_february25_05 (30; 2,030 w), jan_2024_january24_03 (22; 1,512 w)
- wikibooks: 3458: `пенెట్రేషన్`. Most: 3458 (1; 4,728 w)
- wikiquote: 5615: `액్షన్`; 5761: `మանչెస్టర్`; 6305: `вооружిత`. Most: 5615 (1; 338 w), 5761 (1; 388 w), 6305 (1; 63 w), 6464 (1; 129 w), 6579 (1; 56 w)

**word in Latin letters**

- wikipedia: 787: `Caucasian mongoloid`; 787: `AP`; 787: `APSFL`. Most: 181943 (360; 7,520 w), 112238 (232; 9,418 w), 303229 (202; 6,750 w), 489195 (196; 4,142 w), 92950 (192; 3,511 w)
- wikisource: ws_00005: `insensitive`; ws_00005: `Indian state`; ws_00005: `dominant Sepoy Mutiny`. Most: ws_00542 (2585; 233,910 w), ws_00541 (2104; 214,909 w), ws_01118 (2016; 236,548 w), ws_00362 (919; 22,285 w), ws_00654 (774; 81,959 w)
- auchithyam: apr_2023_april23_06: `Litterae`; apr_2023_april23_09: `Persona Non grata`; apr_2023_april23_11: `AHCI`. Most: dec_2025_december25_02 (103; 2,162 w), jul_2025_july25_07 (87; 2,480 w), mar_2024_march24_01 (82; 1,632 w), apr_2026_april26_01 (74; 3,112 w), may_2025_may25_02 (72; 2,797 w)
- factly: 12004: `DCP`; 12008: `CRPF`; 12008: `taji iraq huge explosion`. Most: 78767 (44; 1,092 w), 64048 (38; 547 w), 87169 (36; 597 w), 47694 (35; 746 w), 44825 (34; 739 w)
- oldfont_books: auth_4522c494: `Article titled The`; auth_4522c494: `Article titled Revolt of`; auth_4522c494: `The Committe`. Most: auth_8608dee8 (362; 57,836 w), auth_4522c494 (222; 67,988 w), tslc_bf277f09 (56; 23,159 w), tslc_b73b55ba (43; 35,866 w), tslc_c6298a4f (42; 10,604 w)
- wikibooks: 2101: `ply`; 2305: `sudo`; 2305: `D D`. Most: 3482 (60; 5,932 w), 3458 (57; 4,728 w), 3021 (46; 803 w), 3479 (45; 2,379 w), 2308 (17; 520 w)
- ammanudi: 2018_vol-4_issue-03: `CLEAR`; 2018_vol-4_issue-03: `leg islature executive Judiciary`; 2018_vol-4_issue-03: `site cite sight syllable no`. Most: 2018_vol-4_issue-03 (40; 16,974 w), 2018_vol-4_issue-04 (23; 16,242 w), 2019_vol-5_issue-01 (17; 17,151 w), 2019_vol-5_issue-05 (16; 18,992 w), 2019_vol-5_issue-11 (16; 16,662 w)
- wikiquote: 1787: `The mother of the tree`; 1830: `Quote`; 1866: `Proverbs`. Most: 5846 (30; 476 w), 5502 (15; 611 w), 2546 (14; 290 w), 5615 (12; 338 w), 5427 (10; 276 w)
- sahithivani: 1831: `Personality Development`; 1832: `man centered literature`; 1832: `content`. Most: 3349 (96; 1,976 w), 2776 (22; 2,361 w), 2774 (21; 1,067 w), 4048 (12; 3,322 w), 3348 (8; 1,831 w)
- blogs: spveerapaneni_35892152130702717: `K b`; spveerapaneni_228253092968064768: `System settings Appearance`; spveerapaneni_292178456538071438: `IT schools IT schools ODF`. Most: spveerapaneni_3904505151789151649 (19; 851 w), spveerapaneni_1011238696283612922 (13; 203 w), spveerapaneni_7065450076839804733 (12; 213 w), spveerapaneni_5268183831383267938 (11; 152 w), spveerapaneni_3848623367555131151 (10; 149 w)

**word in another script (not Telugu, not Latin)**

- wikipedia: 1119: `δ`; 1123: `सत्ययुग`; 1133: `κίνημα`. Most: 480214 (40; 8,354 w), 480030 (32; 6,942 w), 494917 (27; 3,612 w), 181943 (26; 7,520 w), 161204 (25; 883 w)
- wikisource: ws_00033: `श्री`; ws_00034: `ಅಲ್ಲ`; ws_00109: `Σ`. Most: ws_00224 (81; 165,273 w), ws_00621 (49; 8,486 w), ws_00521 (32; 11,319 w), ws_00189 (31; 60,844 w), ws_00197 (31; 61,338 w)
- auchithyam: dec_2024_december24_02: `ʼ`; dec_2024_december24_02: `ʼ`; dec_2025_december25_05: `ʼ`. Most: feb_2025_february25_05 (4; 2,030 w), dec_2024_december24_02 (2; 1,875 w), dec_2025_december25_05 (1; 2,252 w), mar_2025_march25_12 (1; 1,735 w)
- factly: 26119: `ತರಳಬಳು`; 30478: `കനല് ഒരിത്തിരി`; 32649: `Велесстрой`. Most: 50189 (3; 188 w), 30478 (2; 175 w), 41171 (2; 237 w), 26119 (1; 207 w), 32649 (1; 250 w)
- wikibooks: 3550: `️`; 3550: `️`; 3578: `️`. Most: 3578 (15; 567 w), 3550 (2; 981 w), 3579 (1; 708 w)
- ammanudi: 2018_vol-4_issue-03: `π`; 2018_vol-4_issue-03: `π`. Most: 2018_vol-4_issue-03 (2; 16,974 w)
- wikiquote: 5176: `孔夫子`; 5475: `ملاله يوسفزئي`; 5476: `ಸುಧಾ ಮೂರ್ತಿ`. Most: 5486 (6; 939 w), 5475 (2; 473 w), 5476 (2; 544 w), 5587 (2; 268 w), 6265 (2; 218 w)

**paragraph with under 90% of its words in Telugu script (condition 11)**

- wikipedia: 377358: `▪️ ముత్యాలహారం నూతన కవిత ప్రక్రియ`; 377358: `▪️ 1, 2, 3, 4 పాదాల్లో చివర అంత్యానుప్రాస ఉండాలి.`; 377358: `▪️ మొత్తం నాలుగు పాదంలో కూడా మాత్రలు 10 నుండి 12 వరకు ఉండాలి.`. Most: 377358 (4; 917 w), 458327 (3; 276 w), 485529 (1; 1,962 w)
- wikisource: ws_00490: `దంపతులను గూర్చిన పౌలు ముఖ్యభావం গু3ে. దంపతులు కొన్నిసార్లు శారీరకమైన క`; ws_00622: `©️ తెలుగు విశ్వవిద్యాలయం`. Most: ws_00490 (1; 12,374 w), ws_00622 (1; 116,649 w)
- wikibooks: 3578: `✍️ పిల్లల కోసం: నూతన సంవత్సరం శుభాకాంక్షల పత్రాలు తయారుచేయడం.`; 3578: `✍️ పిల్లల కోసం: శ్రీరాముడి పాత్రల నాటకం`; 3578: `✍️ పిల్లల కోసం: హనుమాన్ ముఖ శిల్పం తయారీ`. Most: 3578 (14; 567 w), 3579 (1; 708 w)
- wikiquote: 6426: `✒️ **"విద్య ఒక ఆయుధం – అది మనల్ని విముక్తి వైపుకు నడిపిస్తుంది."**`; 6449: `🗣️ **"తెలంగాణా ముద్దుబిడ్డ… దానిని తల్లి కడుపునుంచి బయటకు తీయాలి!"**`. Most: 6426 (1; 132 w), 6449 (1; 139 w)

**paragraph of 30 or more words with no common Telugu word (other language, Sanskrit verse, list)**

- wikipedia: 787: `బౌద్ధమతం చరిత్ర ప్రారంభంలో ఆంధ్రప్రదేశ్ కు వ్యాపించింది. దాదాపు వెయ్యి`; 787: `మద్రాస్ రాష్ట్రంలోని తెలుగు మాట్లాడే ప్రజల ప్రయోజనాలను పరిరక్షించే ప్ర`; 787: `జిల్లాల సవరణలతో 50 రెవెన్యూ విభాగాలను 75 కు పెంచారు. కొత్తగా 25 డివిజన`. Most: 74150 (20; 4,291 w), 4337 (19; 1,354 w), 88279 (16; 3,243 w), 337107 (15; 864 w), 75870 (13; 4,064 w)
- wikisource: ws_00001: `ఇందుకు నిదర్శనము లనేకములు కలవు. కుమారసంభవమను శైవకావ్యము నితఁడు రచియించ`; ws_00001: `తా॥పండితుడైన యొమహారాజా! నీకీర్తిని బ్రహ్మదేవుడు తక్కెడలో బెట్టి తూచదలచ`; ws_00004: `ప్రకృతమందు హిందూబాలికలకు ప్రత్యేకముగా వారల నిమిత్తము స్థాపింపబడిన పాఠశ`. Most: ws_00486 (364; 40,685 w), ws_00870 (284; 48,321 w), ws_00909 (249; 57,533 w), ws_00523 (210; 119,811 w), ws_01102 (208; 63,222 w)
- ocr_books: dli.language.2003: `కాకతి గణపతి దేవుని యేలుబడిలో ఏక ఖండంగా రూపొందిన తెలుగు సీమ బహమనీ సుల్త`; dli.language.2003: `శిష్టు కృష్ణమూర్తి కవి ఉత్పలమాలిక, సురవరము ప్రతాపరెడ్డి దండకము ఫారసీ, `; dli.language.2003: `ఆధునిక యుగంలో మహా పండితులైన వావిలి కొలను సుబ్బారావు, జనమంచి శేషాద్రిశర`. Most: in.ernet.dli.2015.333638 (151; 28,127 w), in.ernet.dli.2015.373252 (141; 24,809 w), in.ernet.dli.2015.385598 (129; 38,632 w), in.ernet.dli.2015.373508 (128; 45,094 w), in.ernet.dli.2015.371080 (125; 51,545 w)
- wikisource_unproofread: wsun_0000000: `ఇరువురును విందురు: బ్రహ్మచారి యీశ్వరభజన వినును; భోగి విలాస గీతములు విన`; wsun_0011058_Sri_Mahabagavathamu_Vol_1: `జయమను పేరు భారతమునకే కాక పురాణములకును వర్తించును. య అనునది ఒకటి కిని, `; wsun_0011058_Sri_Mahabagavathamu_Vol_1: `వైచుచు వంగి యాడు" (10-304) అను పద్యము కృష్ణుని మహత్త్వముతో పాటు సహజ బా`. Most: wsun_0096088_2015_386215_kumaara_sanbhavamu (224; 84,673 w), wsun_0146432_1932 (207; 82,878 w), wsun_0172160 (186; 50,605 w), wsun_0170728 (157; 85,459 w), wsun_0172159 (144; 49,460 w)
- wikisource_unproofread_pictures: sets_1_2_wsun_0034718_Satya_harishchandriiyamu: `ఓరీ! దుర్మతీ! ఇప్పటికిని నీనైసర్గికదుస్స్వభావము మాఱినదికాదే! ఆత్మస్తుత`; sets_1_2_wsun_0035522: `గుహను నిర్మించినట్లు సప్తమాశ్వాసాదిపద్యమువలన దెలియు చున్నది. ఈవంశమువార`; sets_1_2_wsun_0035522: `దీపక ! యలకాధిరాజ : దేవయతిప్పా!" / యని యున్నదనియు, దీనినిబట్టి తిప్పయసెట్`. Most: sets_3_wsun_0220736 (236; 159,314 w), sets_5_wsun_0131389_01_1938 (143; 67,201 w), sets_8_wsun_0218238_Purva_Gadha_Lahari_Dictionary_Of_Puurani (126; 83,903 w), sets_6_wsun_0149937_5 (112; 59,805 w), sets_6_wsun_0149936_4 (96; 47,154 w)
- assembly_proceedings: aplegislature.assembly.A.000021_13.07.1955: `రెండవది, 10 లక్షలరూపాయలు అధికంగా యీ బడ్జెట్టులో యిప్పుడు భవనాల క్రింద `; aplegislature.assembly.A.000046_07.05.1957: `వర్తక సంమాలు పెంపొందడానికి అవకాశముంటుంది. వాళ్ళు ప్రభుత్వానికి సహకార మ`; aplegislature.assembly.A.000046_08.05.1957: `యీ అయిదు రోజులు చర్చ జరుపుతున్నప్పుడు ప్రజలమీద భారం పడే ముఖ్యమైన యీ బి`. Most: aplegislature.assembly.A.000119.20.03.1963 (5; 5,672 w), aplegislature.assembly.A.000121_06.03.1963 (5; 13,036 w), aplegislature.assembly.A.000083_12.03.1960 (4; 2,748 w), aplegislature.assembly.A.000101.02.08.1965 (4; 5,587 w), aplegislature.assembly.A.000108.13.03.1961 (4; 10,189 w)
- auchithyam: apr_2023_april23_01: `స్వతహాగా వేదవేదాంగములను, సమస్తశాస్త్రములను అభ్యసించిన సోమనాథుడు, కేవలమ`; apr_2023_april23_07: `ఆదిలాబాద్ జిల్లాలో గోండులు, లంబాడీలు, ప్రధాన్, మన్నేవార్, కొలాం, నాయక్`; apr_2023_april23_11: `“సాహిత్యం లేకుంటే సాహిత్య విమర్శ రాదు. మంచి సాహిత్య విమర్శ లేకుంటే మంచ`. Most: vol3_issue4_april2022_drchsavitri (6; 1,766 w), nov_2024_november24_10 (4; 2,643 w), apr_2024_april24_08 (3; 2,806 w), jun_2023_june23_06 (3; 1,163 w), vol2_issue1_jan2021_chsrilakshmi (3; 1,325 w)
- factly: 13121: `పోస్ట్ చేసిన ఫోటో ని గూగుల్ రివర్స్ ఇమేజ్ సెర్చ్ లో వెతకగా సెర్చ్ రిజల`; 13588: `ఫాక్ట్ (నిజం): పోస్ట్ చేసిన వీడియోని సరిగ్గా చూస్తే టీచర్ విద్యార్థుల `; 20185: `క్లెయిమ్: అరెస్ట్ చేయబడిన టెర్రరిస్ట్ ని నేషనల్ కరెక్షనల్ సిస్టం ఫెసిల`. Most: 104139 (1; 198 w), 104740 (1; 225 w), 105680 (1; 355 w), 106014 (1; 281 w), 13121 (1; 114 w)
- assembly_debates: in.ernet.dli.2015.442552: `ఇవ్వడానికి సంశయింపరని మనవిచేస్తున్నాను. కనుక సౌకర్యాలు చేయండి. అందుకుగ`; in.ernet.dli.2015.442552: `చూస్తే, యీ సిద్ధేశ్వరము ప్రాజెక్టు రెండవ దశలోనే పూర్తిచేస్తే సస్యశ్యామ`; in.ernet.dli.2015.442552: `మెంటువారు హెచ్చు నీటిని తీసుకొనిపోవడానికి ప్రయత్నం చేస్తున్నారు. దానిక`. Most: in.ernet.dli.2015.442763 (5; 5,826 w), in.ernet.dli.2015.442552 (3; 9,294 w), in.ernet.dli.2015.442627 (3; 3,546 w), in.ernet.dli.2015.442804 (3; 5,315 w), in.ernet.dli.2015.442859 (3; 5,998 w)
- rxr: rxr_test_standard: `ద్వారం వైపుగా ఉన్నారు. కుడివైపుగా తిరిగి ముందుకు వెళ్ళండి. కుడివైపున మ`; rxr_train: `మీరు మెట్ల పైన ఉన్నారు. కొద్దిగా కుడివైపుకి తిరిగి, కిందికి వెళ్ళండి. `; rxr_train: `ఇప్పుడు మీరు కుర్చీ దెగ్గర వున్నారు కొద్దిగా ఎడమ వైపుకి తిరిగి నేరుగా `. Most: rxr_train (2; 360,130 w), rxr_test_standard (1; 69,418 w)
- oldfont_books: auth_4522c494: `అనంతపురం జిల్లా హిందూపురంలో స్థానిక ఖిలాఫత్ కమిటీ కార్యదర్శిగా హుసేన్ `; auth_4522c494: `బ్రిటీష్ ప్రభుత్వం ప్రసాదించిన పదవులు, బిరుదులు వదులుకోమని, సంపూర్ణ సహ`; auth_4522c494: `పశ్చిమగోదావరికి చెందిన కోరుమామిడి నివాసి సయ్యద్ దాదాసా సహాయ నిరాకరణ ఉద`. Most: tslc_3e6fbf57 (110; 74,877 w), tslc_3ac9febb (43; 19,523 w), auth_8608dee8 (33; 57,836 w), tslc_35a4f1e1 (32; 23,923 w), auth_4522c494 (29; 67,988 w)
- oldfont_books_ocr: auth_0dd59c13: `మాష్టారుగా, దేవుడు మాష్టారుగా, "కారా"గా, కారా మాష్టారుగా, కథల మాష్టారు`; auth_0dd59c13: `ఇరవైకి పైగా ఇంటర్వ్యూలు ఇచ్చారు కారాగారు. ఈశ్వర్, జగన్, ఉమామహేశ్వరరావు`; auth_0dd59c13: `మాటల్లో చెప్పాలంటే. "దోపిడీ నిజరూపాన్ని బలంగా సాహిత్యపు ఎజండాలోకి తీసు`. Most: tslc_dd2ca877 (29; 69,357 w), tslc_0f49e401 (26; 65,889 w), tslc_da7dd40d (22; 44,311 w), tslc_b3ab71c4 (11; 9,032 w), auth_0dd59c13 (4; 20,556 w)
- ocr_books_drama: andhranatakamila00ramasher: `యీ సచివుఁడేమాకు నకలంకమానసం బదియెందు నెఱుఁగ / జగదీశుఁడగు" నన్న సరణిఁబేర్వ`; andhranatakamila00ramasher: `దేవనాథునకు తలపోయనెక్కువ తక్కువల్లేవు / నొదవంగఁజేసియు నురుకృపాపరతఁ అతనినమ`; andhranatakamila00ramasher: `ములుచెప్పిరావు జలజాతదళనేత్రుఁ జారుపవిత్రుఁ / ధరణినిజన్మసా ర్థకముగాఁజేయ గ`. Most: in.ernet.dli.2015.373000 (31; 13,147 w), in.ernet.dli.2015.372320 (28; 11,664 w), vyasavalivol201venksher (13; 10,811 w), in.ernet.dli.2015.390036 (8; 7,501 w), in.ernet.dli.2015.392129 (8; 10,372 w)
- wikibooks: 1413: `సీ. ఆయంబునందు నాల్గవభాగమొండె మూఁడవ భాగమొండె నం దర్ధమొండె గాని మిక్కిలి`; 1413: `వ. మఱియు నాస్తక్యం, బనృతంబు, ప్రమాదం, బాలస్యం, బనర్థజ్ఞుల తోడి చింతనంబ`; 1830: `7_3_128 వ. అనుటయు నమ్మానస పతికి సూతసూనుం డిట్లను నట్లు సేసినం గినిసి గ`. Most: 3268 (31; 8,589 w), 3254 (3; 1,184 w), 3255 (3; 728 w), 3257 (3; 1,037 w), 1413 (2; 582 w)
- ammanudi: 2018_vol-4_issue-03: `అమ్మనుడుల రక్షణకై దేశంలోని సామాజిక, ప్రగతిశీల ప్రజాస్వామిక శక్తులన్నీ `; 2018_vol-4_issue-03: `వేంకటాచలయ్య రెండవగ్రేడు వకీలు పరీక్ష పాసై, కొంతకాలం నెల్లూరులో ప్లీడరు`; 2018_vol-4_issue-04: `ప్రకటించిందే రాతా. రజితాచలముల పల్టీల్ కొట్టుచు రాసిందంతా రోతా. జీవనమంద`. Most: 2019_vol-5_issue-08 (8; 16,779 w), 2018_vol-4_issue-09 (7; 18,517 w), 2019_vol-5_issue-05 (6; 18,992 w), 2018_vol-4_issue-06 (4; 17,661 w), 2019_vol-5_issue-04 (4; 1,227 w)
- wikiquote: 2001: `పొట్టి శ్రీరాములు ఆంధ్రరాష్ట్ర ఏర్పాటుకై కృషిచేసి ప్రాణాలు అర్పించిన మ`; 2169: `విలియం షేక్స్‌పియర్ ప్రముఖ ఆంగ్ల రచయిత. ఇతడు బ్రిటన్‌కు చెందినవాడు. ఏప`; 2223: `గురజాడ అప్పారావు తెలుగు సాహిత్యాన్ని సుసంపన్నం చేసిన గొప్ప సాహితీకారుల`. Most: 2001 (1; 91 w), 2169 (1; 291 w), 2223 (1; 183 w), 2361 (1; 95 w), 2591 (1; 128 w)
- sahithivani: 2774: `నల్లద్రాక్ష పందిరిలో మరొక కవిత “దూది పూల దుఃఖం” దీన్ని ఆంగ్లంలో “Cry C`; 2786: `పోలవరం, గిరిజనులు, పండగలు, గండి పోచమ్మ, భూదేవి పండుగ, మామిడి పండుగ, కొ`; 2934: `సమాజానికి ప్రతిబింబంగా సాహిత్యం నిలుస్తుంది. ఆధునిక కవిత్వం మొత్తం ప్ర`. Most: 3664 (4; 1,645 w), 3688 (2; 1,529 w), 2774 (1; 1,067 w), 2786 (1; 1,703 w), 2934 (1; 609 w)
- blogs: spveerapaneni_8233896978904426761: `ఆండ్రాయిడ్ 4.2.2 తో తెలుగు అక్షరాలు చూడడానికి మద్దతును కల్పించిన గూగుల`. Most: spveerapaneni_8233896978904426761 (1; 161 w)

**word with a letter sequence Telugu does not allow (broken conversion, OCR)**

- wikipedia: 1190: `మీల్్`; 1202: `ధాన్యాాలు`; 1228: `అజనాభాుని`. Most: 176103 (29; 1,227 w), 436988 (28; 411 w), 10563 (17; 2,025 w), 109073 (15; 330 w), 228479 (15; 637 w)
- wikisource: ws_00005: `తెలియజేేస్తుంది`; ws_00005: `సౖౖెనికాధికారుల`; ws_00005: `బహదూర్్`. Most: ws_00153 (426; 3,453 w), ws_00957 (202; 45,697 w), ws_00005 (133; 45,488 w), ws_00682 (115; 33,129 w), ws_00988 (93; 7,959 w)
- auchithyam: apr_2023_april23_04: `సభ్యుడౖి`; apr_2023_april23_06: `చే్సే`; apr_2026_april26_04: `ఌూ`. Most: vol3_issue1_jan2022_bmohannaik (126; 4,700 w), vol1_issue3_dec2020_drpsrinivas (5; 1,619 w), nov_2023_november23_12 (3; 1,714 w), nov_2024_november24_07 (3; 2,794 w), vol3_issue5_may2022_may22_04 (3; 1,886 w)
- factly: 16651: `రోజుా`; 26587: `చేేస్తూన్నారంట`; 74610: `ఇచ్చామన్నా్రు`. Most: 16651 (1; 276 w), 26587 (1; 197 w), 74610 (1; 265 w)
- rxr: rxr_test_standard: `ఎడమవై్పున`; rxr_train: `కుడివై్పున`; rxr_train: `కుడివై్పున`. Most: rxr_train (2; 360,130 w), rxr_test_standard (1; 69,418 w), rxr_val_unseen (1; 41,215 w)
- oldfont_books: auth_4522c494: `విస్తుృతం`; auth_4522c494: `విస్తుృతంగా`; auth_4522c494: `ి`. Most: tslc_b73b55ba (165; 35,866 w), tslc_3ac9febb (21; 19,523 w), tslc_c741736e (14; 13,252 w), tslc_bb20e6e0 (13; 9,531 w), auth_8608dee8 (12; 57,836 w)
- wikibooks: 1700: `దగ్గరికీి`; 1701: `రూ్హ్హ`; 1701: `డా్హ్హ`. Most: 3268 (4; 8,589 w), 3276 (3; 48,792 w), 1701 (2; 1,144 w), 3458 (2; 4,728 w), 1700 (1; 1,468 w)
- ammanudi: 2018_vol-4_issue-03: `ృ ౄ`; 2018_vol-4_issue-03: `ా`; 2018_vol-4_issue-03: `ి ీ`. Most: 2018_vol-4_issue-03 (16; 16,974 w), 2018_vol-4_issue-04 (8; 16,242 w), 2018_vol-4_issue-06 (8; 17,661 w), 2019_vol-5_issue-01 (2; 17,151 w), 2019_vol-5_issue-05 (2; 18,992 w)
- wikiquote: 1933: `ఆమెే`; 5615: `్షన్`; 5721: `ు`. Most: 6486 (5; 71 w), 1933 (1; 144 w), 5615 (1; 338 w), 5721 (1; 60 w), 5761 (1; 388 w)
- sahithivani: 2025: `ృత`; 3249: `లేెనప్పుడు`. Most: 2025 (1; 472 w), 3249 (1; 1,485 w)

**glued words (word-list test)**

- wikipedia: 786: `ప్రాచీనాంధ్రకాలంనాటి`; 786: `కూరపాడు`; 786: `నేలతీరులో`. Most: 63710 (748; 33,588 w), 314376 (385; 12,645 w), 34871 (336; 5,835 w), 440689 (320; 5,826 w), 74150 (289; 4,291 w)
- wikisource: ws_00001: `గద్యచక్రవర్తులను పుస్తకప్రకాశకులు కోరియుండుటచేతను నేనీపనికిఁ బూనికొంటిని`; ws_00001: `చాలవిచారకరము లోకమునంతటినీ తెలిసికొనఁగలుగుటకు`; ws_00001: `అనివ్రాయుచు రఘుకులమునఁ జెప్పఁదలచిన శతాబ్దమువాఁడై నొకరనిరి మాళవశకము`. Most: ws_00542 (12802; 233,910 w), ws_01118 (11996; 236,548 w), ws_00224 (11664; 165,273 w), ws_00541 (11631; 214,909 w), ws_00449 (7210; 80,209 w)
- ocr_books: dli.language.2003: `బహుముఖమయినది సాహిత్యాలతోను మండలితోను`; dli.language.2003: `సాహిత్యసంచికల ప్రకృతకృతిలో ఆరిపోలేదు`; dli.language.2003: `వ్యాసంగంలోగాని`. Most: in.ernet.dli.2015.371087 (6027; 69,320 w), in.ernet.dli.2015.370770 (4843; 59,925 w), in.ernet.dli.2015.333775 (4445; 57,125 w), in.ernet.dli.2015.492300 (4395; 64,546 w), in.ernet.dli.2015.371080 (4176; 51,545 w)
- wikisource_unproofread: wsun_0000000: `గ్రంథపీఠికయందు పుస్తకరూపమును`; wsun_0000000: `నీయనువాదములు`; wsun_0000000: `కానిసాధ్యము శివరామశాస్త్రిగా శివరామశాస్త్రిగారికిని బొందుఁగాత`. Most: wsun_0048890_Tallapaka_pada_sahityam (32743; 581,518 w), wsun_0146432_1932 (6994; 82,878 w), wsun_0170728 (6517; 85,459 w), wsun_0121359 (5800; 73,156 w), wsun_0096088_2015_386215_kumaara_sanbhavamu (4695; 84,673 w)
- wikisource_unproofread_pictures: sets_1_2_wsun_0034718_Satya_harishchandriiyamu: `నిడువారు`; sets_1_2_wsun_0034718_Satya_harishchandriiyamu: `రొక్కచోఁ గూడియుండుటచే`; sets_1_2_wsun_0034718_Satya_harishchandriiyamu: `గూరుచుండఁగా`. Most: sets_3_wsun_0220736 (8766; 159,314 w), sets_5_wsun_0131389_01_1938 (5606; 67,201 w), sets_6_wsun_0149937_5 (5285; 59,805 w), sets_8_wsun_0218238_Purva_Gadha_Lahari_Dictionary_Of_Puurani (5040; 83,903 w), sets_3_wsun_0149939_7 (4818; 49,432 w)
- assembly_proceedings: aplegislature.assembly.26.06.1964: `గాంధీజీగారి`; aplegislature.assembly.26.06.1964: `ఉపన్యాసములోను`; aplegislature.assembly.26.06.1964: `రకరకాలవారు`. Most: aplegislature.assembly.A.000108.14.03.1961 (449; 12,653 w), aplegislature.assembly.A.000121_06.03.1963 (397; 13,036 w), aplegislature.assembly.A.000021_13.07.1955 (388; 4,534 w), aplegislature.assembly.A.000151_09.03.1965 (355; 8,730 w), aplegislature.assembly.A.000110.22.03.1962 (349; 12,662 w)
- auchithyam: apr_2023_april23_01: `ప్రాఙ్నన్నయయుగం నన్నయయుగాలలో పురుడుపోసుకుని శివకవియుగంలో యుగసాహిత్యాన్ని వృషాధిపశతకంలో`; apr_2023_april23_01: `బరగువాడ`; apr_2023_april23_01: `శతకప్రక్రియకు`. Most: jul_2025_july25_01 (325; 9,657 w), dec_2024_december24_05 (247; 1,891 w), jan_2025_january25_06 (247; 6,156 w), dec_2024_december24_01 (227; 9,171 w), jan_2024_january24_01 (199; 4,315 w)
- factly: 12027: `మొదలుపెట్టినట్టుగా`; 12038: `నూతులపాటి`; 12074: `గుర్తించపడ్డాడు`. Most: 53992 (8; 296 w), 28809 (7; 440 w), 30563 (7; 331 w), 31192 (7; 403 w), 37261 (7; 723 w)
- assembly_debates: in.ernet.dli.2015.442552: `నివసించునటువంటి జారీచేసియున్నారు`; in.ernet.dli.2015.442552: `క్రిందికివస్తుంది`; in.ernet.dli.2015.442552: `బాగుచేత`. Most: in.ernet.dli.2015.442557 (692; 9,018 w), in.ernet.dli.2015.442964 (436; 7,384 w), in.ernet.dli.2015.442606 (424; 9,767 w), in.ernet.dli.2015.442552 (379; 9,294 w), in.ernet.dli.2015.442970 (379; 5,979 w)
- rxr: rxr_test_challenge: `ప్రవేశంలోకి`; rxr_test_challenge: `ఆహారబల్లకి చెక్కకుర్చీని`; rxr_test_challenge: `గాజుబల్లని`. Most: rxr_train (540; 360,130 w), rxr_test_standard (122; 69,418 w), rxr_test_challenge (92; 73,479 w), rxr_val_unseen (90; 41,215 w), rxr_val_seen (46; 30,277 w)
- oldfont_books: auth_4522c494: `ఆంగ్లసైన్యం ఎదుర్కొనప్పటికి`; auth_4522c494: `చిదిమివేశారు సహకరించినట్టు`; auth_4522c494: `నోచుకోకపోవడంతో`. Most: tslc_3e6fbf57 (2874; 74,877 w), tslc_35a4f1e1 (1318; 23,923 w), tslc_3ac9febb (986; 19,523 w), tslc_8573287a (798; 26,713 w), tslc_bf277f09 (695; 23,159 w)
- oldfont_books_ocr: auth_0dd59c13: `సజ్జనుడి`; auth_0dd59c13: `శీలవాదిగా`; auth_0dd59c13: `కథానిలయ`. Most: tslc_0f49e401 (1570; 65,889 w), tslc_dd2ca877 (1517; 69,357 w), tslc_41606636 (1263; 70,749 w), tslc_da7dd40d (755; 44,311 w), tslc_b3ab71c4 (513; 9,032 w)
- ocr_books_drama: andhranatakamila00ramasher: `రామకృష్ణమాచార్యులుగారిచే`; andhranatakamila00ramasher: `గ్రంధకర్తగారైన`; andhranatakamila00ramasher: `మాయింటనున్నవని`. Most: in.ernet.dli.2015.373000 (1542; 13,147 w), in.ernet.dli.2015.372320 (1251; 11,664 w), in.ernet.dli.2015.328669 (1210; 18,970 w), vyasavalivol201venksher (962; 10,811 w), in.ernet.dli.2015.333269 (839; 9,372 w)
- wikibooks: 1413: `దగువారిన్`; 1413: `నుండఁడుగా`; 1413: `ప్రతికారు`. Most: 3276 (1729; 48,792 w), 3268 (551; 8,589 w), 3111 (180; 5,252 w), 2508 (153; 9,742 w), 3136 (151; 3,767 w)
- ammanudi: 2018_vol-4_issue-03: `రజనీగారు`; 2018_vol-4_issue-03: `రజనీగారి రజనీగారి రజనీగారిది`; 2018_vol-4_issue-03: `మాధుర్యంతోనూ సౌందర్యంతోనూ కాంతరావుగారికి`. Most: 2019_vol-5_issue-05 (580; 18,992 w), 2019_vol-5_issue-11 (458; 16,662 w), 2018_vol-4_issue-12 (425; 17,391 w), 2019_vol-5_issue-10 (411; 17,029 w), 2019_vol-5_issue-01 (403; 17,151 w)
- wikiquote: 1785: `సినిమానుండీ`; 1785: `దరికిరాని`; 1785: `చెంగటలేవని`. Most: 4607 (134; 3,295 w), 1896 (77; 2,817 w), 5176 (43; 1,006 w), 5228 (35; 950 w), 2759 (28; 979 w)
- sahithivani: 1831: `సార్థకతకు సూక్తినిధులు విలక్షణతగల పరోక్షబోధ`; 1831: `నైమిశారణ్యంలోకి`; 1831: `గొల్పుతాడు`. Most: 1832 (106; 4,585 w), 2776 (91; 2,361 w), 3278 (81; 2,483 w), 4048 (68; 3,322 w), 3234 (66; 1,758 w)
- xm3600: captions: `అట్టపెట్టెలో కాల్చివున్న విలాసవంతమైనకారు మైదాన్ని హోలీహాక్ హాలీహాక్`. Most: captions (151; 50,134 w)
- blogs: spveerapaneni_35892152130702717: `ఉబుంటుసాఫ్ట్`; spveerapaneni_35892152130702717: `చెరిపివేయుట`; spveerapaneni_93602831731041026: `తయారుచేసుకోవడమే తయారుచేసుకోవాలంటే తయారుచేసుకోవడమే`. Most: spveerapaneni_3731082185706854591 (16; 555 w), spveerapaneni_3904505151789151649 (11; 851 w), spveerapaneni_8337532955363648193 (10; 684 w), spveerapaneni_8478797375552643446 (10; 547 w), spveerapaneni_6169229184557207245 (8; 463 w)

**hyphen and space inside a word, and the joined form is a known word (word-list test)**

- wikipedia: 1525: `మొహంజొ- దారో`; 113611: `ప్ర- భుత్వంబు`; 174291: `తరంగ- దైర్ఘ్యం`. Most: 113611 (1; 3,531 w), 1525 (1; 9,348 w), 174291 (1; 186 w), 364075 (1; 93 w)
- wikisource: ws_00039: `ప్ర- ముఖ`; ws_00039: `భ్రాం- తి`; ws_00039: `భా- ర్యను`. Most: ws_01035 (37; 13,514 w), ws_00581 (18; 51,682 w), ws_00583 (8; 54,546 w), ws_00650 (7; 35,034 w), ws_00582 (4; 20,311 w)
- ocr_books: in.ernet.dli.2015.370894: `సార- సాక్ష`; in.ernet.dli.2015.372587: `దా- నిని`. Most: in.ernet.dli.2015.370894 (1; 6,898 w), in.ernet.dli.2015.372587 (1; 7,117 w)
- wikisource_unproofread: wsun_0171760_Viakarana_Parijathamu: `వ్యా- సం`; wsun_0171760_Viakarana_Parijathamu: `వ్యా- సం`. Most: wsun_0171760_Viakarana_Parijathamu (2; 36,569 w)
- wikisource_unproofread_pictures: sets_1_2_wsun_0177052: `వె- న్నెల`. Most: sets_1_2_wsun_0177052 (1; 10,901 w)
- assembly_proceedings: aplegislature.assembly.A.000109.08.03.1961: `టెలి- కమ్యూనికేషన్`. Most: aplegislature.assembly.A.000109.08.03.1961 (1; 7,681 w)
- auchithyam: jul_2023_july23_01: `రామకృష్ణమా- చార్యులు`; nov_2023_spl_november23_spl_03: `తెలి- యక`. Most: jul_2023_july23_01 (1; 3,624 w), nov_2023_spl_november23_spl_03 (1; 2,015 w)
- ocr_books_drama: in.ernet.dli.2015.328669: `హృ- దయంబు`; in.ernet.dli.2015.373418: `చి- త్త`. Most: in.ernet.dli.2015.328669 (1; 18,970 w), in.ernet.dli.2015.373418 (1; 3,223 w)

**short paragraph repeated 3 or more times in one document (running head, refrain)**

- wikipedia: 1319: `విశ్వదాభిరామ వినుర వేమా. (x93)`; 1598: `సిల్వాస్సా టైమ్స్ (x3)`; 2390: `బొమ్మనహల్లి (బీజాపూర్) (x3)`. Most: 34871 (203; 5,835 w), 1319 (96; 3,277 w), 151914 (83; 1,964 w), 166242 (65; 1,897 w), 130134 (63; 367 w)
- wikisource: ws_00001: `కాళిదాస చరిత్ర (x6)`; ws_00020: `ఇట్లు భాషాసేవకులు, (x5)`; ws_00026: `కం. వీరేశలింగము. (x7)`. Most: ws_00480 (204; 145,107 w), ws_00034 (176; 44,927 w), ws_00258 (147; 31,491 w), ws_00271 (137; 14,231 w), ws_00920 (136; 2,974 w)
- ocr_books: in.ernet.dli.2015.328385: `నాకు నేడు (x4)`; in.ernet.dli.2015.328392: `[యుద్ధ రంగంలో] (x8)`; in.ernet.dli.2015.328416: `తెర పడును. (x3)`. Most: in.ernet.dli.2015.391176 (94; 35,892 w), in.ernet.dli.2015.370943 (73; 16,030 w), in.ernet.dli.2015.370973 (42; 52,648 w), in.ernet.dli.2015.331277 (40; 7,615 w), in.ernet.dli.2015.390315 (40; 11,018 w)
- wikisource_unproofread: wsun_0011058_Sri_Mahabagavathamu_Vol_1: `హ. తం. వా. కల్లూరి. రాయలు. బులుసు. (x20)`; wsun_0016024_BalaRamayanamu: `(తె ర లో) (x3)`; wsun_0016903_RameshwaraMahatyamu: `మహా ప్రబంధము నందుఁ (x3)`. Most: wsun_0048890_Tallapaka_pada_sahityam (304; 581,518 w), wsun_0096088_2015_386215_kumaara_sanbhavamu (130; 84,673 w), wsun_0047304_Tirupati_Venkata_Kavula_Natakamulu (55; 43,347 w), wsun_0011058_Sri_Mahabagavathamu_Vol_1 (45; 66,310 w), wsun_0121359 (41; 73,156 w)
- wikisource_unproofread_pictures: sets_1_2_wsun_0059832_Sitapaharanamu023271mbp: `సీ తా ప హ ర ణ ము. (x3)`; sets_1_2_wsun_0099022_ABHINAVA_SARASWATHI_1914_12_01_Volume_no: `మీఱినసామి! జోహారునీకు (x4)`; sets_1_2_wsun_0099131_Pranaya_Sarani_Rallapalli_Gopalakrishnas: `ప్రణ య స ర ణి (x3)`. Most: sets_6_wsun_0207739 (464; 30,842 w), sets_8_wsun_0218238_Purva_Gadha_Lahari_Dictionary_Of_Puurani (47; 83,903 w), sets_8_wsun_0060279_Bhaktirasashatak018555mbp (31; 7,262 w), sets_6_wsun_0149937_5 (20; 59,805 w), sets_5_wsun_0156446 (19; 9,304 w)
- assembly_proceedings: aplegislature.assembly.A.000054_26.02.1958: `తేది నాటికి (x7)`; aplegislature.assembly.A.000063_20.02.1959: `త్సర వా యి దా ల లో (x5)`; aplegislature.assembly.A.000085_20.02.1960: `నిల్వ తేలిన (x27)`. Most: aplegislature.assembly.A.000085_20.02.1960 (107; 2,792 w), aplegislature.assembly.A.000054_26.02.1958 (28; 2,145 w), aplegislature.assembly.A.000140.03.07.1964 (11; 4,758 w), aplegislature.assembly.A.000110.24.03.1962 (10; 8,724 w), aplegislature.assembly.A.000105.28.07.1961 (8; 3,953 w)
- auchithyam: jul_2025_july25_01: `(నందిరాజుచలపతిరావు స్త్రీలపాటలు. 2024. 470) (x3)`; jul_2025_july25_06: `"-కు" ని జోడించడం ద్వారా బహువచనం ఏర్పడుతుంది. (x3)`; jul_2026_july26_03: `శుద్ధ దైవత ప్రయోగాలు: (x3)`. Most: vol4_issue1_january2023_january23_04 (20; 1,841 w), nov_2023_spl_november23_spl_13 (15; 2,894 w), may_2023_may23_11 (14; 1,389 w), vol3_issue1_jan2022_bmohannaik (11; 4,700 w), nov_2023_november23_10 (9; 1,821 w)
- factly: 68430: `ఆర్థిక సంవత్సరంఉత్తర ప్రదేశ్తెలంగాణ (x3)`. Most: 68430 (3; 358 w)
- assembly_debates: in.ernet.dli.2015.442565: `"తీర్మానమునకు చివర ఈ క్రింది విషయమును చేర్చాలి. (x19)`; in.ernet.dli.2015.442566: `తీర్మానమునకు చివర ఈ క్రింది విషయమును చేర్చాలి. (x17)`; in.ernet.dli.2015.442804: `పెట్టుబడి ఖర్చు (x3)`. Most: in.ernet.dli.2015.442565 (22; 8,358 w), in.ernet.dli.2015.442566 (17; 3,890 w), in.ernet.dli.2015.442804 (3; 5,315 w)
- oldfont_books: tslc_b73b55ba: `విళఖ్థిటష: వరంగల్లు. (x3)`; tslc_bf277f09: `సీతానాథ్ కనకం సీతానాథ్ కనకం సీతానాథ్ కనకం (x3)`; tslc_c6298a4f: `మా ఊరంటే... మా ఊరంటే... (x3)`. Most: tslc_b73b55ba (3; 35,866 w), tslc_bf277f09 (3; 23,159 w), tslc_c6298a4f (3; 10,604 w)
- oldfont_books_ocr: auth_0dd59c13: `- పురాణం సుబ్రహ్మణ్యశర్మ (x11)`; auth_b3899898: `"ఉప్పగా ఉంది." (x3)`; tslc_0f49e401: `ఆధారాల సూచిక పాఠ్యం (x7)`. Most: tslc_da7dd40d (138; 44,311 w), tslc_41606636 (113; 70,749 w), tslc_0f49e401 (38; 65,889 w), auth_0dd59c13 (36; 20,556 w), auth_b3899898 (3; 3,616 w)
- ocr_books_drama: in.ernet.dli.2015.328930: `ద్వితీయ రంగం (x3)`; in.ernet.dli.2015.329401: `బెంతటి దవ్వుగ రువ్వునొ (x3)`; in.ernet.dli.2015.330219: `దృశ్యం ఒకటి (x4)`. Most: in.ernet.dli.2015.388936 (24; 7,261 w), in.ernet.dli.2015.330219 (10; 4,114 w), in.ernet.dli.2015.388100 (7; 7,571 w), in.ernet.dli.2015.390036 (7; 7,501 w), in.ernet.dli.2015.333269 (6; 9,372 w)
- wikibooks: 2661: `కావలసిన పదార్థాలు: (x3)`; 3095: `అంటే ఆరడి - అనకుంటే అలుసు (x3)`; 3116: `జమ్మి ఆకుతో విస్తరి కుట్టినట్లు (x3)`. Most: 3293 (9; 72 w), 3458 (9; 4,728 w), 3276 (8; 48,792 w), 3181 (4; 6,549 w), 2661 (3; 258 w)
- wikiquote: 4780: `సన్-జు(క్రీ.పూ.4వ శతాబ్ది, చైనా), యుద్ధకళ గ్రంథంలో. (x3)`; 5228: `7వ శ్లోకం (x3)`; 5847: `మూలం: సినిమా సంభాషణ (x5)`. Most: 5228 (6; 950 w), 5847 (5; 431 w), 6991 (5; 1,830 w), 4780 (3; 217 w)

Most frequent mixed-script words:

- wikipedia: `NHSకి` (104), `UKలో` (52), `CEలో` (49), `USలో` (39), `ADలో` (33), `Cవద్ద` (33), `GDPలో` (21), `BCలో` (20), `kమీ` (18), `IIను` (14), `ATMలు` (13), `USAలోని` (13), `తిరుమొழி` (12), `సర్గo` (11), `IIకు` (10), `IPAలో` (10), `ISKCONలో` (10), `Iని` (10), `Iలో` (10), `ODIలలో` (10), `USAలో` (10), `IIతో` (9), `XIలో` (9), `kiloమీటర్లు` (9), `తిరువాయిమొழி` (9)
- wikisource: `తిరుమొழி` (40), `తిరువాయిమొழி` (33), `కాcబట్టి` (24), `తిరుమழிశై` (21), `కాCబట్టి` (20), `శాII` (18), `వెంll` (16), `ఇతcడు` (14), `పెరియతిరుమొழி` (13), `అష్పాùఖుల్లా` (12), `తిరువాయిమొழிలో` (10), `θగా` (8), `కాcబోలును` (7), `కరూﬂలు` (7), `డవత్తునుθగా` (6), `అతcడు` (5), `క్రీII` (5), `తోcచదు` (5), `తోcచింది` (5), `నేcటి` (5), `పైCగా` (5), `శాI` (5), `సంll` (5), `శూழ்` (5), `సాﬁతంత్య్ర` (5)
- auchithyam: `చరణoలో` (6), `పదoలో` (4), `స్పష్టoగా` (4), `ʼనువ్వు` (4), `ʼనా` (3), `ʼయశోధర` (3), `ʼయాజ్ఞసేని` (3), `PDFలలో` (2), `PDFలు` (2), `అర్థo` (2), `ఆధారoగా` (2), `ఎoదుకంటే` (2), `కoఠస్థం` (2), `కoఠ్య` (2), `కలిగిoచ్చారు` (2), `కోణoలో` (2), `జరిగిoది` (2), `నిర్వేదo` (2), `పందొమ్మిదవశతాబ్దoలో` (2), `ప్రత్యేకoగా` (2), `బాలేoదుశేఖరం` (2), `బ్రహ్మoగారి` (2), `మనo` (2), `మోహo` (2), `వల్లిoచాడట` (2)
- factly: `EVMలను` (44), `FIRలో` (28), `GDPలో` (28), `EVMలు` (17), `AIతో` (15), `UKలో` (13), `EVMల` (11), `MoUలు` (11), `VATని` (11), `Factlyతో` (10), `STలకు` (9), `Xలో` (9), `AAPకు` (8), `PoKలోని` (8), `YouTubeలో` (8), `GSDPలో` (7), `RSSను` (7), `YSRCPకి` (7), `BRSకు` (6), `Facebookలో` (6), `RBIలో` (6), `SCలకు` (6), `BJPకి` (5), `FPOలో` (5), `Googleలో` (5)
- rxr: `వృత్తాకారo` (3), `గమ్యo` (2), `ద్వారాo` (1), `వృత్తాకారoలో` (1), `స్దానo` (1)
- oldfont_books: `Collegeలో` (1), `consciousnessఉండటం` (1), `eTట్గిార్లీఊ` (1), `nక్షరాలు` (1), `nదిగదిగొ` (1)
- wikibooks: `USలో` (3), `HTMLని` (2), `HTMLను` (2), `AAVుకు` (1), `APIలు` (1), `Akుగా` (1), `FENUగా` (1), `IITలు` (1), `MLలో` (1), `PCని` (1), `PIDని` (1), `Ranganadh़రంగనాధ్` (1), `UKలో` (1), `VisualEditorను` (1), `pubbaజన్మ` (1), `schoolకి` (1), `spiderని` (1), `txtని` (1), `అర్iauw` (1), `ప్రచురించుటo` (1), `భద్రపరచటo` (1), `ప్రాజెक్ట్స్‌పై` (1), `пенెట్రేషన్` (1)
- ammanudi: `Pచ్చోడు` (1), `ఉచ్చారణలున్నాయిbut` (1)
- wikiquote: `officerగా` (2), `вооружిత` (2), `FDIలు` (1), `FDRగా` (1), `GNBని` (1), `ITCకి` (1), `LSEలో` (1), `NCకి` (1), `NGOలు` (1), `SBIలో` (1), `ఆppeల్` (1), `ఉంటుOది` (1), `మరణించాru` (1), `శక్తులేoటో` (1), `స్థాపించాru` (1), `అక్టோబర్` (1), `ఆక్రమిస్తుందంటார்` (1), `తెಲುగు` (1), `హస్తক্ষেপకి` (1), `నفعం` (1), `మանչెస్టర్` (1), `액్షన్` (1)
- sahithivani: `గ్రంథసమÖహమునకు` (1), `తరుణo` (1), `దశఅవతారమÖర్తిగా` (1), `నిత్యదీపారాధŠనకై` (1), `బýరాముడు` (1), `భట్టుమÖర్తిల` (1), `మÖగ` (1), `మÖడవది` (1), `మÖడింటిలోనూ` (1), `మÖఢవిశ్వాసముతో` (1), `మÖర్ఛపోయి` (1), `విష్ణుమÖర్తి` (1), `వేమÖరి` (1), `శ్రీమహావిష్ణుమÖర్తిని` (1), `సమÖహమంతటి` (1)
- blogs: `LGలు` (1), `Xiaomiని` (1), `మరియుwww` (1)

Glued-word test: 1,607,248 word forms of the corpus are flagged. Part of these are real compound words, and Telugu joins words by sandhi; the rate per source is what matters.

| Source | Flagged occurrences | per 10,000 words | Documents |
|---|---|---|---|
| wikipedia | 201,430 | 100.07 | 33,732 |
| wikisource | 697,687 | 587.23 | 809 |
| ocr_books | 460,714 | 691.85 | 696 |
| wikisource_unproofread | 203,409 | 677.36 | 317 |
| wikisource_unproofread_pictures | 172,866 | 609.91 | 378 |
| assembly_proceedings | 37,345 | 311.35 | 327 |
| auchithyam | 28,600 | 250.78 | 576 |
| factly | 2,779 | 28.53 | 1,604 |
| assembly_debates | 39,763 | 435.18 | 218 |
| rxr | 890 | 15.49 | 5 |
| oldfont_books | 12,173 | 265.10 | 19 |
| oldfont_books_ocr | 7,498 | 213.97 | 18 |
| ocr_books_drama | 24,869 | 738.45 | 81 |
| wikibooks | 6,783 | 277.64 | 260 |
| ammanudi | 4,952 | 235.54 | 14 |
| wikiquote | 2,346 | 140.59 | 732 |
| sahithivani | 1,544 | 205.03 | 52 |
| xm3600 | 151 | 30.12 | 1 |
| blogs | 439 | 110.57 | 174 |

Rare word forms: share of a document's words whose form is seen under 10 times in the whole corpus. Clean prose has a few per cent (names, compounds); uncorrected OCR and broken font conversion have much more. Documents of 1,000 words or more:

| Source | Share in the source | Documents of 1,000 words or more | of them over 6% | Words in them | of them over 10% | Words in them | Highest (share; words) |
|---|---|---|---|---|---|---|---|
| wikipedia | 8.050% | 3,153 | 2,220 | 5,664,488 (28.140%) | 954 | 2,157,329 (10.717%) | 111755 (47.7%; 1,153 w), 153283 (43.2%; 1,681 w), 4337 (42.3%; 1,354 w), 85486 (41.2%; 1,020 w), 479245 (39.7%; 1,035 w), 74150 (39.4%; 4,291 w), 501372 (39.4%; 1,187 w), 53265 (39.0%; 1,319 w) |
| wikisource | 28.717% | 619 | 619 | 11,807,815 (99.384%) | 603 | 11,570,768 (97.389%) | ws_00225 (68.9%; 4,914 w), ws_00467 (61.1%; 1,088 w), ws_00623 (58.0%; 4,133 w), ws_00967 (56.0%; 10,596 w), ws_00995 (55.5%; 1,870 w), ws_00389 (55.1%; 2,520 w), ws_00540 (54.3%; 9,891 w), ws_01117 (53.9%; 1,019 w) |
| ocr_books | 33.145% | 595 | 595 | 6,618,147 (99.384%) | 595 | 6,618,147 (99.384%) | in.ernet.dli.2015.394874 (71.3%; 4,986 w), in.ernet.dli.2015.373289 (69.0%; 1,737 w), in.ernet.dli.2015.332986 (67.0%; 1,179 w), in.ernet.dli.2015.373444 (66.8%; 1,351 w), in.ernet.dli.2015.333193 (66.4%; 3,838 w), in.ernet.dli.2015.370957 (62.2%; 9,933 w), in.ernet.dli.2015.332235 (62.1%; 3,071 w), in.ernet.dli.2015.331393 (62.0%; 3,643 w) |
| wikisource_unproofread | 34.570% | 241 | 241 | 2,982,241 (99.310%) | 241 | 2,982,241 (99.310%) | wsun_0196465_by (73.4%; 1,578 w), wsun_0184303 (69.2%; 3,153 w), wsun_0059591_2015_370872_Raamaraajyamu (66.4%; 1,063 w), wsun_0193444 (61.5%; 2,347 w), wsun_0087437_Adhyatma_Ramayana_Keertanalu (61.2%; 3,328 w), wsun_0172522 (60.6%; 1,205 w), wsun_0172235 (59.7%; 3,119 w), wsun_0172513 (59.0%; 1,045 w) |
| wikisource_unproofread_pictures | 29.891% | 276 | 275 | 2,767,415 (97.640%) | 272 | 2,730,643 (96.342%) | sets_8_wsun_0085942_Desinguraju_Katha_Ravuru_Venkatasubbayya (90.2%; 1,340 w), sets_5_wsun_0240435 (70.7%; 4,820 w), sets_6_wsun_0193988 (69.0%; 1,811 w), sets_8_wsun_0240130 (67.6%; 3,490 w), sets_4_wsun_0173869 (66.0%; 1,937 w), sets_8_wsun_0214257_1895_SarpaVishayaSarvasvaSangrahamu_Telu (63.9%; 1,965 w), sets_1_2_wsun_0099022_ABHINAVA_SARASWATHI_1914_12_01_Volume_no (62.5%; 1,172 w), sets_6_wsun_0177185 (61.6%; 1,137 w) |
| assembly_proceedings | 11.631% | 284 | 284 | 1,175,505 (98.003%) | 231 | 969,018 (80.788%) | aplegislature.assembly.A.000021_13.07.1955 (22.9%; 4,534 w), aplegislature.assembly.A.000068_21.08.1958 (16.2%; 1,788 w), aplegislature.assembly.A.000036_28.03.1956 (15.5%; 1,381 w), aplegislature.assembly.A.000142.27.03.1964 (14.9%; 2,633 w), aplegislature.assembly.A.000131_21.02.1964 (14.8%; 1,685 w), aplegislature.assembly.A.000135_16.07.1964 (14.8%; 2,439 w), aplegislature.assembly.A.000046_08.05.1957 (14.7%; 3,608 w), aplegislature.assembly.A.000062.27.02.1959 (14.6%; 1,632 w) |
| auchithyam | 13.104% | 517 | 489 | 1,027,024 (90.055%) | 348 | 717,136 (62.882%) | vol3_issue4_april2022_drjmrkadkaruna (41.3%; 1,010 w), dec_2024_december24_05 (36.1%; 1,891 w), vol4_issue1_january2023_january23_02 (35.9%; 1,185 w), oct_2023_october23_01 (34.3%; 1,913 w), jan_2024_january24_03 (33.7%; 1,512 w), apr_2025_april25_04 (31.8%; 1,020 w), apr_2023_april23_01 (31.6%; 1,435 w), vol3_issue2_feb2022_drelchuri (31.2%; 3,187 w) |
| factly | 3.516% | 3 | 0 | 0 (0.000%) | 0 | 0 (0.000%) | 78767 (3.7%; 1,092 w), 86304 (1.5%; 1,109 w), 52582 (1.5%; 1,142 w) |
| assembly_debates | 14.312% | 208 | 208 | 907,270 (99.296%) | 198 | 872,476 (95.488%) | in.ernet.dli.2015.442691 (24.7%; 1,174 w), in.ernet.dli.2015.442690 (23.0%; 4,029 w), in.ernet.dli.2015.442754 (22.2%; 4,689 w), in.ernet.dli.2015.442557 (21.6%; 9,018 w), in.ernet.dli.2015.442743 (21.2%; 2,740 w), in.ernet.dli.2015.443025 (21.1%; 3,750 w), in.ernet.dli.2015.442878 (20.7%; 4,462 w), in.ernet.dli.2015.442681 (20.6%; 1,993 w) |
| rxr | 0.859% | 5 | 0 | 0 (0.000%) | 0 | 0 (0.000%) | rxr_val_unseen (1.1%; 41,215 w), rxr_val_seen (1.0%; 30,277 w), rxr_train (0.9%; 360,130 w), rxr_test_challenge (0.7%; 73,479 w), rxr_test_standard (0.7%; 69,418 w) |
| oldfont_books | 15.652% | 19 | 19 | 459,189 (100.000%) | 13 | 241,293 (52.548%) | tslc_35a4f1e1 (26.6%; 23,923 w), tslc_bb20e6e0 (26.6%; 9,531 w), tslc_45ded9e1 (26.5%; 11,240 w), tslc_3ac9febb (26.0%; 19,523 w), tslc_c741736e (26.0%; 13,252 w), tslc_03cd84ea (25.0%; 11,015 w), tslc_3e6fbf57 (22.2%; 74,877 w), tslc_c6298a4f (22.1%; 10,604 w) |
| oldfont_books_ocr | 14.080% | 16 | 16 | 349,608 (99.768%) | 12 | 267,646 (76.379%) | tslc_b3ab71c4 (31.1%; 9,032 w), auth_b3899898 (23.6%; 3,616 w), auth_4109ff57 (23.3%; 4,477 w), tslc_41606636 (21.5%; 70,749 w), auth_7f14d2ca (15.3%; 2,011 w), ia_PsychologyOfSelfConcept (15.0%; 16,696 w), auth_1b47b1f5 (13.5%; 1,435 w), tslc_0f49e401 (12.1%; 65,889 w) |
| ocr_books_drama | 35.104% | 63 | 63 | 328,151 (97.440%) | 63 | 328,151 (97.440%) | in.ernet.dli.2015.371890 (54.0%; 2,032 w), in.ernet.dli.2015.386610 (52.7%; 2,830 w), in.ernet.dli.2015.330011 (49.3%; 1,753 w), dli.ministry.29426 (48.9%; 1,497 w), in.ernet.dli.2015.371904 (48.6%; 2,514 w), in.ernet.dli.2015.333205 (48.4%; 1,631 w), in.ernet.dli.2015.371603 (47.6%; 1,621 w), in.ernet.dli.2015.387427 (46.2%; 1,053 w) |
| wikibooks | 16.956% | 50 | 42 | 153,602 (62.872%) | 40 | 148,307 (60.705%) | 3257 (46.6%; 1,037 w), 3254 (44.8%; 1,184 w), 3256 (43.0%; 1,393 w), 3268 (41.7%; 8,589 w), 3260 (38.0%; 1,044 w), 3154 (21.4%; 1,142 w), 3276 (21.0%; 48,792 w), 3156 (20.0%; 2,600 w) |
| ammanudi | 12.719% | 14 | 14 | 210,237 (100.000%) | 14 | 210,237 (100.000%) | 2019_vol-5_issue-05 (15.8%; 18,992 w), 2019_vol-5_issue-04 (14.6%; 1,227 w), 2019_vol-5_issue-01 (13.6%; 17,151 w), 2019_vol-5_issue-11 (13.4%; 16,662 w), 2019_vol-5_issue-03 (13.4%; 1,175 w), 2019_vol-5_issue-02 (13.1%; 16,290 w), 2019_vol-5_issue-08 (13.1%; 16,779 w), 2019_vol-5_issue-10 (13.0%; 17,029 w) |
| wikiquote | 8.966% | 5 | 5 | 10,158 (6.088%) | 4 | 8,328 (4.991%) | 5176 (18.2%; 1,006 w), 4607 (14.6%; 3,295 w), 1896 (12.2%; 2,817 w), 1813 (10.3%; 1,210 w), 6991 (7.7%; 1,830 w) |
| sahithivani | 11.053% | 37 | 31 | 53,670 (71.268%) | 22 | 39,056 (51.862%) | 1868 (23.9%; 1,166 w), 1831 (18.5%; 1,241 w), 2026 (17.6%; 1,383 w), 2776 (16.3%; 2,361 w), 2974 (16.3%; 1,569 w), 3672 (16.2%; 2,000 w), 3249 (16.0%; 1,485 w), 3411 (15.8%; 1,027 w) |
| xm3600 | 3.014% | 1 | 0 | 0 (0.000%) | 0 | 0 (0.000%) | captions (3.0%; 50,134 w) |
| blogs | 8.342% | 0 | 0 | 0 (0.000%) | 0 | 0 (0.000%) |  |

All documents of 1,000 words or more over 4%: `corpus_validation/rare_word_documents.tsv`.

## Paragraphs (e)

The first paragraph of a document (its title, where the cleaner writes one) is not counted here.

| Source | Body paragraphs | Not ending in sentence punctuation | Words in them | Under 3 words | Under 5 words | Words in paragraphs under 5 words | With line breaks (verse) |
|---|---|---|---|---|---|---|---|
| wikipedia | 1,009,489 | 507,913 (50.314%) | 1,887,835 (9.378%) | 330,514 (32.741%) | 483,273 (47.873%) | 1,028,365 (5.109%) | 4,109 |
| wikisource | 457,849 | 169,749 (37.075%) | 2,653,322 (22.333%) | 75,766 (16.548%) | 129,138 (28.205%) | 296,213 (2.493%) | 94,748 |
| ocr_books | 554,951 | 357,203 (64.367%) | 4,343,603 (65.227%) | 59,268 (10.680%) | 174,867 (31.510%) | 505,491 (7.591%) | 53,730 |
| wikisource_unproofread | 337,595 | 274,758 (81.387%) | 2,310,052 (76.926%) | 32,067 (9.499%) | 132,462 (39.237%) | 410,168 (13.659%) | 55,617 |
| wikisource_unproofread_pictures | 263,879 | 194,124 (73.566%) | 1,845,173 (65.101%) | 33,488 (12.691%) | 102,528 (38.854%) | 298,489 (10.531%) | 29,963 |
| assembly_proceedings | 49,785 | 33,279 (66.845%) | 881,622 (73.502%) | 2,050 (4.118%) | 4,034 (8.103%) | 10,167 (0.848%) | 1,032 |
| auchithyam | 42,523 | 13,734 (32.298%) | 99,571 (8.731%) | 4,971 (11.690%) | 12,789 (30.075%) | 35,866 (3.145%) | 0 |
| factly | 25,533 | 559 (2.189%) | 10,319 (1.060%) | 241 (0.944%) | 472 (1.849%) | 1,143 (0.117%) | 0 |
| assembly_debates | 35,713 | 24,438 (68.429%) | 668,473 (73.161%) | 808 (2.262%) | 1,654 (4.631%) | 4,176 (0.457%) | 519 |
| rxr | 10,561 | 87 (0.824%) | 4,789 (0.834%) | 0 (0.000%) | 0 (0.000%) | 0 (0.000%) | 0 |
| oldfont_books | 16,473 | 5,258 (31.919%) | 131,635 (28.667%) | 651 (3.952%) | 1,835 (11.139%) | 5,211 (1.135%) | 4,756 |
| oldfont_books_ocr | 18,481 | 10,503 (56.831%) | 146,933 (41.931%) | 2,915 (15.773%) | 5,985 (32.385%) | 15,026 (4.288%) | 2,100 |
| ocr_books_drama | 43,978 | 27,656 (62.886%) | 220,723 (65.541%) | 5,465 (12.427%) | 15,581 (35.429%) | 44,829 (13.311%) | 8,479 |
| wikibooks | 19,504 | 11,791 (60.454%) | 57,464 (23.521%) | 4,168 (21.370%) | 9,442 (48.411%) | 25,565 (10.464%) | 740 |
| ammanudi | 5,800 | 602 (10.379%) | 15,920 (7.572%) | 109 (1.879%) | 392 (6.759%) | 1,196 (0.569%) | 390 |
| wikiquote | 13,105 | 4,349 (33.186%) | 27,333 (16.381%) | 1,677 (12.797%) | 3,441 (26.257%) | 8,554 (5.126%) | 106 |
| sahithivani | 3,378 | 1,142 (33.807%) | 6,186 (8.214%) | 549 (16.252%) | 1,169 (34.606%) | 3,048 (4.047%) | 0 |
| xm3600 | 0 | 0 (0) | 0 (0.000%) | 0 (0) | 0 (0) | 0 (0.000%) | 0 |
| blogs | 1,414 | 482 (34.088%) | 4,812 (12.120%) | 173 (12.235%) | 378 (26.733%) | 1,013 (2.551%) | 0 |

## Most frequent paragraphs and lines (f)

Most frequent paragraphs (up to 300 characters). Those found 20 times or more: 1,480 distinct, 127,580 occurrences, 181,013 words (0.353%).

| Count | Words in all | By source | Text |
|---|---|---|---|
| 5,472 | 5,472 | wikipedia 5464, wikisource 3, ocr_books 1, wikibooks 2, wikiquote 2 | చరిత్ర |
| 4,744 | 9,488 | wikipedia 4744 | రాజకీయ జీవితం |
| 2,896 | 2,896 | wikipedia 2895, wikiquote 1 | మరణం |
| 2,584 | 2,584 | wikipedia 2583, wikisource 1 | నటీనటులు |
| 2,561 | 5,122 | wikipedia 2559, wikiquote 2 | వ్యక్తిగత జీవితం |
| 2,220 | 2,220 | wikipedia 18, wikisource 2192, auchithyam 9, oldfont_books 1 | పల్లవి: |
| 2,209 | 4,418 | wikipedia 2200, wikisource 3, wikiquote 6 | జీవిత విశేషాలు |
| 2,032 | 2,032 | wikipedia 2032 | కెరీర్ |
| 1,688 | 1,688 | wikipedia 1678, wikisource 5, wikisource_unproofread_pictures 2, wikiquote 3 | రచనలు |
| 1,428 | 1,428 | wikipedia 1427, wikiquote 1 | పురస్కారాలు |
| 1,375 | 2,750 | wikipedia 1375 | సాంకేతిక నిపుణులు |
| 1,242 | 1,242 | wikipedia 1242 | తారాగణం |
| 1,225 | 2,450 | wikipedia 1225 | ప్రారంభ జీవితం |
| 1,144 | 1,144 | wikipedia 1130, wikisource 1, wikiquote 13 | పాటలు |
| 1,065 | 1,065 | wikipedia 1065 | భౌగోళికం |
| 1,044 | 1,044 | wikipedia 1044 | అవార్డులు |
| 988 | 1,976 | wikipedia 988 | సాంకేతిక వర్గం |
| 960 | 1,920 | wikipedia 960 | జననం, విద్యాభాస్యం |
| 924 | 924 | wikipedia 924 | సాంకేతికవర్గం |
| 894 | 894 | wikipedia 894 | జననం |
| 876 | 876 | wikipedia 876 | సంఘటనలు |
| 835 | 835 | wikipedia 835 | జననాలు |
| 821 | 821 | wikipedia 815, wikisource 1, wikisource_unproofread_pictures 1, wikiquote 4 | విశేషాలు |
| 779 | 779 | wikipedia 772, wikisource 4, wikisource_unproofread_pictures 1, assembly_proceedings 1, wikiquote 1 | విద్య |
| 752 | 752 | wikipedia 752 | మరణాలు |
| 729 | 729 | wikipedia 729 | నటవర్గం |
| 689 | 689 | wikipedia 689 | నేపథ్యం |
| 643 | 643 | wikipedia 643 | నిర్మాణం |
| 592 | 1,184 | wikipedia 592 | పాటల జాబితా |
| 577 | 577 | wikipedia 576, wikibooks 1 | గణాంకాలు |
| 548 | 1,096 | wikipedia 548 | ఎన్నికైన సభ్యులు |
| 525 | 1,050 | wikipedia 525 | వృత్తి జీవితం |
| 525 | 525 | wikipedia 524, wikisource 1 | సంస్కృతి |
| 495 | 495 | wikipedia 482, wikibooks 13 | ఉపయోగాలు |
| 478 | 478 | wikipedia 477, wikisource 1 | బాల్యం |
| 466 | 466 | wikipedia 466 | సినిమాలు |
| 454 | 454 | wikipedia 454 | వాతావరణం |
| 438 | 876 | wikipedia 438 | జీవిత చరిత్ర |
| 435 | 870 | wikipedia 435 | ఇతర వివరాలు |
| 433 | 433 | wikipedia 7, wikisource 1, wikiquote 425 | వ్యాఖ్యలు |
| 424 | 424 | wikipedia 422, wikiquote 2 | జీవితం |
| 420 | 420 | wikisource 411, ocr_books 3, wikisource_unproofread 2, wikisource_unproofread_pictures 4 | శ్రీరస్తు |
| 402 | 402 | wikipedia 402 | ఫిల్మోగ్రఫీ |
| 398 | 796 | wikipedia 398 | బాల్యం, విద్యాభ్యాసం |
| 394 | 788 | wikipedia 394 | రెవెన్యూ గ్రామాలు |
| 389 | 389 | wikipedia 389 | ఆర్ధికం |
| 386 | 386 | wikipedia 382, wikisource 2, oldfont_books 1, wikiquote 1 | మతం |
| 378 | 378 | wikipedia 8, wikisource 230, ocr_books 53, wikisource_unproofread 19, wikisource_unproofread_pictures 14, ocr_books_drama 54 | శ్రీ |
| 362 | 362 | wikisource 362 | సంస్కృతన్యాయములు |
| 352 | 352 | wikipedia 350, wikiquote 2 | వారసత్వం |
| 351 | 351 | wikipedia 348, wikibooks 3 | లక్షణాలు |
| 349 | 349 | wikipedia 349 | కుటుంబం |
| 349 | 349 | wikipedia 344, wikibooks 1, wikiquote 4 | వివరణ |
| 349 | 349 | wikipedia 349 | వివాహం |
| 342 | 1,026 | wikipedia 342 | ప్రారంభ జీవితం, విద్యాభ్యాసం |
| 339 | 339 | wikipedia 339 | విభాగాలు |
| 331 | 331 | wikipedia 326, wikisource 1, wikibooks 2, wikiquote 2 | సంగీతం |
| 330 | 660 | wikipedia 330 | జనాభా గణాంకాలు |
| 319 | 319 | wikipedia 317, wikiquote 2 | టెలివిజన్ |
| 319 | 319 | wikipedia 317, wikisource 1, wikisource_unproofread_pictures 1 | భాషలు |
| 316 | 316 | wikisource 316 | వలలో |
| 314 | 628 | wikipedia 314 | 2001 లో గణాంకాలు |
| 313 | 313 | wikipedia 313 | రవాణా |
| 311 | 311 | wikipedia 311 | వృత్తి |
| 302 | 906 | wikipedia 302 | మండలం లోని గ్రామాలు |
| 296 | 592 | wikipedia 296 | అంతర్జాతీయ కెరీర్ |
| 292 | 292 | wikipedia 288, wikisource 4 | సాహిత్యం |
| 290 | 580 | wikipedia 290 | నిర్వహించిన పదవులు |
| 284 | 284 | wikipedia 284 | బ్రహ్మానందం |
| 269 | 269 | wikipedia 268, wikisource 1 | క్రీడలు |

Most frequent lines inside paragraphs with line breaks. Those found 20 times or more: 32 distinct, 1,877 occurrences, 4,749 words (0.009%).

| Count | Words in all | By source | Text |
|---|---|---|---|
| 137 | 274 | wikisource_unproofread_pictures 137 | తయారుచేసే విధానం |
| 115 | 460 | wikisource 115 | భూరిగుణయూథ కాశికాపురసనాథ విగళితామర్త్యరిపుయోధ విశ్వనాథ! |
| 108 | 324 | wikisource 108 | కామ కరుణాలలామ లోకాభిరామ. |
| 108 | 324 | wikisource 108 | రమ్యగుణధామ భద్రాద్రిరామ సత్య |
| 103 | 206 | wikisource 103 | నవ్యతరభోగి శ్రీసదానందయోగి. |
| 102 | 204 | wikisource 102 | రాజగోపాల రాధామనోజఖేల. |
| 102 | 204 | wikisource 102 | సురుచిరాకార ఉన్నవపురవిహార |
| 100 | 200 | wikisource 100 | భూషణవికాస! శ్రీధర్మపురనివాస! |
| 99 | 297 | wikisource 98, wikisource_unproofread 1 | వైరిహరరంహ! సింహాద్రి నారసింహ! |
| 93 | 465 | wikisource 93 | తెలిసి మెలగ మేలు తెలుగు బాల. |
| 90 | 180 | wikisource 90 | ఓ రాములమ్మ! |
| 89 | 178 | wikisource 89 | అని పలుకు . . . . . |
| 51 | 102 | wikisource 51 | ఈమనియగస్త్యలింగ బాలేందుసంగ. |
| 51 | 102 | oldfont_books_ocr 51 | గోల్కొండ చరిత్ర |
| 50 | 100 | wikisource_unproofread 50 | భవ్యగుణశీల వేణుగోపాలబాల. |
| 48 | 144 | wikisource 48 | బోయులో మా బెస్తలు |
| 43 | 86 | ocr_books 3, wikisource_unproofread 1, wikisource_unproofread_pictures 39 | ఎ ఎ |
| 34 | 68 | ocr_books 34 | ప్ర భ |
| 32 | 64 | wikisource 32 | పాడెనమ్మా! భవుఁడు |
| 31 | 62 | ocr_books 29, wikisource_unproofread 2 | అని మూలము. |
| 29 | 58 | wikisource_unproofread 29 | శ్రీయుతాకార వల్లవీచిత్తచోర |
| 27 | 54 | wikisource 27 | ఆడెనమ్మా! శివుఁడు |
| 27 | 81 | ocr_books 27 | నా రా ణి |
| 25 | 75 | ocr_books 25 | నా ప్రియమైన నీడూ, |
| 24 | 48 | wikisource 24 | : పాడెనమ్మా! భవుఁడు |
| 24 | 48 | wikisource 24 | తిరునక్షత్ర తనియన్:- |
| 24 | 96 | wikisource 24 | సతతము సంతస మొసంగు సత్యవ్రతికిన్ |
| 23 | 46 | wikisource 23 | తప్పు - ఒప్పు |
| 23 | 69 | wikisource 23 | విజయరఘునాథ! తొండమాన్ విభువజీర. |
| 23 | 46 | ocr_books 10, wikisource_unproofread 13 | విషయ సంఖ్య. |

Paragraphs over 300 characters found more than once (same text to the letter): 81 distinct, 152 copies beyond the first, 6,260 words in those copies (0.012%). Those with most repeated words:

| Count | Words each | By source | First document | Text |
|---|---|---|---|---|
| 48 | 43 | wikipedia 48 | wikipedia/41688 | ప్రతి యుగానికి ( యుగం ) 60 సంవత్సరాల చక్రం ఉంటుంది. ఉగాది సంవత్సరంలోని ప్రతి సంవత్సరం జ్యో |
| 24 | 38 | wikipedia 24 | wikipedia/344524 | ఐఏఎస్ క్యాడర్‌లో సబ్ కలెక్టర్ లేదా డిప్యూటి కలెక్టర్ హోదాలో ఉన్న రెవెన్యూ డివిజనల్ అధికారి |
| 3 | 54 | wikipedia 3 | wikipedia/323893 | పురపాలక సంఘం కౌన్సిల్ కు ప్రతి 5 సంవత్సరాలకు ఒకసారి ఎన్నిక జరుగుతుంది. పురపాలక సంఘం పరిధిల |
| 3 | 42 | wikibooks 3 | wikibooks/3197 | అనే భాషావేత్త చెప్పిన అర్థం - తరతరాల వాడుక వలన భాషలో కొన్ని పదాల వాడుక శిలావశేషంగా స్థిరపడ |
| 3 | 38 | wikipedia 3 | wikipedia/295868 | కళాశాలలో అందించే ప్రధాన అండర్ గ్రాడ్యుయేట్ కోర్సు MBBS (బ్యాచిలర్ ఆఫ్ మెడిసిన్, బ్యాచిలర్  |
| 2 | 56 | wikipedia 2 | wikipedia/488195 | ఆయన మే 2025లో యూఏఈ పర్యటన కోసం బంగ్లాదేశ్ జట్టులో ఎంపికయ్యాడు. ఆయన 2025 మే 17న ఎమన్ మొదటి  |
| 2 | 55 | wikipedia 2 | wikipedia/484407 | ఆల్ ఇండియా హోమ్ రూల్ లీగ్‌ను 1916 సెప్టెంబరులో మద్రాసు అన్నీ బెసెంట్ ప్రారంభించారు. ఇంతలో  |
| 2 | 55 | wikipedia 2 | wikipedia/66103 | విత్తనం లేక బీజ కణము క్రమంగా పెరగడం ప్రారంభించడాన్ని బీజోత్పత్తి అంటారు. ఈ విధంగా విత్తనం  |
| 2 | 54 | wikipedia 2 | wikipedia/102831 | మథురకు సమీపంలో ఉన్న గోవర్ధన గిరి హిందువులకు ఒక ప్రసిద్ధ పుణ్యక్షేత్రము.ఒక పురాణం ప్రకారం ఈ |
| 2 | 54 | wikipedia 2 | wikipedia/156396 | నరహరి తీర్థ (c. 1243 - c. 1333) ఒక ద్వైత తత్వవేత్త, పండితుడు, రాజనీతిజ్ఞుడు, మధ్వాచార్య శి |
| 2 | 54 | wikipedia 2 | wikipedia/502787 | నిజాం షా పట్టాభిషేకం తరువాత రీజెన్సీ కౌన్సిల్ నియంత్రణను తీసుకున్నప్పుడు, ఒరిస్సా పాలకులు, |
| 2 | 53 | wikipedia 2 | wikipedia/11710 | తల్లి సౌభాగ్యాన్ని, పుట్టబోయే బిడ్డ దీర్ఘాయుష్షును కోరుతూ చేసేది. కడుపులోని బిడ్డ ఆరోగ్యకర |
| 2 | 52 | wikipedia 1, wikiquote 1 | wikipedia/322780 | కృతి శెట్టి 2003 సెప్టెంబరు 21లో కర్ణాటక రాష్ట్రంలోని మంగళూరులో జన్మించింది. ఆమె నాన్న పేర |
| 2 | 52 | wikipedia 2 | wikipedia/485078 | అల్లావుద్దీన్ ఖిల్జీ, మాలిక్ కఫూర్, ముహమ్మద్ బిన్ తుగ్లక్ ఆధ్వర్యంలో ఢిల్లీ నుండి వచ్చిన ఇ |
| 2 | 52 | wikipedia 2 | wikipedia/82810 | ద్వీపం సుసంపన్నమైన వృక్ష దాని తేలికపాటి వాతావరణం, తరచూ వర్షపాతం అది పచ్చని ద్వీపంలోని ప్రక |
| 2 | 51 | wikipedia 2 | wikipedia/83319 | అజ్ఞాతవాసం తరువాత రాయబారాలు, సంధి ప్రయత్నాలు జరుగుతున్నప్పుడు ద్రౌపది వాటిని వ్యతిరేకించిం |
| 2 | 50 | wikipedia 2 | wikipedia/159863 | అతని గ్రామ పెద్ద బాలరాజు తన భార్య బేబీ, తన ఇద్దరు కుమారులతో కలిసి నివసిస్తున్నాడు; చంద్రశే |
| 2 | 50 | wikipedia 2 | wikipedia/54724 | బుద్ధుని జీవిత గాథలు చెక్కబడ్డ ఏనుగుదంతపు కళాకృతి ఒకే ఏనుగు దంతంపై అంతర్భాగాలతో చెక్కిన కళ |
| 2 | 49 | wikipedia 2 | wikipedia/226079 | పంజాబీ (షాముఖీ: ; గురుముఖీ: ਪੰਜਾਬੀ ) ప్రపంచవ్యాప్తంగా 10 కోట్ల మందికి పైగా మాతృభాషగా కలిగి |
| 2 | 47 | wikipedia 2 | wikipedia/468578 | చంద్రచూడ్ ముంబై విశ్వవిద్యాలయం, యునైటెడ్ స్టేట్స్‌లోని యూనివర్సిటీ ఆఫ్ ఓక్లహోమా కాలేజ్ ఆఫ్ |
| 2 | 47 | wikipedia 2 | wikipedia/66706 | 1555 లో పర్షియా బీహ్జాద్ శైలి చిత్రకారులను హుమయూన్ భారతదేశానికి రప్పించాడు. స్వయంగా తానే క |
| 2 | 46 | wikipedia 1, wikiquote 1 | wikipedia/134813 | సర్ అలెగ్జాండర్ ఫ్లెమింగ్ (ఆగస్టు 6, 1881 - మార్చి 11, 1955) స్కాట్లాండుకు చెందిన జీవ శాస్ |
| 2 | 46 | wikipedia 2 | wikipedia/55369 | హెడ్‌ఫోన్స్ అనేవి చెవులపై ధరించే లేదా ప్రైవేట్‌గా ఆడియోను వినడానికి చెవులలోకి చొప్పించబడే  |
| 2 | 46 | wikisource 2 | wikisource/ws_00104 | పార్లమెంట్, అసెంబ్లీలలో మహిళలకు మూడోవంతు సీట్లు రిజర్వు చేయాలని ఉద్దేశించిన బిల్లు తయారయి  |
| 2 | 45 | wikipedia 2 | wikipedia/160397 | గురు అంగద్ మాతా ఖివీని 1520 జనవరిలో వివాహం చేసుకున్నారు. వారికి దాసు, దాటు అనే ఇద్దరు కుమా |

## Samples read by eye (h)

15 documents per source, chosen with a fixed seed, as head / middle / tail excerpts: `corpus_validation/samples_<source>.txt`.

- wikipedia: 35933, 107139, 124894, 140625, 146158, 168082, 221058, 225597, 248873, 303859, 330189, 341229, 358626, 421429, 505658
- wikisource: ws_00053, ws_00195, ws_00237, ws_00275, ws_00285, ws_00331, ws_00393, ws_00404, ws_00454, ws_00533, ws_00563, ws_00606, ws_00665, ws_00851, ws_01146
- ocr_books: in.ernet.dli.2015.329148, in.ernet.dli.2015.331913, in.ernet.dli.2015.332549, in.ernet.dli.2015.332740, in.ernet.dli.2015.333061, in.ernet.dli.2015.333124, in.ernet.dli.2015.333889, in.ernet.dli.2015.371370, in.ernet.dli.2015.371499, in.ernet.dli.2015.371906, in.ernet.dli.2015.372821, in.ernet.dli.2015.373117, in.ernet.dli.2015.373586, in.ernet.dli.2015.386643, in.ernet.dli.2015.392088
- wikisource_unproofread: wsun_0047714_Andhra_Pandita_Bhishakkula_Bhasa_Bhesaja, wsun_0082122_Gramaphonupatalu, wsun_0088352_Ganita_Chandrika, wsun_0089011_1954, wsun_0093635_Naanaa_Raajanya_Charitramu, wsun_0094687, wsun_0102962_TrxnaKankanamu, wsun_0142108, wsun_0159923_Atma_Vicharamu_by_Addanki_Sitarama_Sastr, wsun_0169874_Madyapanamu, wsun_0172271, wsun_0173355, wsun_0183790, wsun_0202085_Bhoja_Charitra_Telugu, wsun_0218294_Shri_Hanumat_Bhagavat_Gita
- wikisource_unproofread_pictures: sets_1_2_wsun_0091756_Venkateswara_Satakamu_Tallapaka_Chinnann, sets_1_2_wsun_0197468, sets_1_2_wsun_0217410_Ammanudi_January_2016_Samala_Rameshbabu, sets_1_2_wsun_0218211_Telugu_Encyclopedia_Vol_3_Edited_By_K_V_, sets_3_wsun_0077467_Pelli_Training_Bhamidipati_Kameswararao, sets_3_wsun_0087441_1951, sets_3_wsun_0188408, sets_4_wsun_0094607, sets_4_wsun_0145817_1924_53_P_199902071206_KK, sets_4_wsun_0188132, sets_5_wsun_0109896, sets_5_wsun_0156446, sets_5_wsun_0217499_Ammanudi_April_May_2023, sets_6_wsun_0099109_Surat_Congress_Charitra_1908, sets_7_wsun_0131091_11
- assembly_proceedings: aplegislature.assembly.A.000061_03.03.1959, aplegislature.assembly.A.000083_11.03.1960, aplegislature.assembly.A.000086_17.02.1960, aplegislature.assembly.A.000088.08.12.1960, aplegislature.assembly.A.000091_01.07.1960, aplegislature.assembly.A.000093_02.12.1961, aplegislature.assembly.A.000101.06.08.1965, aplegislature.assembly.A.000108.16.03.1961, aplegislature.assembly.A.000110.20.03.1962, aplegislature.assembly.A.000115.24.07.1962, aplegislature.assembly.A.000121_06.03.1963, aplegislature.assembly.A.000124_23.07.1963, aplegislature.assembly.A.000127_23.11.1963, aplegislature.assembly.A.000132_04.03.1964, aplegislature.assembly.A.000147_27.11.1965
- auchithyam: apr_2025_april25_05, jan_2024_january24_04, jan_2025_january25_06, jan_2026_january26_03, jul_2024_july24_09, jul_2025_july25_03, mar_2024_march24_02, may_2024_may24_07, may_2025_may25_08, nov_2023_spl_november23_spl_20, oct_2023_october23_14, oct_2026_october26_03, sep_2024_september24_10, vol1_issue3_dec2020_drjmarkad, vol3_issue6_june2022_june22_05
- factly: 13556, 22982, 26963, 30331, 30895, 35738, 39916, 40558, 43370, 47905, 50927, 54892, 61015, 68952, 88257
- assembly_debates: in.ernet.dli.2015.442563, in.ernet.dli.2015.442629, in.ernet.dli.2015.442644, in.ernet.dli.2015.442667, in.ernet.dli.2015.442669, in.ernet.dli.2015.442690, in.ernet.dli.2015.442738, in.ernet.dli.2015.442743, in.ernet.dli.2015.442759, in.ernet.dli.2015.442791, in.ernet.dli.2015.442821, in.ernet.dli.2015.442837, in.ernet.dli.2015.442861, in.ernet.dli.2015.442940, in.ernet.dli.2015.443056
- rxr: rxr_test_challenge, rxr_test_standard, rxr_train, rxr_val_seen, rxr_val_unseen
- oldfont_books: auth_4522c494, auth_8608dee8, tslc_3ac9febb, tslc_03cd84ea, tslc_3e6fbf57, tslc_33e0dba5, tslc_35a4f1e1, tslc_45ded9e1, tslc_8573287a, tslc_22193938, tslc_bb20e6e0, tslc_bf4ed0c9, tslc_bf277f09, tslc_c6298a4f, tslc_c741736e
- oldfont_books_ocr: auth_0dd59c13, auth_1b47b1f5, auth_6e43ae0c, auth_7f14d2ca, auth_4109ff57, auth_b76328cd, auth_b3899898, ia_20240407_20240407_0556, ia_PsychologyOfSelfConcept, ia_sila_silpam_nuvve_peddi_sambasivarao, tslc_0f49e401, tslc_1daa1f5c, tslc_41606636, tslc_b3ab71c4, tslc_da7dd40d
- ocr_books_drama: dli.ministry.29426, in.ernet.dli.2015.330219, in.ernet.dli.2015.330415, in.ernet.dli.2015.331002, in.ernet.dli.2015.332970, in.ernet.dli.2015.333078, in.ernet.dli.2015.333187, in.ernet.dli.2015.371603, in.ernet.dli.2015.371642, in.ernet.dli.2015.371890, in.ernet.dli.2015.371972, in.ernet.dli.2015.372829, in.ernet.dli.2015.373000, in.ernet.dli.2015.373439, in.ernet.dli.2015.386610
- wikibooks: 2055, 3090, 3132, 3136, 3157, 3166, 3199, 3257, 3275, 3362, 3428, 3441, 3459, 3495, 4049
- ammanudi: 2018_vol-4_issue-03, 2018_vol-4_issue-04, 2018_vol-4_issue-06, 2018_vol-4_issue-09, 2018_vol-4_issue-12, 2019_vol-5_issue-01, 2019_vol-5_issue-02, 2019_vol-5_issue-03, 2019_vol-5_issue-04, 2019_vol-5_issue-05, 2019_vol-5_issue-08, 2019_vol-5_issue-09, 2019_vol-5_issue-10, 2019_vol-5_issue-11
- wikiquote: 1892, 4843, 5137, 5169, 5423, 5461, 5691, 5888, 5922, 6040, 6208, 6260, 6328, 6507, 6604
- sahithivani: 1832, 2028, 2135, 2774, 2777, 2926, 2934, 2974, 3249, 3278, 3300, 3349, 3672, 3788, 4048
- xm3600: captions
- blogs: spveerapaneni_388959813669494321, spveerapaneni_2101618354702829094, spveerapaneni_2369030516815455836, spveerapaneni_2536150730583672715, spveerapaneni_2941751235817521459, spveerapaneni_3073074728462170557, spveerapaneni_3797898597154167023, spveerapaneni_4664733971875971868, spveerapaneni_4985596571601016223, spveerapaneni_5606469944168570993, spveerapaneni_6639434659865839365, spveerapaneni_6986954774560579530, spveerapaneni_7484202993076168636, spveerapaneni_8233896978904426761, spveerapaneni_8983576831271009645

