# Voice of America, Georgian service (amerikiskhma.com)

Checked and built on 4 December 2026, on the laptop. Scripts: `scripts/download_voa.py`,
`scripts/voa_origin.py`, `scripts/clean_voa.py`. No language model or language-identification
model was used anywhere: only bylines, credit lines, datelines, sections, web addresses and
the script test of `textutil.is_georgian`.

## 0. Update of 6 December 2026: text taken from the live site

The figures in sections 2 to 7 are from the first run, on the archive copy (MOT v1.11); its
tables are kept in `data/clean/voa_archive_run/`. The corpus now uses the text of the pages
on amerikiskhma.com.

- Fetch (`scripts/download_voa_site.py`, 4 to 6 Dec 2026, 1.5 s pause, robots.txt followed):
  39,513 addresses wanted, 39,508 pages saved, 3 answered 404, 2 not obtained. The site
  refused nothing. Record: `data/raw/voa/site/manifest.tsv`.
- New scripts and options: `scripts/voa_page.py` (page to text, byline, section, links);
  `voa_origin.py` third argument (page records; new rule "link to voa original");
  `clean_voa.py --pages`. Two runs gave identical output.
- Kept after cleaning (`data/clean/voa/SUMMARY.tsv`):

  | Group | Archive run | Site run |
  |---|---|---|
  | Original | 3,731 articles, 1,970,211 words | 4,129 articles, 2,635,990 words |
  | Translated (out) | 2,285, 514,927 | 2,500, 585,881 |
  | Cannot be told (out) | 28,951, 4,076,174 | 34,021, 5,190,006 |

- Why the original group grew: articles the archive held nearly empty are full on the site;
  the glued words of the June 2008 to May 2010 batch are an archive fault and are absent on
  the site (39 articles are still dropped for it, against 4,823); text lost inside
  paragraphs fell from 197,625 words to 8,793.
- In the corpus after duplicate removal: 4,126 articles, 2,632,055 words.
- By-eye check (interim, original group): 26 cleaned articles compared with their pages; no
  words in the cleaned text that are not on the page. The "cannot be told" group was not
  read again; it is out of the corpus.
- Still open: whether to drop the 17 articles that are original by dateline only.

## 1. Licence basis

Both live sites were reached on 4 December 2026; the Wayback Machine was not needed.

**VOA's terms** (https://www.voanews.com/p/5338.html, page title "Privacy Notice - Voice of
America (VOA News)", section "Copyright Statement", no date on the page):

> 1. All text, audio and video material produced exclusively by the Voice of America is in the
> public domain. Credit for any use of VOA material should be given to voanews.com, Voice of
> America, or VOA. However, voanews.com content may also contain text, video, audio, images,
> graphics, and other copyrighted material that is licensed for use in VOA programming only.
> This material is not in the public domain and may not be copied, redistributed, sold, or
> published without the express permission of the copyright owner.
>
> 2. Third Party Content: VOA has individual licenses from Agence France Presse (AFP), the
> Associated Press (AP) and Reuters to use their text, video, audio, photos and graphics on our
> website. All three agencies' material is copyrighted and the property of AFP, AP and Reuters
> respectively, and may not be copied, published or redistributed without the written
> permission of each agency. AFP, AP and Reuters text, video, audio photo, and/or graphic
> material shall not be published, broadcast, rewritten for broadcast or publication or
> redistributed directly or indirectly in any medium.

