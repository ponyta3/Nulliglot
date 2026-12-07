"""Passage tasks for the instruction model, built from the strict corpus by fixed rules.

    python make_passage_tasks.py <final_dir> <tokenizer_dir> <out_dir> [--limit-docs N]

This is the data for the first goal of the instruction model: answer from a passage given in
the prompt. Every row holds a passage of real corpus text (the input), one fixed Tamil
instruction line, and an answer that is copied out of the passage (or, for the headline task,
the headline the news item was published with). No text is generated and nothing is translated.

Tasks
    copy                 the whole passage, unchanged
    first_sentence       its first sentence          last_sentence     its last sentence
    first_words          its first three words       last_words        its last three words
    sentence_with_word   the one sentence that holds a given word
    next_sentence        the sentence after a given sentence
    prev_sentence        the sentence before a given sentence
    headline             (Wikinews only) the headline of a news item, given its text
  Only as extra training rows (--extra), added on 7 Dec 2026 so that the model learns to find
  a short piece of a passage from a question-like line, which is what a free question about a
  passage needs:
    fill_blank           a sentence of the passage is given with one to three words replaced
                         by a line; the answer is the missing words
    word_after           two words that follow each other in the passage are given; the answer
                         is the word after them

Each task has two instruction wordings (INSTRUCTIONS); a row takes one of them by a hash.

Passages
- A passage is 2 to 8 sentences in a row from one paragraph, 25 to 200 words in all. Longer
  passages are preferred; most stretches of sentences that can be cut without doubt are short.
- The tasks are only right if the sentences are cut right, so only sentences that can be cut
  without doubt are used (see `clean_sentences`): the sentence ends in . ? or !, has no other
  such mark inside it (this leaves out initials, abbreviations, numbers like "1.5" and "..."),
  starts with a Tamil letter, has 4 to 40 words, passes the corpus rule for Tamil text, has no
  malformed Tamil word, only ordinary characters, and balanced quotation marks and brackets.
  The sentence before it must also end like a real sentence (its last word has three or more
  Tamil letters and is not a title such as திரு or டாக்டர்), so a piece that follows an initial
  is never taken for a sentence. Text that does not meet this is simply not used: the corpus
  has far more text than is needed.
- Around these sentences the row may also carry up to 100 words of the text before and after
  them from the same paragraph, so that passages are longer and the answer is not always at
  the edge. This surrounding text only has to be readable Tamil; no answer is taken from it.
  "First" tasks get it only after the sentences, "last" tasks only before, copy gets none.
- All sentences of a passage are different from each other, and a sentence that is named in
  the instruction occurs once in the whole input, so "the sentence after ..." has one answer. The word of sentence_with_word is a Tamil word of four or more letters (vowel
  signs not counted) that occurs once in the passage, also when looked for inside longer words.

Split and balance
- Documents keep the split of the base model (`make_split.split_of`): training rows come only
  from training documents, validation rows from validation documents, test rows from test
  documents. The test documents were never trained on, by the base model either.
- Up to PER_DOC passages are cut from a document, at random places that do not overlap.
  Documents are then visited in rounds, one passage per document per round, until the target
  number of rows is reached, so the rows are spread over as many documents as possible and a
  long book cannot fill the data.
- Tasks are dealt out to reach the shares in WEIGHTS; a passage that cannot carry the task
  whose turn it is (for example it has only two sentences) gets the next task that is short.
- Everything depends only on SEED and the file paths, so a second run writes the same files.

Writes <out_dir>/train.jsonl, val.jsonl, test.jsonl (id, task, instruction, input, output,
doc, tokens), STATS.tsv (rows per split, task and source) and samples.txt (rows to read by eye).
"""
import argparse, collections, glob, hashlib, json, os, random, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from textutil import TAW, is_tamil, badshape_share, tidy
from make_split import split_of

SEED = 795
PER_DOC = {"train": 12, "val": 60, "test": 60}
TARGET = {"train": 36000, "val": 1800, "test": 1800}          # headline rows come on top
WEIGHTS = {"copy": 4, "first_sentence": 4, "last_sentence": 4, "sentence_with_word": 10,
           "next_sentence": 5, "prev_sentence": 5, "first_words": 2, "last_words": 2}
MAX_TOKENS = 900

