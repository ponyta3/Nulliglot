# legali.ge court judgments (the `legali` source of the crawl `mewmeters/georgian-web-raw`)

Checked on 4 December 2026, on the laptop. Scripts: `scripts/download_legal.py` (entry
`legali`), `scripts/legali_analysis.py`. Figures: `survey/legali/summary.tsv`,
`survey/legali/by_court_year.tsv`; one line per document in `data/interim/legali/docs.tsv`
(outside git, because it quotes names found in the texts). The analysis was run twice with
identical output. No language model and no language-identification model was used: only
regular expressions, page addresses and `textutil`.

## Verdict: DOES NOT PASS as a source. Nothing was cleaned for the corpus.

Reasons, in order of weight:

1. **legali.ge is a private republisher, and its terms forbid exactly this use.** The site is
   run by an individual entrepreneur. Its terms of use (section 8) forbid automated collection
   and "full or partial reproduction of the site's database for commercial or non-commercial
   purposes". The crawl we were shown was made three months after those terms were dated.
2. **Database right.** Article 54 of the copyright law protects a database maker against
   extraction of the whole or a substantial part even when the contents themselves are not
   protected (Article 54(5)). The crawl holds 105,072 of the 126,687 judgments the site listed
   on 4 December 2026 (83%).
3. **Nothing in it is legali's own text; everything is available from the courts.** The text
   column is the court's text, word for word. 38,927 documents (103.9 million words) are the
   same documents as the `ecd-court` source of the same crawl; 3,058 are the Constitutional
   Court acts of the `const-court` source; 63,087 (101.7 million words) are Supreme Court
   decisions copied from supremecourt.ge, where each one can be fetched directly.
4. **The filtered version is an altered copy.** It deletes 6.2% of the words inside the
   documents it keeps (recurring lines such as the bench, the section headings and the closing
   formula) and drops 36,190 documents.

So legali is a pointer only. What it points to that is new for us: **the Supreme Court's own
site, 63,087 decisions and 101.7 million Georgian words in this crawl** (section 7).

## 1. What legali.ge is

Fetched on 4 December 2026 with a generic User-Agent, a few seconds apart: `robots.txt`, the
home page, `/terms/`, `/court/` and one judgment page (`/court/4-9049444/`). Nothing was
refused.

- The site calls itself "საქართველოს კანონმდებლობის კოპილოტი" (a copilot for Georgian
  legislation): laws from Matsne, court practice, tax practice, an AI assistant, document
  drafting, contract review, and a connector for AI assistants.
- Operator, from the terms: "სერვისს ოპერირებს ინდივიდუალური მეწარმე ANDREI VERBITSKII
  (საიდენტიფიკაციო ნომერი 305573448), საქართველო, თბილისი" (the service is operated by an
  individual entrepreneur, Tbilisi). It is not a court and not a state body.
- Where the texts come from: the footer says "მონაცემები: matsne.gov.ge · info.court.ge ·
  supremecourt.ge · infohub.rs.ge · parliament.ge" (data from those sites). A Supreme Court
  judgment page carries a link "supremecourt.ge" and a "PDF" button that goes to
  `https://supremecourt.ge/ka/download/49444/2`, the court's own file. So legali copied the
  texts from the official sites; it did not digitise anything itself.
- Size on the site on 4 December 2026 (`/court/`): 126,687 judgments "with text, with
  automatic links to normative acts": Supreme Court 87,615, first instance 25,221, second
  instance 11,892, third instance 1,959; civil 47,865, criminal 42,350, administrative 36,472.
- Paid or free: the judgment pages open without an account. The terms (section 9) say the site
  "may offer paid services (AI assistant, extended search, document generation and others)".
  It is not a subscription database for reading the texts.

### Terms of use (https://legali.ge/terms/, "ბოლო განახლება: 2026 წლის 12 ივლისი")

Section 7, intellectual property:

> საიტის სამართლებრივი ტექსტები საჯარო სახელმწიფო დოკუმენტებია. საიტის დიზაინი, კოდი,
> სტრუქტურა და შემუშავებული მასალები legali.ge-ის ინტელექტუალური საკუთრებაა.

