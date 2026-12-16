# Second search round for Telugu text

28 to 29 November 2026. The first round (`strict_shortlist.md`) found about 40 to 45 million
words that meet every rule; the target was at least 120 million. This round searched
newspapers and periodicals, government and library sources, the long tail of openly licensed
material, typed public-domain literature, and Hugging Face again.

## Result

No new source of useful size meets every rule today. Strictly passing new text is about 0.1
to 0.2 million words. The strict total stays at about 40 to 45 million words.

On 29 November 2026 it was decided to keep the rules as they are: web-crawl collections are
not added to reach 120 million.

Three routes to more text stay inside the rules:

1. Converting PDFs set in old non-Unicode fonts, where the rights holder has granted an open
   licence: about 4.4 to 5.6 million words. A conversion test was started; not finished.
2. OCR of scanned public-domain books, if a system reaches about 1 wrong word in 30. A test
   of newer OCR models was started; not finished.
3. Written permission from publishers. This is the only route that could reach 120 million.

## Telugu Wikisource, exact count

In `strict_shortlist.md`: 13.5 million proofread and validated words, plus up to 4.3 million
in texts typed directly.

## Why so little modern text passes

Almost every modern Telugu book, magazine, textbook and legislature PDF is typeset in old
non-Unicode fonts (Anu fonts such as Priyaanka, Brahma, Pallavi, Anupama; SHREE-TEL-0900).
The text layer extracts as garbage. Of about 70 PDFs tested, about 50 extracted as garbage,
about 8 were images or empty, and about 12 gave Unicode text, mostly with broken conjuncts.

## Open licence from the rights holder, but in old fonts

These pass on licence and depend on the font-conversion test.

| Source | Text | Words (millions) | Licence |
|---|---|---|---|
| Ammanudi monthly, 100 issues, 2015 to 2024 (Internet Archive `ammanudi-telugu-magazine`) | Essays, criticism, language policy | 2.1 to 2.2 | CC BY-SA, printed by the publisher inside the magazine; found in 4 of 15 issues sampled (all in 2018 to 2019). Its website says all rights reserved |
| Telangana Department of Language and Culture, 34 Telugu books on Wikimedia Commons | Poetry anthologies, folklore, history, essays, 2014 to 2024 | 1.0 to 1.4 | CC BY-SA 4.0 from the department, permission ticket 2024100810005087 |
| Other author-released books on Commons (Syed Naseer Ahamed, Vavilala Somayajulu and others) | History, essays, plays | 1.3 to 2.0 | CC BY-SA 4.0 or CC0 from authors or heirs, with permission tickets. Vavilala volume 3 is translations |

## Needs a decision

| Source | Words (millions) | Issue |
|---|---|---|
| Prajasakti and Nava Telangana (daily newspapers) | 10 to 30 for 2026 content (guess); far more with older archives | Terms of use state CC BY-SA 4.0, but the footer says all rights reserved, the terms forbid downloading "databases", the wording looks like a shared template, and the site blocks AI crawlers. Needs written confirmation |
| Factly Telugu (fact-check non-profit) | about 1.25 | CC BY 4.0 from the publisher; many posts may be Telugu versions of English fact-checks |
| Veekshanam monthly, 250 issues, 2003 to 2022 | 5 to 8 | CC BY-SA 4.0 set by an individual uploader on the Internet Archive; no statement from the publisher; some translated articles; old fonts |
| Authors' own uploads on the Internet Archive | about 2.0 | CC0 or CC BY set by the author's account, some by volunteers; no statement inside the books; old fonts |
| Andhra Bharati | 2.8 measured; 2.35 public domain, of which about 0.1 is prose | No licence on the site. Mostly classical verse; an estimated 70 to 90% is already on Wikisource (not verified) |
| Assembly debates of Andhra and Hyderabad, 1952 to 1965 | 5 to 12 (unverified) | Public domain by age as government works; scans, need OCR |
| Newspapers and magazines before 1966 (Andhra Patrika, Bharathi, Gruha Lakshmi and others) | about 50 as scans; perhaps 15 to 25 public domain | No licence. Public domain by age only for unsigned pieces and authors dead by 1965; needs OCR of old print |
| Project Gutenberg, six novels by Mahidhara Ramamohan Rao | 0.3 to 0.6 | Marked public domain in the USA; author died in 2000; no grant found |
| IndicVoices Telugu transcripts | 0.7 to 1 (unverified) | CC BY 4.0 from the commissioning body; gated, not sampled; spoken register |
| DIKSHA school material marked CC BY 4.0 | under 0.5 usable | Textbooks are in old fonts; training modules are mostly translated |