INSTRUCTIONS = {
    "copy": ["பின்வரும் பத்தியை எந்த மாற்றமும் இல்லாமல் அப்படியே எழுதுக.",
             "கீழே உள்ள பத்தியை ஒரு சொல்லும் மாறாமல் மீண்டும் எழுதுக."],
    "first_sentence": ["பின்வரும் பத்தியின் முதல் வாக்கியத்தை மட்டும் எழுதுக.",
                       "கீழே உள்ள பத்தியில் முதலில் வரும் வாக்கியம் எது? அதை மட்டும் எழுதுக."],
    "last_sentence": ["பின்வரும் பத்தியின் கடைசி வாக்கியத்தை மட்டும் எழுதுக.",
                      "கீழே உள்ள பத்தியில் இறுதியாக வரும் வாக்கியம் எது? அதை மட்டும் எழுதுக."],
    "first_words": ["பின்வரும் பத்தியின் முதல் மூன்று சொற்களை மட்டும் எழுதுக.",
                    "கீழே உள்ள பத்தி எந்த மூன்று சொற்களுடன் தொடங்குகிறது? அவற்றை மட்டும் எழுதுக."],
    "last_words": ["பின்வரும் பத்தியின் கடைசி மூன்று சொற்களை மட்டும் எழுதுக.",
                   "கீழே உள்ள பத்தி எந்த மூன்று சொற்களுடன் முடிகிறது? அவற்றை மட்டும் எழுதுக."],
    "sentence_with_word": ["பின்வரும் பத்தியில் “{x}” என்ற சொல் இடம்பெறும் வாக்கியத்தை மட்டும் எழுதுக.",
                           "கீழே உள்ள பத்தியில் “{x}” என்னும் சொல் எந்த வாக்கியத்தில் வருகிறது? அந்த வாக்கியத்தை மட்டும் எழுதுக."],
    "next_sentence": ["பின்வரும் பத்தியில் “{x}” என்ற வாக்கியத்தை அடுத்து வரும் வாக்கியத்தை மட்டும் எழுதுக.",
                      "கீழே உள்ள பத்தியில் “{x}” என்ற வாக்கியத்திற்குப் பின் எந்த வாக்கியம் வருகிறது? அதை மட்டும் எழுதுக."],
    "prev_sentence": ["பின்வரும் பத்தியில் “{x}” என்ற வாக்கியத்திற்கு முன் வரும் வாக்கியத்தை மட்டும் எழுதுக.",
                      "கீழே உள்ள பத்தியில் “{x}” என்ற வாக்கியத்திற்கு முன் எந்த வாக்கியம் வருகிறது? அதை மட்டும் எழுதுக."],
    "fill_blank": ["பின்வரும் பத்தியைப் படித்து, இந்த வாக்கியத்தில் கோடிட்ட இடத்தில் வர வேண்டிய சொல்லை அல்லது சொற்களை மட்டும் எழுதுக: “{x}”",
                   "கீழே உள்ள பத்தியின்படி, இந்த வாக்கியத்தின் கோடிட்ட இடத்தை நிரப்பும் சொல் அல்லது சொற்கள் எவை? அவற்றை மட்டும் எழுதுக: “{x}”"],
    "word_after": ["பின்வரும் பத்தியில் “{x}” என்ற சொற்களை அடுத்து வரும் சொல்லை மட்டும் எழுதுக.",
                   "கீழே உள்ள பத்தியில் “{x}” என்ற சொற்களுக்குப் பின் எந்தச் சொல் வருகிறது? அதை மட்டும் எழுதுக."],
    "headline": ["பின்வரும் செய்திக்கு ஒரு தலைப்பு எழுதுக.",
                 "கீழே உள்ள செய்திக்குப் பொருத்தமான தலைப்பை எழுதுக."],
}

BASE = re.compile(r"[அ-ஹ]")                      # Tamil vowels and consonants (no signs)
TAMIL_WORD = re.compile(r"^[஀-௿]+$")
ALLOWED = re.compile(r"^[஀-௿A-Za-z0-9 ,;:\-–—'\"‘’“”()%/.?!]+$")
INNER_END = re.compile(r"[.?!…]")
TITLES = {"திரு", "திருமதி", "செல்வி", "டாக்டர்", "முனைவர்", "பேரா", "புலவர்", "பண்டித", "வித்துவான்", "தோழர்"}
CUT = re.compile(r"(?<=[.?!])\s+")
PLAIN_WORD = re.compile(r"^(?:[஀-௿]+|[0-9]+)$")        # a Tamil word or a number, no punctuation
TRAIL = ",;:.?!'\"’”)"


def h(s):
    return int(hashlib.sha1(s.encode("utf-8")).hexdigest(), 16)


