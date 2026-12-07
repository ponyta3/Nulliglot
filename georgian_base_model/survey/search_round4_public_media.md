# Round 4: public bodies, news media, NGOs, US-government text, other wikis

Survey of 7 December 2026. Survey only: nothing was added to the corpus, no existing file was
changed. Probes: about 150 home, terms and listing pages, two PDF files, one request at a time,
1.5 s pause, robots.txt obeyed, client name `research-downloader/1.0`. "Measured" = counted on
the site that day; "estimate" = everything else.

## Result in short

- No state body, news site or NGO in this search area carries an open licence or any-use
  terms of its own. Geostat remains the only Georgian state site with such terms.
- What passes is tiny: about 0.05 to 0.07 million words (two Wikimedia Incubator projects).
- The only large pools are DOUBTFUL and rest on one legal question: whether reports of state
  bodies are "official documents" under Article 8(1)(a). Largest: State Audit Office audit
  reports (about 9 million words, estimate) and Public Defender reports (about 3 to 5 million,
  estimate). Both sites say "all rights reserved".
- The 16 million non-legal words cannot be reached from this search area under the strict
  conditions.

## Legal background (read in the project's copy of the law, `data/clean/matsne/16198.txt`,
consolidated version fetched from matsne.gov.ge on 4 Dec 2026)

Article 8(1), in full:

> საავტორო უფლება არ ვრცელდება შემდეგ ნაწარმოებებზე:
> ა) ოფიციალურ დოკუმენტებზე (კანონები, სასამართლოს გადაწყვეტილებები, ადმინისტრაციული და
> ნორმატიული ხასიათის სხვა ტექსტები), აგრეთვე მათ ოფიციალურ თარგმანებზე;
> ბ) სახელმწიფოს ოფიციალურ სიმბოლოებზე (დროშა, გერბი, ჰიმნი, ჯილდოები, ფულის ნიშნები,
> სახელმწიფოს სხვა ოფიციალური ნიშნები და სიმბოლოები);
> გ) ინფორმაციებზე ფაქტებისა და მოვლენების შესახებ.

Gloss: no copyright in (a) official documents (laws, court decisions, other texts of
administrative and normative character) and their official translations; (b) state symbols;
(c) information about facts and events.

Speeches are not in Article 8. The only rule on them is the limited exception of Article
23(e):

> საჯაროდ წარმოთქმული პოლიტიკური მოხსენების, სიტყვის, ლექციის, მიმართვის, ქადაგების და
> მსგავსი ნაწარმოებების, მათ შორის, სასამართლო პროცესებზე წარმოთქმული სიტყვების
> რეპროდუცირება ჟურნალ-გაზეთებისა და სხვა პერიოდული გამოცემების მეშვეობით ან საჯარო
> გადაცემა, მხოლოდ იმ მოცულობით, რომელიც გამართლებულია საინფორმაციო მიზნით. ამასთან,
> ავტორს უნარჩუნდება ასეთ ნაწარმოებთა ცალკე კრებულად ან წიგნად გამოცემის განსაკუთრებული
> უფლება;

Gloss: publicly delivered political reports, speeches, lectures, addresses and sermons may be
reproduced by newspapers and periodicals or broadcast, only to the extent justified by the
informational purpose; the author keeps the exclusive right to publish them as a collection.

Strict reading:

- Parliamentary debates and stenograms are not public domain. Speeches stay protected; 23(e)
  is a press exception, not a release. Whether the Rules of Procedure call the stenogram an
  official document was not verified.
- 8(1)(c) frees facts, not the news article that reports them. Ministry news items do not
  pass on this ground.
- Reports (audit reports, the Public Defender's reports, central bank reports, budget
  execution reports) are not named. The examples in the bracket are acts by which a body
  exercises authority. An audit report is the closest (the formal result of a statutory
  audit); the Public Defender's report is analysis and recommendation; National Bank reports
  are analysis. None is clearly covered, and each body's own site claims all rights. Marked
  doubtful (National Bank: out).

## Passing candidates