(The legal texts of the site are public state documents. The design, code, structure and
materials developed are the intellectual property of legali.ge.)

Section 8, ban on automated collection:

> საიტის მონაცემთა ავტომატური შეგროვება, პარსინგი ან სქრეიპინგი აკრძალულია. კერძოდ,
> აკრძალულია: საიტის კონტენტის (სამართლებრივი ტექსტების, მეტამონაცემების, AI-პასუხების)
> ავტომატური ან სისტემატური გადმოწერა ბოტების, სქრეიპერების, კროულერების ან სხვა
> ავტომატიზებული საშუალებებით; საიტის მონაცემთა ბაზის სრული ან ნაწილობრივი რეპროდუქცია
> კომერციული თუ არაკომერციული მიზნით; საიტის API-ების, შიდა სტრუქტურების ან მონაცემთა
> ფაილების არაავტორიზებული წვდომა; ავტომატიზებული მოთხოვნებით საიტის ნორმალური
> ფუნქციონირების შეფერხება. დაშვებულია მხოლოდ საძიებო სისტემების კროულერების წვდომა
> robots.txt-ში მითითებული წესების დაცვით. ამ პუნქტის დარღვევისას legali.ge იტოვებს უფლებას
> დაბლოკოს შესაბამისი IP მისამართები და მოითხოვოს ზიანის ანაზღაურება საქართველოს მოქმედი
> კანონმდებლობის შესაბამისად.

(Automated collection, parsing or scraping of the site's data is forbidden. In particular:
automated or systematic downloading of the content (legal texts, metadata, AI answers) by
bots, scrapers, crawlers or other automated means; full or partial reproduction of the site's
database for commercial or non-commercial purposes; unauthorised access to the site's APIs,
internal structures or data files; hindering the site by automated requests. Only search-engine
crawlers are allowed, under the rules of robots.txt. On a breach legali.ge may block the IP
addresses and claim damages under Georgian law.)

`robots.txt` allows every crawler everywhere except `/auth/` and the document-drafting
pages, and names search and AI crawlers one by one; its comment says "Search and answer
engines are a distribution channel for a public legal corpus, not a threat to it: being quoted
with attribution is the point." This is more open than the terms, but it is an instruction to
crawlers, not a licence, and the terms limit it to search-engine crawlers.

The crawl was made on 11 October 2026 (column `crawled_at`), after the terms of 12 July 2026.
Whether section 8 was already in the terms that day was not checked (earlier versions are
available only on request by e-mail).

## 2. What is in the data

Files: `data/raw/legal/legali/raw/` (6 files, 787 MB) and `.../filtered/` (6 files, 439 MB);
sha256 of each file equals the one Hugging Face lists (`data/raw/legal/manifest.tsv`). Words
are Georgian words (runs of Georgian letters), so the totals differ a little from the dataset
card (the card says 119.5 million for the filtered version; counted here: 116.3 million).

| Group in legali's address | What it is | Documents, raw | Georgian words, raw | Kept by the filtered version | Words, filtered |
|---|---|---|---|---|---|
| `court/1-…` | first instance (city and district courts), text as on ecd.court.ge | 25,221 | 63,180,722 | 6,819 | 16,015,819 |
| `court/2-…` | courts of appeal (Tbilisi, Kutaisi), as on ecd.court.ge | 11,785 | 36,983,167 | 4,421 | 13,858,879 |
| `court/3-…` | Supreme Court decisions as on ecd.court.ge | 1,921 | 3,781,262 | 65 | 134,928 |
| `court/4-…` | Supreme Court decisions as on supremecourt.ge | 63,087 | 101,707,088 | 57,072 | 85,171,052 |
| `practice/constcourt-…` | Constitutional Court acts | 3,058 | 9,983,153 | 505 | 1,092,374 |
| All | | 105,072 | 215,635,392 | 68,882 | 116,273,052 |

Courts (read from the head of each text by rule; `by_court_year.tsv` has every court and
year):

