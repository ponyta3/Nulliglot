# Validation of the assembled Hindi corpus

Written by `scripts/corpus_validate.py` from `data/final/`: 81,716 documents, 47,993,634 Hindi words, 802,723 distinct word forms. Independent of the cleaners: it reads only the final text.

"Words affected" = Hindi words of the paragraphs that hold the problem (for the glued-word test and the character classes: see the table). Shares are of the source's words.

## Judgments (written by hand, 10 December 2026)

Written after reading this report, the detail files and the 60 sampled documents. Nothing in the
corpus or in a cleaner was changed. Counts are from the tables below unless a line says
"separate count" (a one-off count made while reading, not part of the script).

### Real defects, most serious first

1. **Uncorrected OCR inside Wikisource books whose pages are marked as proofread.** Condition 5
   asks for about 1 wrong word in 30 or better. `ws_00179` (निबन्ध-नवनीत, 37,968 words) is raw OCR
   from start to end: फौशल for कौशल, फपि for कपि, फभी for कभी, पडी for बड़ी. `ws_00089`
   (155,164 words) and `ws_00049` (28,655 words) have uncorrected stretches (श्रादमी for आदमी,
   श्राज for आज). Two markers of this kind of error, separate counts: श्र read for अ (श्राप,
   श्रादमी, श्राज ...) 647 times in Wikisource, 5 or more in 17 books, most in `ws_00208` (132),
   `ws_00089` (127), `ws_00319` (66), `ws_00179` (42), `ws_00049` (40); अ followed by a vowel sign
   (अा for आ) 695 times in 50 books, most in `ws_00075` (144), `ws_00412` (129), `ws_00089` (83),
   `ws_00247` (51). The same markers are almost absent elsewhere (hindisamay 5 and 10, pmindia
   3 and 1). How many words are affected in all is not known: the rare-word table cannot tell
   OCR errors from old spelling (see "harmless" 3), so each suspect book has to be read. At
   least 38,000 words are certain (`ws_00179`); the eight books named here hold 0.69M words together,
   most of them clean.
2. **A court judgment with named persons in Wikisource: `ws_00013` (14,376 words).** A sessions
   court judgment of a 2020 criminal case; it names the accused and witnesses and gives a phone
   number. The Allahabad High Court orders were left out on 7 December for this reason. Found
   through its Latin words (Exhibit, dated) and "पी0डब्लू0". `ws_00019` (438 words) is a
   university syllabus of recent date, not a book; its licence is not shown in the text.
3. **English words in Latin letters in the pmindia speeches: 66,883 words, 1.853% of the
   source's words, in 1,467 of 1,617 speeches.** Condition 3 allows brand names and digits; these
   are ordinary English words of the speaker written in Latin (technology, development,
   infrastructure, innovation). No paragraph falls under the 90% rule of condition 11, so the
   row filter passes them; 51.8% of the source's words are in a paragraph with at least one.
   Wikipedia has 105,483 (0.307%), mostly single letters, units, abbreviations and names in
   brackets; Wikisource 2,881 and Hindi Samay 1,134 (quoted English in `ws_00280`, `hs_1608`,
   `hs_1089`). A decision is needed on whether pmindia's Latin words are acceptable.
4. **Two spellings of the same word through the zero-width joiner: 110,634 joiners.** All but 5
   stand correctly between a virama and a consonant, so the cleaners keep them, but they are
   not needed there: क्‍या and क्या are the same word and become two different word forms.
   Words with a joiner (separate count): pmindia 50,103 (1.41% of its words, 680 speeches),
   Hindi Samay 24,633 (0.90%, 62 works; `hs_11863` 6,801, `hs_716` 6,143), Wikipedia 29,368
   (0.09%), Wikisource 373. Most frequent: क्‍या, ज्‍यादा, विश्‍वास, उन्‍होंने. Not an error of the
   text, but it splits the counts of frequent words for a tokenizer.
5. **Words with a letter sequence Devanagari does not allow: 10,779 words (0.022% of all
   words), in paragraphs with 840,805 words.** Mostly typing errors of the source: ॅ after a
   vowel sign for ॉ or ँ (काॅलेज, यहाॅ, हूॅ: Wikipedia 8,480, Wikisource 1,807), a doubled vowel sign
   (हैा, केे, मेें), a sign standing alone (220 in Wikipedia). Hindi Samay 316 (font conversion:
   सन्धिा, स्त्राी, आध्याात्मिक; `hs_4646` 74, `hs_4648` 60, `hs_912` 43), pmindia 176. Worst
   Wikipedia articles: `1553434` (174), `655284` (135), `59969` (126).
6. **Line-break hyphenation left in Wikisource: 1,377 cases in 113 books, paragraphs with
   242,091 words (3.2% of the source).** राज- नीतिज्ञ, अम- रीका, फिल- स्तीन. This is the word-list
   count (the joined form is a known word), so it is a lower bound. Most: `ws_00054` (71),
   `ws_00130` (69), `ws_00322` (68). The plain count "hyphen and space" (21,947) is mostly the
   Hindi way of writing a dash (कहा- मैं) and is not a defect.
7. **The pipe character used as a danda: 17,596 pipes; about 11,900 stand where a danda
   should be** (separate count: Wikipedia 9,375 in 2,540 articles, pmindia 2,001 in 103
   speeches, Wikisource 520, Hindi Samay 4). The rest are table and list debris in Wikipedia
   (`34115` 624, `59993` 420, `60004` 364). Also Latin l, I and Bengali ৷ for the danda (हैl 138,
   हैI 134 in Wikipedia and pmindia; `188109` 102, `pm_65023adee4a06401` 86).
8. **Text that is not Hindi prose inside Wikipedia articles.** 252 articles (37,029 words,
   0.108%) have under 20% Hindi function words: Sanskrit verses quoted in full (`34115` गुरु गीता,
   44.5% rare forms; `217556` रामरक्षास्तोत्र; `1575365`), lists of names. The paragraph rule (10%
   in paragraphs of 12 words or more) finds nothing, because verses are stored as short lines.
   In Hindi Samay the plays of Bharatendu mix Braj verse and some Marathi and Sanskrit speech
   (`hs_40` 16.4%, `hs_80`, `hs_14`, `hs_19`: 8,206 words in the four).
9. **Template and markup debris, small.** Wikisource: `Gap` 14, `em` 74, `br` 5 from broken
   templates (`ws_00121` Gap}]पुन्नी, emइस), 69 empty brackets, rows of colons and dots
   (`ws_00331` 1,898 runs of punctuation in verse indents). Wikipedia: 41 `[[`, 3 HTML tags, 3
   entities, 60 ISBN, 7 e-mail addresses, 478 reference numbers [12] (345 in `8535`), 23 U+FFFD,
   48 unassigned characters in `744216`, stray Hebrew points inside Hindi words in `617600`
   (1,588 words, also broken spacing: शैक्षि क). Hindi Samay: two apostrophes used as a double
   quote 2,449 times in 65 works (`hs_6310` 318, `hs_435` 268), 122 footnote numbers [1] (112 in
   `hs_716`), words with legacy-font letters (रहîौ, सहò; about 20 of the 27 mixed words). pmindia: one run of words with no
   spaces (`pm_ee7d838e47d940df`), 4 web addresses, a Mongolian mark in `pm_c7b69af88d6de1ac`.
10. **Verse in Hindi Samay, one line per paragraph.** `sources.md` says verse was left out of
    this source. `hs_590` (6,721 words, in the sample) is a long poem. Separate count: 34 works
    (179,135 words) have over 70% of their paragraphs at 9 words or fewer; 11 of them 99% or
    more (`hs_551`, `hs_2819`, `hs_11960`, `hs_685`, `hs_3853` ...). Only `hs_590` was read; plays
    and dialogue also give short paragraphs, so the 34 are suspects, not a count of verse.
11. **Page debris in pmindia.** The site's heading "लोकप्रिय समाचार" ends 113 speeches (226 words);
    43 speeches end with the press officers' initials (डीएस/एसएच/एनएस). The typing error औऱ for
    और stands 194 times in 140 speeches; it is most of the 223 ऱ of this source.
12. **Unicode normal form: 7 documents are not NFC** (order of marks only): Wikipedia `66808`,
    `217614`; pmindia `pm_3753d31a78c6fe2e`, `pm_3bea25d57152ea19`, `pm_9fdc64e78ca53228`;
    Hindi Samay `hs_27`, `hs_911`. 43,495 words in these documents; a handful of words each.

### Harmless

1. Characters: no private-use characters. Other scripts are 5,050 words (0.010%), nearly all
   in Wikipedia: original-script names in brackets, Greek letters in science articles, ﷺ.
   Mixed-script words 2,668. 18 paragraphs under 90% Devanagari, all in 6 Wikipedia articles
   (emoji and list markers counted as words: `52976`, `1430607`).
2. ळ ऱ ऴ ॲ: 2,088 letters (ळ 1,276, ऱ 692, ऴ 82, ॲ 38), in names from Marathi and the southern
   languages; in pmindia mostly the typing error औऱ (defect 11). Information only. Other
   Devanagari signs (ॠ, ऩ, Vedic accents, ॱ) 2,013, in Sanskrit quotations and transliteration.
3. Glued-word test: 93,169 hits, 20 per 10,000 words in Wikipedia, 21 in Wikisource, 24 in
   Hindi Samay, 5 in pmindia. Read: Sanskrit compounds (सूर्यकोटि, संक्रांतिकाल) and the older
   spelling that writes the postposition joined to its noun (आकाशमें, ज्योतिषीने: `ws_00317`,
   `ws_00350`, `ws_00448`, `ws_00434`). Not cleaning damage; the low pmindia rate shows the
   test's floor. The same old spelling is why several clean Wikisource books stand high in the
   rare-word table.
4. Devanagari zero as abbreviation sign (पं०, ई०, डॉ०): 11,028, normal in older print. ASCII 0
   in the same use (स्व0, ई0) is most of the 6,324 "digits glued to a word"; true footnote
   numbers are few (`hs_19`, `hs_79`: तुह्मैं1, हरिचन्द1).
5. Paragraph ends and short paragraphs: 30% of Wikipedia body paragraphs do not end in
   sentence punctuation; they are section headings (इतिहास 6,584, परिचय 1,994). In pmindia the
   one-word paragraph "साथियों," stands 9,444 times and "भाइयों और बहनों," 673 times: the
   speaker's address, true to the source. No paragraph is only a page number.
6. Repetition: paragraphs found 20 times or more hold 100,144 words (0.209%), headings and
   forms of address. Long paragraphs found more than once: 17 distinct, 6,452 extra words, all
   Wikipedia stub text (districts of Bangladesh, ग़ज़वा articles). Duplicate removal has worked.
7. "Letters spaced out" (128), "same letter 4 times" (147), long words (471) and long strings
   (182): runs of one-letter words (या तो ये या तो वो), syllable tables, laughter (हहहह), Sanskrit
   compounds and lists without spaces after commas. Real damage among them: about 10 lines
   (`ws_00036`, `ws_00055`: rows of ं and ्).
8. Document sizes: no document under 30 words; 9,557 Wikipedia articles have 30 to 49 words.

### Seen in the samples

- Wikipedia (15): clean text, title then paragraphs. `470624` has sentences that read as machine
  translation from English ("ने उसे सफल बनाया" for "succeeded him"). This cannot be counted by
  rule; see below.
- Wikisource (15): 6 begin with title-page lines (publisher, printer, price, edition); the books
  of भारती भाषा प्रकाशन are a 1995 reprint of Devakinandan Khatri (text in the public domain).
  `ws_00089` shows raw OCR in the middle excerpt. `ws_00019` is the syllabus named above.
- pmindia (15) and Hindi Samay (15): clean running text; joiners and Latin words as counted.

### Not checked

- Machine-translated Wikipedia articles (condition 4): no rule separates them, and no model
  may be used. One of 15 sampled articles shows the signs.
- Hindi written in Latin letters (condition 6): Latin words are counted, but not sorted into
  English and romanised Hindi.
- OCR accuracy as a number of wrong words per book: only markers and reading.
- Licences, authors' death years, and whether a pmindia speech was given in Hindi: outside
  what the final text can show.

## Size and words per document (g)

| Source | Documents | Hindi words | min | 5% | 25% | median | 75% | 95% | max | mean | under 30 words | under 50 words |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| wikipedia | 79,679 | 34,212,947 | 30 | 39 | 75 | 169 | 391 | 1612 | 25,250 | 429 | 0 | 9,557 |
| wikisource | 239 | 7,509,835 | 110 | 318 | 2248 | 20998 | 40842 | 108412 | 242,962 | 31422 | 0 | 0 |
| pmindia | 1,617 | 3,541,213 | 102 | 491 | 1248 | 1992 | 2745 | 4525 | 14,186 | 2190 | 0 | 0 |
| hindisamay | 181 | 2,729,639 | 67 | 132 | 649 | 1855 | 9707 | 65239 | 304,142 | 15081 | 0 | 0 |

## Characters (a)

3,163 distinct characters; every one with its count per source is in `validation/char_inventory.tsv`. Characters by class (count of characters; documents that hold one):

