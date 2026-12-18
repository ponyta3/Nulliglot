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