def real_end(piece):
    """True when the piece ends like a sentence, not like an initial, a number or a title."""
    if piece[-1:] not in ".?!": return False
    w = piece.split()
    last = w[-1].rstrip(".?!").strip("'\"‘’“”()") if w else ""
    return len(w) >= 2 and len(BASE.findall(last)) >= 3 and not re.search(r"\d", last) and last not in TITLES


def is_clean(s):
    n = len(s.split())
    return (4 <= n <= 40 and s[-1] in ".?!" and not INNER_END.search(s[:-1]) and BASE.match(s)
            and ALLOWED.match(s) is not None and is_tamil(s) and badshape_share(s) == 0
            and s.count('"') % 2 == 0 and s.count("'") % 2 == 0 and s.count("“") == s.count("”")
            and s.count("‘") == s.count("’") and s.count("(") == s.count(")"))


def clean_runs(par):
    """The pieces of a paragraph, and the runs of sentences in it that can be cut without doubt
    (each run is a list of positions in the pieces)."""
    pieces = CUT.split(par)
    runs, cur = [], []
    for i, p in enumerate(pieces):
        ok = is_clean(p) and real_end(p) and (i == 0 or real_end(pieces[i - 1]))
        if ok: cur.append(i)
        else:
            if len(cur) >= 2: runs.append(cur)
            cur = []
    if len(cur) >= 2: runs.append(cur)
    return pieces, runs


def context(pieces, start, step, budget):
    """Text next to a passage, taken piece by piece away from it, up to `budget` words. It only
    has to be readable Tamil text; it stops at the first piece that is not."""
    out, n, i = [], 0, start
    while 0 <= i < len(pieces):
        p = pieces[i]; k = len(p.split())
        if not (k <= 60 and n + k <= budget and ALLOWED.match(p) and is_tamil(p) and badshape_share(p) == 0): break
        out.append(p); n += k; i += step
    return out[::-1] if step < 0 else out


def windows(doc_text, rng, per_doc):
    """Up to per_doc passages of one document: the sentences, and the text before and after
    them. The sentences of two passages never overlap; their surrounding text may."""
    units = [tidy(x) for x in doc_text.split("\n")]
    units = [u for u in units if len(u.split()) >= 25]
    rng.shuffle(units)
    out = []
    for u in units[:per_doc * 6]:
        if len(u) > 6000:                                   # a long page: look at one part of it
            a = rng.randrange(0, len(u) - 6000)
            part = CUT.split(u[a:a + 6000])
            u = " ".join(part[1:-1])                        # the cut-off first and last pieces go
        pieces, runs = clean_runs(u)
        for run in runs:
            i = 0
            while i + 2 <= len(run):
                k = max(rng.randint(2, 8), rng.randint(2, 8))    # longer passages are preferred
                w = [pieces[j] for j in run[i:i + k]]
                while len(w) > 2 and sum(len(s.split()) for s in w) > 200: w = w[:-1]
                words = sum(len(s.split()) for s in w)
                if 25 <= words <= 200 and len(set(w)) == len(w):
                    a, b = run[i], run[i] + len(w) - 1
                    out.append({"sents": w, "pre": context(pieces, a - 1, -1, rng.randint(0, 100)),
                                "post": context(pieces, b + 1, 1, rng.randint(0, 100))})
                i += len(w) + 1                             # one sentence is left between passages
            if len(out) >= per_doc * 3: break
        if len(out) >= per_doc * 3: break
    rng.shuffle(out)
    return out[:per_doc]


def three_words(tokens):
    w = [t.strip(",;:.?!'\"‘’“”()") for t in tokens]
    return " ".join(w) if all(TAMIL_WORD.match(x) for x in w) else None


def build(task, win, rng):
    """(x, input, output) for a task on a passage, or None when the passage cannot carry the
    task. Tasks that ask for a place in the passage (first, last) get surrounding text only on
    the other side; tasks that name a word or a sentence get it on both sides; copy gets none."""
    sents = win["sents"]
    pre, post = " ".join(win["pre"]), " ".join(win["post"])
    core = " ".join(sents)
    if task == "copy": return "", core, core
    if task in ("first_sentence", "first_words"): text = (core + " " + post).strip()
    elif task in ("last_sentence", "last_words"): text = (pre + " " + core).strip()
    else: text = (pre + " " + core + " " + post).strip()
    r = answer(task, sents, text, rng)
    if r and task.endswith("sentence") and text.count(r[1]) != 1: return None   # answer sentence occurs once
    return (r[0], text, r[1]) if r else None