| Class | Total | wikipedia | wikisource | pmindia | hindisamay |
|---|---|---|---|---|---|
| Hindi letter or sign (Devanagari) | 196,573,256 | 144,774,390 (79,679) | 28,179,773 (239) | 13,385,181 (1,617) | 10,233,912 (181) |
| space, line break | 49,527,756 | 35,533,292 (79,679) | 7,556,770 (239) | 3,654,524 (1,617) | 2,783,170 (181) |
| punctuation, expected | 4,187,899 | 2,796,384 (76,149) | 834,364 (239) | 275,443 (1,617) | 281,708 (181) |
| danda, double danda | 2,381,446 | 1,574,697 (79,106) | 452,406 (238) | 178,854 (1,605) | 175,489 (181) |
| digit | 2,094,023 | 1,994,518 (51,838) | 5,137 (85) | 72,720 (1,575) | 21,648 (70) |
| Latin letter (basic) | 906,582 | 439,864 (17,205) | 15,195 (125) | 444,620 (1,468) | 6,903 (23) |
| Devanagari digit | 541,348 | 468,001 (24,391) | 72,861 (207) | 68 (15) | 418 (21) |
| zero-width joiner or non-joiner | 110,634 | 30,810 (2,272) | 373 (66) | 53,983 (680) | 25,468 (62) |
| symbol, expected | 39,821 | 35,085 (7,953) | 2,399 (127) | 2,095 (136) | 242 (23) |
| Devanagari abbreviation sign ॰ | 22,015 | 17,275 (4,039) | 4,737 (105) | 3 (1) | 0 |
| letter or sign, Arabic | 5,666 | 5,518 (504) | 148 (3) | 0 | 0 |
| punctuation, other | 4,897 | 377 (173) | 4,511 (56) | 0 | 9 (2) |
| letter or sign, Cyrillic | 3,942 | 3,942 (342) | 0 | 0 | 0 |
| letter or sign, Greek | 3,327 | 3,327 (573) | 0 | 0 | 0 |
| Latin letter (extended) | 2,237 | 2,216 (983) | 2 (2) | 3 (3) | 16 (10) |
| Devanagari letter of other languages (ळ ऱ ऴ ॲ) | 2,088 | 1,658 (717) | 94 (31) | 328 (183) | 8 (5) |
| Devanagari, other (Sanskrit and Vedic signs, letters for other languages and sounds) | 2,013 | 1,575 (660) | 299 (29) | 28 (26) | 111 (34) |
| letter or sign, CJK | 1,798 | 1,798 (339) | 0 | 0 | 0 |
| symbol, other | 1,622 | 1,351 (520) | 38 (24) | 12 (4) | 221 (3) |
| letter, other script | 1,312 | 1,312 (304) | 0 | 0 | 0 |
| letter or sign, Bengali | 1,000 | 1,000 (98) | 0 | 0 | 0 |
| number, not ASCII (raised digits, fractions, other digits) | 713 | 640 (326) | 16 (6) | 0 | 57 (6) |
| combining mark (not Devanagari) | 520 | 518 (130) | 0 | 2 (1) | 0 |
| letter or sign, Hebrew | 441 | 441 (30) | 0 | 0 | 0 |
| letter or sign, Katakana | 312 | 312 (45) | 0 | 0 | 0 |
| letter or sign, Hangul | 293 | 292 (42) | 1 (1) | 0 | 0 |
| letter or sign, Tamil | 203 | 203 (27) | 0 | 0 | 0 |
| letter or sign, Telugu | 196 | 196 (19) | 0 | 0 | 0 |
| letter or sign, Oriya | 192 | 192 (17) | 0 | 0 | 0 |
| letter or sign, Gurmukhi | 184 | 184 (28) | 0 | 0 | 0 |
| letter or sign, Kannada | 167 | 167 (21) | 0 | 0 | 0 |
| letter or sign, Hiragana | 135 | 135 (45) | 0 | 0 | 0 |
| letter or sign, Malayalam | 133 | 133 (13) | 0 | 0 | 0 |
| letter or sign, Thai | 118 | 118 (13) | 0 | 0 | 0 |
| letter or sign, Tibetan | 117 | 117 (18) | 0 | 0 | 0 |
| letter or sign, Armenian | 111 | 110 (7) | 1 (1) | 0 | 0 |
| letter or sign, Sinhala | 109 | 109 (12) | 0 | 0 | 0 |
| letter or sign, Georgian | 77 | 77 (6) | 0 | 0 | 0 |
| letter or sign, Gujarati | 73 | 73 (11) | 0 | 0 | 0 |
| BAD unassigned or surrogate | 48 | 48 (1) | 0 | 0 | 0 |
| BAD format character (zero width, soft hyphen, direction marks) | 36 | 36 (6) | 0 | 0 | 0 |
| BAD replacement character U+FFFD | 23 | 23 (9) | 0 | 0 | 0 |
| Devanagari Extended or Vedic mark | 4 | 1 (1) | 3 (1) | 0 | 0 |

Unexpected classes, and the classes counted as information (joiners, Devanagari of other languages): the characters, and the documents that hold most of them.

| Class | Source | Characters (count) | Documents with most (count) |
|---|---|---|---|
| zero-width joiner or non-joiner | wikipedia | U+200D   (30401), U+200C   (409) | 217601 (569), 1062284 (551), 692483 (436), 218348 (353) |
| zero-width joiner or non-joiner | wikisource | U+200C   (269), U+200D   (104) | ws_00317 (37), ws_00189 (32), ws_00328 (27), ws_00248 (25) |
| zero-width joiner or non-joiner | pmindia | U+200D   (53981), U+200C   (2) | pm_ad1806ff4ef76a18 (733), pm_be4fd8f4937aa510 (602), pm_eac53da0ad763596 (523), pm_681cca2040697ee2 (507) |
| zero-width joiner or non-joiner | hindisamay | U+200D   (25416), U+200C   (52) | hs_11863 (6801), hs_716 (6143), hs_1171 (2892), hs_1089 (1797) |
| letter or sign, Arabic | wikipedia | U+0627 ا (710), U+0644 ل (480), U+0645 م (378), U+0631 ر (335), U+0646 ن (319), U+0648 و (261), U+064A ي (257), U+062F د (225) ... | 683450 (120), 1052470 (97), 1616302 (97), 772967 (85) |
| letter or sign, Arabic | wikisource | U+0627 ا (13), U+0631 ر (13), U+0644 ل (8), U+0646 ن (7), U+06CC ی (7), U+0633 س (6), U+0634 ش (6), U+064A ي (6) ... | ws_00042 (61), ws_00434 (59), ws_00415 (28) |
| punctuation, other | wikipedia | U+2011 ‑ (57), U+2015 ― (55), U+0F0B ་ (37), U+3002 。 (30), U+2020 † (28), U+060C ، (24), U+00BF ¿ (14), U+00A1 ¡ (10) ... |  |
| punctuation, other | wikisource | U+2015 ― (4460), U+2020 † (25), U+201B ‛ (8), U+2021 ‡ (7), U+05F4 ״ (6), U+060C ، (2), U+2010 ‐ (2), U+00A1 ¡ (1) |  |
| punctuation, other | hindisamay | U+2020 † (8), U+2021 ‡ (1) |  |
| letter or sign, Cyrillic | wikipedia | U+0430 а (436), U+043E о (258), U+0438 и (256), U+043D н (250), U+043B л (202), U+0440 р (196), U+0435 е (161), U+0442 т (143) ... | 2426 (80), 184544 (71), 1610730 (50), 1610878 (46) |
| letter or sign, Greek | wikipedia | U+03B1 α (370), U+03BF ο (190), U+03C0 π (178), U+03BD ν (161), U+03B2 β (157), U+03C2 ς (150), U+03C3 σ (148), U+03C1 ρ (143) ... | 213433 (204), 222414 (48), 1408503 (47), 3460 (46) |
| Devanagari letter of other languages (ळ ऱ ऴ ॲ) | wikipedia | U+0933 ळ (1094), U+0931 ऱ (447), U+0934 ऴ (81), U+0972 ॲ (36) | 17712 (58), 59023 (39), 1255802 (27), 59009 (26) |
| Devanagari letter of other languages (ळ ऱ ऴ ॲ) | wikisource | U+0933 ळ (77), U+0931 ऱ (15), U+0972 ॲ (2) | ws_00270 (26), ws_00100 (19), ws_00238 (6), ws_00023 (5) |
| Devanagari letter of other languages (ळ ऱ ऴ ॲ) | pmindia | U+0931 ऱ (223), U+0933 ळ (104), U+0934 ऴ (1) | pm_9c88418a2c73bdf9 (31), pm_cb78ea4c11872d53 (11), pm_91e93a39de0d2bf5 (8), pm_f79d72216a5f2a10 (8) |
| Devanagari letter of other languages (ळ ऱ ऴ ॲ) | hindisamay | U+0931 ऱ (7), U+0933 ळ (1) | hs_464 (4), hs_1608 (1), hs_230 (1), hs_3803 (1) |
| Devanagari, other (Sanskrit and Vedic signs, letters for other languages and sounds) | wikipedia | U+0960 ॠ (236), U+0946   (220), U+0944   (183), U+094A   (171), U+090E ऎ (155), U+0929 ऩ (137), U+0953   (119), U+0952   (103) ... | 100391 (79), 576631 (67), 7397 (58), 552460 (42) |
| Devanagari, other (Sanskrit and Vedic signs, letters for other languages and sounds) | wikisource | U+0971 ॱ (194), U+0952   (31), U+0951   (30), U+0960 ॠ (14), U+0954   (5), U+0929 ऩ (4), U+0955   (4), U+0944   (3) ... | ws_00060 (72), ws_00353 (55), ws_00307 (52), ws_00448 (25) |
| Devanagari, other (Sanskrit and Vedic signs, letters for other languages and sounds) | pmindia | U+0929 ऩ (26), U+090E ऎ (1), U+0951   (1) | pm_30cd825ceb8558b1 (2), pm_3d25e8605fdc3891 (2), pm_000bb475ded86ea3 (1), pm_19374c6b7efef32f (1) |
| Devanagari, other (Sanskrit and Vedic signs, letters for other languages and sounds) | hindisamay | U+0929 ऩ (54), U+0944   (19), U+0971 ॱ (13), U+097D ॽ (12), U+0960 ॠ (7), U+0946   (4), U+090C ऌ (1), U+090E ऎ (1) | hs_11950 (13), hs_11863 (12), hs_11947 (12), hs_913 (7) |
| letter or sign, CJK | wikipedia | U+4E2D 中 (27), U+672C 本 (27), U+56FD 国 (25), U+65E5 日 (24), U+570B 國 (18), U+5927 大 (18), U+5929 天 (17), U+5317 北 (14) ... | 194143 (47), 462265 (45), 228470 (44), 1199610 (24) |
| symbol, other | wikipedia | U+2192 → (170), U+25CF ● (165), U+00B4 ´ (111), U+FFFC ￼ (48), U+2044 ⁄ (40), U+21B5 ↵ (33), U+00A2 ¢ (26), U+2265 ≥ (25) ... |  |
| symbol, other | wikisource | U+2605 ★ (6), U+00A9 © (5), U+25CE ◎ (3), U+25CF ● (3), U+2606 ☆ (3), U+00A4 ¤ (2), U+21D2 ⇒ (2), U+21D7 ⇗ (2) ... |  |
| symbol, other | pmindia | U+25CF ● (7), U+00B4 ´ (2), U+1F642 🙂 (2), U+2B9A ⮚ (1) |  |
| symbol, other | hindisamay | U+2500 ─ (220), U+00B8 ¸ (1) |  |
| letter, other script | wikipedia | U+00BA º (51), U+1019 မ (44), U+00B5 µ (36), U+02D0 ː (27), U+071D ܝ (21), U+02C8 ˈ (20), U+2D30 ⴰ (20), U+02BF ʿ (19) ... | 1434955 (23), 759587 (21), 870485 (17), 931911 (15) |
| letter or sign, Bengali | wikipedia | U+09BE   (127), U+09CD   (62), U+09B0 র (49), U+09A8 ন (48), U+09AC ব (46), U+09BF   (46), U+0995 ক (40), U+09B2 ল (37) ... | 6865 (124), 1616302 (45), 548770 (22), 18404 (21) |
| combining mark (not Devanagari) | wikipedia | U+103A   (49), U+FE0F   (44), U+102C   (30), U+102F   (28), U+1038   (24), U+103C   (22), U+102D   (21), U+0301   (20) ... | 52976 (18), 1430607 (17), 892762 (17), 1175248 (14) |
| combining mark (not Devanagari) | pmindia | U+180B   (2) | pm_c7b69af88d6de1ac (2) |
| letter or sign, Hebrew | wikipedia | U+05BA   (166), U+05D9 י (43), U+05D5 ו (29), U+05D4 ה (22), U+05D3 ד (17), U+05D0 א (15), U+05E8 ר (15), U+05DE מ (13) ... | 617600 (166), 166890 (26), 494941 (24), 221788 (17) |
| letter or sign, Katakana | wikipedia | U+30F3 ン (28), U+30B9 ス (21), U+30E9 ラ (19), U+30C8 ト (17), U+30DE マ (13), U+30AB カ (11), U+30AF ク (11), U+30A2 ア (10) ... | 1517409 (21), 1522335 (17), 193347 (16), 1520114 (14) |
| letter or sign, Hangul | wikipedia | U+AD6D 국 (9), U+D55C 한 (9), U+ACE0 고 (8), U+B9AC 리 (7), U+BAA8 모 (6), U+C804 전 (6), U+B300 대 (5), U+B3C4 도 (5) ... | 1319942 (33), 1277705 (29), 1354339 (25), 1354310 (18) |
| letter or sign, Hangul | wikisource | U+B418 되 (1) | ws_00023 (1) |
| letter or sign, Tamil | wikipedia | U+0BCD   (33), U+0BBF   (18), U+0BA4 த (16), U+0BBE   (13), U+0B95 க (12), U+0B9A ச (10), U+0BAE ம (10), U+0BAA ப (9) ... | 381583 (19), 533773 (16), 1175673 (13), 661451 (13) |
| letter or sign, Telugu | wikipedia | U+0C4D   (23), U+0C30 ర (17), U+0C3E   (13), U+0C15 క (11), U+0C3F   (11), U+0C28 న (8), U+0C2E మ (8), U+0C41   (8) ... | 442102 (20), 842653 (18), 691063 (17), 1539149 (15) |
| letter or sign, Oriya | wikipedia | U+0B4D   (24), U+0B3F   (15), U+0B30 ର (13), U+0B3E   (11), U+0B26 ଦ (9), U+0B28 ନ (9), U+0B17 ଗ (7), U+0B2A ପ (7) ... | 478450 (22), 1041441 (19), 732681 (15), 622406 (14) |
| letter or sign, Gurmukhi | wikipedia | U+0A3E   (23), U+0A30 ਰ (16), U+0A38 ਸ (14), U+0A3F   (11), U+0A26 ਦ (8), U+0A32 ਲ (8), U+0A2E ਮ (7), U+0A70   (7) ... | 842249 (15), 189455 (11), 1201668 (10), 27912 (10) |
| letter or sign, Kannada | wikipedia | U+0CB0 ರ (20), U+0CCD   (15), U+0C95 ಕ (11), U+0CBE   (11), U+0CB5 ವ (9), U+0CBF   (9), U+0CC1   (8), U+0CA4 ತ (7) ... | 67153 (17), 71779 (16), 49570 (10), 67048 (10) |
| letter or sign, Hiragana | wikipedia | U+30FC ー (38), U+306E の (13), U+304B か (6), U+3044 い (5), U+304C が (5), U+305F た (5), U+306A な (5), U+3089 ら (5) ... | 1032888 (10), 1227970 (8), 1329366 (7), 613393 (7) |
| letter or sign, Malayalam | wikipedia | U+0D4D   (17), U+0D15 ക (12), U+0D3F   (10), U+0D3E   (9), U+0D02   (8), U+0D31 റ (7), U+0D1F ട (6), U+0D24 ത (5) ... | 1541175 (26), 1542749 (21), 695026 (16), 1393707 (14) |
| letter or sign, Thai | wikipedia | U+0E23 ร (13), U+0E32 า (10), U+0E01 ก (7), U+0E19 น (7), U+0E22 ย (7), U+0E2D อ (7), U+0E27 ว (5), U+0E38   (5) ... | 228433 (21), 32455 (16), 523710 (14), 759587 (11) |
| letter or sign, Tibetan | wikipedia | U+0F7C   (11), U+0F62 ར (10), U+0F58 མ (8), U+0F66 ས (7), U+0F42 ག (6), U+0F51 ད (6), U+0F41 ཁ (5), U+0F44 ང (5) ... | 1608169 (10), 216638 (10), 193447 (9), 522512 (9) |
| letter or sign, Armenian | wikipedia | U+0561 ա (21), U+0580 ր (10), U+0565 ե (8), U+0576 ն (8), U+056B ի (6), U+0575 յ (5), U+056F կ (4), U+0570 հ (4) ... | 673688 (36), 223466 (27), 1618173 (14), 640288 (13) |
| letter or sign, Armenian | wikisource | U+053F Կ (1) | ws_00007 (1) |
| letter or sign, Sinhala | wikipedia | U+0DBB ර (11), U+0DCF   (10), U+0DD2   (8), U+0DB4 ප (6), U+0DC4 හ (6), U+0DB1 න (5), U+0DB8 ම (5), U+0DBD ල (5) ... | 220912 (17), 773217 (15), 183856 (14), 2912 (13) |
| letter or sign, Georgian | wikipedia | U+10D0 ა (12), U+10D8 ი (11), U+10D4 ე (8), U+10D5 ვ (5), U+10DC ნ (5), U+10D7 თ (4), U+10DA ლ (4), U+10E0 რ (4) ... | 27881 (17), 481236 (15), 1610675 (14), 72782 (14) |
| letter or sign, Gujarati | wikipedia | U+0ABE   (11), U+0AB8 સ (5), U+0AC0   (5), U+0AAC બ (4), U+0AB5 વ (4), U+0A82   (3), U+0A85 અ (3), U+0A9C જ (3) ... | 715664 (19), 528610 (15), 33181 (8), 106159 (7) |
| BAD unassigned or surrogate | wikipedia | U+FFF8   (31), U+FFF1   (14), U+FFF7   (2), U+FFF3   (1) | 744216 (48) |
| BAD format character (zero width, soft hyphen, direction marks) | wikipedia | U+06DD   (30), U+E0062   (1), U+E0063   (1), U+E0067   (1), U+E0073   (1), U+E0074   (1), U+E007F   (1) | 60069 (12), 60067 (7), 60065 (5), 60073 (5) |
| BAD replacement character U+FFFD | wikipedia | U+FFFD � (23) | 745482 (7), 508674 (5), 37207 (2), 48324 (2) |
| Devanagari Extended or Vedic mark | wikipedia | U+1CEC ᳬ (1) | 729827 (1) |
| Devanagari Extended or Vedic mark | wikisource | U+1CEC ᳬ (2), U+A8F3 ꣳ (1) | ws_00353 (3) |

