# FineWeb-2 used as a list of Georgian websites (4 Dec 2026)

Question: does the Georgian part of FineWeb-2 point to websites that carry an open licence
from their own publisher (CC BY, CC BY-SA, CC0, public domain) or that hold government
official text, so that the text could be taken from the site itself under the project rules?

Answer in short: among the 820 largest websites, six carry an open licence from their
publisher and sixteen belong to government bodies. The ones of useful size are Georgian
Wikipedia, the Georgian service of Voice of America (public domain by VOA's own terms),
the Legislative Herald (laws) and the Constitutional Court. Every large Georgian news site
that could be read either reserves all rights or gives no licence.

No text from FineWeb-2 was kept. Only website names, document counts, word counts and one
example address per host were recorded.

## What was counted

Source: `HuggingFaceFW/fineweb-2`, folder `data/kat_Geor/train/`, two parquet files
(4,842,108,039 and 1,953,347,065 bytes). The schema has no word or token count column, so
the words of the `text` column were counted inside the query and only the counts left it.
Reading the files remotely (DuckDB httpfs) was refused by the server (HTTP 429), so each
file was downloaded to a temporary folder, read once and deleted; the folder is empty.

| Measure | Value |
|---|---|
| Documents | 3,706,659 |
| Words (text split at white space; includes numbers and non-Georgian words) | 1,250,585,446 |
| Words written in Georgian letters | 1,177,631,440 |
| Hosts | 41,228 |
| Registered domains | 32,072 |

Hosts were grouped into registered domains with the Public Suffix List (so
`matsne.gov.ge` and `mes.gov.ge` stay separate, and all `*.wordpress.com` blogs are one
row). The 10 largest domains hold 20% of the words, the 100 largest 51%, the 178 domains
with at least 1,000,000 words 59%, and the 820 domains with at least 200,000 words 81%.

Largest domains: 4love.ge (42.5 million words; a site of stories and poems sent in by
users), Radio Tavisupleba (34.5), wordpress.com blogs (26.8), Sputnik Georgia (26.6),
Netgazeti (22.2), Airbnb (22.1), bm.ge (21.5), 1tv.ge (18.9), Interpressnews (17.2),
Tabula (17.1), Imedi News (15.7), Wikipedia (14.0). Full list: `web_pointer/domains.tsv`
(per host: `web_pointer/hosts.tsv`).

## Licence check

Checked: all 820 domains with at least 200,000 words (this includes the 178 domains with at
least 1,000,000 words, which is more than the top 150). For each domain the host with the
most words was opened: the home page and up to three pages linked from it whose link looks
like a terms, copyright, licence or about page, in English or Georgian wording
(`web_pointer/scripts/check_licence.py`). The script records open-licence wording, "all
rights reserved" wording (also ყველა უფლება დაცულია) and copyright lines. Sites that failed
were tried a second time, slowly. Every open-licence hit, and every one of the 178 large
domains, was then looked at by hand; eight pages were opened and read
separately (Netgazeti, news.ge, VOA terms, Amerikis Khma home and about pages,
accreditation.ge, Civil.ge, and the copyright law on matsne.gov.ge).

Reached: 564 of the 820 domains answered. 256 could not be read: 148 host names no longer
resolve, 64 refused the script or returned an error page (HTTP 402, 403 or 404), and 44 gave
no answer (time-out or server error). Among the 178 large domains: 132 answered, 20 do not
resolve, 14 refused, 12 gave no answer. Sites that refused automated access were not read
by any other means.

### Verdicts

| Verdict | Domains with at least 1,000,000 words | Words (millions) | All 820 checked | Words (millions) |
|---|---|---|---|---|
| Open licence from the publisher | 2 | 21.2 | 6 | 22.5 |
| Government official text | 3 | 10.6 | 16 | 16.2 |
| All rights reserved | 46 | 184.7 | 189 | 249.2 |
| No statement (none found, or a bare copyright line) | 67 | 224.0 | 336 | 341.0 |
| Non-commercial or no-derivatives licence | 0 | 0 | 1 | 0.2 |
| Translated content | 21 | 61.4 | 28 | 64.2 |
| Social or forum | 4 | 48.3 | 4 | 48.3 |
| Site dead | 15 | 53.5 | 139 | 97.9 |
| Refused automated access (not read) | 12 | 122.0 | 61 | 145.1 |
| Not reached (no answer) | 8 | 15.4 | 40 | 28.0 |
| **Total** | **178** | **741.2** | **820** | **1,012.6** |

A site with no statement keeps all rights by default. The verdict counts differ a little
from the reach counts above because a few sites were placed by hand: machine-translated
sites are counted as translated content even when they no longer answer, two sites that
answer are counted as dead (a parked domain and a forward to an unrelated site), and
government sites are counted as government even when they did not answer.

Types of the 178 large domains: news 104, other 28, machine-translated content farm 19,
blog platform 6, religious 6, forum or social 4, commercial 4, government 3, academic 3,
wiki 1. Types were given by hand from the site's title, its own description, its addresses
in the crawl and general knowledge of the site, not by reading articles. The 642 smaller
domains were not typed unless they were read by hand.

The twelve large domains that refused access are bm.ge, 1tv.ge, tabula.ge, imedinews.ge,
tbiliselebi.ge, dzvranje.org, pia.ge, gurianews.com, rustavi2.ge, aversi.ge, armradio.am and
funtime.ge (plus wordpress.com and lacroixx.com, which are placed under other verdicts).
They are commercial or public broadcasters and news sites, one church site and one pharmacy;
their licence statements were not read.

Per-domain results: `web_pointer/licence_check.tsv`; the wording found by the script:
`web_pointer/licence_scan.json`.

## Domains with an open licence from the publisher, or government official text

Word counts are from FineWeb-2 and only show rough size; they are not what the site holds
today.

| Domain | Words in FineWeb-2 | What it is | Statement | Where |
|---|---|---|---|---|
| wikipedia.org (ka) | 13,998,412 | Georgian Wikipedia | CC BY-SA 4.0, site footer | https://ka.wikipedia.org/ |
| amerikiskhma.com | 7,224,406 | Voice of America, Georgian service | "All text, audio and video material produced exclusively by the Voice of America is in the public domain." | https://www.voanews.com/p/5338.html |
| wikisource.org | 643,277 | Wikisource (multilingual site; Georgian pages) | CC BY-SA 4.0, site footer | https://wikisource.org/wiki/Wikisource:Main_Page |
| accreditation.ge | 229,320 | Public Health Institute of Georgia | "PHIG's own text, data and graphics are licensed under CC BY 4.0 with attribution" | https://accreditation.ge/legal-notice/ |
| wikibooks.org (ka) | 225,997 | Georgian Wikibooks | CC BY-SA 4.0, site footer | https://ka.wikibooks.org/ |
| fandom.com | 214,607 | Star Wars fan wiki | "Community content is available under CC-BY-SA unless otherwise noted." | https://starwars.fandom.com/wiki/Main_Page |
| matsne.gov.ge | 6,757,474 | Legislative Herald of Georgia: laws and other normative acts | Government official text. Footer says ყველა უფლება დაცულია (all rights reserved) | https://matsne.gov.ge/ |
| constcourt.ge | 2,620,421 | Constitutional Court of Georgia: decisions | Government official text. Footer says ყველა უფლება დაცულია | https://constcourt.ge/ |
| mes.gov.ge | 1,250,476 | Ministry of Education and Science | Government body; no licence statement | https://mesy.gov.ge/ka |
| parliament.ge | 920,123 | Parliament of Georgia | Government body; site refused access, not read | |
| mfa.gov.ge | 863,982 | Ministry of Foreign Affairs | Government body; no licence statement | |
| president.gov.ge | 467,000 | President of Georgia | Government body; host name does not resolve | |
| tbilisi.gov.ge | 422,219 | Tbilisi City Hall | Government body; no licence statement | |
| justice.gov.ge | 398,237 | Ministry of Justice | Government body; no licence statement | |
| coi-mra.gov.ge | 366,293 | Government body, not identified | Host name does not resolve | |
| mod.gov.ge | 354,209 | Ministry of Defence | Host name does not resolve | |
| abkhazia.gov.ge | 352,909 | Government of the Autonomous Republic of Abkhazia | Footer says ყველა უფლება დაცულია | |
| kvemokartli.gov.ge | 311,568 | State Representative's administration, Kvemo Kartli | No licence statement | |
| nbg.gov.ge | 304,636 | National Bank of Georgia | Footer says ყველა უფლება დაცულია | |
| msy.gov.ge | 286,764 | Ministry of Sport and Youth Affairs | Host name does not resolve | |
| president.ge | 273,514 | President of Georgia | No licence statement | |
| imereti.gov.ge | 215,619 | State Representative's administration, Imereti | Footer says ყველა უფლება დაცულია | |

Notes on these rows:

- **Government official text.** No government site states an open licence; several say "all
  rights reserved" in the footer. The basis is the Georgian Law on Copyright and Related
  Rights, Article 8: copyright does not extend to official documents (laws, court decisions,
  other texts of administrative and normative character) and their official translations.
  The article was read on matsne.gov.ge in the original 1999 version of the law
  (https://matsne.gov.ge/ka/document/view/16198?publication=0); the current consolidated
  version was not read. This clearly covers the laws on matsne.gov.ge and the decisions on
  constcourt.ge. Ministry and city hall sites also carry news items and announcements;
  whether those count as official documents was not settled here.
- **Voice of America (amerikiskhma.com).** The public-domain sentence is on VOA's terms page,
  which the footer of amerikiskhma.com links to. That page names voanews.com and does not say
  in words that it covers the language sites; amerikiskhma.com itself shows no copyright
  line. Material from AP, AFP and Reuters is excluded ("All three agencies' material is
  copyrighted"). How much of the Georgian service is translated from English VOA reports was
  not checked. The about page shows no recent dates, so whether the service still publishes
  was not established.
- **accreditation.ge.** The licence is on the site as it is today. Its legal notice also says
  "Automated services operate under published rules with human editorial accountability".
  Whether the Georgian text is written by people, machine-written or translated, and whether
  the site today is the same as the one crawled, was not checked.
- **fandom.com.** A fan wiki; whether the Georgian pages are translations of the English wiki
  was not checked.
- Left out of this table on purpose: `nplg.gov.ge` (National Parliamentary Library; library
  holdings, footer all rights reserved) and `finedu.gov.ge` (National Bank's teaching portal,
  all rights reserved) are government sites but not official documents.

## Near misses

- `reporter.ge` (232,361 words): CC BY-NC-ND 4.0. Fails (non-commercial, no derivatives).
- `netgazeti.ge` (22.2 million): full republication forbidden without written consent
  (https://netgazeti.ge/terms/).
- `chernovetskyifund.ge` (1.3 million): "All rights reserved. Materials from this website
  may be shared or reproduced with proper credit to the source." Reuse with credit, but no
  named licence.
- `agrokavkaz.ge`, `saqinform.ge`: all rights reserved, use with a link or credit.
- `ncp.ge` (340,025): "© 2014 Some Rights Reserved", no licence named.
- The Actualidad blog network (eight domains, about 4.6 million words): CC BY-NC-SA 2.5 and
  machine-translated from Spanish.
- Blog and site hosts (wordpress.com 26.8 million words in 1,490 blogs, blogspot.com 11.9
  million in 1,271 blogs, ucoz and others): a licence, if any, is given per blog by its
  author. The blogs were not checked one by one.

## Not verified

- The 256 domains that could not be read (list in `licence_check.tsv`, verdicts SITE DEAD,
  REFUSED AUTOMATED ACCESS, NOT REACHED), among them 1tv.ge, bm.ge, tabula.ge, imedinews.ge,
  rustavi2.ge and parliament.ge.
- The script reads at most four pages per site. A licence stated only on article pages or on
  a page not linked from the home page would be missed. "No statement" means none was found
  on the pages read.
- The 31,252 domains below 200,000 words (19% of the words) were not checked.
- "Translated content" for the 19 content farms and for Airbnb is judged from the addresses
  and the kind of site, not from a statement on the site.
- Site types were not checked by reading articles; nobody on the project reads Georgian.

## Files

In `web_pointer/`:

- `domains.tsv`: registered domain, documents, words, share of all words, Georgian-letter
  words, hosts; first row is the total.
- `hosts.tsv`: the same per host, with one example address.
- `sites_to_check.tsv`: the 820 domains and the host opened for each.
- `licence_check.tsv`: domain, words, type, verdict, statement, address of the statement.
- `licence_scan.json`: what the script found on each site.
- `scripts/count_domains.py`, `scripts/check_licence.py`, `scripts/build_licence_table.py`
  (the last holds the hand-read corrections and the site types); logs `count_domains.log`,
  `build_licence_table.log`.