def answer(task, sents, text, rng):
    if task == "first_sentence": return "", sents[0]
    if task == "last_sentence": return "", sents[-1]
    if task == "first_words":
        o = three_words(text.split()[:3]); return ("", o) if o else None
    if task == "last_words":
        o = three_words(text.split()[-3:]); return ("", o) if o else None
    if task == "sentence_with_word":
        cand = []
        for s in sents:
            for t in s.split():
                t = t.strip(",;:.?!'\"‘’“”()")
                if TAMIL_WORD.match(t) and len(BASE.findall(t)) >= 4 and text.count(t) == 1: cand.append((t, s))
        if not cand: return None
        return rng.choice(sorted(cand))
    if task == "fill_blank":
        cand = {1: [], 2: [], 3: []}
        for s in sents:
            t = s.split()
            if len(t) < 6 or text.count(s) != 1: continue
            for n in (1, 2, 3):
                for i in range(len(t) - n + 1):
                    last = t[i + n - 1].rstrip(TRAIL)
                    words = t[i:i + n - 1] + [last]
                    if not all(PLAIN_WORD.match(w) for w in words): continue
                    if not any(w.isdigit() or len(BASE.findall(w)) >= 4 for w in words): continue
                    span = " ".join(words)
                    if text.count(span) != 1: continue
                    blank = " ".join(t[:i] + ["______" + t[i + n - 1][len(last):]] + t[i + n:])
                    cand[n].append((blank, span))
        sizes = [n for n in cand if cand[n]]
        if not sizes: return None
        return rng.choice(sorted(cand[rng.choice(sizes)]))
    if task == "word_after":
        t = " ".join(sents).split(); cand = []
        for i in range(len(t) - 2):
            c = t[i + 2].rstrip(TRAIL)
            if TAMIL_WORD.match(t[i]) and TAMIL_WORD.match(t[i + 1]) and PLAIN_WORD.match(c) \
                    and text.count(t[i] + " " + t[i + 1]) == 1:
                cand.append((t[i] + " " + t[i + 1], c))
        return rng.choice(sorted(cand)) if cand else None
    if len(sents) < 3: return None
    idx = [i for i in range(len(sents) - 1)] if task == "next_sentence" else [i for i in range(1, len(sents))]
    idx = [i for i in idx if len(sents[i].split()) <= 20 and "“" not in sents[i] and "”" not in sents[i]
           and text.count(sents[i]) == 1]
    if not idx: return None
    i = rng.choice(idx)
    return sents[i], sents[i + 1] if task == "next_sentence" else sents[i - 1]


