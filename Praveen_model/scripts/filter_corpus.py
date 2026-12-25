#!/usr/bin/env python3
"""Filter the FineWeb-2 documents of one language (Praveen_model/CLAUDE.md, conditions 10 and 12).

The same code and the same thresholds run for every language; only the row of
scripts/languages.tsv differs (FineWeb-2 config, script, language-ID label, FLORES code).

Steps, in this order, for every document that is drawn:

  1. Machine translation, whole document.  The document is dropped when its site is in
     scripts/mt_domains.txt or its text matches a line of scripts/mt_markers.txt.
  2. Script check, per paragraph (a paragraph is one non-empty line of the document).  Words are
     the pieces between spaces that hold at least one letter; digits and punctuation are not
     counted.  The paragraph is kept when at least 90% of its words are written only in the
     language's script.
  3. English words, per paragraph.  One or two words with Latin letters are allowed (brand
     names); with more than two the paragraph is dropped.
  4. Language ID, per paragraph.  The method of run_mixed_language_audit.py (fastText lid.176,
     thresholds read from external/mixed_language_audit/mixed_language_audit_config.json): a
     segment is judged only when it has at least min_segment_chars characters and min_alpha
     letters, and a label counts only at confidence min_confidence or more.  Unlike that script,
     which samples at most 12 segments of a document and only counts, every paragraph is checked
     here and removed when it fails: a paragraph is kept when every judged segment of it is the
     target language.  Paragraphs too short to judge are kept only inside a document whose judged
     segments are mostly the target language; otherwise the whole document is dropped.
  5. FLORES-200, per sentence.  A sentence that matches a dev or devtest sentence of the language
     (letters and digits compared; spaces and punctuation ignored) is removed.

Drawing documents: every document gets a number in [0, 1) from a hash of the seed and its id.
Only documents below --fraction are filtered, and the number is written to the output as "key".
Taking the kept documents in order of key is a uniform random sample of the filtered split, so
the token budget can be cut from that order later without filtering the whole split.

Output, under <language folder>/data/filtered/<split>/:
  part-FFF-RRRR.jsonl.gz   one line per kept document: id, url, key, text (paragraphs joined by "\n")
  part-FFF-RRRR.stats.json counts for that part
  stats.json               totals
  dropped_samples.jsonl    up to 300 examples per reason, for checking by eye

Run again with the same options to continue: finished parts are skipped.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import os
import re
import sys
import unicodedata
from collections import Counter
from multiprocessing import Pool
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
AUDIT_CONFIG = ROOT / "external" / "mixed_language_audit" / "mixed_language_audit_config.json"

SCRIPT_SHARE = 0.90        # condition 10: 90% script check
MAX_LATIN_WORDS = 2        # condition 12: brand names
FLORES_ANCHOR = 16         # length of the piece of a FLORES sentence looked up first
SAMPLES_PER_PART = 15
SAMPLES_TOTAL = 300

# Unicode blocks of each script (the name in the "script" column of languages.tsv).
SCRIPT_RANGES = {
    "Tamil": [(0x0B80, 0x0BFF), (0x11FC0, 0x11FFF)],
    "Malayalam": [(0x0D00, 0x0D7F)],
    "Devanagari": [(0x0900, 0x097F), (0xA8E0, 0xA8FF), (0x1CD0, 0x1CFF)],
    "Arabic": [(0x0600, 0x06FF), (0x0750, 0x077F), (0x08A0, 0x08FF), (0xFB50, 0xFDFF), (0xFE70, 0xFEFF)],
}

LETTER_RE = re.compile(r"[^\W\d_]")                  # one letter of any script (marks are not letters)
LATIN_RE = re.compile(r"[A-Za-z\u00C0-\u024F]")
SPACE_RE = re.compile(r"\s+")
SENTENCE_RE = re.compile(r"(?<=[.!?\u0964\u0965\u06D4\u061F])\s+")   # . ! ? danda, double danda, Urdu full stop, Arabic ?


def read_languages() -> dict[str, dict]:
    langs = {}
    for line in (SCRIPTS / "languages.tsv").read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        folder, cfg, script, lid, flores = line.split("\t")
        langs[folder] = {"folder": folder, "config": cfg, "script": script, "lid": lid, "flores": flores}
    return langs


def read_list(path: Path) -> list[str]:
    if not path.exists():
        return []
    return [l.strip() for l in path.read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")]


def class_of(ranges) -> str:
    return "".join(f"{chr(a)}-{chr(b)}" for a, b in ranges)


def doc_key(seed: int, doc_id: str) -> float:
    h = hashlib.blake2b(f"{seed}:{doc_id}".encode("utf-8"), digest_size=8).digest()
    return int.from_bytes(h, "big") / 2.0**64


def host_of(url: str) -> str:
    try:
        h = (urlsplit(url).hostname or "").lower()
    except ValueError:
        return ""
    return h[4:] if h.startswith("www.") else h


def squeeze(text: str) -> str:
    """Letters, marks and digits only, lower case: the form in which FLORES sentences are compared."""
    return "".join(ch for ch in unicodedata.normalize("NFC", text).lower() if unicodedata.category(ch)[0] in "LMN")


class Filter:
    def __init__(self, lang: dict, tools: Path):
        self.lang = lang
        cfg = json.loads(AUDIT_CONFIG.read_text(encoding="utf-8"))
        self.chunk_chars = int(cfg["chunk_chars"])
        self.min_segment_chars = int(cfg["min_segment_chars"])
        self.min_alpha = int(cfg["min_alpha"])
        self.min_confidence = float(cfg["min_confidence"])
        cls = class_of(SCRIPT_RANGES[lang["script"]])
        self.only_script_re = re.compile(f"[{cls}]+")
        self.mt_domains = set(read_list(SCRIPTS / "mt_domains.txt"))
        markers = read_list(SCRIPTS / "mt_markers.txt")
        self.mt_marker_re = re.compile("|".join(f"(?:{m})" for m in markers), re.IGNORECASE) if markers else None
        import fasttext
        fasttext.FastText.eprint = lambda *a, **k: None
        self.lid = fasttext.load_model(str(tools / "lid.176.bin"))
        self.target = "__label__" + lang["lid"]
        # FLORES sentences, squeezed; looked up through their first FLORES_ANCHOR characters.
        self.flores: dict[str, list[str]] = {}
        self.flores_short: set[str] = set()
        n = 0
        for part, ext in (("dev", "dev"), ("devtest", "devtest")):
            f = tools / "flores200_dataset" / part / f"{lang['flores']}.{ext}"
            for line in f.read_text(encoding="utf-8").splitlines():
                s = squeeze(line)
                if not s:
                    continue
                n += 1
                if len(s) < FLORES_ANCHOR:
                    self.flores_short.add(s)
                else:
                    self.flores.setdefault(s[:FLORES_ANCHOR], []).append(s)
        self.flores_count = n

    # -- step 1 ---------------------------------------------------------------------------------
    def machine_translated(self, url: str, text: str) -> str | None:
        host = host_of(url)
        if host:
            parts = host.split(".")
            for i in range(len(parts) - 1):
                if ".".join(parts[i:]) in self.mt_domains:
                    return "mt_domain"
        if self.mt_marker_re is not None and self.mt_marker_re.search(text):
            return "mt_marker"
        return None

    # -- steps 2 and 3 --------------------------------------------------------------------------
    def script_verdict(self, para: str) -> str:
        words = in_script = latin = 0
        for tok in para.split():
            letters = LETTER_RE.findall(tok)
            if not letters:
                continue
            words += 1
            if LATIN_RE.search(tok):
                latin += 1
            elif self.only_script_re.fullmatch("".join(letters)):
                in_script += 1
        if words == 0:
            return "no_words"
        if in_script < SCRIPT_SHARE * words:
            return "script"
        if latin > MAX_LATIN_WORDS:
            return "latin"
        return "ok"

    # -- step 4 ---------------------------------------------------------------------------------
    def judged(self, seg: str) -> bool:
        return len(seg) >= self.min_segment_chars and sum(1 for ch in seg if ch.isalpha()) >= self.min_alpha

    def segments(self, para: str) -> list[str]:
        seg = SPACE_RE.sub(" ", para).strip()
        if len(seg) > self.chunk_chars * 2:
            pieces = [seg[i:i + self.chunk_chars].strip() for i in range(0, len(seg), self.chunk_chars)]
        else:
            pieces = [seg]
        return [p for p in pieces if self.judged(p)]

    def labels(self, segs: list[str]) -> list[str]:
        """'target', 'other' or 'unsure' for each segment."""
        if not segs:
            return []
        labs, probs = self.lid.predict(segs, k=1)
        out = []
        for l, p in zip(labs, probs):
            if not l or float(p[0]) < self.min_confidence:
                out.append("unsure")
            else:
                out.append("target" if l[0] == self.target else "other")
        return out

    # -- step 5 ---------------------------------------------------------------------------------
    def flores_hits(self, sq: str) -> list[str]:
        hits = []
        if self.flores:
            a = FLORES_ANCHOR
            fl = self.flores
            for i in range(len(sq) - a + 1):
                cands = fl.get(sq[i:i + a])
                if cands:
                    for c in cands:
                        if sq.startswith(c, i):
                            hits.append(c)
        return hits

    def remove_flores(self, para: str, st: Counter) -> str | None:
        sq = squeeze(para)
        if sq in self.flores_short:
            st["flores_paragraphs_dropped"] += 1
            return None
        hits = self.flores_hits(sq)
        if not hits:
            if self.flores_short:
                sents = SENTENCE_RE.split(para)
                keep = [s for s in sents if squeeze(s) not in self.flores_short]
                if len(keep) != len(sents):
                    st["flores_sentences_removed"] += len(sents) - len(keep)
                    return " ".join(keep).strip() or None
            return para
        keep = []
        for s in SENTENCE_RE.split(para):
            ss = squeeze(s)
            if ss and any(h in ss or (len(ss) >= FLORES_ANCHOR and ss in h) for h in hits):
                st["flores_sentences_removed"] += 1
            else:
                keep.append(s)
        rest = " ".join(keep).strip()
        if not rest or self.flores_hits(squeeze(rest)):
            st["flores_paragraphs_dropped"] += 1      # the sentence could not be cut out cleanly
            return None
        return rest

    # -- one document ---------------------------------------------------------------------------
    def document(self, url: str, text: str, st: Counter, samples: dict) -> str | None:
        def sample(reason: str, piece: str):
            lst = samples.setdefault(reason, [])
            if len(lst) < SAMPLES_PER_PART:
                lst.append({"url": url, "text": piece[:600]})

        text = unicodedata.normalize("NFC", text or "")
        st["chars_in"] += len(text)
        reason = self.machine_translated(url or "", text)
        if reason:
            st["docs_dropped_" + reason] += 1
            sample(reason, text)
            return None

        paras = [p.strip() for p in text.split("\n")]
        paras = [p for p in paras if p]
        st["paragraphs_in"] += len(paras)
        passed = []
        for p in paras:
            v = self.script_verdict(p)
            if v == "ok":
                passed.append(p)
            else:
                st["paragraphs_dropped_" + v] += 1
                if v != "no_words":
                    sample("paragraph_" + v, p)
        if not passed:
            st["docs_dropped_nothing_left"] += 1
            return None

        segs_of = [self.segments(p) for p in passed]
        flat = [s for segs in segs_of for s in segs]
        labs = self.labels(flat)
        counts = Counter(labs)
        if counts["target"] + counts["other"] == 0:
            # Nothing long enough was labelled with confidence: judge the document as one piece.
            whole = SPACE_RE.sub(" ", " ".join(passed)).strip()[: self.chunk_chars * 4]
            lab = self.labels([whole])[0] if self.judged(whole) else "unsure"
            if lab != "target":
                st["docs_dropped_language_" + lab] += 1
                sample("doc_language_" + lab, whole)
                return None
        elif counts["target"] <= counts["other"]:
            st["docs_dropped_language_other"] += 1
            sample("doc_language_other", " ".join(passed))
            return None

        kept = []
        cur = 0
        for p, segs in zip(passed, segs_of):
            pl = labs[cur:cur + len(segs)]
            cur += len(segs)
            if "other" in pl:
                st["paragraphs_dropped_language_other"] += 1
                sample("paragraph_language_other", p)
                continue
            if "unsure" in pl:
                st["paragraphs_dropped_language_unsure"] += 1
                sample("paragraph_language_unsure", p)
                continue
            if not pl:
                st["paragraphs_kept_too_short_to_judge"] += 1
            p2 = self.remove_flores(p, st)
            if p2 is None:
                sample("flores", p)
                continue
            if p2 != p:
                sample("flores", p)
            kept.append(p2)
        if not kept:
            st["docs_dropped_nothing_left"] += 1
            return None
        out = "\n".join(kept)
        st["docs_kept"] += 1
        st["paragraphs_kept"] += len(kept)
        st["chars_kept"] += len(out)
        st["words_kept"] += len(out.split())
        return out


# ---------------------------------------------------------------------------------------------
_F: Filter | None = None
_A = None


def _init(lang, tools, a):
    global _F, _A
    _F = Filter(lang, Path(tools))
    _A = a


def _unit(job):
    import pyarrow.parquet as pq
    path, fi, rg, out_dir = job
    out = Path(out_dir) / f"part-{fi:03d}-{rg:04d}.jsonl.gz"
    stats_path = Path(out_dir) / f"part-{fi:03d}-{rg:04d}.stats.json"
    if stats_path.exists() and out.exists():
        return json.loads(stats_path.read_text(encoding="utf-8"))
    st: Counter = Counter()
    samples: dict = {}
    table = pq.ParquetFile(path).read_row_group(rg, columns=["id", "url", "text"])
    ids, urls, texts = (table.column(c).to_pylist() for c in ("id", "url", "text"))
    tmp = out.with_suffix(".tmp")
    with gzip.open(tmp, "wt", encoding="utf-8", compresslevel=4) as f:
        for doc_id, url, text in zip(ids, urls, texts):
            st["docs_in_split"] += 1
            key = doc_key(_A["seed"], doc_id)
            if key >= _A["fraction"]:
                continue
            st["docs_drawn"] += 1
            kept = _F.document(url, text, st, samples)
            if kept is not None:
                f.write(json.dumps({"id": doc_id, "url": url, "key": key, "text": kept}, ensure_ascii=False) + "\n")
    os.replace(tmp, out)
    res = {"stats": dict(st), "samples": samples}
    stats_path.write_text(json.dumps(res, ensure_ascii=False), encoding="utf-8")
    return res


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("language", help="folder name from scripts/languages.tsv, for example Tamil_model_new")
    ap.add_argument("--split", choices=["train", "test"], default="train")
    ap.add_argument("--fraction", type=float, default=1.0, help="share of the documents to draw (by hashed id)")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--workers", type=int, default=int(os.environ.get("SLURM_CPUS_PER_TASK", "4")))
    ap.add_argument("--out", type=Path, default=None, help="output folder (default <language>/data/filtered/<split>)")
    ap.add_argument("--max-parts", type=int, default=0, help="only the first N row groups (for tests)")
    a = ap.parse_args()

    import pyarrow.parquet as pq
    lang = read_languages()[a.language]
    raw = ROOT / a.language / "data" / "raw" / "fineweb2" / "data" / lang["config"] / a.split
    files = sorted(raw.glob("*.parquet"))
    if not files:
        sys.exit(f"no parquet files in {raw}")
    out_dir = a.out or (ROOT / a.language / "data" / "filtered" / a.split)
    out_dir.mkdir(parents=True, exist_ok=True)
    jobs = [(str(p), fi, rg, str(out_dir)) for fi, p in enumerate(files) for rg in range(pq.ParquetFile(p).num_row_groups)]
    if a.max_parts:
        jobs = jobs[: a.max_parts]
    opts = {"seed": a.seed, "fraction": a.fraction}
    print(f"{a.language} {a.split}: {len(files)} files, {len(jobs)} row groups, fraction {a.fraction}, seed {a.seed}, "
          f"{a.workers} workers -> {out_dir}", flush=True)

    total: Counter = Counter()
    samples: dict = {}
    with Pool(a.workers, initializer=_init, initargs=(lang, ROOT / "tools", opts)) as pool:
        for n, res in enumerate(pool.imap_unordered(_unit, jobs), 1):
            total.update(res["stats"])
            for reason, lst in res["samples"].items():
                have = samples.setdefault(reason, [])
                have.extend(lst[: max(0, SAMPLES_TOTAL - len(have))])
            if n % 50 == 0 or n == len(jobs):
                print(f"  {n}/{len(jobs)} row groups; drawn {total['docs_drawn']}, kept {total['docs_kept']} documents, "
                      f"{total['words_kept']} words", flush=True)

    f0 = Filter(lang, ROOT / "tools")
    summary = {
        "language": a.language, "config": lang["config"], "split": a.split, "fraction": a.fraction, "seed": a.seed,
        "row_groups": len(jobs), "script_share": SCRIPT_SHARE, "max_latin_words": MAX_LATIN_WORDS,
        "lid_model": "lid.176.bin", "lid_label": lang["lid"], "min_segment_chars": f0.min_segment_chars,
        "min_alpha": f0.min_alpha, "min_confidence": f0.min_confidence, "chunk_chars": f0.chunk_chars,
        "flores_sentences": f0.flores_count, "mt_domains": len(f0.mt_domains),
        "mt_markers": len(read_list(SCRIPTS / "mt_markers.txt")), "counts": dict(sorted(total.items())),
    }
    (out_dir / "stats.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    with (out_dir / "dropped_samples.jsonl").open("w", encoding="utf-8") as f:
        for reason in sorted(samples):
            for s in samples[reason]:
                f.write(json.dumps({"reason": reason, **s}, ensure_ascii=False) + "\n")
    print(json.dumps(summary["counts"], indent=1))


if __name__ == "__main__":
    main()
