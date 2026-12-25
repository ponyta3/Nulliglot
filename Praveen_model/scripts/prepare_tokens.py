#!/usr/bin/env python3
"""Turn the filtered text of one language into Gemma 3 token ids and cut the token budget
(Praveen_model/CLAUDE.md, conditions 4, 6, 8 and 10). The same code runs for every language.

    python prepare_tokens.py <language folder> [--train-tokens 100000000] [--val-tokens 1000000]

The tokenizer is tokenizer/gemma-3-1b-pt/tokenizer.json (google/gemma-3-1b-pt, files only, no
weights). No tokenizer is trained.

Each document is stored as: <bos>, its tokens, <eos>.

Random sample: filter_corpus.py gave every document a number ("key") from a hash of the seed
and its id. The kept train documents are taken in order of that number, which is a uniform
random order:
  1. the first documents, until they hold at least --val-tokens tokens, are the held-out slice
     (val). They are never trained on. Whole documents only.
  2. the following documents are the training text, until exactly --train-tokens tokens. The
     last document is cut short so that the count is exact.
The test split (FineWeb-2's own test split, filtered) is tokenized whole and kept for the final
evaluation.

Writes to <language folder>/data/tokens/gemma-3-1b-pt/:
  train.bin, val.bin, test.bin   token ids, one document after the other, 32-bit integers
  <split>.idx.npy                where each document starts, plus the total length at the end
  <split>.ids.txt                the FineWeb-2 id of each document, in the same order
  meta.json                      counts, and the SHA-256 of the tokenizer file and of each .bin

A document is left out (and counted) when its text produces one of the tokens <pad>, <eos>,
<bos> or <unk>, for example because the page holds the literal string "<eos>".
"""
from __future__ import annotations
import argparse, gzip, hashlib, json, os, sys, time
from pathlib import Path

import numpy as np
from tokenizers import Tokenizer

ROOT = Path(__file__).resolve().parent.parent
TOKENIZER = ROOT / "tokenizer" / "gemma-3-1b-pt" / "tokenizer.json"
PAD, EOS, BOS, UNK = 0, 1, 2, 3
VOCAB = 262144
BATCH_CHARS = 20_000_000


