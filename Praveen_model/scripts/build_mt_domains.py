#!/usr/bin/env python3
"""Build scripts/mt_domains.txt, the list of machine-translated sites used by filter_corpus.py.

Two rules, the same for every language:
  A. A site with at least 20 documents in each of at least 3 of the 4 languages
     (survey/sites_in_3_or_more.tsv, made by site_keys.py) is taken as automatically translated,
     unless it is in scripts/mt_allow.txt (publishers known to write or hand-translate each
     language).
  B. A site in scripts/mt_evidence_hosts.txt (its own pages say they are machine translated).
"""
from pathlib import Path

S = Path(__file__).resolve().parent
ROOT = S.parent
MIN_DOCS, MIN_LANGS = 20, 3


def lines(p):
    return [l.rstrip("\n") for l in p.read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")]


allow = set(lines(S / "mt_allow.txt"))


def allowed(site):
    parts = site.split(".")
    return any(".".join(parts[i:]) in allow for i in range(len(parts)))


rows = lines(ROOT / "survey" / "sites_in_3_or_more.tsv")
head = rows[0].split("\t")[1:]
listed, kept_allow = [], []
docs = [0] * len(head)
for r in rows[1:]:
    p = r.split("\t")
    v = list(map(int, p[1:]))
    if not p[0] or sum(1 for x in v if x >= MIN_DOCS) < MIN_LANGS:
        continue
    if allowed(p[0]):
        kept_allow.append(p[0])
        continue
    listed.append(p[0])
    docs = [a + b for a, b in zip(docs, v)]
evidence = [l.split("\t")[0] for l in lines(S / "mt_evidence_hosts.txt")]
all_sites = sorted(set(listed) | set(evidence))
out = [
    "# Machine-translated sites (step 1 of filter_corpus.py). One site per line, without \"www.\".",
    "# A document is dropped when its host is this site or a sub-domain of it. The same list is",
    "# used for every language. Made by build_mt_domains.py; do not edit by hand.",
    f"# Rule A: {len(listed)} sites with {MIN_DOCS}+ documents in {MIN_LANGS}+ of the 4 languages, not in mt_allow.txt",
    "#         (train documents on these sites: " + ", ".join(f"{h} {d}" for h, d in zip(head, docs)) + ")",
    f"# Rule B: {len(evidence)} sites from mt_evidence_hosts.txt",
] + all_sites
(S / "mt_domains.txt").write_text("\n".join(out) + "\n", encoding="utf-8")
print("\n".join(out[3:6]))
print("allowed sites that met rule A:", len(kept_allow))