| Source | URL | Licence (seen where) | Set by | Documents | Georgian words | How to fetch | Risks |
|---|---|---|---|---|---|---|---|
| Georgian Wikinews test project (Wikimedia Incubator, prefix `Wn/ka/`) | https://incubator.wikimedia.org/wiki/Wn/ka | "Creative Commons Attribution-Share Alike 4.0" (site API `rightsinfo`, measured) | contributors | 424 pages, 979,474 bytes of wikitext (measured) | 30,000 to 40,000 (estimate: bytes / 25 to 30) | MediaWiki API or Incubator dump; existing Wikipedia cleaner | News items written by a few volunteers, may follow news-site wording closely; one long help page is not prose |
| Georgian Wikivoyage test project (`Wy/ka/`) | https://incubator.wikimedia.org/wiki/Wy/ka | same | contributors | 202 pages, 669,589 bytes (measured) | 20,000 to 27,000 (estimate) | same | The largest pages are phrasebooks (Russian, Armenian, Turkish words): drop. Country pages may be translated from other Wikivoyage editions: not checked |
| Posts on ge.boell.org with their own CC BY field (from the survey of 4 Dec, not re-read) | https://ge.boell.org/ka | CC BY per post | publisher | 29 | about 13,000 | per post | Small |

Total passing: about 0.05 to 0.08 million words (estimate).

Georgian Wikinews, Wikivoyage and Wikiversity do not exist as own sites (ka.wikinews and
ka.wikivoyage redirect, ka.wikiversity 404; `Wv/ka` has 0 pages; measured). wikimedia.ge
(Wikimedia Georgia, CC BY-SA 4.0 in the footer) holds 2 posts and 8 pages: negligible.

## Doubtful candidates (largest first)

| Source | URL | Statement on the rights holder's page | Size | Text | What would have to be confirmed |
|---|---|---|---|---|---|
| State Audit Office, audit reports | https://sao.ge/ka/reports_ | Footer: "სახელმწიფო აუდიტის სამსახური © 2019 ყველა უფლება დაცულია" (all rights reserved). No terms page found | 106 list pages of 10 = about 1,060 reports (measured from the page numbers); one report = 46 pages, 8,706 Georgian words, clean text layer (measured, 1 file); about 9 million words, range 5 to 12 (estimate) | PDF with text layer; list page, report page, PDF. robots.txt absent (404) | That an audit report is an "official document of administrative character" under 8(1)(a): written confirmation from the Office, or the Office's permission. Without it: out, by the footer |
| Public Defender, parliamentary and special reports | https://www.ombudsman.ge/geo/saparlamento-angarishebi , `/geo/spetsialuri-angarishebi` | Footer: "საქართველოს სახალხო დამცველი © 2018 - 2026 - ყველა უფლება დაცულია" | 22 files of parliamentary reports, 2004 to 2025 (measured); the report on 2025 = 428 pages, 107,539 Georgian words, no broken characters (measured, 1 file); all 22: 2.0 to 2.4 million (estimate). Special reports: 18 on the first list page, total not counted; 1 to 3 million (guess) | PDF with text layer (newest checked; files before about 2012 may use old fonts) | Same question; weaker than for audit reports. Some special reports are donor-funded and may carry other owners or be translations |
| Chernovetskyi Charity Fund | https://chernovetskyifund.ge/ | Footer (English, measured): "© 2012–2026 Chernovetskyi Charity Fund. Non-profit Organization. All rights reserved. Materials from this website may be shared or reproduced with proper credit to the source." | 1.3 million words in FineWeb-2 (count of 4 Dec; not what the site holds now) | HTML | Commercial use and modification are not mentioned; "all rights reserved" stands next to it. Whether the Georgian text is original or translated from Ukrainian or Russian was not checked |
| Ministry of Finance, budget execution reports and similar yearly government reports | https://www.mof.ge/ | No statement (bare "© 2025 საქართველოს ფინანსთა სამინისტრო") | not counted | PDF | Same Article 8 question; mostly tables |
| Fandom wikis in Georgian | fandom.com | "Community content is available under CC-BY-SA unless otherwise noted" (seen on 4 Dec) | 214,607 words in FineWeb-2 (Star Wars wiki) | not fetched: community.fandom.com answered 403 to our client | Access refused, so stopped. Fan content, likely translated from the English wiki |
| accreditation.ge | https://accreditation.ge/legal-notice/ | CC BY 4.0 for its own text (seen on 4 Dec) | about 0.2 million | HTML | Carried over, not re-read: the notice speaks of "automated services", so the text may be machine-written |

## Out, and why