def headline_row(text):
    """(body, headline) of a Wikinews item, or None."""
    lines = [tidy(x) for x in text.split("\n") if x.strip()]
    if len(lines) < 2: return None
    title, body = lines[0], []
    if not (3 <= len(title.split()) <= 20 and is_tamil(title) and ALLOWED.match(title)): return None
    for p in lines[1:]:
        if not (is_tamil(p) and ALLOWED.match(p) and badshape_share(p) == 0): break
        if sum(len(x.split()) for x in body) + len(p.split()) > 300: break
        body.append(p)
    words = sum(len(x.split()) for x in body)
    return ("\n".join(body), title.rstrip(".")) if words >= 30 and title not in body[0] else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("final_dir"); ap.add_argument("tokenizer_dir"); ap.add_argument("out_dir")
    ap.add_argument("--limit-docs", type=int, default=0)
    ap.add_argument("--extra", default="", help="more training rows of tasks, as task=rows[,task=rows] (for example "
                    "last_words=6000,fill_blank=10000); written to train_extra_<task>.jsonl, the other files stay the same")
    a = ap.parse_args()
    from tokenizers import Tokenizer
    tok = Tokenizer.from_file(os.path.join(a.tokenizer_dir, "tokenizer.json"))
    ntok = lambda s: len(tok.encode(s, add_special_tokens=False).ids)
    os.makedirs(a.out_dir, exist_ok=True)

    docs = {"train": [], "val": [], "test": []}
    heads = {"train": [], "val": [], "test": []}
    for d in sorted(glob.glob(os.path.join(a.final_dir, "*", ""))):
        src = os.path.basename(d[:-1])
        files = sorted(glob.glob(d + "*.txt"))
        if a.limit_docs: files = files[:a.limit_docs]
        for f in files:
            rel = src + "/" + os.path.basename(f)
            sp = split_of(rel)
            text = open(f, encoding="utf-8").read()
            if src == "wikinews":
                hr = headline_row(text)
                if hr: heads[sp].append((rel, hr))
                text = "\n".join(text.split("\n")[1:])       # the headline is not passage text
            w = windows(text, random.Random(h(rel) + SEED), PER_DOC[sp])
            if w: docs[sp].append((rel, w))
        print(src, "read", flush=True)

    stats = collections.Counter(); samples = []
    total_w = sum(WEIGHTS.values())
    for sp in ("train", "val", "test"):
        rng = random.Random(SEED + len(sp))
        order = sorted(docs[sp]); rng.shuffle(order)
        quota = {t: TARGET[sp] * w // total_w for t, w in WEIGHTS.items()}
        left = dict(quota); rows = []
        for r in range(PER_DOC[sp]):
            for rel, wins in order:
                if r >= len(wins) or not any(left.values()): continue
                for task in sorted(left, key=lambda t: -left[t] / quota[t]):
                    if left[task] <= 0: break
                    b = build(task, wins[r], rng)
                    if b is None: continue
                    rid = "%s-%s-%d" % (task, rel, r)
                    ins = INSTRUCTIONS[task][h(rid) % 2].replace("{x}", b[0])
                    row = {"id": rid, "task": task, "instruction": ins, "input": b[1],
                           "output": b[2], "doc": rel}
                    row["tokens"] = ntok(ins) + ntok(row["input"]) + ntok(row["output"])
                    if row["tokens"] > MAX_TOKENS: continue
                    rows.append(row); left[task] -= 1; break
        for rel, (body, title) in sorted(heads[sp]):
            rid = "headline-%s" % rel
            ins = INSTRUCTIONS["headline"][h(rid) % 2]
            row = {"id": rid, "task": "headline", "instruction": ins, "input": body, "output": title, "doc": rel}
            row["tokens"] = ntok(ins) + ntok(body) + ntok(title)
            if row["tokens"] <= MAX_TOKENS: rows.append(row)
        for spec in (a.extra.split(",") if sp == "train" and a.extra else []):
            # More rows of one task, from passages of training documents that do not carry this
            # task yet. Own random numbers per task, so the rows above and the other extra
            # files do not change.
            task, want = spec.split("="); want = int(want)
            used = {row["id"] for row in rows}
            rng2 = random.Random(SEED + 1000 + len(task)); extra = []
            for r in range(PER_DOC[sp]):
                for rel, wins in order:
                    rid = "%s-%s-%d" % (task, rel, r)
                    if r >= len(wins) or rid in used or len(extra) >= want: continue
                    b = build(task, wins[r], rng2)
                    if b is None: continue
                    ins = INSTRUCTIONS[task][h(rid) % 2].replace("{x}", b[0])
                    row = {"id": rid, "task": task, "instruction": ins, "input": b[1], "output": b[2], "doc": rel}
                    row["tokens"] = ntok(ins) + ntok(row["input"]) + ntok(row["output"])
                    if row["tokens"] <= MAX_TOKENS: extra.append(row)
            with open(os.path.join(a.out_dir, "train_extra_%s.jsonl" % task), "w", encoding="utf-8") as o:
                for row in extra: o.write(json.dumps(row, ensure_ascii=False) + "\n")
            stats[("train_extra", task, "all")] = len(extra)
        rng.shuffle(rows)
        with open(os.path.join(a.out_dir, sp + ".jsonl"), "w", encoding="utf-8") as o:
            for row in rows: o.write(json.dumps(row, ensure_ascii=False) + "\n")
        for row in rows:
            stats[(sp, row["task"], row["doc"].split("/")[0])] += 1
        stats[(sp, "DOCUMENTS", "all")] = len({row["doc"] for row in rows})
        if sp == "train":
            seen = collections.Counter()
            for row in rows:
                k = (row["task"], row["doc"].split("/")[0])
                if seen[row["task"]] < 6 and seen[k] < 2:
                    seen[row["task"]] += 1; seen[k] += 1; samples.append(row)
    with open(os.path.join(a.out_dir, "STATS.tsv"), "w", encoding="utf-8") as o:
        o.write("split\ttask\tsource\trows\n")
        for k in sorted(stats): o.write("%s\t%s\t%s\t%d\n" % (k + (stats[k],)))
    with open(os.path.join(a.out_dir, "samples.txt"), "w", encoding="utf-8") as o:
        for row in sorted(samples, key=lambda r: r["task"]):
            o.write("=== %s | %s\nINSTRUCTION: %s\nINPUT: %s\nOUTPUT: %s\n\n" %
                    (row["task"], row["doc"], row["instruction"], row["input"], row["output"]))
    by = collections.Counter()
    for (sp, task, src), n in stats.items(): by[(sp, task)] += n
    for k in sorted(by): print("%-6s %-20s %d" % (k + (by[k],)))


if __name__ == "__main__":
    main()