| Court | Documents | Georgian words |
|---|---|---|
| Supreme Court, civil chamber (group 4) | 29,754 | 51,174,766 |
| Supreme Court, administrative chamber (group 4) | 23,972 | 39,293,844 |
| Supreme Court, criminal chamber (group 4) | 9,360 | 11,237,742 |
| Supreme Court, via ecd.court.ge (group 3) | 1,921 | 3,781,262 |
| Tbilisi Court of Appeal | 8,369 | 27,505,535 |
| Kutaisi Court of Appeal | 3,236 | 8,794,296 |
| Tbilisi City Court | 9,664 | 26,680,040 |
| Batumi City Court | 2,142 | 5,400,853 |
| Kutaisi City Court | 1,986 | 4,788,508 |
| Rustavi City Court | 1,585 | 4,065,826 |
| 20 other city and district courts (Gori 1,000; Akhaltsikhe 784; Zugdidi 650; Bolnisi 583; Zestaponi 507 …) | 8,137 | 17,579,454 |
| court not found in the first 1,500 characters, or its name damaged by the masking | 1,865 | 5,238,734 |
| Constitutional Court | 3,058 | 9,983,153 |

Years (date in the head of the text):

- Groups 1 to 3 (ecd.court.ge): 37,254 of 38,927 documents are from 2018, 2019 or 2020;
  1,898 documents of all groups have no date found (818 of them Constitutional Court).
- Group 4 (Supreme Court): every year from 2000 to 2026. Documents per year: 2000: 371;
  2001: 725; 2002: 1,129; 2003: 1,657; 2004: 733; 2005: 816; 2006: 671; 2007: 2,274;
  2008: 1,994; 2009: 2,816; 2010: 3,001; 2011: 3,888; 2012: 2,858; 2013: 1,828; 2014: 1,972;
  2015: 2,942; 2016: 2,612; 2017: 2,817; 2018: 3,014; 2019: 2,896; 2020: 2,546; 2021: 3,963;
  2022: 4,323; 2023: 3,917; 2024: 3,924; 2025: 3,091; 2026: 306 (and 3 from 1999).
- Constitutional Court: 1991 to 2026 where a date was found. The scattered years before 1991
  in `by_court_year.tsv` are dates quoted in a text, not decision dates.

## 3. What legali added, and what is the court's text

On a judgment page legali adds: a page title of its own making ("outcome — case number"), a
box of metadata (case number, court, instance, category, type of dispute, date), a list
"გამოყენებული ნორმები" (norms used: the codes and articles cited, found automatically), links
from citations in the text to the laws, a bookmark button and the link back to the court's
file. On the one judgment page read there was no headnote, no summary, no keywords written
by an editor and no commentary. The Constitutional Court pages (`/practice/`) were not opened.

In the crawl:

- The `text` column holds only the body of the judgment. None of the page boxes is in it.
- The `title` column is legali's own wording: 437,606 Georgian words in all, 0.2% of the
  words. It is separable with certainty (it is a separate column).
- Compared word by word with the court's own pages for two Supreme Court decisions
  (`supremecourt.ge/ka/fullcase/19494/0` and `/46815/1`): all 2,611 and all 836 words of the
  crawl text are in the official page in the same order; the only extra words on the official
  page are the site's header and footer. For a third decision the legali page and the court's
  .docx file have the same words.
- Groups 1 to 3: 38,915 documents have exactly the same Georgian letters as a document of the
  `ecd-court` source (section 4).

So the share of legali's own text inside the documents is zero as far as measured; its
additions are the title, the metadata and the arrangement, i.e. the database, not the text.
One thing legali's metadata does that the court did not: in 1,725 documents of groups 1 and 2
the case number is masked in the court's text but printed in full in legali's title.

## 4. Overlap with the `ecd-court` and `const-court` sources of the same crawl

Method: exact = same string of Georgian letters; otherwise 1 in 32 of the 8-word sequences of
each text is compared; near = at least 80% of the smaller set is in the other; partial = 30 to
80%. All 105,072 documents were compared with all 38,972 `ecd-court` and 3,100 `const-court`
documents (those files were read, not changed).

