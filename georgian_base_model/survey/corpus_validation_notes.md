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