## Words of other scripts and Hindi function words (b)

A word here is a run of letters with their signs. Share = of all words (Hindi and other). Roman numerals (XIX) are counted apart: the cleaners treat them as numbers.

| Source | Hindi words | Latin words | Share | of them Roman numerals | Latin without them | Share | Words of other scripts | By script |
|---|---|---|---|---|---|---|---|---|
| wikipedia | 34,212,947 | 117,363 | 0.342% | 11,880 | 105,483 | 0.307% | 5,010 (0.015%) | Arabic 1,236, Greek 1,203, CJK 739, Cyrillic 650, other script 365, Bengali 182, Hangul 105, Hebrew 63, Katakana 59, marks only 52, Tibetan 46, Gurmukhi 43, Tamil 41, Hiragana 34, Oriya 34, Telugu 31, Kannada 29, Sinhala 20, Armenian 19, Malayalam 18, Thai 17, Gujarati 14, Georgian 10 |
| wikisource | 7,509,835 | 2,976 | 0.040% | 95 | 2,881 | 0.038% | 40 (0.001%) | Arabic 39, Hangul 1 |
| pmindia | 3,541,213 | 67,414 | 1.868% | 531 | 66,883 | 1.853% | 0 (0.000%) |  |
| hindisamay | 2,729,639 | 1,145 | 0.042% | 11 | 1,134 | 0.042% | 0 (0.000%) |  |
| TOTAL | 47,993,634 | 188,898 | 0.392% | 12,517 | 176,381 | 0.366% | 5,050 (0.010%) | Arabic 1,275, Greek 1,203, CJK 739, Cyrillic 650, other script 365, Bengali 182, Hangul 106, Hebrew 63, Katakana 59, marks only 52, Tibetan 46, Gurmukhi 43, Tamil 41, Hiragana 34, Oriya 34, Telugu 31, Kannada 29, Sinhala 20, Armenian 19, Malayalam 18, Thai 17, Gujarati 14, Georgian 10 |

Most frequent Latin words (all are in `validation/other_script_words.tsv`):

- wikipedia (32,131 distinct): `I` (1838), `C` (1709), `A` (1466), `II` (990), `x` (985), `km` (974), `B` (936), `S` (823), `m` (817), `D` (785), `V` (783), `F` (744), `III` (683), `M` (640), `H` (618), `US` (594), `X` (583), `s` (562), `O` (549), `G` (532), `T` (532), `U` (523), `N` (496), `E` (491), `R` (481), `K` (470), `of` (449), `WWE` (422), `L` (407), `n` (400), `com` (390), `P` (379), `l` (366), `a` (364), `HIV` (360), `DVD` (350), `NBC` (349), `IV` (334), `UK` (319), `The` (295)
- wikisource (1,547 distinct): `x` (216), `of` (124), `em` (74), `the` (50), `and` (41), `The` (36), `A` (33), `X` (31), `is` (20), `s` (15), `Criticism` (14), `Gap` (14), `India` (14), `D` (13), `I` (12), `J` (12), `in` (12), `M` (11), `to` (11), `B` (10), `P` (10), `Literary` (9), `Literature` (9), `a` (9), `by` (9), `or` (9), `Exhibit` (8), `Indian` (8), `Reaction` (8), `Romanticism` (8), `W` (8), `dated` (8), `for` (8), `N` (7), `Poetry` (7), `World` (7), `C` (6), `Hindustan` (6), `House` (6), `Love` (6)
- pmindia (10,817 distinct): `of` (692), `India` (535), `technology` (314), `I` (283), `Technology` (268), `G` (257), `development` (201), `GST` (200), `and` (195), `Global` (194), `for` (189), `Ease` (177), `One` (177), `National` (171), `infrastructure` (163), `MSMEs` (160), `LED` (150), `Health` (149), `MSP` (149), `Infrastructure` (147), `innovation` (143), `initiative` (142), `sector` (142), `Energy` (139), `MSME` (134), `IIT` (131), `World` (130), `Digital` (129), `connectivity` (127), `the` (126), `Development` (125), `s` (125), `New` (124), `to` (124), `AI` (123), `system` (121), `exam` (117), `in` (117), `skill` (115), `NCC` (113)
- hindisamay (791 distinct): `of` (33), `and` (22), `the` (20), `is` (16), `action` (10), `Law` (9), `The` (8), `balance` (8), `to` (8), `I` (7), `A` (5), `Nature` (5), `a` (5), `are` (5), `assigned` (5), `for` (5), `or` (5), `s` (5), `Common` (4), `H` (4), `Left` (4), `No` (4), `Religion` (4), `Struggle` (4), `Theory` (4), `Xandramus` (4), `be` (4), `by` (4), `experiment` (4), `in` (4), `not` (4), `on` (4), `seizer` (4), `war` (4), `Diversity` (3), `Evolution` (3), `God` (3), `India` (3), `Material` (3), `Natural` (3)

Most frequent words of other scripts:

- wikipedia: `α` (Greek, 153), `ﷺ` (Arabic, 112), `β` (Greek, 105), `π` (Greek, 94), `γ` (Greek, 54), `º` (other script, 47), `σ` (Greek, 46), `θ` (Greek, 29), `️` (marks only, 26), `δ` (Greek, 21), `λ` (Greek, 19), `ρ` (Greek, 19), `ζ` (Greek, 17), `̶` (marks only, 17), `μ` (Greek, 16), `φ` (Greek, 16), `ε` (Greek, 15), `μm` (Greek, 15), `الله` (Arabic, 14), `Ω` (Greek, 14), `ω` (Greek, 13), `بن` (Arabic, 12), `محمد` (Arabic, 12), `µm` (other script, 11), `облысы` (Cyrillic, 10)
- wikisource: `الاوليا` (Arabic, 1), `الدین` (Arabic, 1), `العظیم` (Arabic, 1), `بالبن` (Arabic, 1), `بهادر` (Arabic, 1), `ت` (Arabic, 1), `تاريخ` (Arabic, 1), `تاریخ` (Arabic, 1), `رشض` (Arabic, 1), `رضیہیہ` (Arabic, 1), `زرخ` (Arabic, 1), `سرکشان` (Arabic, 1), `سرکوب` (Arabic, 1), `سلطان` (Arabic, 1), `سلطنت` (Arabic, 1), `شاهي` (Arabic, 1), `ضشض` (Arabic, 1), `ظح` (Arabic, 1), `غ` (Arabic, 1), `فيروز` (Arabic, 1), `ق` (Arabic, 1), `قیر` (Arabic, 1), `لسصش` (Arabic, 1), `مدينة` (Arabic, 1), `و` (Arabic, 1)

Hindi function words (है, के, में, ...: `textutil.HINDI_WORDS`) as a share of the Hindi words. Running Hindi prose has 25 to 40%; Sanskrit, Marathi and Nepali close to 0; Braj and Awadhi verse a few per cent.

| Source | Share in the source | Documents under 20% | Words in them | Documents under 10% | Words in them | Lowest documents of 200 words or more (share; words) |
|---|---|---|---|---|---|---|
| wikipedia | 39.663% | 252 | 37,029 (0.108%) | 4 | 159 (0.000%) | 182512 (12.0%; 317 w), 34115 (12.4%; 1,624 w), 572091 (12.6%; 380 w), 32056 (12.9%; 225 w), 96528 (13.8%; 283 w), 103805 (14.4%; 263 w) |
| wikisource | 40.087% | 2 | 448 (0.006%) | 0 | 0 (0.000%) | ws_00120 (17.2%; 338 w), ws_00276 (23.0%; 2,248 w), ws_00038 (26.1%; 5,012 w), ws_00112 (26.5%; 4,634 w), ws_00261 (27.9%; 494 w), ws_00275 (29.6%; 2,521 w) |
| pmindia | 42.670% | 0 | 0 (0.000%) | 0 | 0 (0.000%) | pm_11a6a3c15f459847 (34.7%; 404 w), pm_91245db1972c8882 (34.8%; 935 w), pm_58206a6ab6c4ac45 (35.8%; 562 w), pm_9122a611b434f247 (36.0%; 1,027 w), pm_f05047a5001dad2e (36.3%; 262 w), pm_bb60453e776d804c (36.3%; 2,403 w) |
| hindisamay | 40.103% | 1 | 1,747 (0.064%) | 0 | 0 (0.000%) | hs_40 (16.4%; 1,747 w), hs_78 (20.2%; 1,275 w), hs_10 (21.6%; 611 w), hs_14 (23.9%; 2,125 w), hs_11952 (24.2%; 902 w), hs_551 (25.7%; 1,795 w) |

All documents under 20%: `validation/low_function_word_documents.tsv`.

## Checks on words, lines and leftover markup (b, c, d)