## Fails

- **Assembly debates, 1966 to 2024** (about 18 to 25 million words for 2002 to 2022, in old
  fonts): both legislatures state that material may be reproduced only "after taking proper
  permission". The public-domain mark on the Internet Archive copies was set by the uploader.
- **Government orders on the Internet Archive** (about 600,000 items): in English; 0 of 65
  sampled were mostly Telugu.
- **All rights reserved:** Namasthe Telangana, Andhra Prabha, Vaartha, Surya, BBC Telugu, The
  Wire Telugu, Chandamama, All India Radio, Publications Division, the Telangana government
  magazine, Telugu Akademi, SCERT, Telugu University, the open-university repositories, the
  agricultural universities, Sundarayya Vignana Kendram, the eemaata library, Pratilipi.
- **Non-commercial or restricted:** Shodhganga theses, Bharatavani, PARI, the Pothana
  Bhagavatam site (telugubhagavatam.org), LDC-IL, EMILLE.
- **Hugging Face:** 1,628 Telugu datasets and 595 Kaggle datasets were listed. None is built
  from text granted by its authors, publisher or government; the only ones that pass are
  copies of Wikipedia and Wikisource.

## Publishers who could grant permission

| Who | What they hold | Words (millions, rough) |
|---|---|---|
| Prajasakti; Nava Telangana | Daily news archives | 50 to 100 and 30 to 60 with older archives (guess) |
| Andhra Pradesh and Telangana legislatures | Debates 2002 to 2022 | 18 to 25 |
| Veekshanam (Samataa Publications) | 250 issues | 5 to 8 |
| Telangana Information and Public Relations department | Telangana monthly magazine, press notes | 1 to 8 |
| Ammanudi Trust | Ammanudi and its predecessor Nadustunna Charithra (74 issues announced under CC BY-SA in 2015, text not found) | 2 to 3 |
| Andhra Bharati | Typed classics | about 2.4 |
| Visalaandhra; Factly; Media Academy of Telangana | News archive; fact-checks; old newspaper scans | unknown |

## Public-domain prose

Authors who died in or before 1965 left an estimated 15 to 20 million words of prose in print
(estimate from memory). About 3 to 3.5 million is typed, all on Telugu Wikisource. The largest
untyped works: Veeresalingam's collected works, Sripada Subrahmanya Sastri's stories,
Chilakamarti's novels, the Sakshi essays, Gopichand, Malapalli.

## Telugu base models on Hugging Face (for later comparison)

Models that look trained from scratch on Telugu, judged from their listings and not from the
model cards: `viswamaicoe/nanochat-telugu-560M`, `srikarkashyap/telugu-gpt-moe-sangraha-10k`
(298 million parameters, Sangraha), `goldfish-models/tel_telu_1000mb` (Glot500 and OSCAR),
`pulipakav-1/gpt-2-telugu1`, `harsha-desaraju/telugu-llama-small`,
`YogeshNarasimha/telugu-gpt-17m` (Wikipedia), `l3cube-pune/telugu-bert-scratch`. None is
trained on text that meets the rules here.

## Limits

- Most sizes are estimates from small samples; several are guesses and are marked so.
- Many Indian government sites refused connections; several were read through web archives.
- The copyright readings are the searchers' reading of the Copyright Act, not legal advice.
- Not checked: Kaggle beyond listings, GitLab, CLARIN, ELRA, Bhashini, several state
  libraries, the National Digital Library of India, HathiTrust.
