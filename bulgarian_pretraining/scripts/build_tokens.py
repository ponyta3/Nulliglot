"""Remove duplicates, split by document and write token-id files for continued pre-training.

    python build_tokens.py <clean_dir> <model_dir> <out_dir> [--limit-docs N]

Reads <clean_dir>/<source>/pages.jsonl (clean_wiki.py, clean_parlamint.py).

Duplicates
- A document whose whole text was already seen is dropped.
- A paragraph of 20 or more Bulgarian words that was already seen anywhere in the corpus is
  dropped (repeated formulae in the transcripts, text copied between articles). Documents left
  with fewer than 50 Bulgarian words are dropped.

Split: each document goes to one split by a hash of "<source>/<id>": 98% train, 1% validation,
1% test. Whole documents are held out.

Tokens: the tokenizer of the model in <model_dir> (bul_100m; 128,256 ids, so 32-bit integers).
Each document is stored as <|begin_of_text|>, its tokens, <|end_of_text|>, and the documents
of a split are in a random order fixed by the seed. For every split:
  <split>.bin, <split>.idx.npy (document starts, plus the total length), and once meta.json.
A document that contains a special token of the tokenizer stops the script.
"""
import argparse, glob, hashlib, json, os, random, sys, time
import numpy as np
from tokenizers import Tokenizer
from bgtext import nwords


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()


def split_of(key):
    b = int(hashlib.sha1(key.encode("utf-8")).hexdigest(), 16) % 100
    return "val" if b == 0 else "test" if b == 1 else "train"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("clean_dir"); ap.add_argument("model_dir"); ap.add_argument("out_dir")
    ap.add_argument("--limit-docs", type=int, default=0, help="documents per source (for tests)")
    ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args()
    os.makedirs(a.out_dir, exist_ok=True)
    if os.path.exists(os.path.join(a.out_dir, "meta.json")): sys.exit(f"{a.out_dir} already holds token files")
    tok_file = os.path.join(a.model_dir, "tokenizer.json")
    tok = Tokenizer.from_file(tok_file)
    BOS, EOS = tok.token_to_id("<|begin_of_text|>"), tok.token_to_id("<|end_of_text|>")
    first_special = min(i for t, i in tok.get_vocab(with_added_tokens=True).items() if t.startswith("<|") and i >= 128000)
    assert BOS == first_special, (BOS, first_special)

    # ---- duplicates and split
    seen_doc, seen_par = set(), set()
    docs = {"train": [], "val": [], "test": []}
    report = {}
    for path in sorted(glob.glob(os.path.join(a.clean_dir, "*", "pages.jsonl"))):
        src = os.path.basename(os.path.dirname(path))
        r = report.setdefault(src, {"read": 0, "duplicate documents": 0, "duplicate paragraphs": 0,
                                    "too short after duplicates": 0, "kept": 0, "words": 0})
        for line in open(path, encoding="utf-8"):
            if a.limit_docs and r["read"] >= a.limit_docs: break
            d = json.loads(line); r["read"] += 1
            h = hashlib.sha1(d["text"].encode("utf-8")).digest()
            if h in seen_doc: r["duplicate documents"] += 1; continue
            seen_doc.add(h)
            paras = []
            for p in d["text"].split("\n\n"):
                if nwords(p) >= 20:
                    hp = hashlib.sha1(" ".join(p.split()).lower().encode("utf-8")).digest()[:12]
                    if hp in seen_par: r["duplicate paragraphs"] += 1; continue
                    seen_par.add(hp)
                paras.append(p)
            text = "\n\n".join(paras); w = nwords(text)
            if w < 50: r["too short after duplicates"] += 1; continue
            r["kept"] += 1; r["words"] += w
            docs[split_of(f"{src}/{d['id']}")].append((src, text, w))
    for src, r in report.items(): print(src, r, flush=True)

    # ---- tokens
    meta = {"model": os.path.abspath(a.model_dir), "tokenizer_sha256": sha256(tok_file),
            "vocab_size": tok.get_vocab_size(with_added_tokens=True), "bos": BOS, "eos": EOS, "dtype": "uint32",
            "seed": a.seed, "limit_docs": a.limit_docs, "duplicates": report, "splits": {}}
    for split, items in docs.items():
        t0 = time.time()
        random.Random(f"{a.seed}-{split}").shuffle(items)
        starts, n = [], 0
        stats = {"docs": 0, "tokens": 0, "chars": 0, "words": 0, "sources": {}}
        with open(os.path.join(a.out_dir, split + ".bin"), "wb") as o:
            for i in range(0, len(items), 2000):
                chunk = items[i:i + 2000]
                for (src, text, w), e in zip(chunk, tok.encode_batch([t for _, t, _ in chunk], add_special_tokens=False)):
                    ids = np.asarray(e.ids, dtype=np.int64)
                    if ids.size == 0 or ids.max() >= first_special:
                        sys.exit(f"{src}: empty document, or a special token inside a document")
                    starts.append(n)
                    np.concatenate(([BOS], ids, [EOS])).astype(np.uint32).tofile(o)
                    n += ids.size + 2
                    s = stats["sources"].setdefault(src, {"docs": 0, "tokens": 0, "words": 0})
                    for dct in (s, stats):
                        dct["docs"] += 1; dct["tokens"] += ids.size + 2; dct["words"] += w
                    stats["chars"] += len(text)
        idx = np.asarray(starts + [n], dtype=np.int64)
        np.save(os.path.join(a.out_dir, split + ".idx.npy"), idx)
        d = np.fromfile(os.path.join(a.out_dir, split + ".bin"), dtype=np.uint32)
        assert d.size == idx[-1] == stats["tokens"]
        assert (d[idx[:-1]] == BOS).all() and (d[idx[1:] - 1] == EOS).all()
        assert int((d == BOS).sum()) == int((d == EOS).sum()) == stats["docs"]
        meta["splits"][split] = stats
        print(f"{split}: {stats['docs']} documents, {stats['words']} words, {stats['tokens']} tokens "
              f"({stats['tokens'] / max(1, stats['words']):.2f} per word), {time.time() - t0:.0f} s", flush=True)
    json.dump(meta, open(os.path.join(a.out_dir, "meta.json"), "w"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main()