**The Georgian site** (https://www.amerikiskhma.com/):

- It does not repeat the public-domain sentence anywhere that was read (home page, about page
  https://www.amerikiskhma.com/p/3971.html). The copyright line in its footer is an empty
  element (`<p class="copyright"></p>`).
- Its footer has no "terms of use" link. The footer link "კონფიდენციალურობა" (privacy) goes to
  the VOA page quoted above, https://www.voanews.com/p/5338.html. That is the only connection
  between the Georgian site and the public-domain statement.
- The about page says that VOA is funded entirely by US taxpayers and is part of the US Agency
  for Global Media ("„ამერიკის ხმა“ მთლიანად შეერთებული შტატების გადამხდელების მიერ
  ფინანსდება და წარმოადგენს „შეერთებული შტატების გლობალური მედიის სააგენტოს“ ნაწილს"). It
  says nothing about copyright.

**What this amounts to.** The statement covers "material produced exclusively by the Voice of
America" and the Georgian service is part of VOA, so its own text falls under it. Three weak
points, stated plainly:

1. The statement names voanews.com; it is reached from the Georgian site only through the
   privacy link, and the Georgian site carries no statement of its own.
2. "Produced exclusively by VOA" excludes more than agency copy. An article that VOA wrote but
   that uses agency material ("some information for this report came from Reuters") is not
   clearly "exclusively" VOA's. Only 4 Georgian articles carry such a credit line; how many
   more used agency copy without saying so cannot be established (section 4).
3. The site carries RFE/RL articles (1,161 with an RFE/RL byline). RFE/RL is a separate
   corporation with its own copyright; these are left out.

The legal root of the statement (works of the US government are not protected by copyright in
the United States) was not researched here beyond VOA's own wording.

**MOT** (https://github.com/bltlab/mot, README): "The source material is in the public domain,
our collection is licensed using a creative commons license (CC BY 4.0), and all software used
to create the corpus is released under the MIT License." The README does not say that agency
or RFE/RL articles were removed, and the code does not remove them (`extraction/extracttext.py`
drops only a few boilerplate lines such as "Avec Reuters"; `extraction/release.sh` drops whole
content types: polls, quizzes, index pages). So MOT's "public domain" is a statement about VOA
as a whole, not a per-article check. MOT's CC BY 4.0 covers its own collection work and adds
nothing to the basis for the text.

How MOT took the text (read in `extraction/extracttext.py`): pages listed in the site's
sitemaps were fetched; from each page the teaser (`div.intro`) and the `<p>` elements of the
article body were read, **keeping only the plain text directly inside a paragraph**. Text
inside a link, bold or italic element is not kept, text of a paragraph is split at line breaks
and the pieces are joined with nothing between them, and a body that mixes `<p>` with bare text
loses the bare text. Sentence splitting and tokens are added by MOT (not used here). The fields
`cld3_detected_languages` and `predicted_language` come from Google's CLD3 language model; they
are not read by our scripts. The consequences are measured in section 5.

**Status of the Georgian service.** It stopped publishing on 15 March 2025 and the site is
frozen but online:

- the site's feed (https://www.amerikiskhma.com/api/) has its newest item dated Sat, 15 Mar
  2025; the newest article is https://www.amerikiskhma.com/a/view-from-washington-march-15-2025/8011166.html;
- the site's news sitemap is empty, and no article number above 8011166 is in its sitemaps
  (59,089 addresses read);
- the MOT release note for v1.11 (8 May 2025): "Scrapes through 3.16.25 when VOA paused
  publication." v1.11 is the newest release.

The English site voanews.com lists pages changed in late November 2026 in its sitemap; whether
the English service publishes regularly again was not looked into. Nothing after March 2025
exists in Georgian.

## 2. The archive

`kat_amerikiskhma.tgz`, MOT release v1.11, 91,251,910 bytes (matches GitHub's release listing;
MOT publishes no checksum; our SHA-256 is in `data/raw/voa/kat_amerikiskhma_v1.11.sha256`).
57,029 JSON documents. Fields: `filename`, `url`, `url_origin` (the sitemap), `content_type`,
`site_language`, `time_published`, `time_modified`, `time_retrieved`, `title`, `authors`,
`paragraphs`, `n_paragraphs`, `n_chars`, `cld3_detected_languages`, `predicted_language`,
`sentences`, `tokens`, `n_tokens`, `n_sentences`, `keywords`, `section`.

| Content type | Documents | Georgian words |
|---|---|---|
| article | 43,087 | 7,790,703 |
| video (description of a recording) | 7,751 | 218,127 |
| audio (description of a recording) | 5,902 | 131,234 |
| photo (gallery caption) | 289 | 7,204 |

Articles by year. `time_published` is wrong for older articles: everything written before May
2010 was moved to the present site in 2010 and carries the date of the move (11,116 articles
dated 2010). The true date is in the address (`/a/a-54-2008-08-13-voa1-...`) and is used below
and in all our tables; it goes back to 2002.

| Year | Articles in the archive | Georgian words | Kept: (a) original | words | (b) translated | words | (c) cannot be told | words | Kept, all | words |
|---|---|---|---|---|---|---|---|---|---|---|
| 2002 | 2 | 76 | 0 | 0 | 0 | 0 | 1 | 50 | 1 | 50 |
| 2003 | 1 | 57 | 0 | 0 | 0 | 0 | 1 | 57 | 1 | 57 |
| 2004 | 190 | 13,765 | 0 | 0 | 5 | 696 | 122 | 9,506 | 127 | 10,202 |
| 2005 | 218 | 16,320 | 1 | 72 | 8 | 1,015 | 153 | 11,460 | 162 | 12,547 |
| 2006 | 1,240 | 153,081 | 11 | 3,341 | 2 | 244 | 1,027 | 121,829 | 1,040 | 125,414 |
| 2007 | 1,190 | 163,555 | 2 | 692 | 1 | 329 | 1,050 | 137,938 | 1,053 | 138,959 |
| 2008 | 1,395 | 163,735 | 0 | 0 | 0 | 0 | 455 | 61,935 | 455 | 61,935 |
| 2009 | 2,681 | 283,139 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2010 | 4,199 | 685,919 | 167 | 57,222 | 98 | 41,344 | 2,492 | 359,987 | 2,757 | 458,553 |
| 2011 | 4,282 | 655,428 | 168 | 51,103 | 135 | 43,329 | 3,796 | 496,406 | 4,099 | 590,838 |
| 2012 | 4,848 | 615,250 | 177 | 51,282 | 83 | 19,554 | 4,280 | 483,474 | 4,540 | 554,310 |
| 2013 | 3,944 | 458,415 | 172 | 59,216 | 119 | 32,402 | 3,032 | 323,189 | 3,323 | 414,807 |
| 2014 | 1,081 | 170,900 | 98 | 32,392 | 13 | 3,230 | 851 | 123,608 | 962 | 159,230 |
| 2015 | 917 | 179,865 | 169 | 72,707 | 3 | 270 | 703 | 101,264 | 875 | 174,241 |
| 2016 | 1,917 | 318,761 | 334 | 135,082 | 2 | 1,463 | 1,544 | 174,422 | 1,880 | 310,967 |
| 2017 | 2,148 | 442,189 | 367 | 195,457 | 91 | 12,671 | 1,671 | 222,350 | 2,129 | 430,478 |
| 2018 | 2,069 | 469,689 | 372 | 201,015 | 147 | 25,580 | 1,543 | 231,691 | 2,062 | 458,286 |
| 2019 | 1,944 | 453,901 | 367 | 185,447 | 207 | 36,067 | 1,353 | 222,333 | 1,927 | 443,847 |
| 2020 | 3,023 | 766,478 | 310 | 211,672 | 517 | 114,026 | 2,175 | 421,329 | 3,002 | 747,027 |
| 2021 | 1,935 | 503,559 | 238 | 155,865 | 317 | 61,682 | 1,329 | 269,812 | 1,884 | 487,359 |
| 2022 | 1,582 | 467,397 | 273 | 192,032 | 236 | 50,397 | 696 | 140,093 | 1,205 | 382,522 |
| 2023 | 985 | 337,549 | 209 | 156,242 | 123 | 25,688 | 303 | 67,756 | 635 | 249,686 |
| 2024 | 1,105 | 400,473 | 260 | 179,430 | 112 | 30,183 | 322 | 80,277 | 694 | 289,890 |
| 2025 | 191 | 70,361 | 37 | 29,667 | 66 | 14,729 | 52 | 15,033 | 155 | 59,429 |
| All | 43,087 | 7,789,862 | 3,732 | 1,969,936 | 2,285 | 514,899 | 28,951 | 4,075,799 | 34,968 | 6,560,634 |

No article of 2009 is kept and few of 2008 and 2010: they are in the damaged batch (section 5).
Archive words in this table are counted after removing zero-width characters (7,789,862 in all).

Audio and video documents exist from 2012 (audio 2014 to 2022, about 730 a year; video 136 to
1,138 a year); they hold one or two sentences each.

Author field of the articles: "ამერიკის ხმა" (Voice of America, no person) 38,063; a named
Georgian-service reporter about 3,900 (11 names; the largest are ზაზა წულაძე 1,191, ნინო
დალაქიშვილი 550, ია მეურმიშვილი 401); RFE/RL in three spellings 1,162; Agence France Presse
34; reporters of the English service or other VOA services 34. Sections: "ახალი ამბები" (news)
27,541 articles, "article" 3,815, "აშშ" (USA) 3,398, "მსოფლიო" (world) 2,724, "მთავარი" (main)
2,428, "საქართველო" (Georgia) 2,357, "გალილეო" 152, "ინტერვიუ" 138, 17 smaller ones.

Two helper lists of the English site were also fetched, as an index only (no English text is
kept): MOT's `eng_voanews.tgz` (916,062,539 bytes; read without unpacking into
`eng_voanews_index.tsv`, 286,595 documents, of which 29,861 articles, nearly all from 2017 on)
and the 47 sitemap files of voanews.com (920,398 addresses, 458,135 of them with a headline
slug, reaching back to 2012).

## 3. What was left out (agency material, stubs, duplicates)

Final numbers (`data/clean/voa/SUMMARY.tsv`; words of an excluded document are its words in the
archive):

| Exclusion | Documents | Georgian words |
|---|---|---|
| Audio descriptions | 5,902 | 131,234 |
| Video descriptions | 7,751 | 218,127 |
| Photo captions | 289 | 7,204 |
| RFE/RL byline in the author field ("წყარო: RFE/RL", "რადიო თავისუფლება", "წყარო: რადიო თავისუფლება") | 1,161 | 260,017 |
| RFE/RL credit line in the text ("სიუჟეტი მომზადებულია "რადიო თავისუფლების" მასალაზე დაყრდნობით") | 8 | 4,151 |
| RFE/RL: English twin has an RFE/RL byline | 5 | 846 |
| AFP byline in the author field ("წყარო: Agence France Presse") | 34 | 6,460 |
| Reuters credit line in the text ("მასალაში გამოყენებულია "როიტერის" ... პუბლიკაციები") | 4 | 1,626 |
| Reuters: English twin has a Reuters credit line | 1 | 139 |
| AP: English twin's address is marked "ap-" | 1 | 162 |
| Damaged batch, June 2008 to May 2010 (glued words, section 5) | 4,823 | 550,463 |
| Glued words (2 or more) in other articles moved in 2010 | 114 | 36,524 |
| Under 40 Georgian words after cleaning | 1,796 | 72,005 |
| Exact duplicate of another article | 93 | 10,692 |
| Near duplicate (80% of the shorter text's 8-word sequences are in the longer one) | 79 | 16,700 |

Every excluded document is listed with its reason in `survey/exclusions/voa_excluded.tsv`
(22,061 lines).

**Agency material: what the data shows.** There is no AP or Reuters byline in any author field,
and no dateline of the form "(Reuters) -" (searched in Georgian and Latin spellings). Agency names appear in three ways:

- as a byline or a credit line of the whole piece: the 53 agency and 1,174 RFE/RL documents
  above;
- as a quoted source in running text ("as Reuters reports"): 214 articles for Reuters, 63 for
  AP, 59 for RFE/RL, 13 for AFP. This is VOA's own text citing a source; these stay in, and the
  agencies are listed per article in column `agency_cited` of `clean_stats.tsv` (302 kept
  articles, 59,141 words) so that they can be taken out later;
- not at all, although the text may be a Georgian version of an agency story that the English
  site carried. voanews.com marks such stories in the address ("reu-", "ap-") and deletes most
  of them later, so they are mostly absent from the English lists. Several kept Georgian
  articles have an address that is word for word an agency headline (for example
  `koala-declared-endangered-as-disease-lost-habitat-take-toll`). These cannot be separated by
  rule; they sit in the bucket "cannot be told" under the hint "english headline slug"
  (section 4).

**Minimum length.** Words per article after cleaning (headline not counted) fall into two
groups: 1,043 articles with under 20 words (a headline and one teaser line: a video or audio
item filed as an article, or an article whose whole body MOT lost), few between 20 and 29
(200), then a steady rise: 30 to 39: 553, 40 to 49: 1,332, 50 to 59: 2,554, 60 to 79: 6,638
(the peak). Short news items of two or three sentences are a real and frequent form in
2006 to 2013. The limit is set at 40, above the tail of the stub group; articles of 30 to 39
words that were read were partly truncated ones. Below 40 lie 1,796 articles with 35,612 words
after cleaning (0.5% of the words).

**Inside kept articles** these Georgian words were removed: paragraphs with a hole left by lost
inline text 197,658; the teaser when the article repeats it word for word 43,833; paragraphs
that are not Georgian 22,312; a paragraph repeated in the same article 2,307; fragments under
3 words 2,102; datelines ("ვაშინგტონი —") 511; reporter sign-offs 397; "listen", "watch the
video", "end of quote", photo credit lines and the editorial label 355; lines found in 10 or
more articles 24. MOT's extraction had already left out embedded tweets, captions, "see also"
boxes and share prompts (they are not `<p>` text of the article body), so little boilerplate
was left to remove.

## 4. Translation: what can be established by rule

Every article has a bucket in `data/clean/voa_origin.tsv` and in
`data/clean/voa/clean_stats.tsv` (columns `bucket`, `rule`, `evidence`, `all_rules`). All three
buckets are written to `data/clean/voa/`; a later step picks buckets from the table.

Kept articles after cleaning:

| Bucket | Rule | Articles | Georgian words |
|---|---|---|---|
| **(a) original** | | **3,732** | **1,969,936** |
| | staff byline: the author field names a Georgian-service reporter | 3,616 | 1,932,794 |
| | text says the Georgian service made it or was spoken to ("ამერიკის ხმის ქართულმა რედაქციამ") | 54 | 19,471 |
| | reporter's sign-off line ("ელენე ბარათაშვილი, თბილისი") | 30 | 8,180 |
| | dateline from a town in Georgia ("თბილისი —") | 17 | 4,129 |
| | text credits a Georgian-service reporter as correspondent | 15 | 5,362 |
| **(b) translated or adapted** | | **2,285** | **514,899** |
| | twin, same address: slug equals an English VOA slug of 5 or more content words | 811 | 167,844 |
| | twin, similar address: slug words overlap an English VOA slug (Jaccard 0.6 or more) | 1,043 | 209,482 |
| | text credits a correspondent of the English service ("ამერიკის ხმის კორესპონდენტი დორიან ჯონსი სტამბოლიდან იუწყება") | 346 | 103,860 |
| | foreign press review (passages of English newspaper articles in Georgian) | 42 | 18,727 |
| | author field: English-service reporter or another VOA language service | 19 | 8,518 |
| | US government editorial (written in English for all VOA languages) | 17 | 3,785 |
| | credit line names another VOA service as the maker | 6 | 2,341 |
| | line naming the translator | 1 | 342 |
| **(c) cannot be told** | | **28,951** | **4,075,799** |
| | no evidence of any kind | 20,703 | 2,526,344 |
| | hint: not a Georgia topic, and the address is an English headline of 5 or more words, but no English VOA page with it was found | 4,477 | 798,313 |
| | hint: Georgia topic (section or tag "Georgia", or Georgia in the headline) | 2,760 | 606,304 |
| | hint: possible twin (weaker or shorter slug match, near in time) | 999 | 137,377 |
| | hint: filed under "interview" | 12 | 7,461 |
| **All** | | **34,968** | **6,560,634** |

So by rule, 30% of the kept words are clearly the Georgian service's own, 8% are clearly
versions of English text, and **62% cannot be told**.

**Evidence for the rules.**

- *Twins.* The site's addresses are English. When a Georgian article is a version of an English
  VOA report, the editor often reuses the English headline as the address:
  `azerbaijan-to-evacuate-embassy-in-iran-after-fatal-shooting/6939986` (Georgian) and the same
  slug `/6939012` on voanews.com. Article numbers are shared across VOA sites, so a close number
  means "published within days". 28 randomly chosen twins with the lowest accepted similarity
  (0.60 to 0.72) were read: all 28 are the same headline with small changes
  (`gunman-kills-4-people-in-n-australia` / `gunman-kills-4-people-in-northern-australia`).
  Topic slugs of 3 or 4 words were found to match by coincidence (the Georgian service's own
  `georgia-nato-training-center` against a Reuters story `reu-nato-georgia-training-center`),
  so they are only a hint ("possible twin"), as are matches years apart
  (`britain-has-a-new-prime-minister`, 2024, against an English page of 2010).
- *English correspondents.* 366 articles in the archive credit a VOA correspondent by name with
  a reporting verb; the names are transliterated English-service reporters (დორიან ჯონსი,
  ჯეიმს ბრუკი, ალ პესინი, ელიზაბეტ აროტი, ჯიმ მალონი ...). A name with a Georgian surname ending
  that is not on the staff list gives no verdict.
- *The word "თარგმნა" (translated by)* is used as a credit once in the whole archive. Links to
  voanews.com originals cannot be used: MOT drops link text and addresses.
- *Datelines.* "ვაშინგტონი —" (263 articles) is used both by the English newsroom and by the
  Georgian service's Washington staff, so it decides nothing. Datelines exist only from about
  2016.
- *Staff bylines.* 13 kept articles have a staff byline and also a twin or a foreign credit;
  the "translated" rule wins for them.

**Limits, stated plainly.**

- The English lists start in 2012 (sitemaps) and are dense only from 2017 (MOT index). For the
  15,398 archive articles written before 2012, no twin can be found at all; they are "cannot be
  told" unless a correspondent credit or byline decides. Bylines of Georgian reporters are rare
  before 2014.
- No twin is found when the Georgian editor wrote a new address, when the English page was
  deleted, or when the source was an agency story. "No twin found" is therefore not evidence
  of original writing.
- "Staff byline" proves who signed the article, not that no English text was used for parts of
  it. Interviews by the Georgian service with English speakers are in bucket (a), although the
  answers were given in English and put into Georgian by the reporter (there is no English
  twin; this is the service's own work, but the reader should know).
- Among "cannot be told", the hint "english headline slug" (4,477 articles, 0.80 million
  words) most likely marks versions of English VOA or agency copy, and the hint "Georgia
  topic" (2,760 articles, 0.61 million words) most likely marks the service's own reporting.
  Neither is proven; both are hints for the decision, not rules. The 20,703 articles without
  any hint are mostly short world and US news items of 2006 to 2013 with numeric or short topic
  addresses.

Examples of each bucket are in section 7.

## 5. Text quality: damage done by MOT's extraction

Measured against the live site: 362 article pages were fetched from amerikiskhma.com (12 per
year at random, and three targeted groups) and compared with MOT's text.

**Glued words.** Articles written from June 2008 to May 2010 lost the space at every line break
of their source: about 1 word in 20 is two words run together ("შეერთებულშტატებში",
"ოფიციალურიპირების"). A word-list test (a form seen at most twice in the archive that splits
into two forms each seen 30 times or more) finds 40 to 65 such forms per 1,000 words in every
month of that period, against a constant 1.0 to 1.5 elsewhere (false alarms: rare compounds).
Against the live pages: 30 of 30 flagged articles of the period really have glued words; of 60
unflagged ones, 2 have them as well. Because the test misses some, **the whole batch is
dropped** (4,823 articles, 550,463 words), and 114 more moved articles without a date in the
address that hold 2 or more flagged forms. Outside the batch, 271 sampled articles (about
71,000 words) held 2 glued words in all. No repair was tried: where the space was lost cannot be
known without the live page.

**Lost inline text.** In the random sample (232 articles, 56,582 Georgian words on the live pages):

- MOT's text lacks 11% of the words of the live article bodies; 14% of the articles lack 10%
  or more. What is lost is text inside links, bold and italic elements (often a whole quoted
  answer in bold, or the questions of an interview) and bodies written without `<p>` elements.
- Most of the loss is whole paragraphs, which leaves the rest readable. But 2.3% of MOT's words
  stand in a paragraph with a hole in the middle of a sentence, where a linked or bold word is
  gone ("გამოცემა Bloomberg-ში გამოქვეყნებული , რომელშიც ავტორი ..."). The hole leaves a
  signature: two spaces in a row, a space before a comma or full stop, empty quotation marks or
  brackets. Paragraphs with the signature are dropped (197,658 words, 3.0% of the kept text;
  this also drops some paragraphs where the author simply typed a space before a comma: 1.3% of
  the intact paragraphs in the sample).
- After cleaning, in the 206 sampled articles that are kept (43,796 words): 97.5% of the words
  are in paragraphs identical to the live page, 1.5% are in paragraphs that are a part of a
  live paragraph (cut at a link or line break), and 1.0% are in paragraphs that still differ
  from the live page (13 paragraphs in 6 articles; some of these are later edits of the page,
  not damage). 26% of the kept articles lack 10% or more of their live text.
- A visible trace of lost quotations: 7,300 kept paragraphs end with a colon ("... განაცხადა:")
  and the quotation that followed is missing.

**Other.** Articles of 2006 to 2008 hold a few words with a Latin letter in place of a Georgian
one ("ანგარიშI", "წu"): about 0.3 per 1,000 words in those years (about 100 words in all),
under 0.05 per 1,000 later. Not removed.

**A better source exists.** The site is frozen, online, and its `robots.txt` allows the article
pages. Fetching the 34,968 kept pages (or all 43,087) from amerikiskhma.com itself and reading
the article body with `textutil.html_paragraphs` would give the complete text: the missing 11%
of words, the quotations, no holes, and the batch of 2008 to 2010 without glued words (about
0.55 million words more). It would also give the links to voanews.com originals, which is
direct twin evidence for bucket (c). At one page per 1.5 seconds this is about 18 hours. It was
not done here because the brief named the MOT archive; `clean_voa.py` reads paragraphs in one
function (`paragraphs`), and the buckets, the agency rules and the duplicate test would stay as
they are.

## 6. Files

| File | Content |
|---|---|
| `scripts/download_voa.py` | fetches the Georgian archive, the English archive (index only) and the English sitemaps; resumable; writes `data/raw/manifest.tsv` |
| `scripts/voa_origin.py` | bucket, rule, evidence and agency mark per article → `data/clean/voa_origin.tsv` |
| `scripts/clean_voa.py` | cleaning, exclusions, duplicates → `data/clean/voa/` |
| `data/raw/voa/` | `kat_amerikiskhma_v1.11.tgz`, `unpacked/`, `eng_voanews_v1.11.tgz`, `eng_voanews_index.tsv`, `eng_sitemaps/`, checksums, `release_v1.11.json` |
| `data/clean/voa/<article number>.txt` | 34,968 articles: headline, blank line, paragraphs separated by blank lines (the format of the Telugu web sources) |
| `data/clean/voa/clean_stats.tsv` | one line per archive article (43,087): id, date, status, paras, words, repeated_words_dropped, title, link (as for Telugu), then bucket, rule, evidence, all_rules, agency_cited, section, authors, raw_words |
| `data/clean/voa/SUMMARY.tsv` | kept documents and words per bucket and per year; every exclusion; words removed inside kept articles |
| `survey/exclusions/voa_excluded.tsv` | every excluded document with its reason |

Run (twice, with identical output both times):

    python scripts/download_voa.py data/raw
    python scripts/voa_origin.py data/raw data/clean/voa_origin.tsv
    python scripts/clean_voa.py data/raw data/clean/voa --origin data/clean/voa_origin.tsv --excluded survey/exclusions/voa_excluded.tsv

Read by eye: 60 cleaned articles from 2006 to 2025, 20 from each bucket.

## 7. Examples: 15 kept articles of each bucket

Chosen at random (fixed seed) within the rules of each bucket. Headline, date, words kept, rule
and evidence; address; first 40 words of the cleaned text.

### (a) Original: the Georgian service's own reporting

1. **გიგანტური „ციმბირის ძალა" მსოფლიო გეოპოლიტიკას ცვლის** (2014-05-22, 388 words; rule: staff byline; evidence: ია მეურმიშვილი)  
   https://www.amerikiskhma.com/a/china-russia-gas-deal/1919912.html  
   შეთანხმებასთან დაკავშირებით ინფორმაცია ჩინეთის ეროვნული პერტროლიუმის კორპორაციამ საკუთარ ვებგვერდზე გაავრცელა, სადაც ნათქვამია, რომ 2018 წლიდან რუსეთი ჩინეთს 38 მილიარდ კუბურ მეტრ ბუნებრივ აირს მიაწოდებს. რამდენიმე წელში კი მილსადენს მოცულობის თითქმის სამჯერ გაზრდის შესაძლებლობა ექნება. ჩინეთი მილსადენს საკუთარ ტერიტორიაზე ქვეყნის ჩრდილოეთში …
2. **პუტინის ხელფასი თვეში $10,000, მისი 29 წლის ქალიშვილის ქონება კი $2 მილიარდია** (2015-11-11, 662 words; rule: staff byline; evidence: ია მეურმიშვილი)  
   https://www.amerikiskhma.com/a/putins-daughter/3053861.html  
   ვლადიმირ პუტინის რუსეთის ხელისუფლებაში სტაბილური დაწინაურების პარალელურად, მისი საუკეთესო მეგობრები ქვეყანაში უმდიდრეს ადამიანებად და უკიდურესად წარმატებულ ბიზნესმენებად ყალიბდებოდნენ. თუმცა, თავად პრეზიდენტი პუტინი რიგით სახელმწიფო მოხელედ დარჩა - როგორც ამას რუსულ მედიაში და პუტინის მხარდამჭერებისგან ხშირად მოისმენთ. საჯაროდ გამოქვეყნებულ ფინანსურ დეკლარაციაში …
3. **პოლ გობლი: ვშიშობ, ტრამპი ყურადღებას არ მიაქცევს საქართველოს მსგავს ქვეყნებს** (2017-01-21, 245 words; rule: staff byline; evidence: ანა კალანდაძე)  
   https://www.amerikiskhma.com/a/paul-goble-interview/3686383.html  
   საქართველოს შიდა და საგარეო პოლიტიკის რამდენიმე მიმდინარე საკითხზე ამერიკის ხმა ევრაზიის ქვეყნების დამოუკიდებელ მკვლევარს, წარსულში ამერიკის მთავრობის მაღალჩინოსანს პოლ გობლს ესაუბრა: ამერიკის ხმა: რას, ან ვის უნდა მივაწეროთ ოპოზიციური პარტიების თანმიმდევრული გაქრობა საქართველოს პოლიტიკური სცენიდან? პოლ გობლი: არა მგონია, ეს …
4. **მაკკეინი: საქართველოში ყველას ხმის გაგონება უნდა იყოს შესაძლებელი** (2017-03-14, 108 words; rule: staff byline; evidence: ია მეურმიშვილი)  
   https://www.amerikiskhma.com/a/john-mccain-comments-on-rustavi2/3765578.html  
   სენატორმა ჯონ მაკკეინმა „ამერიკის ხმასთან“ ექსკლუზიურ კომენტარში განაცხადა, რომ ტელეკომპანია „რუსთავი2“-თან დაკავშირებული პროცესები ოპოზიციის ხმის ჩახშობის მცდელობას ჰგავს. „ღრმად ვარ შეშფოთებული იმით, რომ საქართველოს უზენაესი სასამართლოს გადაწყვეტილება „რუსთავი-2“-თან დაკავშირებით ჰგავს პრესაში ოპოზიციის ხმების ჩახშობის მცდელობას და ქვეყანაში მოქნილი, პლურალისტური და …
5. **გენდერული თანასწორობა პოლიტიკაში: რა სურთ ქალებს?** (2018-03-26, 742 words; rule: staff byline; evidence: ზაზა წულაძე)  
   https://www.amerikiskhma.com/a/georgia-mps-vote-down-mandatory-gender-quotas-bill/4316748.html  
   კანონპროექტმა, რომელიც არაფორმალური გაერთიანების „ქალთა პოლიტიკაში მონაწილეობის სამუშაო ჯგუფის“ მიერ არის მომზადებული და თან 37 000-ზე მეტი ამომრჩევლის ნოტარიალურად დამოწმებული ხელმოწერა ახლავს, 150 ადგილიან პარლამენტში მხოლოდ 66 დეპუტატის მხარდაჭერა მოიპოვა, 14-მა წინააღმდეგ მისცა ხმა, 70 პარლამენტარმა კი კენჭისყრაში მონაწილეობა დემონსტრაციულად …
6. **როგორ დავიხსნათ რუსეთისგან საქართველოს ევროპული მომავალი?** (2018-10-19, 624 words; rule: staff byline; evidence: ეკა მაღალდაძე)  
   https://www.amerikiskhma.com/a/erasing-the-grey-zone/4621185.html  
   "რუსეთი ცდილობს შექმნას ე.წ. "რუხი ზონა" მას და ევროპას შორის, თუმცა ეს ქვეყნები - საქართველო, უკრაინა, მოლდოვა - ეს თავისუფლების ფრონტის ხაზია და არა "რუხი ზონა". ჩვენ არ უნდა ვუჭერდეთ მხარს კონკრეტულ მთავრობას ან ლიდერს, მაგრამ ყოველთვის უნდა დავიცვათ ამ …
7. **ვაშინგტონმა ირანის ისლამური რევოლუციის მცველთა კორპუსი ტერორისტულ ორგანიზაციად გამოაცხადა** (2019-04-08, 238 words; rule: staff byline; evidence: ანი ჩხიკვაძე)  
   https://www.amerikiskhma.com/a/trump-declares-irans-revolutionary-guard-as-a-terrorist-organization/4866610.html  
   პრეზიდენტმა დონალდ ტრამპმა, ირანის ისლამური რევოლუციის მცველთა კორპუსი ტერორისტულ ორგანიზაციად გამოაცხადა. ტრამპის გადაწვეტილება ირანზე ზეწოლის გაზრდას ისახავს მიზნად. ეს პირველი შემთხვევაა, როცა შეერთებულმა შტატებმა უცხო ქვეყნის მთავრობის ნაწილის ტერორისტულ ორგანიზაციად კლასიფიკაცია მოახდინა. გადაწვეტილებით ამერიკის იურისდიქციაში მყოფი, მცველთა კორპუსი აქტივები გაიყინება …
8. **რინკევიჩი საქართველოს: უნდა გადაწყვიტოთ ისტორიის რომელ მხარეს დგახართ** (2023-04-03, 1033 words; rule: staff byline; evidence: ეკა მაღალდაძე)  
   https://www.amerikiskhma.com/a/7032559.html  
   რინკევიჩი ლატვიის საგარეო უწყებას 4 პრემიერ-მინისტრის კაბინეტში, უკვე 12 წელია, რაც ხელმძღვანელობს. მანამდე ის 10 წელზე მეტი ხნის განმავლობაში თავდაცვის საკითხებში სახელმწიფო მდივანი იყო. ის ერთ-ერთი ლიდერი იყო იმ დელეგაციისაც, რომელიც ლატვიის ნატოში წევრობის თაობაზე მოლაპარაკებებს აწარმოებდა. 29 მარტს ზუსტად …
9. **"ჟურნალისტები საზღვრებს გარეშე": მზიას დაკავება "ქართული ოცნების" შურისძიებაც შეიძლება იყოს** (2025-02-01, 395 words; rule: staff byline; evidence: მარიამ უგრეხელიძე)  
   https://www.amerikiskhma.com/a/7958793.html  
   მზია ამაღლობელის საქმე ძალიან კარგად გამოხატავს იმ დარბევების ხასიათს, რაც საქართველოში, ოდესღაც კავკასიაში დემოკრატიის შუქურაში, ახლა ხდება. რა თქმა უნდა, ვფიქრობთ, რომ ის უსამართლოდ არის დაპატიმრებული. პოლიციელისითვის გარტყმისთვის მას უფრო მკაცრად ექცევიან [ვიდრე კანონითაა გათვალისწინებული] მისი პროფესიის გამო, რადგან ის …
10. **ქართული მართლმადიდებლური ფესტივალი ფილადელფიაში** (2010-09-06, 75 words; rule: georgian service credit; evidence: ართული ეკლესიის მშენებლობას. "ამერიკის ხმის" ქართული რედაქცია ეროვნული ფესტივალის ამსახველ)  
   https://www.amerikiskhma.com/a/article----2323-102299284/531348.html  
   შეერთებულ შტატებში ქართულმა მრევლმა საქველმოქმედო ზეიმი გამართა 5 სექტემბერს, შეერთებულ შტატებში ქართული მართლმადებელი ეკლესიის და ქართული ასოციაციის თაოსნობით ფილადელფიაში ქართული ფესტივალი გაიმართა. ზეიმს რამდენიმე ასეული ქართველი დაესწრო. ქართული ხალხური ცეკვები და სიმღერები, ქართველი მოზარდების შეჯიბრი ჭიდაობაში, ქართული ხელოვნების ნიმუშების გამოფენა …
11. **საერთაშორისო სავალუტო ფონდი:კავკასიაში ეკონომიკური გამოცოცხლება დაიწყო** (2010-12-03, 412 words; rule: georgian service credit; evidence: ღნიშნა ოუენმა. ფორუმის შემდეგ ამერიკის ხმის ქართულმა რედაქციამ ბატონ ოუენს კომენტარი სთხოვ)  
   https://www.amerikiskhma.com/a/recovery-and-risks-economies-of-the-caucasus-and-central-asia-today-111270274/533293.html  
   საერთაშორისო სავალუტო ფონდის რეკომენდაციები ფინანსური სექტორის გაუმჯობესებას ეხება. გუშინ ვაშინგტონში მდებარე ჯონს ჰოპკინსის უნივერსიტეტთან არსებულმა შუა აზიისა და კავკასიის კვლევათა ცენტრმა საერთაშორისო სავალუტო ფონდთან ერთად ჩაატარა ფორუმი სახელწოდებით „ეკონომიკური გამოცოცხლება და რისკი: კავკასიისა და შუა აზიის ეკონომიკა საერთაშორისო სავალუტო ფონდის …
12. **შეერთებული შტატების ეროვნული ჰიმნის ესპანურ ენაზე შესრულებამ ბევრის უკმაყოფილება გამოიწვია** (2006-05-02, 242 words; rule: staff sign-off; evidence: ზაქარია კიკნაძე)  
   https://www.amerikiskhma.com/a/a-54-2006-05-02-voa6-93089944/521204.html  
   ამერიკის ჰიმნის ესპანურენოვან ვერსიას ლათინო ამერიკელები “ნუესტრო ჰიმნოს” ანუ ჩვენს ჰიმნს უწოდებენ. მას ლათინოამერიკელი ვარსკვლავები: კარლოს პონსე, გლორია ტრევი და სხვები ასრულებენ. ვარსკვლავებით მოხატული დროშის სახელით ცნობილი ჰიმნის ტექსტი საკმაოდ თავისუფლადაა ნათარგმნი. ინგლისურ ორიგინალური ტექსტში შეტანილმა ცვლილებებმა დიდი აჟიოტაჟი გამოიწვია. …
13. **ლტოლვილთა საერთაშორისო დღე გორში** (2012-06-21, 433 words; rule: staff sign-off; evidence: ნინო დალაქიშვილი)  
   https://www.amerikiskhma.com/a/unhcr_gori_refugees/1216452.html  
   რა მიზნები აქვს გაეროს ლტოლვილთა უმაღლეს კომისარიატს საქართველოში გუშინ, გაეროს ლტოლვილთა უმაღლესი კომისარიატის ინიციატივით, გორში დევნილთა საერთაშორისო დღე აღნიშნეს. UNHCR–ის ინიციატივით საქართველოში 2008 წლის ომის შემდეგ არაერთი მსხვილბიუჯეტიანი პროექტი განხორციელდა, რაც უშუალოდ მიმართული იყო ომით გამოწვეული ზიანის შემცირებისკენ. UNHCR–მა ლტოლვილთა …
14. **შსს-მ წამების ამსახველი კადრები გაასაჯაროვა** (2013-06-20, 187 words; rule: georgia dateline; evidence: თბილისი, საქართველო —)  
   https://www.amerikiskhma.com/a/sss--wameba-kadrebi/1685895.html  
   შინაგან საქმეთა სამინისტრომ დღეს მედიის და არასამთავრობო სექტორისთვის სამეგრელოში ნაპოვნი ვიდეო ფირების ჩვენება მოაწყო. შსს-მ წამების ამსახველი კადრები გაასაჯაროვა. შეხვედრაზე მისული მედიის ნაწილმა შეხვედრა მისვლისთანავე დატოვა. რამდენიმე არასამთავრობო ორგანიზაციისა და მედიის წარმომადგენელი კი მას შემდეგ გამოვიდა შსს-ს შენობიდან, რაც ფირები …
15. **"სააკაშვილი შეიძლება დაბრუნდეს" -ალექსანდრ ქული** (2013-11-23, 221 words; rule: staff correspondent credit; evidence: თეა თუაშვილთან)  
   https://www.amerikiskhma.com/a/alexander-cooley-talks-about-rose-revolution/1796332.html  
   "ვარდების რევოულუციის" განვლილ ათ წელიწადს "ამერიკის ხმასთან" კოლუმბიის უნივერსიტეტის პროფესორი აფასებს ვარდების რევოლუცია ათი წლისთავზე ამერიკელი ექსპერტების შეფასებით საქართველოსთვის მნიშვნელოვანი ისტორიული პერიოდია. ამ თემაზე საუბრისას, პოლიტოლოგები პრეზიდენტ სააკაშვილს როლზე და პოლიტიკურ მარცხზე საუბრობენ. არ გამორიცხავენ იმასაც, რომ ახალგაზრდული და ენერგიული …

### (b) Translated or adapted

1. **ზამთრის ოლიმპიადა ოფიციალურად დაიხურა** (2018-02-26, 90 words; rule: twin: same address; evidence: voanews.com/a/korean-peace-olympics-end-on-hopeful-note/4270599.html)  
   https://www.amerikiskhma.com/a/korean-peace-olympics-end-on-hopeful-note/4270859.html  
   კვირას სამხრეთ კორეაში ზამთრის ოლიმპიური თამაშები ოფიციალურად დაიხურა. დახურვის ცერემონიაზე „საერთაშორისო ოლიმპიური კომიტეტის“ პრეზიდენტმა თომას ბახმა მადლობა გადაუხადა სამხრეთ და ჩრდილოეთ კორეას იმისთვის, რომ ეს შესაძლებლობა დაძაბულობის განმუხტვისთვის გამოიყენეს და ზამთრის ოლიმპიური თამაშები "მშვიდობის ოლიმპიადად" აქციეს. „თქვენ აჩვენეთ, როგორ აერთიანებს …
2. **აშშ-ის ადმინისტრაციის ეკონომიკური გუნდის წევრები ჩინეთში მიემგზავრებიან** (2019-04-24, 59 words; rule: twin: same address; evidence: voanews.com/a/us-negotiators-to-visit-china-next-week-for-new-round-of-trade-talks/4840841)  
   https://www.amerikiskhma.com/a/us-negotiators-to-visit-china-next-week-for-new-round-of-trade-talks-/4889392.html  
   თეთრი სახლის განცხადებით, მომავალ კვირას ადმინისტრაციის ეკონომიკური გუნდის ორი წარმომადგენელი ჩინეთში გაემგზავრება სავაჭრო საკითხებზე მოლაპარაკებების გასაგრძელებლად. გუშინ გამოქვეყნებული განცხადების თანახმად ეროვნული ხაზინის ხელმძღვანელი სტივენ მნუჩინი და ამერიკის სპეციალური წარმომადგენელი სავაჭრო მოლაპარაკებებში რობერტ ლაითიზერი ჩინეთის ვიცე-პრემიერს, ლიუ ჰის პეკინში 30 აპრილს …
3. **რუსეთმა CIA-ის სავარაუდო აგენტი დაკარგულად გამოაცხადა** (2019-09-23, 133 words; rule: twin: same address; evidence: voanews.com/a/russia-declares-alleged-cia-mole-missing-launches-search/6176293.html)  
   https://www.amerikiskhma.com/a/russia-declares-alleged-cia-mole-missing-launches-search/5095445.html  
   რუსეთის შინაგან საქმეთა მინისტრის განცხადებით, კრემლის ყოფილი მაღალჩინოსანი, რომელსაც მედიაში ამერიკის ცენტრალური სადაზვერვო სააგენტოს (CIA) ინფორმატორად მოიხსენიებდნენ, დაიკარგა. ორშაბათს, სამინისტროს გავრცელებული ინფორმაციის მიხედვით, 1969 წელს დაბადებული ოლეგ სმოლენკოვი ოფიციალურად დაკარგულად გამოცხადდა და მას ეძებენ. თვის დასაწყისში, ამერიკული მედიის ნაწილი წერდა, …
4. **ჩრდილოეთ კორეა ფრთოსანი რაკეტების გამოცდას აგრძელებს** (2022-01-25, 128 words; rule: twin: same address; evidence: voanews.com/a/n-korea-fires-two-more-missiles-continuing-dizzying-pace-of-launches/6411338)  
   https://www.amerikiskhma.com/a/n-korea-fires-two-more-missiles-continuing-dizzying-pace-of-launches-/6411641.html  
   ჩრდილოეთ კორეამ კიდევ ორი ფრთოსანი რაკეტა გამოსცადა. ამის შესახებ ინფორმაციას სამხრეთ კორეის შეიარაღებული ძალები ავრცელებს. მათივე ცნობით ეს 2022 წელს რაკეტების უკვე მეხუთე გამოცდაა. სამხრეთ კორეის საინფორმაციო საშუალებების თანახმად, რაკეტები ხმელეთიდან გაისროლეს და ისინი კორეის აღმოსავლეთ სანაპიროსთან, ზღვაში ჩაეშვა. მთავრობა …
5. **ლოს ანჯელესში აფრიკული წარმოშობის სანტას შეხვდებით** (2013-12-25, 222 words; rule: twin: similar address; evidence: voanews.com/a/diverse-santas-a-big-hit-in-la/1816319.html (0.71))  
   https://www.amerikiskhma.com/a/diverse-santas-are-big-hit-in-south-central-la/1817275.html  
   ლოს ანჯელესის სავაჭრო ცენტრში ბავშვებს ლათინო-ამერიკელი და აფრიკული წარმოშობის სანტა კლაუსები ართობენ ბევრ ევროპულ ქვეყანაში სანტა კლაუსი ტრადიციულად წარმოსახულია, როგორც თეთრკანიანი მამაკაცი, თეთრი წვერით და წითელი მოსასხამით. თუმცა შეერთებულ შტატებში სხვადასხვაგავრად გარდასახულ შობის სიმბოლოსაც შეიძლება შეხვდეთ. პროდუსერი დეინ მოსესი ლოს …
6. **რა სიახლეები შეიძლება გავიგოთ კენედის მკვლელობის შესახებ?** (2017-10-26, 460 words; rule: twin: similar address; evidence: voanews.com/a/jfk-files-50-years-of-questions-conspiracies/4086874.html (0.75))  
   https://www.amerikiskhma.com/a/jfk-files-more-than-50-years-of-questions-and-conspiracies/4087531.html  
   დიდი ხნის განმავლობაში გასაიდუმლოებული ათასობით დოკუმენტი, რომელიც აქამდე ამერიკის პრეზიდენ ჯონ ფიცჯერალდ კენედის მკვლელობის საგამოძიებო მასალებში ინახებოდა, დღეს საჯაროდ უნდა გამოქვეყნდეს. დოკუმენტები 3 000-ზე მეტ ფაილს შეიცავს. ამ ფაილების გასაჯაროების შეზღუდვა პრეზიდენტ დონალდ ტრამპს ოფიციალურად შეეძლო, თუმცა, მან შაბათს „ტვიტერზე“ …
7. **ბრიტანეთმა ახალი კორონავირუსის ვაქცინის ადამიანებზე გამოცდა დაიწყო** (2020-04-24, 132 words; rule: twin: similar address; evidence: voanews.com/a/britain-starts-testing-vaccine-coronavirus-humans/6188114.html)  
   https://www.amerikiskhma.com/a/britain-starts-testing-vaccine-for-coronavirus-on-humans/5390046.html  
   ბრიტანეთი ევროპაში პირველი სახელმწიფოა, სადაც ევროპაში კორონავირუსის ვაქცინის ადამიანებზე გამოცდა დაიწყეს. ხუთშაბათს ქალაქ ოქსფორდში უნივერსიტეტის გუნდის წევრებმა, რომელმაც შესაძლო, საცდელი ვაქცინა 3 თვეზე ნაკლებ დროში შეიმუშავა, ინექცია 2 მოხალისეს გაუკეთეს. ვაქცინის ეფექტურობის დასადგენ ამგვარ გამოცდაში ასობით სხვა მოხალისეც მიიღებს მონაწილეობას. …
8. **ვენაში ირანის ბირთვული მოლაპარაკებების მეხუთე რაუნდი დაიწყო** (2021-05-26, 191 words; rule: twin: similar address; evidence: voanews.com/a/round-five-iran-nuclear-talks-opens-vienna/6206210.html)  
   https://www.amerikiskhma.com/a/round-five-of-iran-nuclear-talks-opens-in-vienna/5905157.html  
   სამშაბათს ვენაში განახლდა მოლაპარაკებები ირანსა მსოფლიოს წამყვან სახელმწიფოებს შორის, რომლებიც ჯერ კიდევ 2015 წლის ბირთვულ შეთანხმებაში რჩებიან. მოლაპარაკებების მიზანი შეერთებული შტატების ამ შეთანხმებაში დაბრუნებაა. მოლაპარაკებების მეხუთე რაუნდი, გაეროს საერთაშორისო ატომური ენერგიის სააგენტოსა და ირანს შორის მიღწეული შეთანხმების მეორე დღეს შედგა. …
9. **აშშ-ი რუსეთის ბრალდებებს უარყოფს** (2012-10-25, 220 words; rule: english correspondent; evidence: სკოტ სტერნსი)  
   https://www.amerikiskhma.com/a/us-russia-weapon/1533673.html  
   ვიქტორია ნულანადი - აშშ-ი სირიელ მეამბოხეებს არასაბრძოლო ტექნიკით უზრუნველყოფს შეერთებული შტატები უარყოფს რუსეთის ბრალდებას სირიელი ამბოხებულებისთვის იარაღის მიწოდების თაობაზე. დეტალებს „ამერიკის ხმის“ კორესპონდენტი სკოტ სტერნსი არკვევდა. მოსკოვის განცხადებით, ობამას ადმინისტრაცია სირიის კონფლიქტში მონაწილე ჯგუფებისთვის იარაღის მიწოდებაზე ობამას ადმინისტრაცია ინფორმირებულია. წერილობით …
10. **ფილიპინებში უკიდურესად მძიმე მდგომარეობაა** (2013-11-13, 67 words; rule: english correspondent; evidence: სტივ ჰერმანი)  
   https://www.amerikiskhma.com/a/phillipines-typhoon-weather-/1789411.html  
   ფილიპინებისთვის დახმარების მასშტაბი იზრდება, თუმცა ათასობით ადამიანი ჯერ კიდევ უკიდურესად მძიმე მდგომარეობაშია. უკვე 5 დღეა ფილიპინელთა ნაწილი თავშესაფრის, მინიმალური საკვების და სასმელი წყლის გარეშე იმყოფება. მანილაში მყოფი ამერიკის ხმის კორესპონდენტი, სტივ ჰერმანი იუწყება, რომ მართალია ტაკლობანის აეროპორტი გაიხსნა, მაგრამ ის …
11. **ყირიმელი თათრები: ფიქრი წარსულსა და მომავალზე** (2014-03-09, 247 words; rule: english correspondent; evidence: ელიზაბეტ აროტი)  
   https://www.amerikiskhma.com/a/crimea-tatars/1867466.html  
   ყირიმის კონფლიქტზე საუბრისას აქცენტი უკრაინა-რუსეთის დაპირისპირებაზე კეთდება. თუმცა რეგიონში მცხოვრებ ეთნიკურ თათრებს, კონფლიქტის შედეგად, დასაკარგი ყველაზე მეტი აქვთ. ამერიკის ხმის კორესპონდენტი ელიზაბეტ აროტი ყირიმის ქალაქ ბახჩისარაიდან მოგვითხრობს. ყირიმის პირველყოფილ მოსახლეობა-თათრებს-სლავური წარმოშობის მეზობლები ჭარბობენ. მაგრამ ისინი ყირიმის ნახევარკუნძულისთვის ბრძოლას ყურადღებით ადევნებენ …
12. **რუსი ჟურნალისტის ლექცია ‘თავისუფლებაზე’** (2011-01-18, 354 words; rule: press review)  
   https://www.amerikiskhma.com/a/russia-media-114145019/533714.html  
   „საკმაოდ გამაღიზიანებელი და იმავდროულად სასაცილოა, როცა თეთრი სახლის პრეს მდივანს რუსი ჟურნალისტი ამერიკაში აზრის გამოხატვის თავისუფლებასთან დაკავშირებით ლექციას უკითხავს. სიტოვს მიაჩნია, რომ არიზონაში დატრიალებული ტრაგედია ამერიკაში აზრის თავისუფლების გამოვლინება იყო რადგან მისივე სიტყვები რომ მოვიშველიოთ ‘შეშლილმა ადამიანმა საკუთარი აზრი ძალადობით …
13. **აშშ სირიას ფინანსურად ეხმარება** (2012-06-18, 232 words; rule: editorial)  
   https://www.amerikiskhma.com/a/syria_humanitarian_aid/1212500.html  
   ამერიკა დამატებით 12.8 მილიონი დოლარის ჰუმანიტარულ დახმარებას აწვდის სირიელ ხალხს, რომლებსაც საკუთარი მთავრობა ხოცავს. ამით ამერიკის მთლიანმა საგანგებო დახმარებამ სირიელი ხალხის მიმართ 52 მილიონი დოლარი შეადგინა. დახმარება ძალადობით დაზარალებულ ადამიანებს ხმარდება და, ძირითადად, საერთაშორისო და არასამთავრობო ჰუმანიტარული პარტნიორების საშუალებით გადადის: …
14. **ლუკაშენკომ პოლიტპატიმრები შეიწყალა-რას მოასწავებს ეს?** (2024-09-09, 515 words; rule: foreign byline; evidence: ემი კელოგი)  
   https://www.amerikiskhma.com/a/7777301.html  
   ბელარუსის პრეზიდენტმა, ალექსანდრ ლუკაშენკომ გასული კვირის ოთხშაბათს, 4 თებერვალს, განაცხადა, რომ 30 პოლიტპატიმარს შეიწყალებს. ეს უკვე მესამე ასეთი პატიმართა შეწყალების აქტია, ბოლოსამი თვის განმავლობაში. გათავისუფლებულთა სია არ გამოქვეყნებულა, მაგრამ, დიდი ალბათობით, ქვეყნის ყველაზე ცნობილი პოლიტპატიმარი, მარია კოლესნიკოვა, სიაში არაა. კოლესნიკოვა …
15. **ნატოს ყოფილი მეთაური მოელის, რომ ბაიდენის ადმინისტრაცია ავღანეთში ჯარს დატოვებს** (2020-11-25, 274 words; rule: other voa service; evidence: მასალა მოამზადა “ამერიკის ხმის” ექსტრემიზმის კვლევის რედაქციამ ვაშინგტონში.)  
   https://www.amerikiskhma.com/a/former-nato-commander-expects-biden-administration-to-keep-troops-in-afghanistan/5676263.html  
   გადამდგარმა ადმირალმა და ნატოს ყოფილმა სამხედრო მეთაურმა ჯეიმს სტავრიდისმა, ორშაბათს “ამერიკის ხმისთვის” მიცემულ ინტერვიუში თქვა, რომ შეერთებულმა შტატებმა და მისმა მოკავშირეებმა ავღანეთში 10 ათასი ჯარისკაცი უნდა დატოვონ, რათა თალიბანი აიძულონ ავღანეთის მთავრობასთან სამშვიდობო მოლაპარაკებები აწარმოოს. სტავრიდისმა თქვა, რომ დარწმუნებულია პრეზიდენტად …

### (c) Cannot be told

1. **ლიტვის პრეზიდენტი ქვეყნის თავდაცვის მინისტრს პრემიერ მინისტთრის პოსთზე უკეთებს ნომინაციას.** (2006-06-29, 94 words; rule: no evidence)  
   https://www.amerikiskhma.com/a/a-54-2006-06-29-voa5-93092889/521646.html  
   როგორც ამ განცხადებაშია ნათქვამი, თალიბმა მეამბოხეებმა ავღანეთის სამხრეთში, კერძოდ ჰელმანდის პროვინციაში სამხედრო ავტოკოლონაზე განახორციელეს თავდასხმა. კოალიციური ძალების პრესცენტრის განცხადების თანახმად, ბრძოლა 4 საათს გაგრძელდა. კოალიციური ჯარების მხარეს მსხვერპლი არ არის. იმავე პროვინციაში ქვეითთა საწინაღო ნაღმზე კოალიციის ჯარისკაცი აფეთქდა და დაიღუპა. …
2. **შეერთებულმა შტატებმა დალაი ლამას საკონგრესო მედალი გადასცა** (2007-10-18, 107 words; rule: no evidence)  
   https://www.amerikiskhma.com/a/a-54-2007-10-18-voa3-93095419/521943.html  
   ჩინეთმა განაცხადა, რომ დალაი ლამასთვის შეერთებული შტატების საკონგრესო მედლის გადაცემის ფაქტი ამერიკასა და ჩინეთს შორის ურთიერთობაზე ძალზე ნეგატიურად იმოქმედებს. ჩინეთის საგარეო საქმეთა სამინისტროს პრეს-მდივანმა ლიუ ჯიანჩაომ დღეს ჟურნალისტებს განუცხადა, რომ შეერთებულმა შტატებმა კონკრეტული ნაბიჯები უნდა გადადგას, მისი სიტყვებით რომ ვთქვათ …
3. **კლინტონის ვიზიტი ალჟირში** (2012-10-29, 112 words; rule: no evidence)  
   https://www.amerikiskhma.com/a/clinton-algeria/1535340.html  
   დაუჭერს თუ არა ალჟირი მხარს დასავლეთ აფრიკის ძალებს? სახელმწიფო მდივანი, ჰილარი კლინტონი ალჟირში იმყოფება და უმაღლეს სახელმწიფო პირებთან შეხვედრებს გეგმავს. სახელმწიფო დეპარტამენტის განცხადებით, კლინტონს სურს დააზუსტოს, თუ როგორ აპირებს ალჟირი ამერიკის, საფრანგეთის და სხვა ქვეყნების გვერდში დგომას და მალიში დასავლეთ …
4. **მექსიკაში მიწისძვრამ 61 ადამიანი იმსხვერპლა** (2017-09-09, 61 words; rule: no evidence)  
   https://www.amerikiskhma.com/a/mexico-death-toll/4021936.html  
   შაბათს, მექსიკის სამხრეთში, იქ სადაც ხუთშაბათს დამანგრეველი მიწისძვრა მოხდა, სამაშველო სამუშაოები გრძელდებოდა. მიწისძვრის შედეგად, დაღუპულთა რაოდენობა უკვე 61-მდეა გაზრდილი. ქალაქ უაჰაკას ხელისუფლება იტყობინება, რომ დაღუპულთა რიცხვი, სავარაუდოდ, გაიზრდება. მექსიკის პრეზიდენტი ენრიკე ნიეტო აცხადებს, რომ ხუთშაბათის მიწისძვრა უფრო მასშტაბური იყო, ვიდრე …
5. **ჩრდილოეთ კორეა შეერთებულ შტატებს კორეული რაკეტების გამოცდის დაგმობის გამო კიცხავს** (2019-12-12, 161 words; rule: no evidence)  
   https://www.amerikiskhma.com/a/us-nkorea-nuklear/5203457.html  
   ხუთშაბათს ჩრდილოეთ კორეამ შეერთებული შტატები მკაცრად გაკიცხა იმის გამო, რომ გაეროს უშიშროების საბჭოს შეხვედრაზე, შეერთებულმა შტატებმა კორეის ბალისტიკური რაკეტების გამოცდა დაგმო. შეერთებული შტატების ელჩმა კელი კრაფტმა შეხვედრაზე თქვა, რომ ფხენიანის მიერ რაკეტების გამოცდა “ღრმად უკუ-პროდუქტიულია” და საფრთხეს უქმნის მოლაპარაკებებს, რომელიც …
6. **ვენესუელა მილიონობით ადამიანმა დატოვა** (2019-12-18, 97 words; rule: no evidence)  
   https://www.amerikiskhma.com/a/venezuela-human-rights/5210755.html  
   ადამიანის უფლებათა საკითხებში, გაეროს უმაღლესი კომისარი აცხადებს, რომ ვენესუელას დატოვებას ათასობით მოქლაქე განაგრძობს. მიზეზი, პოლიტიკურიდა ეკონომიკური, ასევე, ადამიანის უფლებების დაცვის მხრივ არსებული კრიზისია. სხვადასხვა წყაროებზე დაყრდნობით, ვენესუელა უკვე დატოვა 4.7 მილიონმა ადამიანმა. გაეროს ადამიანის უფლებათა ოფისში ამბობენ, რომ კრიზისის გაღრმავების …
7. **ტრამპმა ჯანდაცვის დეპარტამენტის მომავალი მდივანი შეარჩია** (2016-11-29, 119 words; rule: english headline slug; evidence: trump-selects-secretary-of-health)  
   https://www.amerikiskhma.com/a/trump-selects-secretary-of-health/3616107.html  
   ამერიკის ახლადარჩეულმა პრეზიდენტმა დონალდ ტრამპმა ჯანმრთელობის დაცვის და სოციალური მომსახურების დეპარტამენტის ხელმძღვანელად ჯორჯიის შტატის კონგრესმენი ტომ პრაისი შეარჩია. ის პრეზიდენტ ბარაკ ობამას მიერ გატარებული ჯანდაცვის რეფორმის კრიტიკით გამოირჩეოდა. საარჩევნო კამპანიის მსვლელობაში ტრამპი ობამაქეარად წოდებული რეფორმის ანულირებით იმუქრებოდა. არჩევის შემდეგ კი …
8. **ნიუ-იორკში კორონავირუსი კიდევ 2 ადამიანს დაუდასტურდა** (2020-03-05, 53 words; rule: english headline slug; evidence: new-york-confirms-2-more-cases-state-wide-total-now-13)  
   https://www.amerikiskhma.com/a/new-york-confirms-2-more-cases-state-wide-total-now-13/5316320.html  
   ნიუ-იორკში, კორონავირუსი კიდევ ორ ადამიანს დაუდასტურდა. ჯამში, ამ დროისთვის, ნიუ-იორკის შტატში, კოვიდ-19 ის 13 დადასტურებული შემთხვევა ფიქსირდება. ინიფცირების ორი ახალი შემთხვევის შესახებ ქალაქ ნიუ-იორკის მერმა, ბილ დე ბლაზიომ "MCNBC"- ის ეთერში ისაუბრა. მისი თქმით, ინფიცირებულია, დაახლოებით, 40 წლის მამაკაცი და …
9. **მხოლოდ თებერვალში ბიტკოინის ფასი 60%-ით გაიზარდა** (2021-02-19, 75 words; rule: english headline slug; evidence: bitcoin-steams-to-new-record)  
   https://www.amerikiskhma.com/a/bitcoin-steams-to-new-record/5785021.html  
   ბიტკოინზე მოთხოვნა იზრდება და იზრდება მისი ფასიც. მხოლოდ თებერვლის თვის არასრული მონაცემბით, ბიტკოინის ფასი 60%-ით არის გაზრდილი. ბოლო ერთ კვირაში კრიპტოვალუტის ფასი 2.6%-ით (59.923 ამერიკული დოლარით) გაიზრდა. ფასის ზრდას კი ინვესტორთა რაოდენობის ზრდა იწვევს, ამას ემატება ის, რომ დიდი კომპანიები …
10. **უკრაინამ სამხრეთში სტრატეგიული დასახლება გაათავისუფლა** (2023-08-28, 148 words; rule: english headline slug; evidence: ukraine-says-it-liberates-strategic-southeastern-settlement)  
   https://www.amerikiskhma.com/a/ukraine-says-it-liberates-strategic-southeastern-settlement/7244075.html  
   უკრაინა აცხადებს, რომ მისმა შეიარაღებულლმა ძალებმა ქვეყნის სამხრეთ-აღმოსავლეთით მდებარე სოფელი რობოტინე გაათავისუფლა და კონტრიერიში სოფლიდან სამხრეთით გრძელდება. უკრაინის სამხედრო უწყება გასულ კვირას იუწყებოდა, რომ სტრატეგიულად მნიშვნეელოვან დასახლებაში დროშა აღმართა, თუმცა მის სრულ კონტროლზე საუბარი არ იყო. გასულ კვირას "როიტერი" უკრაინის …
11. **"ვფიქრობ, ყურადღების გაზრდის გზების ძიებაში, ჟენევის შეხვედრების დონის აწევა იქნებოდა პირველი ნაბიჯი"** (2019-09-17, 740 words; rule: georgia topic)  
   https://www.amerikiskhma.com/a/kurt-volker-about-geneva-format-for-georgia/5087160.html  
   გმადლობთ შეკითხვისთვის და პირველი, როგორც თქვენ თქვით, უკიდურესად მნიშვნელოვანია საერთაშორისო ყურადღების მეტად მიპყრობა ადგილზე არსებული ვითარების მიმართ: ეს არის ადამიანების დანგრეული ცხოვრება, ოჯახის წევრები დაცილებული არიან ერთმანეთისგან, შერეული ოჯახების წევრები ვერ ნახულობენ ნათესავებს, ვერ მიდიან საფლავებზე, განადგურებულია სოფლები - სოფლის …
12. **ამერიკელებთან ერთად ავღანეთს ქართველი ჯარისკაცებიც დატოვებენ** (2021-04-14, 194 words; rule: georgia topic)  
   https://www.amerikiskhma.com/a/nato-forces-to-leave-afganistan-together-us-says/5852782.html  
   ამერიკის სახელმწიფო მდივნის ენტონი ბლინკენის განცხადებით, ნატოს ხელმძღვანელობით ავღანეთში მყოფი უცხოეთის ჯარები ქვეყანას სექტემბერში დატოვებენ. საუბარია 7 000 სამხედროზე, რომლებიც ავღანეთში მოქმედ ჩრდილო-ატლანტიკური ალიანსის მისიაში მსახურობენ. გადაწყვეტილება, რომელიც ხანგძლივი განხილვის შემდეგ იქნა მიღებული, შეეხება ქართველ, ავსტრალიელ და ახალ ზელანდიელ სამხედროებსაც, …
13. **"ევროკავშირი გააგრძელებს საქართველოს მხარდაჭერას" - ბლოკის ლიდერები დადებით რეკომენდაციას ეხმაურებიან** (2023-11-08, 163 words; rule: georgia topic)  
   https://www.amerikiskhma.com/a/reactions-on-georgia-getting-eu-candidate-recomendation/7346609.html  
   ევროკომისიამ რეკომენდაციით მიმართა ევროპულ საბჭოს, მიანიჭოს საქართველოს ევროკავშირის კანდიდატი ქვეყნის სტატუსი. ერთობლივი განცხადება ევროკომისიის პრეზიდენტის - ურსულა ფონ დერ ლეიენისა და გაფართოების საკითხებში ევროკომისრის - ოლივერ ვარჰეის ერთობლივ ბრიფინგზე 8 ნოემბერს გაკეთდა. ურსულა ფონ დერ ლეიენი ევროკომისიის პრეზიდენტმა ურსულა ფონ …
14. **ტრამპი რუსეთის მიერ მასზე კომპრომატის შეგროვების შესახებ ვარაუდებს, „გამოგონილ სიცრუეს“ უწოდებს** (2017-01-12, 75 words; rule: possible twin; evidence: russia-analysts-skeptical-of-report-of-compromising-material-collected-on-trump (0.40))  
   https://www.amerikiskhma.com/a/trump-denies-russia-having-compromising-material/3673661.html  
   შეერთებული შტატების ეროვნული დაზვერვის დირექტორმა ჯეიმს კლეპერმა გუშინ განაცხადა, რომ მან პრეზიდენტად არჩეულ დონალდ ტრამპს უთხრა, რომ სადაზვერვო საზოგადოებას არ შეუდგენია ის დოკუმენტი, რომელიც შეიცავს განცხადებებს იმის შესახებ, რომ რუსეთმა, ტრამპის კომპრომეტაციის მიზნით, ინფორმაცია შეაგროვა. „სი ენ ენ“-მა, რომელმაც ეს …
15. **ფხენიანი და ვაშინგტონი სამიტისთვის ემზადებიან** (2018-05-10, 198 words; rule: possible twin; evidence: us-north-korea-summit-to-focus-on-denuclearization (0.50))  
   https://www.amerikiskhma.com/a/us-north-korea-summit-prep/4388132.html  
   მიმომხილველები ამბობენ, რომ ჩრდილოეთ კორეის მიერ ამერიკელი ტყვეების გათავისუფლება ორ ქვეყანას შორის ურთიერთობების გაუმჯობესების ნიშანია. პრეზიდენტ ტრამპის თქმით, ამერიკისა და ჩრდილოეთ კორეის მომავალი სამიტი რეგიონისა და მსოფლიოსთვის პოზიტიური მოვლენაა. თუმცა მან ჟურნალისტებს ოთხშაბათს განუცხადა, რომ “ყველაფერი შეიძლება ჩაიშალოს“. “ურთიერთობა, რომელიც …