State bodies (statement read on the body's own home page on 7 Dec unless noted):

- All rights reserved in the footer: National Bank (nbg.gov.ge, "©2021 ყველა უფლება
  დაცულია"; its user-policy page holds one sentence on personal data only; reports are
  analysis, not official documents), Public Defender and State Audit Office (see above),
  Rustaveli Science Foundation, Competition Agency, Food Agency, Environment Agency,
  heritagesites.ge, Digital Governance Agency, Anti-Corruption Bureau, Prosecutor's Office,
  High Council of Justice, State Minister for Reconciliation, Rural Development Agency.
- No licence statement (bare copyright line or nothing): President (president.ge), Ministry
  of Education, Finance, Economy, Foreign Affairs, Justice, Environment and Agriculture,
  Revenue Service, Communications Commission, Public Registry (napr.gov.ge), Tbilisi, Kutaisi,
  Rustavi and Batumi city halls, Supreme Court, Sakpatenti, NAEC, education quality centre,
  Academy of Sciences (science.org.ge), museum.ge, protected areas agency, NCDC (page is a
  script shell; no statement readable).
- georgia.travel (National Tourism Administration): terms forbid commercial use and building
  a database by systematic download.
- Parliament: parliament.ge and info.parliament.ge answer 403 to robots.txt; not read.
  Stenograms would fail anyway on the strict reading above.
- Refused our client (403), not read: Central Election Commission (cesko.ge), Public
  Broadcaster (1tv.ge), National Archives (archive.gov.ge), Ministry of Health, Ministry of
  Defence. robots.txt disallows: tpdc.ge.
- Not reachable (time-out or connection error): gov.ge, data.gov.ge, opendata.ge, police.ge,
  mrdi.gov.ge, gnerc.org, pdps.ge, csb.gov.ge, spa.ge, nsc.gov.ge, fms.gov.ge,
  enterprisegeorgia.gov.ge, adjara.gov.ge, cra.gov.ge, lsg.gov.ge.

News media and magazines (in addition to the 26 news sites and 15 NGO sites rejected on
4 Dec, which were not read again):

- All rights reserved or reuse by written consent or fee: interpressnews.ge ("მასალების
  გადაბეჭდვა/რეპროდუცირება აკრძალულია"), euronewsgeorgia.com, formulanews.ge, mtavari.tv,
  forbes.ge, resonancedaily.com (copying forbidden, databases named), for.ge, accentnews.ge,
  ick.ge (internet reuse only with permission; 200 lari per item otherwise), marneulifm.ge
  (written consent or 100 lari), edu.aris.ge (personal use free; reprint by contract, 250
  lari), chemikharagauli.com, heretifm.com, qartli.ge, guriismoambe.com, radiotavisupleba.ge
  ("RFE/RL, Inc. ყველა უფლება დაცულია"; RFE/RL is not a US government body).
- No statement: kvirispalitra.ge, ambebi.ge, palitranews.ge, bpn.ge, commersant.ge,
  ajaratv.ge, newposts.ge, arilimag.ge, nsp.ge, patriarchate.ge.
- robots.txt disallows or 403: civil.ge, bm.ge, tvpirveli.ge, tabula.ge, ambioni.ge.
- Not reachable: sputnik-georgia.com, radiomarneuli.ge, livepress.ge, chai-khana.org,
  komli.ge, kakhetisxma.ge, tspress.ge, radioway.ge.

NGOs and think tanks: all rights reserved or no statement at osgf.ge, tdi.ge, wisg.org,
sapari.ge, phr.ge, gdi.ge, iset-pi.ge, pmcg-i.com, gip.ge, crrc.ge, economists.ge, doctrina.ge;
feminism-boell.org/ka shows a licence field per post, "All rights reserved" on both posts
opened; robots.txt disallows feradi.info, greenalt.org, gfsis.org.ge; 403 at csogeorgia.org;
not reachable or gone: jumpstart.ge, emc.org.ge, cenn.org/ka, forset.ge, epfound.ge/ka.

US-government Georgian text other than VOA: none found that is original. US Embassy pages
are translations (not opened); RFE/RL keeps all rights. Peace Corps and Defense Language
Institute course books are bilingual and scanned (from general knowledge, not opened).

Other: Common Voice Georgian sentences (CC0): `wiki.ka.txt` (22.9 MB) is cut from Wikipedia,
already in the corpus; `sentence-collector.txt` is 371 KB, about 15,000 words (file sizes
measured, words estimated): not worth a source.

## Not done

- No search of single blogs, small regional sites or the 31,252 small domains.
- Scholarly sources (journals, theses, repositories) were left to the parallel scholarly
  round.
- Old-font and translation checks on Public Defender and audit reports rest on one file each.
- The Law on the State Audit Office and Parliament's Rules of Procedure were not read.
- matsne.gov.ge answered "Access Denied" to one request today, so Article 8 was read in the
  project's copy of 4 Dec.