Per check and source: occurrences / documents / words affected (share of the source's words).

| Check | Total occurrences | Total words affected | wikipedia | wikisource | pmindia | hindisamay |
|---|---|---|---|---|---|---|
| wiki link brackets [[ ]] | 41 | 3,602 (0.008%) | 41 / 31 / 3,602 (0.011%) | 0 | 0 | 0 |
| wiki template braces {{ }} | 0 | 0 (0.000%) | 0 | 0 | 0 | 0 |
| wiki bold or italic quotes '' | 2,451 | 95,997 (0.200%) | 2 / 2 / 137 (0.000%) | 0 | 0 | 2,449 / 65 / 95,860 (3.512%) |
| pipe character | | 17,596 | 595,957 (1.242%) | 14,926 / 2,624 / 466,371 (1.363%) | 619 / 85 / 68,182 (0.908%) | 2,037 / 105 / 60,833 (1.718%) | 14 / 5 / 571 (0.021%) |
| <ref or other HTML tag | 3 | 220 (0.000%) | 3 / 3 / 220 (0.001%) | 0 | 0 | 0 |
| HTML entity (&nbsp; &amp; &#160;) | 3 | 382 (0.001%) | 3 / 3 / 382 (0.001%) | 0 | 0 | 0 |
| URL (http, www) | 5 | 1,039 (0.002%) | 1 / 1 / 249 (0.001%) | 0 | 4 / 4 / 790 (0.022%) | 0 |
| e-mail address | 7 | 637 (0.001%) | 7 / 6 / 637 (0.002%) | 0 | 0 | 0 |
| DOI | 4 | 289 (0.001%) | 4 / 2 / 289 (0.001%) | 0 | 0 | 0 |
| ISBN or ISSN | 60 | 3,627 (0.008%) | 60 / 38 / 3,627 (0.011%) | 0 | 0 | 0 |
| reference number in brackets [12] | 705 | 29,783 (0.062%) | 478 / 52 / 19,372 (0.057%) | 105 / 16 / 2,623 (0.035%) | 0 | 122 / 3 / 7,788 (0.285%) |
| paragraph that is only a number (page number) | 0 | 0 (0.000%) | 0 | 0 | 0 | 0 |
| digits glued to the end of a Hindi word (footnote number) | 6,324 | 409,945 (0.854%) | 6,087 / 2,256 / 380,160 (1.111%) | 97 / 34 / 20,966 (0.279%) | 50 / 32 / 6,288 (0.178%) | 90 / 13 / 2,531 (0.093%) |
| Devanagari zero ० after a letter, as abbreviation sign (पं० ई०; information) | 11,028 | 531,858 (1.108%) | 3,668 / 1,131 / 198,905 (0.581%) | 7,209 / 144 / 323,075 (4.302%) | 59 / 13 / 4,664 (0.132%) | 92 / 14 / 5,214 (0.191%) |
| digits after closing punctuation (footnote number) | 623 | 65,912 (0.137%) | 518 / 433 / 50,322 (0.147%) | 26 / 17 / 7,217 (0.096%) | 36 / 26 / 6,003 (0.170%) | 43 / 14 / 2,370 (0.087%) |
| hyphen and space inside a word (line-break hyphenation) | 21,947 | 2,036,733 (4.244%) | 10,217 / 4,772 / 882,945 (2.581%) | 5,768 / 182 / 726,017 (9.668%) | 2,586 / 782 / 289,986 (8.189%) | 3,376 / 56 / 137,785 (5.048%) |
| letters spaced out (भा र त व र्ष) | 128 | 11,384 (0.024%) | 92 / 65 / 6,479 (0.019%) | 21 / 15 / 2,621 (0.035%) | 4 / 4 / 887 (0.025%) | 11 / 8 / 1,397 (0.051%) |
| same letter 4 or more times in a row | 147 | 13,965 (0.029%) | 103 / 78 / 11,668 (0.034%) | 41 / 14 / 2,223 (0.030%) | 0 | 3 / 3 / 74 (0.003%) |
| same punctuation mark 6 or more times in a row | 2,501 | 57,025 (0.119%) | 178 / 111 / 16,112 (0.047%) | 2,307 / 66 / 39,674 (0.528%) | 0 | 16 / 12 / 1,239 (0.045%) |
| Hindi word over 30 characters | 471 | 15,222 (0.032%) | 260 / 131 / 7,032 (0.021%) | 81 / 27 / 4,395 (0.059%) | 1 / 1 / 58 (0.002%) | 129 / 10 / 3,737 (0.137%) |
| unbroken string over 45 characters | 182 | 16,089 (0.034%) | 122 / 99 / 9,857 (0.029%) | 34 / 20 / 5,344 (0.071%) | 1 / 1 / 58 (0.002%) | 25 / 5 / 830 (0.030%) |
| paragraph starts with a closing mark (, . ; : ) । cut fragment) | 244 | 10,143 (0.021%) | 102 / 74 / 4,710 (0.014%) | 104 / 50 / 4,632 (0.062%) | 4 / 4 / 387 (0.011%) | 34 / 17 / 414 (0.015%) |
| unbalanced or empty brackets ( ) [ ] () | 69 | 1,623 (0.003%) | 0 | 69 / 5 / 1,623 (0.022%) | 0 | 0 |
| joiner (ZWJ, ZWNJ) not between a virama and a consonant | 5 | 14 (0.000%) | 5 / 5 / 14 (0.000%) | 0 | 0 | 0 |
| letter ळ ऱ ऴ ॲ (Marathi and other languages; information) | 2,088 | 193,663 (0.404%) | 1,658 / 717 / 138,607 (0.405%) | 94 / 31 / 13,596 (0.181%) | 328 / 183 / 40,920 (1.156%) | 8 / 5 / 540 (0.020%) |
| line of 30 or more characters with no space | 155 | 669 (0.001%) | 84 / 44 / 262 (0.001%) | 23 / 16 / 327 (0.004%) | 0 | 48 / 9 / 80 (0.003%) |
| Devanagari and Latin letters in one word | 2,300 | 212,855 (0.444%) | 1,658 / 819 / 138,844 (0.406%) | 77 / 29 / 9,619 (0.128%) | 538 / 116 / 58,157 (1.642%) | 27 / 17 / 6,235 (0.228%) |
| Devanagari and another Indic script in one word | 93 | 7,615 (0.016%) | 93 / 23 / 7,615 (0.022%) | 0 | 0 | 0 |
| Devanagari and another script or stray mark in one word | 275 | 16,657 (0.035%) | 273 / 105 / 16,526 (0.048%) | 0 | 2 / 1 / 131 (0.004%) | 0 |
| word in Latin letters | 188,898 | 6,424,289 (13.386%) | 117,363 / 16,948 / 4,321,494 (12.631%) | 2,976 / 116 / 191,114 (2.545%) | 67,414 / 1,467 / 1,832,975 (51.761%) | 1,145 / 19 / 78,706 (2.883%) |
| word in another script (not Devanagari, not Latin) | 5,050 | 245,495 (0.512%) | 5,010 / 2,230 / 243,193 (0.711%) | 40 / 4 / 2,302 (0.031%) | 0 | 0 |
| paragraph with under 90% of its words in Devanagari (condition 11) | 18 | 357 (0.001%) | 18 / 6 / 357 (0.001%) | 0 | 0 | 0 |
| paragraph of 12 or more words with under 10% Hindi function words (other language, verse, list) | 0 | 0 (0.000%) | 0 | 0 | 0 | 0 |
| word with a letter sequence Devanagari does not allow (broken conversion, OCR) | 10,779 | 840,805 (1.752%) | 8,480 / 2,637 / 555,618 (1.624%) | 1,807 / 132 / 216,676 (2.885%) | 176 / 116 / 31,763 (0.897%) | 316 / 51 / 36,748 (1.346%) |
| document not in Unicode NFC | 7 | 43,495 (0.091%) | 2 / 2 / 5,815 (0.017%) | 0 | 3 / 3 / 20,149 (0.569%) | 2 / 2 / 17,531 (0.642%) |
| glued words (word-list test) | 93,169 | 8,127,053 (16.934%) | 68,727 / 22,986 / 5,481,889 (16.023%) | 16,121 / 223 / 1,733,255 (23.080%) | 1,873 / 821 / 280,276 (7.915%) | 6,448 / 144 / 631,633 (23.140%) |
| hyphen and space inside a word, and the joined form is a known word (word-list test) | 1,407 | 245,421 (0.511%) | 28 / 24 / 3,173 (0.009%) | 1,377 / 113 / 242,091 (3.224%) | 0 | 2 / 2 / 157 (0.006%) |
| short paragraph repeated 3 or more times in one document (running head, refrain) | 4,497 | 14,263 (0.030%) | 718 / 79 / 2,717 (0.008%) | 507 / 40 / 1,257 (0.017%) | 2,913 / 371 / 9,145 (0.258%) | 359 / 25 / 1,144 (0.042%) |

Examples (first three in file order) and the documents with most occurrences (count; words of the document):

**wiki link brackets [[ ]]**

- wikipedia: 928: `खारिज कर दिया गया था। [१ ९ ५ ९]] टैगलाइन के साथ Microsoft का ल`; 65795: `न जैसे योगी बियर शो, टॉप कैट, [[द फ्लिंटस्टोन्स, और स्कूबी-डू।`; 97396: `ावरकर के साथ इनका विवाह फरवरी,[[१९०१ (तदनुसार माघ, वि॰सं॰१९५७)`. Most: 163689 (9; 435 w), 188510 (2; 98 w), 719414 (2; 1,598 w), 1013514 (1; 1,500 w), 1104640 (1; 3,298 w)

**wiki bold or italic quotes ''**

- wikipedia: 42052: `ष्मगतिक तापक्रम या 'परम तापमान'' तापमान का विशुद्ध माप है। यह `; 222667: `रतीक, जैसे शरीर के धड़ के लिए '', संपर्क के लिए '×' और ऊपर की `. Most: 222667 (1; 4,439 w), 42052 (1; 106 w)
- hindisamay: hs_193: `ुनता रहा। आखिर झुँझला कर बोला-''अच्छा, अब चुप रहो अम्माँ। भूल `; hs_193: `''आने के बारे में तो कुछ नहीं लि`; hs_193: `''यहाँ से उनका पड़ाव कितनी दूर ह`. Most: hs_6310 (318; 6,837 w), hs_435 (268; 44,076 w), hs_1608 (249; 260,751 w), hs_1171 (169; 46,724 w), hs_6311 (119; 3,786 w)

**pipe character |**

- wikipedia: 175: `िंद महासागर, प्रशान्त महासागर \| दक्षिण महासागर स्थलाकृति विज्`; 175: ` कायांतरित शैल (3) अवसादी शैल \|`; 175: ` उष्णता, क्षय ऊष्मा, आर्द्रता \|`. Most: 34115 (624; 1,624 w), 59993 (420; 3,459 w), 60004 (364; 2,575 w), 189865 (258; 5,776 w), 59983 (256; 4,783 w)
- wikisource: ws_00003: ` हो के बहा खूने तमन्ना कैसा"] \| आंसू की प्रकृति में प्रेम का `; ws_00003: `ष्टि से आंसू का बड़ा महत्व है \| यदि द्वन्द्वात्मक विश्व में व`; ws_00003: `ृष्टि कोण से वर्णन किया गया है\| मानव कुलटा के प्रति भी प्रेम `. Most: ws_00359 (75; 64,981 w), ws_00331 (65; 39,320 w), ws_00049 (56; 28,655 w), ws_00320 (53; 25,773 w), ws_00089 (39; 155,164 w)
- pmindia: pm_0a3a8d8d48f3a1bf: `गातार विचार-विमर्श होता रहा है\|`; pm_0a3a8d8d48f3a1bf: `ण निर्णय के लिए अनुकूलता बनेगी\|`; pm_0d0f0fc304ff0177: ` एक जन-आंदोलन का रूप ले रहा है\| इतिहास को लेकर लोगों की दिलचस`. Most: pm_cb61676d8e8d9cb3 (226; 4,089 w), pm_f82101c550ed468b (209; 3,954 w), pm_6b2f1d9cff23427c (182; 3,157 w), pm_3566f062e7bb28f1 (181; 3,683 w), pm_aaaeeafc70a36c4a (175; 3,372 w)
- hindisamay: hs_27: `रण आसपास खँडहर दिखाई पड़ते हैं\| चाकोर से कुछ पहले कितने ही घर`; hs_11796: `बज किसी कटि की कलकिंकिणी।।33\|\|`; hs_11796: `पर रही बजती वर-वंशिका \|\|42 ॥`. Most: hs_11796 (9; 37,823 w), hs_11880 (2; 31,925 w), hs_11885 (1; 35,971 w), hs_12024 (1; 9,851 w), hs_27 (1; 7,227 w)

**<ref or other HTML tag**

- wikipedia: 166945: `े का एक समान तरीका बताते हैं। <OBJECT > टैग के आने से पहले, एपलेट्स क`; 181848: `यह पैटर्न वास्तव में के बदले "<January 26 >" में वापस जाना चाहेगा, जो अपे`; 220491: `ण खोज इंटरफेस को पसंद करेंगे."<refनाम=गूगल के नये मुखपृष्ठ का मोटो है: 'यह स्थान जानबूझकर खाली छोड़ दिया गया है'> निजीकृत गूगल होमपेजों में दोन`. Most: 166945 (1; 1,539 w), 181848 (1; 3,588 w), 220491 (1; 4,302 w)

**HTML entity (&nbsp; &amp; &#160;)**

- wikipedia: 524391: `लभूत कण है। इसका प्रतीक चिह्न &muon; है। इसका आवेश इकाई (e) होता ह`; 1154258: `बीकाल (1987), पोनमुट्टयिदुन्ना&nbsp;थारवु (1988), वडक्कुनोक्कियांत`; 1453043: `ी रूप से वनों का प्रबंधन करके &quot;स्थायी कल्याण और विकास के साथ `. Most: 1154258 (1; 423 w), 1453043 (1; 2,599 w), 524391 (1; 93 w)

**URL (http, www)**

- wikipedia: 46698: `E0%A4%A6%E0%A5%8D%E0%A4%A7.jpghttps:// लिखित रूप से इसका उल्लेख महात`. Most: 46698 (1; 481 w)
- pmindia: pm_871b7e8bbadfeb98: ` का नाम भी बहुत simple रखा है www.bharatrajya.com उन्होंने जो प्र`; pm_3324606acb97f42f: `प सभी से आग्रह करता हूँ कि आप www.abhilekh-patal.in को जरूर visit`; pm_e4244c167ef4b579: `ो Gallantry Awards Portal है- www.gallantry awards.gov.in, उसको भ`. Most: pm_3324606acb97f42f (1; 2,543 w), pm_871b7e8bbadfeb98 (1; 2,441 w), pm_e4244c167ef4b579 (1; 2,468 w), pm_f82101c550ed468b (1; 3,954 w)

**e-mail address**

- wikipedia: 8066: `ये संदेश service@youtube.com से आए थे। [...] ये संदेश दिखन`; 16135: `ता के बारे में ज्यादा जानकारी sd@nifindia.org पर मेल कर प्राप्त की जा सकती `; 62417: `55-555-5555 था तब आप संदेश को 5555555555@txt.att.net. पर भेजेंगे। संदेश भेजने `. Most: 190673 (2; 414 w), 146664 (1; 787 w), 16135 (1; 3,245 w), 62417 (1; 2,180 w), 63570 (1; 543 w)

**DOI**

- wikipedia: 974228: `। बिबकोड:1935Natur.135R.132.. doi:10.1038/135132d0. पीएमसी 5159`; 1595527: `ाज्य अमेरिका का आंतरिक विभाग (DOI) अमेरिका की संघीय सरकार का एक`; 1595527: `DOI संयुक्त राज्य की लगभग 75% संघ`. Most: 1595527 (2; 338 w), 974228 (2; 920 w)

**ISBN or ISSN**

- wikipedia: 31769: `हू लघु कथाएँ। ग्रासरूट, 2006. ISBN 81-89040-26-X साहू, सरोजिनी। `; 164384: `ेक :The Classified FBI Files (ISBN 1-4165-3845-3) में दूसरे सीज़`; 166125: `ित किया जायेगा. माइल्स टु गो (ISBN 978-1-4231-1992-0) नाम की स्म`. Most: 189526 (7; 9,096 w), 189411 (5; 8,370 w), 217747 (4; 5,438 w), 1618983 (3; 1,061 w), 31769 (3; 2,507 w)

**reference number in brackets [12]**

- wikipedia: 928: `ा प्रबंधन करने के कारण कम था। [143]`; 1782: `, इस बारे में काफी भिन्नता है।[22] दक्षिण एशिया और एशिया के अन्य`; 1819: `युक्त राज्य अमरीका के राज्य – [2] तक हो सकता है, इनमें एक स्वाय`. Most: 8535 (345; 8,641 w), 223472 (49; 2,586 w), 539156 (8; 1,652 w), 99489 (8; 4,210 w), 9920 (6; 12,508 w)
- wikisource: ws_00065: `अभियुक्ता [१] मजिस्ट्रेट मिस्टर मिश्रा की अ`; ws_00101: `कहानी-कला / [१]`; ws_00101: `कहानी-कला / [२]`. Most: ws_00467 (44; 38,395 w), ws_00468 (19; 3,599 w), ws_00333 (12; 16,072 w), ws_00263 (6; 13,986 w), ws_00319 (4; 49,891 w)
- hindisamay: hs_716: `ं लिख देते हैं और वह पैरेग्राफ[1] उस्‍का बचन समझा जाता है परन्त`; hs_716: `ृप, चित्र जो न गहे यहरीति" ।। [2] पंडित पुरुषोत्तमदासनें मिल्‍त`; hs_716: `े कछु अधिक देत शोभा कोमलमन ।।"[3]`. Most: hs_716 (112; 65,239 w), hs_11965 (8; 10,726 w), hs_11885 (2; 35,971 w)

**digits glued to the end of a Hindi word (footnote number)**

- wikipedia: 841: `स्व0 राम सागर मिश्र ये प्रखर समाजव`; 872: `ी और अंततः इसके लिये सन् १९३३ ई0 में सविनय अवज्ञा प्रारम्भ की `; 872: `गए समझौते के अनुसार ५५ करोड़ रू0 न देने का निर्णय लियाथा। सरदा`. Most: 381978 (135; 6,369 w), 215044 (89; 10,328 w), 47173 (67; 1,741 w), 612007 (57; 1,876 w), 1217605 (48; 4,843 w)
- wikisource: ws_00008: `ह समूह स्थित है। इनका क्षेत्रफल१,१४,००० वर्गमील और आबादी लगभग `; ws_00013: `ई" यह सही है कि मैंने प्रदर्श क1 में यह लिखा है कि "मेरी माँ न`; ws_00013: `17. साक्षी पी0डब्लू0 -5 कु० रश्मि, महिला आरक्षी PI`. Most: ws_00013 (19; 14,376 w), ws_00208 (7; 190,350 w), ws_00179 (6; 37,968 w), ws_00238 (6; 22,682 w), ws_00178 (5; 45,730 w)
- pmindia: pm_2e1bdcbd7511553e: `ी बार नौकरी पाने वाले युवाओं को15 हजार रुपए तक का incentive भी `; pm_2e28009a90b30644: ` भूमिका निभाएगी।और इसलिए मैनेये16-17-18 का महत्व आपके सामने विश`; pm_3aff24034dff4290: `ुट्टी लेने में खर्च हो जाते हैं1`. Most: pm_cde352981ed90e17 (9; 1,888 w), pm_114c1ed39337b67e (4; 4,653 w), pm_44bce6a1c29ad5fd (3; 1,063 w), pm_1956bb098e519226 (2; 1,857 w), pm_3f8be454ab412679 (2; 2,592 w)
- hindisamay: hs_19: `पा : मित्र आज तुह्मैं1 क्या हो गया है और क्या बकते ह`; hs_40: `(डिसलायलटी1 का प्रवेश)`; hs_79: `कमला तजन जय शिव नृप कवि हरिचन्द1 ।। 1 ।।`. Most: hs_4648 (34; 38,321 w), hs_79 (20; 9,707 w), hs_4646 (15; 77,698 w), hs_993 (6; 74,290 w), hs_11796 (3; 37,823 w)

**Devanagari zero ० after a letter, as abbreviation sign (पं० ई०; information)**

- wikipedia: 54: `र ने भारतीय भाषाओं में यू०आर०एल० (वेबसाइट पता) का प्रयोग शुरू `; 79: `्री श्रीनारायण चतुर्वेदी तथा पं० कृष्ण वल्लभ द्विवेदी द्वारा व`; 79: `ी हिंदुस्तानी) कोश था जो १७७३ ई० में लंदन में प्रकाशित हुआ। इन`. Most: 163541 (53; 1,628 w), 34874 (42; 1,785 w), 6539 (41; 2,875 w), 163542 (40; 1,826 w), 27000 (38; 7,192 w)
- wikisource: ws_00008: `रवास-विभाग के सदस्य। शिक्षा--बी० ए०, एलएल० बी०। आप लोकमान्य ति`; ws_00008: ` लगा दी। सन् १९४० से जून १९४२ ई० तक अफ्रीका में ब्रिटेन, इटली `; ws_00008: `, डाक्टर भीमराव--सन् १८९३ मे डा० भीमराव अम्बेदकर का जन्म हुआ। `. Most: ws_00247 (1383; 108,302 w), ws_00439 (936; 131,324 w), ws_00254 (419; 36,135 w), ws_00434 (344; 181,994 w), ws_00067 (329; 25,214 w)
- pmindia: pm_0d0f0fc304ff0177: `ं महात्मा गाँधी, सरदार पटेल, डॉ० अम्बेडकर, जय प्रकाश नारायण और`; pm_1ffbe1eb2e1b650f: ` जानकार और भी अच्छा लगेगा कि डॉ० निकिच ने 70 वर्ष की उम्र में `; pm_3b5747ab418332a4: `ं वहाँ के नवनिर्वाचित एम.पी. डॉ० गौरव शर्मा ने विश्व की प्राची`. Most: pm_db39899877fa8852 (11; 3,065 w), pm_b1040275dc98ba84 (10; 2,873 w), pm_cdd9c8e46599c3da (10; 2,363 w), pm_cb61676d8e8d9cb3 (8; 4,089 w), pm_cdab3882d796c445 (6; 2,378 w)
- hindisamay: hs_229: `ँ पढ़ने को मिल सकती है, यदि कोई० इतना धीर हो कि वे सब पढ़ ले; `; hs_238: ` उनकी बेटे हो यह नसीहत थी कि मु० बदरीप्रसाद की लड़की से अवश्य `; hs_238: `अमृत०- यह क्यों नहीं कहतीं कि यहाँ `. Most: hs_238 (30; 38,561 w), hs_930 (13; 6,346 w), hs_12024 (10; 9,851 w), hs_927 (8; 5,424 w), hs_11796 (6; 37,823 w)

**digits after closing punctuation (footnote number)**

- wikipedia: 814: `्षिक औसत 2.5% था। IMF के अनुसार,17 वर्षो विकास के बाद ऑस्ट्रेलिय`; 815: `का कुल क्षेत्रफल ३,५७,०२१ कि.मी.२ है\|`; 825: `ालय है,और 3 श्वेतांबर जिनालय है,1 जैन स्थानकवासी जिनालय है जो क`. Most: 98060 (8; 7,375 w), 184241 (6; 910 w), 248121 (6; 747 w), 194795 (5; 6,190 w), 166890 (4; 9,414 w)
- wikisource: ws_00051: ` फ्रान्सीसियों ने बड़ी वीरता से,२३ तारीख तक चन्दननगर के किले की `; ws_00088: `ग-विभूति ईर्षा-पवन से हो व्यस्त,1 / बिखरती थी और खुलते ज्वलन-कण ज`; ws_00110: `होगी। नब्बू जुलाहा, २धाना फोहरी,३ परसा कहार, मैं कालू कुर्मी, ५`. Most: ws_00179 (7; 37,968 w), ws_00165 (3; 33,056 w), ws_00412 (2; 64,641 w), ws_00051 (1; 53,617 w), ws_00088 (1; 26,610 w)
- pmindia: pm_01b15aeb99ddec4d: `इपरटेंशन, करीब 3 करोड़ डाइबिटीज,1 करोड़ 75 लाख Oral कैंसर,70 ला`; pm_3e8f8b6d09f29f0e: `ज की सुविधाएं तो हैं ही, साथ ही,12 अलग-अलग हेल्थ पैकेज सर्विस भी`; pm_4c57b688fb1b29f1: `s,1 मिलियन से ज्यादा पोलिंग बूथ,5 मिलियन से ज्यादा Electronic V`. Most: pm_01b15aeb99ddec4d (3; 4,294 w), pm_cde352981ed90e17 (3; 1,888 w), pm_f72dcc51d02e842e (3; 2,493 w), pm_5826dc894c6bb6d4 (2; 3,527 w), pm_916f97bbe6b95e4d (2; 3,409 w)
- hindisamay: hs_19: `) शास्त्री जी! थोड़े से बढ़ा तर।2`; hs_19: `मालिक आहे, मला छानतां येत नाहीं।3 (गोपाल शास्त्री की ओर दिखलाकर`; hs_19: ` अच्छा दीक्षित जी, मीच आलों सही।4`. Most: hs_11796 (17; 37,823 w), hs_19 (5; 3,263 w), hs_1089 (4; 174,719 w), hs_4648 (4; 38,321 w), hs_993 (3; 74,290 w)

**hyphen and space inside a word (line-break hyphenation)**

- wikipedia: 54: `हिन्दी की बोलियों में प्रमुख हैं- अवधी, ब्रजभाषा, कन्नौजी, बुंदेली, `; 54: `साहित्य के प्रचार-प्रसार करने हेतु- प्रबोध, विशारद, प्रवीण, आदि परीक्षाओ`; 79: `ोश, जीवनचरितकोश पुराख्यानकोश, पौराणिक- ख्यातपुरुषकोश आदि आदि प्रकार के विविध नामरू`. Most: 164315 (108; 25,250 w), 35260 (105; 4,526 w), 47706 (62; 3,221 w), 47707 (62; 1,994 w), 1430607 (48; 6,690 w)
- wikisource: ws_00002: ` प्रत्येक कार्य में देखा जाता है- जिसका पालन किया जाता है। और इनके पू`; ws_00002: `श्रीउम्मेदसिंहजी का ही चरित्र हो- सो नहीं। यह चार खण्डों में विभक्`; ws_00002: `केवल इतना ही क्यों- इसमें उस समय की और २ अनेक सामयिक घट`. Most: ws_00271 (321; 100,011 w), ws_00054 (203; 48,806 w), ws_00322 (171; 23,835 w), ws_00434 (171; 181,994 w), ws_00270 (162; 96,595 w)
- pmindia: pm_0a67a29a6be72fcc: `ों, जब देश आत्मविश्वास से भरा हो- संकल्प से भरा हो, विदेश भी, दुनिया क`; pm_0a67a29a6be72fcc: `कि पूरे विश्व की एक बहुत बड़ी चुनौती- प्रॉपर्टी राइट्स की भी है। वर्ल्ड बैंक `; pm_0b81573a7c4b2235: `ं देख रहा हूं, जिन्‍होंने मंच बनाया- सोचा होगा कि इस तरफ बना लें ताकि भ`. Most: pm_ad1806ff4ef76a18 (61; 14,186 w), pm_be4fd8f4937aa510 (36; 11,900 w), pm_681cca2040697ee2 (34; 8,086 w), pm_813da9c0fc0c06e2 (26; 6,079 w), pm_3507a219f534b1a9 (24; 1,813 w)
- hindisamay: hs_10: `चना खाते मियाँ- जुलाहे।`; hs_14: `यकुल की जय-महाराज सूर्यदेव की जय- महारानी नीलदेवी की जय-कुमार सोमदेव की`; hs_27: `्रसिद्धि नहीं रखता। तिब्बत की कृषि- योग्य भूमि का बहुत बड़ा भाग विहरों `. Most: hs_436 (1315; 87,539 w), hs_474 (511; 93,437 w), hs_193 (450; 49,057 w), hs_465 (184; 92,204 w), hs_238 (108; 38,561 w)

**letters spaced out (भा र त व र्ष)**

- wikipedia: 184: `्यबोध वाली मनभावन कार वह नहीं है जो ए से बी को मिलती है, बल्कि जो अनुग्रह, श`; 5127: `सा शि सु से सो शा शु शो`; 5127: `ना ञि नु ने नो ञा ञु ञो`. Most: 5127 (4; 2,603 w), 666613 (4; 218 w), 1261257 (3; 364 w), 185346 (3; 1,813 w), 216583 (3; 1,167 w)
- wikisource: ws_00053: `तीन लाख। बस इस लिये इतनी भीड़ में से सौ दो सौ के सिवाय सब ही जैसे भगवान के दर्`; ws_00077: `ैसे आर्य-भाषाओं का एक नियम यह है कि दो या दो से अधिक शब्द परस्पर मिलकर समास य`; ws_00110: `ता जीते थे, पर यह तुम सब जानो कि मैं भी जी ही जी में तुम्हें चाहने लगी थी।`. Most: ws_00258 (4; 7,179 w), ws_00439 (3; 131,324 w), ws_00128 (2; 102,785 w), ws_00053 (1; 50,537 w), ws_00077 (1; 60,100 w)
- pmindia: pm_b3abebcb9658bbc4: `तो ये या तो वो। इतने बड़े देश में या तो ये या तो वो नहीं चलता। हमारे देश में कोई `; pm_e9cdc26ea2eb9af7: `े समझाया कि मुझे भी समझ आ गया कि हां ये तो मैं भी कर सकता हूं। वर्ना स्‍कूल तो `; pm_ea5cccc32d5a8210: `े चुके हैं। कहने का तात्‍पर्य ये है कि जो भी आ रहा है, अब जा नहीं रहा है। ये`. Most: pm_b3abebcb9658bbc4 (1; 4,653 w), pm_e9cdc26ea2eb9af7 (1; 2,070 w), pm_ea5cccc32d5a8210 (1; 3,360 w), pm_ed898301548e15fd (1; 7,942 w)
- hindisamay: hs_19: ` पढ़ना जानैं न लिखना, रात दिन हा हा ठी ठी यै है कि और कुछ?`; hs_144: `सी बच्चे से हम अशर्फी ले लेते हैं कि खो न दे तो उसे मिठाइयों से फुसला देते है`; hs_238: `एक मिनट तक तो वह इस सोच विचार में थी कि लूँ या न लूँ या न लूँ। उन गजरों का ध्यान आया जो`. Most: hs_11957 (4; 39,428 w), hs_11950 (1; 18,569 w), hs_144 (1; 50,186 w), hs_1608 (1; 260,751 w), hs_1609 (1; 304,142 w)

**same letter 4 or more times in a row**

- wikipedia: 904: `स्थित देश है, जो विश्व का एक भूूूू-आवेष्ठित देश है। अप्रैल २००७ `; 1768: `,मैहर,बिलासपुर इत्यादि। रीवा रेेेेल्वे स्टेशन हैं, जहा सेे भोपाल`; 2294: `ियों के साथ आँख नाक कान हृदय फेेेेफडे दाॅॅॅत नाडी आदि आपस में मि`. Most: 110436 (11; 2,955 w), 1201542 (3; 41 w), 8454 (3; 4,038 w), 860897 (3; 305 w), 98107 (3; 881 w)
- wikisource: ws_00036: ` से पहले माथे पर बल पड़ गए है ंंंंंंंंंंंंंंंंंंंंंंंंंंंंंंंंंंंंंंंंंंंंंंंंं।'`; ws_00055: `ैं: पापो के सागर में डूबे हुए ््््््््््््््््््््््््् हम लोगों के नैत्र ही नहीं। आं`; ws_00055: `भी क्यों न हो। ्र्र््र्र्््र्र््््र्र्र््र्र्््र्र्र्र््र्र्््र्`. Most: ws_00448 (9; 192,973 w), ws_00060 (8; 26,791 w), ws_00055 (5; 50,597 w), ws_00193 (4; 37,855 w), ws_00439 (4; 131,324 w)
- hindisamay: hs_79: `(सुनकर और ऊपर देखकर आनंद से) हहहह! अच्छा हुआ! यह देखो किरीट कुं`; hs_80: `भं : हहहह, रक्त रजसोपि दारिद्यं मम नारी`; hs_11958: `"अरररररर!" जैसे भूली बात याद आई। बोली,`. Most: hs_11958 (1; 47,651 w), hs_79 (1; 9,707 w), hs_80 (1; 1,071 w)

**same punctuation mark 6 or more times in a row**

- wikipedia: 2920: `ें रूपांतरित नहीं हो सकते हैं,....... और निकाय, प्रकाश के कणों से अ`; 2972: `के लिए रेल सेवाएँ उपलब्ध हैं। ========`; 4874: `--‘यो ब्रह्मणो नाधमानस्य कीरेः.............अविता’। उसकी सहायता के बिना वि`. Most: 179684 (21; 12,465 w), 62306 (14; 4,336 w), 44120 (5; 8,791 w), 159578 (4; 464 w), 217382 (4; 808 w)
- wikisource: ws_00007: `------नींव से शिखर तक------`; ws_00013: `ST Act थाना चन्दपा" पीड़िता कु.......... (नाम अंकित नहीं किया जा रहा ह`; ws_00035: `िन्धु-शब्द से उत्पन्न नहीं है।.........ज़ेन्दावस्ता नामक पारसियों का `. Most: ws_00331 (1898; 39,320 w), ws_00135 (35; 44,781 w), ws_00350 (35; 47,755 w), ws_00422 (34; 27,138 w), ws_00068 (31; 7,019 w)
- hindisamay: hs_233: ` साधुओं के भेष में बहुधा दुष्ट........।'`; hs_233: `भाई साहब का खयाल है कि अमृतराय......'`; hs_238: `न......न। मुझसे ऐसा न होगा। अगर यह व्`. Most: hs_11864 (2; 43,549 w), hs_233 (2; 6,381 w), hs_238 (2; 38,561 w), hs_4647 (2; 25,115 w), hs_11950 (1; 18,569 w)

**Hindi word over 30 characters**

- wikipedia: 1289: `यमनियमासनप्राणायामप्रत्याहारधारणाध्यानसमाधयोऽष्टांगानि।`; 1292: `या बद्धाभुविमुक्तिदास्युरमृतंयस्यांमृताजन्तव:।`; 1292: `या नित्यंत्रिजगत्पवित्रतटिनीतीरेसुरै:सेव्यते`. Most: 783263 (21; 456 w), 49769 (13; 293 w), 34115 (10; 1,624 w), 476147 (10; 481 w), 725880 (9; 5,845 w)
- wikisource: ws_00036: ` से पहले माथे पर बल पड़ गए है ंंंंंंंंंंंंंंंंंंंंंंंंंंंंंंंंंंंंंंंंंंंंंंंंं।'`; ws_00042: `आसीदवन्यामतिभोगभाराद्दिवोऽवतीर्णा नगरीव दिव्या। / ;क्षत्रानलस्थान`; ws_00042: `नाभूदभिसारिकाणाम्। / ;निशासु या काञ्चनतोरण्स्थरत्नांशुभिर्भिन्नतमिस्रराशिः॥`. Most: ws_00320 (19; 25,773 w), ws_00080 (15; 22,087 w), ws_00094 (5; 30,591 w), ws_00413 (5; 37,312 w), ws_00042 (3; 51,815 w)
- pmindia: pm_ee7d838e47d940df: `िटिजन हमारे वरिष्ठनागरिकभीहैं।एकआयुकेबादसुविधाकेअनेकउपकरणोंकीज़रुरतहमारे इन वरिष्ठ नागरिकों को होती है`. Most: pm_ee7d838e47d940df (1; 2,625 w)
- hindisamay: hs_76: `‘धूपोपहारबलिभिस्सर्वकामवरेश्वरीं’`; hs_76: `अच्छेद्योयामदह्योयमक्लेद्योऽशोष्य एव च ।।`; hs_79: `स्वस्त्यस्तुतेकुशलमस्तुचिरायुरस्तु`. Most: hs_1089 (63; 174,719 w), hs_1609 (44; 304,142 w), hs_79 (7; 9,707 w), hs_4646 (5; 77,698 w), hs_11796 (3; 37,823 w)

**unbroken string over 45 characters**

- wikipedia: 824: `जा सकता है। पहले वर्ग में नगर ब्राह्मण,राजपूत,दरबार,भरवाड़,आहिर,गढ़वी,रबारी, पाटीदारपटेल और कई जातियां (जब`; 1289: `यमनियमासनप्राणायामप्रत्याहारधारणाध्यानसमाधयोऽष्टांगानि।`; 1768: `सकता है। जैसे- दिल्ली,राजकोट, सूरत,नागपुर,जबलपुर,कानपुर,प्रयागराज,इंदौर,भोपाल,मैहर,बिलासपुर इत्यादि। रीवा रेेेेल्वे स्टेश`. Most: 98933 (5; 4,812 w), 1768 (3; 743 w), 31913 (3; 1,035 w), 811871 (3; 806 w), 1099444 (2; 394 w)
- wikisource: ws_00008: `क ने की है । इसके अनुसार पहले बरतानिया,अमरीका,फ्रान्स,बेलजियम,नीदरलैन्ड्स,स्वीडन, नार्वे,डेनमार्क,फिनलैंड,न्विट`; ws_00036: ` से पहले माथे पर बल पड़ गए है ंंंंंंंंंंंंंंंंंंंंंंंंंंंंंंंंंंंंंंंंंंंंंंंंं।'`; ws_00055: `ियों का स्वामी भी क्यों न हो। ्र्र््र्र्््र्र््््र्र्र््र्र्््र्र्र्र््र्र्््र्और सूर्य भगवान् भी इसी से जल लेक`. Most: ws_00080 (4; 22,087 w), ws_00165 (4; 33,056 w), ws_00320 (4; 25,773 w), ws_00439 (3; 131,324 w), ws_00008 (2; 69,892 w)
- pmindia: pm_ee7d838e47d940df: `़ से अधिक सीनियर सिटिजन हमारे वरिष्ठनागरिकभीहैं।एकआयुकेबादसुविधाकेअनेकउपकरणोंकीज़रुरतहमारे इन वरिष्ठ नागरिकों को होती है`. Most: pm_ee7d838e47d940df (1; 2,625 w)
- hindisamay: hs_1089: `तांश्‍चारयित्वात्रीन्कृच्छ्रान्यथाविध्युपनाययेत्॥191॥`; hs_1089: `इति वाराणसेयदशाश्‍वमेधाघट्टस्थमठभूतपूर्वालङ्कारश्रीमद्विश्‍वरूपसरस्वतीपूज्यपादविनेयपरम्पराप्रविष्ट`; hs_1089: `श्रीमत्स्वामिवर्याद्वैतानन्दसरस्वतीपूज्यचरणाम्बुजभृयमाणस्वामि-सहजानन्दसरस्वतीविरचियोऽयं ग्रन्थ:।`. Most: hs_1089 (18; 174,719 w), hs_1609 (4; 304,142 w), hs_1171 (1; 46,724 w), hs_11796 (1; 37,823 w), hs_11947 (1; 12,063 w)

**paragraph starts with a closing mark (, . ; : ) । cut fragment)**

- wikipedia: 2604: `] बेल्जियम की तीन राजभाषाएं, जो`; 10645: `] जिन पुरुषों का खतना हुआ है, व`; 10730: `॥ दोहा ॥`. Most: 40932 (10; 1,823 w), 193717 (6; 846 w), 217556 (6; 1,279 w), 10730 (3; 6,017 w), 1282049 (2; 197 w)
- wikisource: ws_00007: `...अनपूछी ग्यारस है। अब क्या पू`; ws_00007: `...घड़ी साध ली गई है। लोग वापस `; ws_00027: `॥ स्नेहालाप नामक पहिला अंक समाप`. Most: ws_00434 (15; 181,994 w), ws_00331 (12; 39,320 w), ws_00340 (7; 47,632 w), ws_00179 (5; 37,968 w), ws_00353 (5; 10,720 w)
- pmindia: pm_1862e3d3aa3a8ed5: `..और मैं आपको विश्‍वास दिलाता ह`; pm_a2e710ea5d3180aa: `..और बुनकर परिवार जो साड़ी बनात`; pm_c13097c38f655925: `..’नान तमिलकला चाराक्तिन पेरिये`. Most: pm_1862e3d3aa3a8ed5 (1; 3,722 w), pm_a2e710ea5d3180aa (1; 920 w), pm_c13097c38f655925 (1; 4,277 w), pm_e702f6a2542d2c7d (1; 2,578 w)
- hindisamay: hs_14: `।। ऐतिहासिक गीतिरूपक ।।`; hs_19: `।। इति प्रस्तावना ।।`; hs_40: `।। मंगलाचरण ।।`. Most: hs_88 (8; 4,867 w), hs_1089 (5; 174,719 w), hs_3852 (4; 842 w), hs_4646 (3; 77,698 w), hs_766 (2; 1,761 w)

**unbalanced or empty brackets ( ) [ ] ()**

- wikisource: ws_00137: `ोटे अक्षरो तथा छोटे कोष्ठकों '()' में बंद कर दी है। जो अंश पाद`; ws_00189: `ं के समय लगाया जाता है और ऐसे () चिन्हों (पेरेन थिसेस) के भीतर`; ws_00238: ` को भूखे रख लें, परन्तु उस दस () को कभी भूखा न रक्खे जो उसका द`. Most: ws_00439 (64; 131,324 w), ws_00137 (2; 776 w), ws_00189 (1; 69,314 w), ws_00238 (1; 22,682 w), ws_00295 (1; 2,933 w)

**joiner (ZWJ, ZWNJ) not between a virama and a consonant**

- wikipedia: 44460: `क्षेनः वर्‍इओर प्रिन्चेस्स्`; 146612: `भारत लोक शिक्षा परिषद्‌`; 439100: `चंद्रगोमिन्‌`. Most: 146612 (1; 117 w), 439100 (1; 605 w), 44460 (1; 186 w), 464425 (1; 174 w), 665596 (1; 69 w)

**letter ळ ऱ ऴ ॲ (Marathi and other languages; information)**

- wikipedia: 54: `इनमें से ळ (मूर्धन्य पार्विक अंतस्थ) एक `; 58: `इनमें से ळ (मूर्धन्य पार्श्विक अंतस्थ) ए`; 203: `retroflex lateral approximant ळ और इसका बलाघाती सहायक ळ्ह भी,`. Most: 17712 (58; 957 w), 59023 (39; 657 w), 1255802 (27; 2,039 w), 59009 (26; 3,294 w), 803468 (24; 484 w)
- wikisource: ws_00008: `५०,००० जर्मन सैनिक मारे गये। पऱन्तु इसमे फ्रांस की शक्ति का भ`; ws_00023: `ं) / पारावारां परठि उदधि (फिर) जळनिधि (दख्यं)। / सिंधू सागर (नांम`; ws_00023: `कळब्रछपता पयध मकराकर (भाखां फिर)`. Most: ws_00270 (26; 96,595 w), ws_00100 (19; 8,430 w), ws_00238 (6; 22,682 w), ws_00023 (5; 27,787 w), ws_00062 (4; 27,347 w)
- pmindia: pm_0a0ef3127ecb1201: `र्षों में भाजपा सरकार ने ANM औऱ आशा बहनों को और सशक्त किया है`; pm_0cdbc6272917d967: `ी अर्थ, असली उद्देश्य यही है औऱ हमारी सरकार यही कर रही है।`; pm_0f3468a4c1993b0c: `हागू शुभकामने गळु!`. Most: pm_9c88418a2c73bdf9 (31; 1,788 w), pm_cb78ea4c11872d53 (11; 3,316 w), pm_91e93a39de0d2bf5 (8; 761 w), pm_f79d72216a5f2a10 (8; 1,439 w), pm_1ebbf4abc77b2383 (7; 2,462 w)
- hindisamay: hs_230: `ें असफल होकर उसके ह्रदय का रस-ऱेत सूख गया है। वहाँ रस का संचा`; hs_464: ` ! कवि का ह्रदय कोमल भावों का ऱेत है, मधुर संगीत का भण्डार है`; hs_464: `ा। रुदन और प्रेम, दोनों एक ही ऱेत से निकलते हैं। उसी समय फिर `. Most: hs_464 (4; 61,589 w), hs_1608 (1; 260,751 w), hs_230 (1; 22,278 w), hs_3803 (1; 2,008 w), hs_469 (1; 35,247 w)

**line of 30 or more characters with no space**

- wikipedia: 1289: `यमनियमासनप्राणायामप्रत्याहारधारणाध्यानसमाधयोऽष्टांगानि।`; 1292: `जन्तोर्दक्षिणकर्णेतुमत्तारंसमुपादिशेत्॥`; 1292: `अन्यानिमुक्तिक्षेत्राणिकाशीप्राप्तिकराणिच।`. Most: 476147 (12; 481 w), 1292 (5; 3,703 w), 615131 (5; 669 w), 725880 (5; 5,845 w), 220327 (4; 268 w)
- wikisource: ws_00038: `जानकी-भीरु-उर—आशाभर—रावण-सम्वर।`; ws_00042: `रामानन्द.........शिष्योअयोभ्यायामुपागतः`; ws_00042: `वज्रेंद्रनीलवैडूर्यहर्म्य-किर्मीररश्मिभिः।`. Most: ws_00080 (5; 22,087 w), ws_00042 (2; 51,815 w), ws_00094 (2; 30,591 w), ws_00358 (2; 57,979 w), ws_00038 (1; 5,012 w)
- hindisamay: hs_76: `‘धूपोपहारबलिभिस्सर्वकामवरेश्वरीं’`; hs_79: `स्वस्त्यस्तुतेकुशलमस्तुचिरायुरस्तु`; hs_79: `गोवाजिहस्तिधनधान्यसमृद्धिरस्तु`. Most: hs_1089 (24; 174,719 w), hs_1609 (9; 304,142 w), hs_79 (8; 9,707 w), hs_11947 (2; 12,063 w), hs_11957 (1; 39,428 w)

**Devanagari and Latin letters in one word**

- wikipedia: 174: `प्jay`; 815: `यूरोपीhjhjhjghjgh`; 826: `सेo`. Most: 188109 (102; 2,318 w), 4688 (81; 6,154 w), 19905 (44; 1,490 w), 62379 (29; 7,460 w), 470951 (20; 9,695 w)
- wikisource: ws_00055: `किस्सT`; ws_00067: `वाणाo`; ws_00067: `वाणाo`. Most: ws_00180 (13; 62,677 w), ws_00247 (11; 108,302 w), ws_00320 (7; 25,773 w), ws_00121 (4; 162,600 w), ws_00238 (4; 22,682 w)
- pmindia: pm_0b81573a7c4b2235: `मेंCentre`; pm_0c0ba334f91ad31e: `बढ़Iने`; pm_0dc0528185631c6a: `wasteसे`. Most: pm_65023adee4a06401 (86; 3,287 w), pm_20add5498bc99732 (54; 4,281 w), pm_4a00426763f06e6e (36; 4,824 w), pm_be4fd8f4937aa510 (31; 11,900 w), pm_aeebf6c5fcfaf5f6 (19; 2,492 w)
- hindisamay: hs_14: `रहîौ`; hs_72: `डøन`; hs_78: `परîौ`. Most: hs_1609 (4; 304,142 w), hs_144 (2; 50,186 w), hs_464 (2; 61,589 w), hs_4648 (2; 38,321 w), hs_466 (2; 37,065 w)

**Devanagari and another Indic script in one word**

- wikipedia: 6186: `দৃक`; 8892: `तमिழ்लिपि`; 21136: `যक़ब`. Most: 185766 (53; 1,365 w), 1616302 (8; 19,661 w), 23629 (6; 177 w), 26850 (4; 1,078 w), 592072 (3; 31 w)

**Devanagari and another script or stray mark in one word**

- wikipedia: 6137: `कहाµ`; 6394: `कि所谓`; 6586: `यорк`. Most: 617600 (83; 1,588 w), 498231 (17; 548 w), 498784 (14; 492 w), 17905 (9; 1,075 w), 78617 (9; 356 w)
- pmindia: pm_c7b69af88d6de1ac: `पश्चि᠋म पश्चि᠋म`. Most: pm_c7b69af88d6de1ac (2; 1,728 w)

**word in Latin letters**

- wikipedia: 10: `I ll Overcome Some Day`; 54: `India Hindiyyah Hindia India`; 54: `r̩`. Most: 186979 (477; 12,442 w), 470951 (472; 9,695 w), 215044 (453; 10,328 w), 247944 (399; 9,717 w), 186922 (344; 5,938 w)
- wikisource: ws_00007: `RԿ`; ws_00008: `Pan American Union`; ws_00008: `Pan Islamism`. Most: ws_00448 (322; 192,973 w), ws_00096 (292; 32,340 w), ws_00008 (216; 69,892 w), ws_00013 (190; 14,376 w), ws_00280 (171; 49,867 w)
- pmindia: pm_0a0ef3127ecb1201: `Less than Aspirational Districts`; pm_0a0ef3127ecb1201: `ANM ANM`; pm_0a0ef3127ecb1201: `milk silk`. Most: pm_1f551a531e8c76ff (372; 4,901 w), pm_ecbe574a52c8d7e3 (356; 6,149 w), pm_2b01420954e37eb9 (317; 9,695 w), pm_70c6be9a4f697948 (298; 5,411 w), pm_859033f3ff94d558 (285; 8,487 w)
- hindisamay: hs_229: `electric lamp`; hs_435: `Mismerism`; hs_435: `Williamvanhum bold`. Most: hs_1609 (394; 304,142 w), hs_1608 (323; 260,751 w), hs_1089 (197; 174,719 w), hs_11957 (76; 39,428 w), hs_4646 (66; 77,698 w)

**word in another script (not Devanagari, not Latin)**

- wikipedia: 54: `هندية`; 56: `Πέρσις`; 176: `Ιστορία`. Most: 59293 (48; 3,232 w), 462265 (40; 1,405 w), 191362 (37; 2,794 w), 194816 (33; 3,410 w), 213433 (31; 15,089 w)
- wikisource: ws_00023: `되`; ws_00042: `قیر`; ws_00042: `تاريخ فيروز شاهي`. Most: ws_00434 (21; 181,994 w), ws_00042 (12; 51,815 w), ws_00415 (6; 75,621 w), ws_00023 (1; 27,787 w)

**paragraph with under 90% of its words in Devanagari (condition 11)**

- wikipedia: 52976: `⭐️2.फ्लोएम अथवा पोषवाह\|`; 52976: `⭐️⭐️⭐️फ्लोएम अथवा पोषवाह के विभिन्न घटकों में केवल फ्लोएम तन्तु अथवा ब`; 52976: `⭐️1.चालनी नलिका (SEIVE TUBES) - ये लम्बी,पतली एवं नलिकाकार कोशिकाएँ है`. Most: 1430607 (7; 6,690 w), 52976 (4; 486 w), 625433 (4; 3,325 w), 1138220 (1; 453 w), 1184142 (1; 175 w)

**word with a letter sequence Devanagari does not allow (broken conversion, OCR)**

- wikipedia: 58: `ि`; 128: `़`; 185: `भ्ीा`. Most: 1553434 (174; 2,283 w), 655284 (135; 2,237 w), 59969 (126; 9,302 w), 59970 (122; 9,827 w), 672291 (107; 2,915 w)
- wikisource: ws_00002: `फेेरना`; ws_00002: `झडबेेरी`; ws_00008: `सधियाॅ`. Most: ws_00439 (253; 131,324 w), ws_00319 (215; 49,891 w), ws_00119 (192; 95,452 w), ws_00434 (80; 181,994 w), ws_00204 (58; 4,921 w)
- pmindia: pm_0a8b7928fa1a5b47: `समु्द्र`; pm_0dd887e83af31394: `किेतना`; pm_1a55ae88408180c0: `स्‍वीकिृति`. Most: pm_69d4648b6115fc89 (17; 2,527 w), pm_3f8be454ab412679 (15; 2,592 w), pm_d1d93423f0096f4c (6; 1,952 w), pm_968f3f161e498125 (5; 4,307 w), pm_f72dcc51d02e842e (5; 2,493 w)
- hindisamay: hs_14: `ौ`; hs_14: `त्राुटि`; hs_14: `सत्राु`. Most: hs_4646 (74; 77,698 w), hs_4648 (60; 38,321 w), hs_912 (43; 23,191 w), hs_913 (19; 43,873 w), hs_1089 (12; 174,719 w)

**document not in Unicode NFC**

- wikipedia: 66808: `order of marks`; 217614: `order of marks`. Most: 217614 (1; 5,333 w), 66808 (1; 482 w)
- pmindia: pm_3bea25d57152ea19: `order of marks`; pm_9fdc64e78ca53228: `order of marks`; pm_3753d31a78c6fe2e: `order of marks`. Most: pm_3753d31a78c6fe2e (1; 10,046 w), pm_3bea25d57152ea19 (1; 2,559 w), pm_9fdc64e78ca53228 (1; 7,544 w)
- hindisamay: hs_27: `order of marks`; hs_911: `order of marks`. Most: hs_27 (1; 7,227 w), hs_911 (1; 10,304 w)

**glued words (word-list test)**

- wikipedia: 14: `सूर्यकोटि`; 54: `लातिनीकृत`; 54: `संक्रांतिकाल`. Most: 164315 (186; 25,250 w), 1575365 (124; 2,743 w), 725880 (116; 5,845 w), 193079 (95; 10,332 w), 192575 (92; 7,693 w)
- wikisource: ws_00002: `दुर्भाग्यरूपी धर्मभूमि`; ws_00002: `हाड़ाक्षत्रियों बुधसिंहजी`; ws_00002: `प्रथमखण्ड भावसिंहजी हाडाराव हाडाराव`. Most: ws_00448 (758; 192,973 w), ws_00208 (582; 190,350 w), ws_00434 (579; 181,994 w), ws_00062 (406; 27,347 w), ws_00317 (396; 39,666 w)
- pmindia: pm_0a8b7928fa1a5b47: `मिलाकरके`; pm_0a8b7928fa1a5b47: `शिलन्यास`; pm_0b81573a7c4b2235: `मंडलडैम`. Most: pm_82da59034b4f2eca (30; 2,725 w), pm_c6b632e5aded7e6a (29; 2,998 w), pm_8151ffc6bd71f1d4 (19; 2,127 w), pm_3459992e3626b763 (14; 863 w), pm_42a12a24983c5cda (14; 2,591 w)
- hindisamay: hs_10: `परितुष्ट`; hs_14: `धरमधुरन्धर`; hs_14: `प्रेमहिं`. Most: hs_1089 (779; 174,719 w), hs_1609 (697; 304,142 w), hs_1608 (521; 260,751 w), hs_4646 (419; 77,698 w), hs_4648 (363; 38,321 w)

**hyphen and space inside a word, and the joined form is a known word (word-list test)**

- wikipedia: 2242: `पर्ण- पाती`; 4417: `आस- पास`; 30381: `शब्दो- त्पत्ति`. Most: 1574962 (3; 2,298 w), 30381 (2; 5,217 w), 35260 (2; 4,526 w), 1009656 (1; 151 w), 1327084 (1; 271 w)
- wikisource: ws_00008: `राज- नीतिज्ञ`; ws_00008: `फिल- स्तीन`; ws_00008: `अम- रीका`. Most: ws_00054 (71; 48,806 w), ws_00130 (69; 110,874 w), ws_00322 (68; 23,835 w), ws_00343 (63; 36,183 w), ws_00433 (63; 28,442 w)
- hindisamay: hs_144: `मनो- कामना`; hs_1050: `व्यव- स्थापक`. Most: hs_1050 (1; 1,834 w), hs_144 (1; 50,186 w)

**short paragraph repeated 3 or more times in one document (running head, refrain)**

- wikipedia: 827: `वंश:राजगोंड (x4)`; 2804: `नगर के महत्वपूर्ण क्षेत्र (x3)`; 2949: `स्थिति: सक्रिय (x3)`. Most: 164315 (140; 25,250 w), 1616374 (60; 1,030 w), 10291 (36; 1,760 w), 1374701 (30; 2,755 w), 105891 (27; 895 w)
- wikisource: ws_00023: `भूण थारा बारे मास (x3)`; ws_00050: `प्रिय रमेश! (x5)`; ws_00062: `दूसरा हिस्सा (x3)`. Most: ws_00247 (107; 108,302 w), ws_00439 (61; 131,324 w), ws_00350 (44; 47,755 w), ws_00075 (37; 54,531 w), ws_00087 (27; 22,015 w)
- pmindia: pm_0a0ef3127ecb1201: `भाइयों और बहनों, (x3)`; pm_0a1015a429ae4ab9: `हरि ओम। (x3)`; pm_0b81573a7c4b2235: `भारत माता की – जय (x4)`. Most: pm_ae9dc34b40252e62 (94; 8,825 w), pm_d371fb2eb01b53c2 (75; 11,437 w), pm_be8380131cd6ba08 (74; 8,189 w), pm_ef6da8dcc27438d3 (71; 7,623 w), pm_eea103bf81cca449 (63; 8,577 w)
- hindisamay: hs_14: `अब तजहु बीर बर भारत की सब आसा ।। (x3)`; hs_40: `हा हा! भारतदुर्दशा न देखी जाई ।। (x3)`; hs_76: `रामरस पीओ रे भाई (x13)`. Most: hs_11796 (63; 37,823 w), hs_144 (55; 50,186 w), hs_12024 (47; 9,851 w), hs_1196 (44; 26,342 w), hs_1609 (33; 304,142 w)

Most frequent mixed-script words:

- wikipedia: `हैl` (138), `ईo` (123), `हैI` (54), `हैंI` (40), `हैІ` (26), `हैंl` (24), `संo` (16), `पूo` (14), `थाl` (12), `मार्केÀट` (11), `वेÏल्डग` (11), `अֺֺरब` (11), `उíेश्य` (10), `कियाl` (9), `पुटिकाs` (9), `Iइस` (7), `Iयह` (7), `Iलेजर` (7), `सेंo` (7), `थी৷` (7), `nवें` (6), `डॉo` (6), `थीl` (6), `विo` (6), `किया৷` (6)
- wikisource: `तोताo` (6), `नयनo` (5), `वाणाo` (3), `Gapहोरी` (2), `emइस` (2), `emहर्ष` (2), `फुटx` (2), `Dथती` (1), `Fatदिया` (1), `Gapसेवती` (1), `Gapसौदा` (1), `Iत` (1), `Tफरदा` (1), `brरहना` (1), `bज़रा` (1), `bही` (1), `emकी` (1), `emके` (1), `emगगनांगण` (1), `emगया` (1), `emजन्म` (1), `emजिस` (1), `emदेवी` (1), `emनवीन` (1), `emबा` (1)
- pmindia: `हैI` (80), `हैंI` (34), `करेंI` (7), `हूँI` (7), `होI` (6), `दियाI` (5), `thमें` (3), `कियाI` (3), `थेI` (3), `MyGovके` (2), `NDRFके` (2), `Unityके` (2), `करेगाI` (2), `कीजिएI` (2), `गयाI` (2), `चाहिएI` (2), `थाI` (2), `थीI` (2), `धन्यवादI` (2), `पड़ेगाI` (2), `मिलाI` (2), `मिलेगाI` (2), `शुभकामनायेंI` (2), `स्पर्धाorganize` (2), `होगाI` (2)
- hindisamay: `ftक्र` (2), `सहò` (2), `òोत` (1), `òोता` (1), `अग्नौप्रास्ताssहुति` (1), `कe` (1), `क्रांतिSocial` (1), `जानs` (1), `जैसेShip` (1), `डøन` (1), `तपसाsनाशकेन` (1), `दरîौ` (1), `परîौ` (1), `पूरîो` (1), `पूरîौ` (1), `बÐों` (1), `ब्रã` (1), `भ्रमतोsनुपश्ये` (1), `मध्यn` (1), `मयाsनुकूलेन` (1), `योगोsनिर्विण्णचेतसा` (1), `रहîौ` (1), `सहòदल` (1), `सहòों` (1), `हिंò` (1)

Glued-word test: 77,379 word forms of the corpus are flagged. Part of these are real compound words, and older books write the postposition joined to its noun; the rate per source is what matters.

| Source | Flagged occurrences | per 10,000 words | Documents |
|---|---|---|---|
| wikipedia | 68,727 | 20.09 | 22,986 |
| wikisource | 16,121 | 21.47 | 223 |
| pmindia | 1,873 | 5.29 | 821 |
| hindisamay | 6,448 | 23.62 | 144 |

Rare word forms: share of a document's words whose form is seen under 10 times in the whole corpus. Clean prose has a few per cent (names, compounds); uncorrected OCR and broken font conversion have much more. Documents of 1,000 words or more:

| Source | Share in the source | Documents of 1,000 words or more | of them over 6% | Words in them | of them over 10% | Words in them | Highest (share; words) |
|---|---|---|---|---|---|---|---|
| wikipedia | 2.907% | 7,060 | 446 | 897,454 (2.623%) | 80 | 165,874 (0.485%) | 34115 (44.5%; 1,624 w), 217556 (31.7%; 1,279 w), 18503 (22.4%; 1,057 w), 12349 (18.8%; 4,244 w), 1575365 (18.6%; 2,743 w), 13161 (16.8%; 2,523 w), 472423 (16.3%; 1,361 w), 553556 (16.2%; 1,124 w) |
| wikisource | 2.915% | 202 | 29 | 421,896 (5.618%) | 11 | 159,587 (2.125%) | ws_00098 (13.6%; 1,555 w), ws_00317 (13.0%; 39,666 w), ws_00204 (12.7%; 4,921 w), ws_00062 (12.6%; 27,347 w), ws_00276 (12.5%; 2,248 w), ws_00143 (12.4%; 11,813 w), ws_00353 (11.2%; 10,720 w), ws_00334 (11.2%; 12,398 w) |
| pmindia | 0.912% | 1,311 | 1 | 2,127 (0.060%) | 0 | 0 (0.000%) | pm_8151ffc6bd71f1d4 (7.2%; 2,127 w), pm_64c5d71e10e6a75b (5.7%; 1,448 w), pm_1c4e3ba44d4b1ef3 (4.5%; 1,557 w), pm_78e373fefe866aae (3.9%; 1,581 w), pm_3f8be454ab412679 (3.7%; 2,592 w), pm_c58c6f98a3653d7a (3.6%; 1,678 w), pm_b98ee400d902c526 (3.6%; 2,865 w), pm_a1bb5c7b6157ba6e (3.4%; 1,102 w) |
| hindisamay | 3.010% | 113 | 17 | 197,224 (7.225%) | 6 | 47,802 (1.751%) | hs_80 (22.8%; 1,071 w), hs_40 (13.5%; 1,747 w), hs_14 (13.5%; 2,125 w), hs_78 (13.0%; 1,275 w), hs_4648 (12.9%; 38,321 w), hs_19 (12.0%; 3,263 w), hs_76 (8.5%; 5,123 w), hs_415 (8.3%; 16,730 w) |

All documents of 1,000 words or more over 4%: `validation/rare_word_documents.tsv`.

## Paragraphs (e)

The first paragraph of a document (its title, where the cleaner writes one) is not counted here.

| Source | Body paragraphs | Not ending in sentence punctuation | Words in them | Under 3 words | Under 5 words | Words in paragraphs under 5 words | With line breaks (verse) |
|---|---|---|---|---|---|---|---|
| wikipedia | 672,775 | 201,392 (29.935%) | 1,751,047 (5.118%) | 114,275 (16.986%) | 162,681 (24.181%) | 324,321 (0.948%) | 1,565 |
| wikisource | 140,679 | 15,082 (10.721%) | 669,887 (8.920%) | 6,589 (4.684%) | 13,825 (9.827%) | 35,691 (0.475%) | 8,726 |
| pmindia | 49,348 | 15,908 (32.236%) | 128,975 (3.642%) | 11,891 (24.096%) | 16,251 (32.931%) | 27,622 (0.780%) | 0 |
| hindisamay | 71,361 | 16,385 (22.961%) | 234,478 (8.590%) | 3,139 (4.399%) | 12,030 (16.858%) | 37,375 (1.369%) | 0 |

## Most frequent paragraphs and lines (f)

Most frequent paragraphs (up to 300 characters). Those found 20 times or more: 606 distinct, 72,702 occurrences, 100,144 words (0.209%).

| Count | Words in all | By source | Text |
|---|---|---|---|
| 9,444 | 9,444 | pmindia 9444 | साथियों, |
| 6,584 | 6,584 | wikipedia 6584 | इतिहास |
| 1,994 | 1,994 | wikipedia 1988, wikisource 5, hindisamay 1 | परिचय |
| 1,668 | 1,668 | wikipedia 1668 | विवरण |
| 1,517 | 3,034 | wikipedia 1517 | प्रारंभिक जीवन |
| 1,263 | 2,526 | wikipedia 1263 | व्यक्तिगत जीवन |
| 1,099 | 1,099 | wikipedia 1099 | करियर |
| 1,034 | 1,034 | wikipedia 1034 | भूगोल |
| 962 | 962 | wikipedia 962 | संक्षेप |
| 927 | 927 | wikipedia 927 | जीवनी |
| 864 | 864 | wikipedia 864 | जनसांख्यिकी |
| 795 | 795 | wikipedia 794, hindisamay 1 | पृष्ठभूमि |
| 734 | 734 | wikipedia 734 | कहानी |
| 709 | 709 | wikipedia 705, wikisource 4 | शिक्षा |
| 673 | 2,019 | pmindia 673 | भाइयों और बहनों, |
| 617 | 617 | wikipedia 617 | निर्माण |
| 615 | 615 | wikipedia 614, hindisamay 1 | संगीत |
| 595 | 2,380 | wikipedia 595 | प्रारंभिक जीवन और शिक्षा |
| 507 | 1,014 | wikipedia 507 | जीवन परिचय |
| 491 | 491 | wikipedia 491 | आवागमन |
| 491 | 491 | wikipedia 491 | कथानक |
| 465 | 465 | wikipedia 465 | पुरस्कार |
| 446 | 446 | wikipedia 446 | जीवन |
| 440 | 880 | wikipedia 440 | निजी जीवन |
| 408 | 408 | wikipedia 407, wikisource 1 | मृत्यु |
| 400 | 400 | wikipedia 400 | उपयोग |
| 378 | 378 | pmindia 377, hindisamay 1 | साथियो, |
| 356 | 356 | wikipedia 356 | प्रकार |
| 353 | 353 | wikipedia 353 | कारण |
| 351 | 351 | wikipedia 351 | कैरियर |
| 342 | 342 | wikipedia 342 | अर्थव्यवस्था |
| 342 | 342 | wikipedia 340, wikisource 2 | उदाहरण |
| 338 | 1,014 | pmindia 338 | आदरणीय सभापति जी, |
| 300 | 300 | wikipedia 300 | विकास |
| 295 | 295 | wikipedia 295 | परिवहन |
| 294 | 294 | wikipedia 294 | विवाद |
| 279 | 279 | wikipedia 279 | सम्मान |
| 275 | 275 | wikipedia 275 | जनसंख्या |
| 271 | 271 | wikipedia 271 | जलवायु |
| 269 | 269 | wikipedia 268, wikisource 1 | उद्देश्य |
| 268 | 268 | wikipedia 268 | नाम |
| 268 | 268 | wikipedia 268 | संरचना |
| 260 | 260 | wikipedia 260 | कृतियाँ |
| 251 | 251 | wikipedia 251 | वर्गीकरण |
| 249 | 249 | wikipedia 249 | नामोत्पत्ति |
| 249 | 249 | wikipedia 249 | परिणाम |
| 240 | 720 | pmindia 240 | आदरणीय अध्यक्ष जी, |
| 239 | 239 | wikipedia 239 | कार्य |
| 239 | 239 | wikipedia 239 | परिभाषा |
| 235 | 470 | wikipedia 235 | राजनीतिक जीवन |
| 230 | 230 | wikipedia 230 | संस्कृति |
| 230 | 460 | wikipedia 230 | सड़क मार्ग |
| 229 | 229 | wikipedia 229 | अवलोकन |
| 223 | 223 | wikipedia 223 | पर्यटन |
| 219 | 219 | wikipedia 219 | वास्तुकला |
| 217 | 217 | wikipedia 217 | निधन |
| 215 | 430 | wikipedia 215 | रेल मार्ग |
| 214 | 214 | wikipedia 214 | उपचार |
| 214 | 214 | wikipedia 214 | स्थान |
| 213 | 213 | wikipedia 213 | विशेषताएँ |
| 212 | 424 | wikipedia 212 | प्रारम्भिक जीवन |
| 212 | 212 | wikipedia 212 | विरासत |
| 211 | 211 | wikipedia 211 | महत्व |
| 208 | 208 | wikipedia 208 | व्यवसाय |
| 208 | 208 | wikipedia 207, wikisource 1 | सारांश |
| 202 | 202 | wikipedia 202 | व्युत्पत्ति |
| 201 | 201 | wikipedia 199, wikisource 1, hindisamay 1 | धर्म |
| 198 | 792 | pmindia 198 | भारत माता की जय। |
| 197 | 394 | wikipedia 197 | भौगोलिक स्थिति |
| 197 | 197 | wikipedia 197 | मार्ग |

Most frequent lines inside paragraphs with line breaks. Those found 20 times or more: 2 distinct, 43 occurrences, 86 words (0.000%).

| Count | Words in all | By source | Text |
|---|---|---|---|
| 22 | 44 | wikipedia 22 | सहायक प्रलेखन |
| 21 | 42 | wikisource 21 | मन्दाक्रान्ता छन्द |
| 15 | 30 | wikisource 15 | द्रुतविलम्बित छन्द |
| 11 | 33 | wikisource 11 | भारती भाषा प्रकाशन |
| 11 | 22 | wikisource 11 | मालिनी छन्द |
| 11 | 22 | wikisource 11 | शाहदरा, दिल्ली-110032 |
| 8 | 16 | wikisource 8 | दूसरी तरफ़ |
| 6 | 18 | wikisource 6 | आवरण : हरिप्रकाश त्यागी |
| 6 | 12 | wikisource 6 | एक तरफ़ |
| 6 | 30 | wikisource 6 | जब कोई तुम्हें सेक्युलर कहे |
| 6 | 30 | wikipedia 6 | बुल्ला की जाणा मैं कौण |
| 6 | 18 | wikisource 6 | मुद्रक : विकास ऑफसेट |
| 6 | 12 | wikisource 6 | वंशस्थ छन्द |
| 5 | 10 | wikisource 5 | 518/6 बी, विश्वासनगर |
| 5 | 20 | wikipedia 5 | कलाकारों में शामिल हैं— |
| 5 | 15 | wikisource 5 | कि ये बचाएंगे |
| 5 | 15 | wikisource 5 | कोई तो है |
| 5 | 15 | wikisource 5 | जिन समयों में |
| 5 | 15 | wikisource 5 | नवीन शाहदरा, दिल्ली-110032 |
| 5 | 55 | wikisource 5 | यहाँ वहाँ या और कहीं बस तलफ तलफ दुख सहते हैं । |
| 5 | 15 | wikisource 5 | लीडर प्रेस, इलाहाबाद |
| 5 | 25 | wikipedia 5 | साधयति संस्कार भारति, भारते नवजीवनम् |
| 4 | 8 | wikisource 4 | (नेपथ्य में) |
| 4 | 16 | wikipedia 4 | क़दम क़दम बढ़ाये जा |
| 4 | 20 | wikipedia 4 | ख़ुशी के गीत गाये जा |
| 4 | 20 | wikisource 4 | जाने वो कैसे लोग थे |
| 4 | 20 | wikipedia 4 | तू क़ौम पे लुटाये जा |
| 4 | 8 | wikisource 4 | बोलना मत |
| 4 | 24 | wikisource 4 | भई, क्यों रन से मुँह मोडै़? |
| 4 | 56 | wikipedia 4 | मक्कन सूरा अर्थात् पैग़म्बर मुहम्मद के मक्का के निवास के अंतिम समय अवतरित हुई। |

Paragraphs over 300 characters found more than once (same text to the letter): 17 distinct, 65 copies beyond the first, 6,452 words in those copies (0.013%). Those with most repeated words:

| Count | Words each | By source | First document | Text |
|---|---|---|---|---|
| 14 | 109 | wikipedia 14 | wikipedia/749643 | यहाँ की आधिकारिक स्तर की भाषाएँ बांग्ला और अंग्रेज़ी है। तथा बांग्लादेश के किसी भी अन्य क् |
| 10 | 136 | wikipedia 10 | wikipedia/750183 | यहाँ की आधिकारिक स्तर की भाषाएँ बांग्ला और अंग्रेज़ी है। तथा बांग्लादेश के किसी भी अन्य क् |
| 8 | 116 | wikipedia 8 | wikipedia/750402 | यहाँ की आधिकारिक स्तर की भाषाएँ बांग्ला और अंग्रेज़ी है। तथा बांग्लादेश के किसी भी अन्य क् |
| 7 | 130 | wikipedia 7 | wikipedia/750454 | यहाँ की आधिकारिक स्तर की भाषाएँ बांग्ला और अंग्रेज़ी है। तथा बांग्लादेश के किसी भी अन्य क् |
| 12 | 56 | wikipedia 12 | wikipedia/1427225 | इस्लामी शब्दावली में अरबी शब्द ग़ज़वा इस्लाम के पैग़ंबर के उन अभियानों को कहते हैं जिन मुह |
| 5 | 115 | wikipedia 5 | wikipedia/751000 | यहाँ की आधिकारिक स्तर की भाषाएँ बांग्ला और अंग्रेज़ी है। तथा बांग्लादेश के किसी भी अन्य क् |
| 5 | 114 | wikipedia 5 | wikipedia/750724 | यहाँ की आधिकारिक स्तर की भाषाएँ बांग्ला और अंग्रेज़ी है। तथा बांग्लादेश के किसी भी अन्य क् |
| 2 | 130 | wikipedia 2 | wikipedia/749639 | यहाँ की आधिकारिक स्तर की भाषाएँ बांग्ला और अंग्रेज़ी है। तथा बांग्लादेश के किसी भी अन्य क् |
| 3 | 56 | wikipedia 3 | wikipedia/1428476 | इस्लामी शब्दावली में अरबी शब्द ग़ज़वा इस्लाम के पैग़ंबर के उन अभियानों को कहते हैं जिन मुह |
| 2 | 59 | wikipedia 2 | wikipedia/1355445 | निम्नलिखित सूची सभी भारतीय राज्यों और केंद्र शासित प्रदेशों के लिए मौजूदा कीमतों पर करोड़ो |
| 2 | 59 | wikipedia 2 | wikipedia/1546250 | इस स्टेशन को 2016 की शुरुआत में डीएमआरसी ने रेड लाइन के विस्तार के तहत प्रस्तावित किया था। |
| 2 | 58 | wikipedia 2 | wikipedia/11483 | मैं जीवन भर ब्रह्मचारी रहूँगा। ऋषियों की तरह मेरी भेष-भूषा होगी। किसी से द्वेष नहीं करूँगा |
| 2 | 58 | wikipedia 2 | wikipedia/1326525 | जनवरी 2018 में, उन्हें 2018 आईसीसी विश्व क्रिकेट लीग डिवीजन टू टूर्नामेंट के लिए केन्या की |
| 2 | 56 | wikipedia 2 | wikipedia/1427408 | इस्लामी शब्दावली में अरबी शब्द ग़ज़वा इस्लाम के पैग़ंबर के उन अभियानों को कहते हैं जिन मुह |
| 2 | 54 | wikipedia 2 | wikipedia/15169 | जैसलमेर दुर्ग, नगर व आस-पास के क्षेत्र मं स्थित ऊँचे शिखरों, भव्य गुंबदों वाले जैन मंदिरों |
| 2 | 52 | wikipedia 2 | wikipedia/500943 | हवाई पट्टी ने ऑपरेशन टोर्च के दौरान एक अहम भूमिका निभाई। द्वितीय विश्व युद्ध के दौरान हुए  |
| 2 | 49 | wikipedia 2 | wikipedia/189349 | 6. इस युग के प्रारंभ में ईसाई सहित्य का अपूर्व विकास हुआ। यूनानी भाषा के लेखकों में अथानास |

## Samples read by eye (h)

15 documents per source, chosen with a fixed seed, as head / middle / tail excerpts: `validation/samples_<source>.txt`.

- wikipedia: 14823, 183868, 219961, 228371, 441406, 470624, 544094, 684970, 708407, 779678, 960891, 1058051, 1167476, 1310048, 1616394
- wikisource: ws_00019, ws_00080, ws_00089, ws_00094, ws_00110, ws_00128, ws_00131, ws_00141, ws_00172, ws_00193, ws_00204, ws_00259, ws_00336, ws_00427, ws_00439
- pmindia: pm_1e2968abe18a8ca2, pm_6b46d083d3ee32ed, pm_8a765d8a4f0e8541, pm_9ed94138593f7c41, pm_011edbee30a36cc1, pm_43d4897436bf9029, pm_88bd7fb21a076a2b, pm_95b874dd2dec3905, pm_483c66d9acd269ae, pm_5209b03b0bd6b2d7, pm_24663ebca040a53e, pm_363596cd76cca059, pm_86901869691ac7be, pm_bf5f76dd94f667d5, pm_fa6e808b2aca1dcc
- hindisamay: hs_32, hs_384, hs_446, hs_450, hs_474, hs_590, hs_911, hs_926, hs_930, hs_1196, hs_2819, hs_3104, hs_3805, hs_4647, hs_6310