| legali group | Exact | Near | Partial | No match |
|---|---|---|---|---|
| 1, first instance (25,221) | 25,215 | 4 | 2 | 0 |
| 2, appeal (11,785) | 11,779 | 4 | 2 | 0 |
| 3, Supreme Court via ecd (1,921) | 1,921 | 0 | 0 | 0 |
| 4, Supreme Court (63,087) | 37 | 1,113 | 10,102 | 51,835 |
| Constitutional Court (3,058) | 0 | 3,042 | 2 | 14 |

- Groups 1 to 3 are the `ecd-court` source: 38,915 of its 38,972 documents are in legali
  letter for letter, 13 more nearly. legali adds nothing to it.
- The Constitutional Court group is the `const-court` source (3,043 of 3,100 found).
- Group 4 is not in `ecd-court`. The 1,150 exact and near matches are the Supreme Court
  decisions that ecd.court.ge also carries (group 3; 1,125 of its 1,921 documents are also in
  group 4, with a different masking). The 10,102 partial matches are mostly rulings on
  admissibility (7,146 of them), which share long formula passages or quote the appealed
  decision; median overlap 37.5%. They were not read one by one.
- Inside legali, 297 documents repeat an earlier one exactly.

Courts in legali that are not in `ecd-court`: only the Supreme Court as published on its own
site (63,087 documents, 101.7 million words; 2000 to 2026, against 2018 to 2020 for
ecd.court.ge).

## 5. Database right: what the law says

Law of Georgia on Copyright and Related Rights, official English translation, consolidated
version, read on 4 December 2026 at https://matsne.gov.ge/en/document/view/16198.

Article 8(1): "Copyright shall not be applicable to the following works: a) official documents
(laws, court decisions, other administrative and normative texts), as well as their official
translations; …"

Article 54:

> 1. A database (which is not a work) producer, who confirms that he/she carried out a
> substantial investment in purchasing, obtaining, specifying or presenting the contents of a
> database from the qualitative and quantitative point of view, shall enjoy an exclusive right
> to prevent an extraction and/or re-use of its total content or of its significant part,
> which has been evaluated qualitatively and/or quantitatively.
>
> 2. For the purposes of this chapter, an extraction shall mean a permanent or temporary
> transfer of all the contents of a database or its important part to another material carrier
> in any way or in any form, while re-use shall mean a public distribution of the above
> carrier or its copies by rent or another form transfer of ownership, or communication to the
> public of the whole contents of a database or of its significant part. …
>
> 3. Repeated or systematic extraction and/or re-use of insignificant parts from a database
> content shall be inadmissible, if such action conflicts with its normal exploitation and
> unreasonably prejudices the legitimate interests of the database producer.
>
> 5. The rights specified in paragraph 1 of this article shall be valid regardless of whether
> works, subject matters of related rights and other data, included in the data base, are
> protected, irrespective of their content. …

Article 56: "A legitimate database user shall, without the permission of its producer, be
entitled to: a) extract a significant part of a non-electronic database contents for personal
use; b) extract a significant part of a database contents for illustrating study and research
materials, aknowledging the source, and in a size determined by a specified non-commercial
purpose; c) extract and re-use a significant part of the contents of a database for the
purposes of protecting public safety and administrative or court proceedings."

Article 57(5): "A database producer's right provided in Article 54 of this Law shall be valid
for 15 years from the making of the database. If, within this term the database was made
lawfully available to the public by way of lawful publication or communication to the public,
15 years shall be counted from the first occurrence of such a fact."

Article 58(1): "Infringement of copyright, related rights and the rights of a database
producer under this Law shall lead to civil, administrative and criminal liability."

Assessment (not legal advice; nobody on the project is a lawyer):