def sha256(path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def read_docs(folder: Path) -> list[tuple[float, str, str]]:
    docs = []
    for p in sorted(folder.glob("part-*.jsonl.gz")):
        with gzip.open(p, "rt", encoding="utf-8") as f:
            for line in f:
                d = json.loads(line)
                docs.append((d["key"], d["id"], d["text"]))
    docs.sort(key=lambda d: (d[0], d[1]))
    return docs


def batches(docs, start):
    i = start
    while i < len(docs):
        j, chars = i, 0
        while j < len(docs) and (chars < BATCH_CHARS or j == i):
            chars += len(docs[j][2]); j += 1
        yield i, docs[i:j]
        i = j


class Writer:
    def __init__(self, out: Path, name: str):
        self.out, self.name = out, name
        self.f = open(out / f"{name}.bin", "wb")
        self.idx, self.ids, self.n = [0], [], 0
        self.chars = self.words = 0

    def add(self, doc_id: str, text: str, arr: np.ndarray):
        arr.astype(np.uint32).tofile(self.f)
        self.n += len(arr); self.idx.append(self.n); self.ids.append(doc_id)
        self.chars += len(text); self.words += len(text.split())

    def close(self) -> dict:
        self.f.close()
        np.save(self.out / f"{self.name}.idx.npy", np.asarray(self.idx, dtype=np.int64))
        (self.out / f"{self.name}.ids.txt").write_text("\n".join(self.ids) + "\n", encoding="utf-8")
        return {"tokens": self.n, "documents": len(self.ids), "chars": self.chars, "words": self.words,
                "sha256": sha256(self.out / f"{self.name}.bin")}


def encode(tok, part):
    """Token arrays (with <bos> and <eos>) for a batch of documents; None for a document with a reserved token."""
    out = []
    for enc in tok.encode_batch([d[2] for d in part], add_special_tokens=False):
        a = np.asarray(enc.ids, dtype=np.int64)
        if len(a) == 0 or a.min() <= UNK or a.max() >= VOCAB:
            out.append(None)
        else:
            out.append(np.concatenate(([BOS], a, [EOS])))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("language")
    ap.add_argument("--train-tokens", type=int, default=100_000_000)
    ap.add_argument("--val-tokens", type=int, default=1_000_000)
    a = ap.parse_args()
    t0 = time.time()
    tok = Tokenizer.from_file(str(TOKENIZER))
    assert tok.token_to_id("<bos>") == BOS and tok.token_to_id("<eos>") == EOS and tok.token_to_id("<pad>") == PAD and tok.token_to_id("<unk>") == UNK
    base = ROOT / a.language / "data"
    out = base / "tokens" / "gemma-3-1b-pt"
    out.mkdir(parents=True, exist_ok=True)
    meta = {"language": a.language, "tokenizer": "google/gemma-3-1b-pt", "tokenizer_sha256": sha256(TOKENIZER),
            "vocab_size": VOCAB, "bos": BOS, "eos": EOS, "pad": PAD, "dtype": "uint32",
            "train_tokens_wanted": a.train_tokens, "val_tokens_wanted": a.val_tokens, "splits": {}}

    docs = read_docs(base / "filtered" / "train")
    fstats = json.loads((base / "filtered" / "train" / "stats.json").read_text(encoding="utf-8"))
    print(f"{a.language}: {len(docs)} filtered train documents (seed {fstats['seed']}, share drawn {fstats['fraction']})", flush=True)
    val, train = Writer(out, "val"), Writer(out, "train")
    skipped = used = 0
    cut_doc = None
    done = False
    for start, part in batches(docs, 0):
        for (key, doc_id, text), arr in zip(part, encode(tok, part)):
            used += 1
            if arr is None:
                skipped += 1
                continue
            if val.n < a.val_tokens:
                val.add(doc_id, text, arr)
                continue
            room = a.train_tokens - train.n
            if len(arr) >= room:
                train.add(doc_id, text, arr[:room])
                cut_doc = {"id": doc_id, "tokens_of_document": int(len(arr)), "tokens_used": int(room)}
                done = True
                break
            train.add(doc_id, text, arr)
        print(f"  {used}/{len(docs)} documents read; val {val.n} tokens, train {train.n} tokens; {time.time()-t0:.0f}s", flush=True)
        if done:
            break
    if not done:
        sys.exit(f"NOT ENOUGH TEXT: only {train.n} training tokens from {len(docs)} documents; filter a larger share")
    meta["splits"]["val"], meta["splits"]["train"] = val.close(), train.close()
    assert meta["splits"]["train"]["tokens"] == a.train_tokens
    meta["train_sampling"] = {
        "order": "ascending key (hash of seed and document id), a uniform random order",
        "filtered_documents_available": len(docs), "documents_read": used,
        "documents_left_out_reserved_token": skipped, "last_document_cut": cut_doc,
        "share_of_split_drawn_by_filter": fstats["fraction"], "last_key_used": docs[used - 1][0],
    }

    tdocs = read_docs(base / "filtered" / "test")
    test = Writer(out, "test"); tskip = 0
    for start, part in batches(tdocs, 0):
        for (key, doc_id, text), arr in zip(part, encode(tok, part)):
            if arr is None:
                tskip += 1
            else:
                test.add(doc_id, text, arr)
    meta["splits"]["test"] = test.close()
    meta["splits"]["test"]["documents_left_out_reserved_token"] = tskip
    # No document of the held-out slice or of the test split may be in the training text.
    tr = set(train.ids)
    assert not tr & set(val.ids) and not tr & set(test.ids), "overlap between splits"
    for name in ("train", "val", "test"):
        s = meta["splits"][name]
        s["tokens_per_word"] = round(s["tokens"] / max(1, s["words"]), 4)
    (out / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    # Check: the stored ids of the first training document decode back to its text.
    idx = np.load(out / "train.idx.npy")
    first = np.fromfile(out / "train.bin", dtype=np.uint32, count=int(idx[1]))
    d0 = next(d for d in docs if d[1] == train.ids[0])
    back = tok.decode(first[1:-1].tolist(), skip_special_tokens=False)
    print("first training document decodes back to its text:", back == d0[2], flush=True)
    print(json.dumps({k: v for k, v in meta.items() if k in ("splits", "train_sampling")}, ensure_ascii=False, indent=1))
    print(f"done in {time.time()-t0:.0f}s")


if __name__ == "__main__":
    main()
