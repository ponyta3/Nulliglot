# Georgian Wikimedia projects

Survey of 4 December 2026, dumps of 1 December 2026. Nothing is downloaded for the corpus yet.
"Measured" figures come from the site APIs or from the dump files; the rest are estimates.

## Sizes

| Project | Pages | Georgian words | Dump file (`pages-articles.xml.bz2`) | To leave out | Words expected to pass (estimate) |
|---|---|---|---|---|---|
| Wikipedia | 202,490 articles (measured) | about 36.7 million of prose (estimate from 300 random articles, give or take 15 to 20%) | 246 MB | pages made with the translation tool, one-line template stubs, 5,773 disambiguation pages, 2,212 year pages, lists and tables | 31 to 34 million |
| Wikisource | 7,334 pages (measured) | 4.30 million (measured) | 13.6 MB | old chronicles and charters, translations, modern scholarship, authors still in copyright | 1.3 to 1.5 million; up to 2.8 million if archaic texts are allowed |
| Wikibooks | 641 pages (measured) | 288,000 (measured) | 1.4 MB | 175 pages under 50 words; manuals of unknown origin | 0.15 to 0.25 million |
| Wikiquote | 1,342 pages (measured) | 136,000 (measured) | 1.8 MB | translated quotes, Bible text, 989 pages under 50 words | 20,000 to 30,000 |
| Wikinews | does not exist | | | | 0 |
| Wiktionary | 26,711 entries | dictionary entries, not prose | 5.4 MB | all | 0 |

All projects are under CC BY-SA 4.0 (measured).

## Wikipedia

- Translation tool (measured): the `contenttranslation` tag is on 6,208 pages. Published
  translations: 3,726 from English, 981 from Russian, 75 from Turkish, French and German. The
  recorded machine-text share has a median of 0.73 (English) and 0.76 (Russian). Every page
  with the tag is to be left out. That is about 3% of articles; the share of words is not
  measured (guess: 5 to 8%). Machine translation pasted in by hand cannot be found this way.
- One-line template stubs: about 23% of articles and about 3% of words in the sample of 300
  (villages, species, craters, metro stations, municipalities). Of 12 such stubs checked, 11
  were created by human accounts and 1 by a bot, so a "created by a bot" filter misses them;
  they have to be removed by length or pattern. Articles created by bots were not counted.
- Length (sample of 300): median 65.5 Georgian words, mean 181. Articles under 50 words are
  40.7% of articles and 5.9% of words; articles of 80 words or more are 46% of articles and
  90% of words.
- Large series (measured from the category table): ants 3,678; gastropods 1,772; Lasioglossum
  1,726; lunar craters 1,626; Camponotus 1,435; years 2,212; biology stubs 3,032.
- Not checked: how much text is copied from the Georgian Soviet Encyclopedia.
- By words, the machine or template share is about 8 to 11% (estimate). Tamil had about a
  third, Telugu about 40%.

## Wikisource

- The proofreading tool is not in use (2 Page pages and 2 Index pages in the dump). All text is
  typed or pasted into the main pages; whether it was checked against print is not known.
- The old texts are in the modern alphabet but in old language (4 characters of the older
  alphabets in the whole dump).
- Content, by category (pages and words measured, the grouping is ours):

| Group | Pages | Words | Note |
|---|---|---|---|
| Fiction, drama, essays | 530 | 1.18 million | Barnovi, Kazbegi, Aragvispireli, Kldiashvili, Vazha-Pshavela, Ninoshvili, Chavchavadze, Tsereteli |
| Poetry | 1,774 | 0.44 million | Granel, Galaktion Tabidze, Leonidze, Titsian Tabidze, Vazha-Pshavela, Tsereteli |
| Chronicles and old history writing | 193 | 1.08 million | Kartlis Tskhovreba in editions of 1955 to 2008 |
| Foreign sources about Georgia | 199 | 0.44 million | translations by 20th-century scholars |
| Charters and documents, 15th to 18th century | 1,221 | 0.35 million | old language |
| Modern scholarship | 1,305 | 0.24 million | licence doubtful |
| Translated literature | 9 | 62,000 | |
| Other | 2,103 | 0.50 million | includes Vakhushti (18th century, about 130,000) |

## Open points

- Old and Middle Georgian texts (about 1.5 million words): Georgian, but not the modern
  language. Not decided.
- Authors probably still in copyright in Georgia (the term is to be confirmed): Galaktion
  Tabidze (died 1959), Leonidze (1966), Demna Shengelaia (1980), Dumbadze (1984). The site
  licence does not clear these.
- Translations into Georgian by 20th-century translators (about 0.5 million words): translated
  text and probably still in copyright; left out.