- Clear: the judgments are not protected by copyright (Article 8). Clear: that does not
  remove a database right over a collection of them (Article 54(5)). Clear: 105,072 of
  126,687 documents is a "significant part" by any quantitative reading, and downloading
  them to disk is an "extraction" as Article 54(2) defines it. Clear: the 15 years have not
  run (the site's terms are from 2026). Clear: the terms forbid it by contract as well.
- Not clear: whether legali qualifies as a producer at all. The right needs a "substantial
  investment in purchasing, obtaining, specifying or presenting the contents". legali
  obtained the texts by copying the courts' sites and added automatic links and
  classification; whether that is a substantial investment is a question for a court. The
  courts' own databases (ecd.court.ge, supremecourt.ge) could raise the same question; there
  the answer usually given for state publication of official documents is that Article 8
  texts are meant to be reused, but this law does not say so in words.
- Not clear: whether the research exception of Article 56(b) would cover training and
  releasing a model. Its wording ("illustrating study and research materials … in a size
  determined by a specified non-commercial purpose") is narrow, and our model is to be
  released without a non-commercial limit.
- Under our own rule the question does not need an answer: a licence or packaging by a third
  party does not count, a crawl collection is not a licence source, and every text here is
  available from the court that issued it. The texts are taken from the courts or not at all.

## 6. Quality and personal data (measured on the raw crawl text)

How the text was made: legali shows the court's HTML or .docx text; the crawl kept the text of
the body, one line per paragraph. Line breaks inside a paragraph were not checked beyond the
three documents compared.

| Measure | Group 1 | Group 2 | Group 3 | Group 4, Supreme Court | Const. Court |
|---|---|---|---|---|---|
| Dash masks (ა---, დ---–-–---–ი) per 1,000 words | 47.5 | 49.0 | 34.9 | 0.3 | 0.0 |
| Initial masks (ფ. პ-ი, ნ.ტ–ის, ი.ბ.) per 1,000 words | 1.9 | 1.2 | 0.8 | 16.8 | 0.4 |
| Dot masks (… in place of an address or date) per 1,000 words | 0.1 | 0.1 | 0.1 | 4.3 | 0.6 |
| Documents with no mask of any kind | 71 | 12 | 7 | 547 | 1,144 |
| Documents with an 11-digit number after a personal-number label (პ/ნ, პირადი ნომერი) | 709 | 104 | 16 | 77 | 18 |
| Documents with any 11-digit number | 723 | 110 | 19 | 594 | 26 |
| Documents with a mobile number after a telephone label | 30 | 12 | 1 | 20 | 1 |
| Documents with a home-address pattern (lives at … street … number) | 417 | 242 | 0 | 40 | 1 |
| Documents with a party or witness named in full (first name and a surname in -შვილი or -ძე after a party word) | 540 | 148 | 20 | 155 | 528 |
| Documents with letter-spaced headings (გ ა ნ ჩ ი ნ ე ბ ა) | 22,102 | 11,153 | 1,921 | 62,558 | 1,287 |
| Documents with ¹ in place of № (left by an old font) | 41 | 25 | 2 | 16,597 | 43 |
| Documents with over 10% of words in another script | 6 | 1 | 3 | 57 | 24 |

- Anonymisation is the court's, not legali's. ecd.court.ge replaces letters by dashes (one
  mask every 20 words; it also eats parts of court names and case numbers). The Supreme Court
  uses initials ("ფ. პ-ი") and dots, which reads much better.
- The masking leaks. Read in context: personal numbers left next to a masked name ("ნ. ფ-ის
  (პ/ნ 59001069040)"), a full payer name with personal number in the order on court fees,
  telephone numbers quoted in the reasoning, a convicted person's flat address (2008), and
  witnesses named in full ("მოწმე ლეილა ს…"). The counts above are rule counts; the name rule
  covers two surname endings only, so it is a floor. The 11-digit count without a label
  includes payment-order and parcel numbers. In the Constitutional Court group the named
  persons are the claimants the court itself names in the case title; that is not a leak.
- The old-font sign ¹ for № is in the official Supreme Court text as well (seen on the
  court's page), in 26% of group 4, mostly decisions up to 2012.
- The filtered version deletes 6.98% of the words inside the Supreme Court documents it
  keeps; the deleted lines seen in two documents were the place, the chamber, the bench, the
  section headings, the closing formula and the judges' signatures.

## 7. What legali points to: the official publications

All three official sites answered on 4 December 2026 (generic User-Agent, a few pages each).

| Court | Official publication | Answers | What it offers | Covered by |
|---|---|---|---|---|
| City and district courts, courts of appeal, some Supreme Court decisions (legali groups 1 to 3) | https://ecd.court.ge/ (also reached as info.court.ge), section "გადაწყვეტილებები": decisions "in which the personal and identifying data of the parties are hidden" | yes; no `robots.txt` (404) | count not shown on the page read; the crawl's `ecd-court` source holds 38,972, and legali's 38,927 are the same documents | the agent handling `ecd-court` |
| Constitutional Court | https://www.constcourt.ge/ka/judicial-acts | yes; `robots.txt` disallows nothing | the list page shows 10 acts a page and 313 pages (about 3,130 items, including claims and opinions) | the agent handling `const-court` |
| Supreme Court (legali group 4) | https://www.supremecourt.ge/ka/cases (search form); one decision is at `https://www.supremecourt.ge/ka/fullcase/<number>/<chamber>` (HTML) and `/ka/download/<number>/<chamber>` (.docx); chamber 0 = administrative, 1 = civil, 2 = criminal | yes: three decision pages and one .docx fetched, text identical to the crawl | no total shown; legali lists 87,615 Supreme Court decisions, the crawl holds 63,087 with numbers 3,698 to 76,108 | nobody yet |

Notes on the Supreme Court site, which is the only new material:

- `robots.txt` reads: "User-agent: * / Disallow: /api/ / Disallow: /manager / Disallow:
  /!admin/login / Disallow: /ka/getCases*". The search-result list (`/ka/getCases`) is closed
  to robots and was not fetched; the decision pages (`/ka/fullcase/`) are not disallowed.
- Without the list, the decision numbers have to come from somewhere. Two ways: use the
  numbers in legali's addresses (`court/4-90<number>`, with the chamber from the text) as a
  list of pointers, taking no text from legali; or try every number from 1 to about 77,000.
  A number asked with the wrong chamber returns HTTP 500 (seen twice), so blind trying
  triples the requests and produces server errors. This is a decision for the user.
- The site says it runs in test mode ("საიტი მუშაობს სატესტო რეჟიმში") and links to
  `old.supremecourt.ge`. No terms of use were found on the pages read; the basis would be
  Article 8(1)(a) alone.
- At one request every 5 seconds, 63,000 to 88,000 pages take 4 to 5 days.
- The text there has the same properties as measured above for group 4: initials for names,
  48% rulings that find an appeal inadmissible (30,346 documents, 52.1 million words, by
  legali's outcome labels), formula lines, the ¹ sign
  in older decisions, and the personal-data leaks listed in section 6, which a cleaner would
  have to handle.

## 8. What is left out by this verdict

Not used from legali: 105,072 documents, 215,635,392 Georgian words (raw crawl); in the
filtered version 68,882 documents, 116,273,052 words. Of the raw total, 103.9 million words
are the same documents as `ecd-court` and 10.0 million the same as `const-court`, so they are
not lost if those sources pass. The part with no other copy in the crawl is the Supreme
Court: 63,087 documents, 101,707,088 words (civil 51.2 million, administrative 39.3 million,
criminal 11.2 million), available from supremecourt.ge.

## 9. Not verified

- Whether section 8 of legali's terms existed on the day of the crawl.
- legali's Constitutional Court pages and any page type other than one judgment page were not
  opened; "no summaries or commentary" rests on one page and on the data.
- The identity of crawl text and official text was checked on three Supreme Court decisions,
  not on a sample of all years.
- The total number of decisions on supremecourt.ge, and whether every decision in legali is
  still served there.
- The personal-data counts are rule counts read in context for about 40 hits, not a review.
- Nobody on the project reads Georgian; role words and formulas were matched by rule.
