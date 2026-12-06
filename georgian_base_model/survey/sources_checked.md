# Georgian sources already checked

One row per source, so that none is looked at twice. The conditions are in `../README.md`.

## Left out

| Source | Checked | What it is | Why it is out |
|---|---|---|---|
| BTU Georgian research corpus | 4 Dec 2026 | Reported as over 7 billion tokens inside a research environment; about 12 million tokens released publicly | The public set is CC BY-NC (non-commercial). The larger corpus is not released. Sizes are from the user's note, not measured by us. |
| CulturaX, Georgian part (`uonlp/CulturaX`, `ka`) | 4 Dec 2026 | Multilingual collection built from mC4 and OSCAR web crawls; 7 files, 8.86 GB; gated on Hugging Face | Web crawl with a licence from the collector only; the sites the text was taken from gave no licence. Not downloaded. |
| FineWeb-2, Georgian part (`HuggingFaceFW/fineweb-2`, `kat_Geor`) | 4 Dec 2026 | Multilingual web crawl from Common Crawl; 2 files, 6.8 GB; ODC-BY | Web crawl with a licence from the collector only. Not downloaded. May be used only as a list of websites to look for publishers with their own open licence, as was done for Telugu. |

Decided by the user on 4 Dec 2026: these three stay out, and the conditions hold for every
step of the Georgian work.

## Checked on 4 Dec 2026 (second round): legal sources of `mewmeters/georgian-web-dedub-filtered`

The dataset is a web crawl with a licence from the collector only, so it is not a source by
itself. Its legal parts were checked one by one, because laws and court decisions are official
documents under Article 8(1)(a) of the copyright law.

| Source | Checked | What it is | Result |
|---|---|---|---|
| `legali` (legali.ge) | 4 Dec 2026 | Court judgments republished by a private website: 105,072 documents and 215.6 million Georgian words in the raw crawl (116.3 million in the filtered version) | Out. The site's terms forbid automated collection and any reproduction of its database; Georgian law gives a database maker a 15-year right against extraction of a significant part (Article 54). Every text in it comes from a court's own site. Details in `legali.md`. Nothing was cleaned |
| `ecd-court`, `const-court` | 4 Dec 2026 | Common-court and Constitutional Court decisions | See `courts.md` |
| `matsne` | 4 Dec 2026 | Legislative Herald | See `matsne.md` |

What `legali` points to: the Supreme Court's own site (supremecourt.ge), not covered by any
other source. In the crawl its decisions are 63,087 documents and 101.7 million words, about
half of them rulings that an appeal is inadmissible. Not fetched.
