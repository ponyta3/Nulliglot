"""Fine-tune the Tamil base model into the instruction model.

    python finetune_instruct.py <set_dir> <base_model_dir> <out_dir> [options]

<set_dir> is the output of make_instruct_set.py (train.jsonl, val.jsonl); <base_model_dir> is
the chosen base model (models/<run>/best, with its tokenizer). The test files are never opened
here.

Prompt format
    <|begin_of_text|><|user|>{instruction}\\n\\n{input}<|assistant|>{output}<|end_of_text|>
  (the blank line and the input are left out when a row has no input). <|user|> and
  <|assistant|> are token ids 3 and 4, two of the ids the tokenizer kept free for this
  (`<|reserved_0|>`, `<|reserved_1|>`); the tokenizer saved with the instruction model gives
  them these names and a chat template, nothing else in it changes. The base model has never
  seen the two ids, so their vectors are learned here.

Training
- All weights are trained (the model has 251M parameters; no adapter). The loss is counted only
  on the answer and the end-of-text token, not on the instruction or the passage.
- Rows of similar length are batched together, up to --batch-tokens tokens per batch with the
  padding counted; the order of the batches is shuffled each epoch from the seed.
- AdamW (betas 0.9 and 0.95, weight decay on the weight matrices only), gradient clipping at
  1.0, linear warm-up over the first 5% of the steps, then a cosine fall to a tenth of the peak
  learning rate. On a GPU: bfloat16 mixed precision.
- A run is short (minutes), so there is no continuing: an interrupted run is started again.
  The script refuses an output folder that is not empty.

Measured on the validation rows at every evaluation, written to eval.tsv
  loss_aya, loss_passage   loss per answer token for each kind of row
  val_loss                 the mean of the two, so both goals count the same; the checkpoint
                           with the lowest val_loss is kept in <out_dir>/best
  loss_indicqa, em_indicqa, f1_indicqa, has_indicqa, from_passage_indicqa
                           only when the set holds IndicQA rows (make_instruct_set.py
                           --indicqa-train): the loss then also counts in val_loss (mean of
                           three), and for every IndicQA validation question the generated
                           answer is compared with the annotators' answers without punctuation:
                           exact match, word F1, contains an expected answer, is a piece of
                           the passage
  em_<task>                share of --gen-per-task validation rows of a passage task for which
                           the generated answer (greedy) is exactly the expected one, after
                           white space is made uniform; em_all is their mean over the tasks
  f1_headline              word overlap (F1) between the generated and the real headline;
                           a headline has no single right answer, so no exact match
samples.txt holds, for every evaluation, the answers generated for a fixed set of validation
questions without a passage, to be read by eye.
"""
import argparse, json, math, os, random, re, shutil, sys, time

import torch
from tokenizers import Tokenizer

PAD, BOS, EOS, USER, ASSISTANT = 0, 1, 2, 3, 4
NAMES = {"<|reserved_0|>": "<|user|>", "<|reserved_1|>": "<|assistant|>"}
CHAT_TEMPLATE = ("{{ bos_token }}{% for m in messages %}{% if m['role'] == 'user' %}<|user|>{{ m['content'] }}"
                 "{% elif m['role'] == 'assistant' %}<|assistant|>{{ m['content'] }}{{ eos_token }}{% endif %}{% endfor %}"
                 "{% if add_generation_prompt %}<|assistant|>{% endif %}")
EM_TASKS = ["copy", "first_sentence", "last_sentence", "first_words", "last_words",
            "sentence_with_word", "next_sentence", "prev_sentence"]


def load(path):
    return [json.loads(l) for l in open(path, encoding="utf-8")]


def prompt_text(r):
    return r["instruction"] + ("\n\n" + r["input"] if r["input"] else "")


def encode(tok, r, context):
    """(prompt ids, answer ids) of a row; None when the row does not fit the context."""
    p = [BOS, USER] + tok.encode(prompt_text(r), add_special_tokens=False).ids + [ASSISTANT]
    a = tok.encode(r["output"], add_special_tokens=False).ids + [EOS]
    return (p, a) if len(p) + len(a) <= context else None


def batches(items, batch_tokens, rng):
    """Batches (lists of positions) of rows of similar length, padded size <= batch_tokens."""
    order = sorted(range(len(items)), key=lambda i: (len(items[i][0]) + len(items[i][1]), rng.random()))
    out, cur, longest = [], [], 0
    for i in order:
        n = len(items[i][0]) + len(items[i][1])
        if cur and max(longest, n) * (len(cur) + 1) > batch_tokens:
            out.append(cur); cur, longest = [], 0
        cur.append(i); longest = max(longest, n)
    if cur: out.append(cur)
    rng.shuffle(out)
    return out


def collate(items, idx, dev):
    n = max(len(items[i][0]) + len(items[i][1]) for i in idx)
    x = torch.full((len(idx), n), PAD, dtype=torch.long); y = torch.full((len(idx), n), -100, dtype=torch.long)
    m = torch.zeros((len(idx), n), dtype=torch.long)
    for k, i in enumerate(idx):
        p, a = items[i]
        x[k, :len(p) + len(a)] = torch.tensor(p + a); y[k, len(p):len(p) + len(a)] = torch.tensor(a)
        m[k, :len(p) + len(a)] = 1
    return x.to(dev), m.to(dev), y.to(dev)


@torch.no_grad()
def answer_loss(net, items, batch_tokens, dev, amp):
    """Loss per answer token over the rows."""
    total, count = 0.0, 0
    for idx in batches(items, batch_tokens, random.Random(0)):
        x, m, y = collate(items, idx, dev)
        with amp():
            logits = net(input_ids=x, attention_mask=m).logits
        loss = torch.nn.functional.cross_entropy(logits[:, :-1].float().reshape(-1, logits.size(-1)),
                                                 y[:, 1:].reshape(-1), ignore_index=-100, reduction="sum")
        total += loss.item(); count += int((y[:, 1:] != -100).sum())
    return total / max(count, 1)


@torch.no_grad()
def generate(net, prompts, max_new, dev, amp, batch=32, penalty=1.0):
    """Greedy answers (lists of ids, cut at end-of-text) for prompts (lists of ids)."""
    out = [None] * len(prompts)
    order = sorted(range(len(prompts)), key=lambda i: len(prompts[i]))
    for s in range(0, len(order), batch):
        idx = order[s:s + batch]
        n = max(len(prompts[i]) for i in idx)
        x = torch.full((len(idx), n), PAD, dtype=torch.long); m = torch.zeros((len(idx), n), dtype=torch.long)
        for k, i in enumerate(idx):                         # padding goes on the left
            x[k, n - len(prompts[i]):] = torch.tensor(prompts[i]); m[k, n - len(prompts[i]):] = 1
        with amp():
            g = net.generate(input_ids=x.to(dev), attention_mask=m.to(dev), do_sample=False,
                             max_new_tokens=max(max_new[i] for i in idx), repetition_penalty=penalty,
                             eos_token_id=EOS, pad_token_id=PAD)
        for k, i in enumerate(idx):
            ids = g[k, n:].tolist()
            out[i] = ids[:ids.index(EOS)] if EOS in ids else ids
    return out


def norm(s):
    return " ".join(s.split())


PUNCT = re.compile(r"[.,;:!?\"'“”‘’()\[\]\-–—]")


def plain(s):
    """Text without punctuation, for comparing short answers."""
    return norm(PUNCT.sub(" ", s))


def qa_scores(got, answers, passage):
    """(exact, word F1, contains an expected answer, is a piece of the passage) for one generated answer."""
    g, want = plain(got), [plain(x) for x in answers]
    return (any(g == w for w in want), max(word_f1(g, w) for w in want),
            any(w and w in g for w in want), bool(g) and g in plain(passage))


def word_f1(a, b):
    a, b = a.split(), b.split()
    if not a or not b: return 0.0
    left = list(b); same = 0
    for w in a:
        if w in left: left.remove(w); same += 1
    return 0.0 if not same else 2 * same / (len(a) + len(b))


def save_tokenizer(base_dir, path):
    """The tokenizer of the base model with the two marker tokens named, and a chat template."""
    text = open(os.path.join(base_dir, "tokenizer.json"), encoding="utf-8").read()
    for old, new in NAMES.items():
        assert old in text
        text = text.replace(old, new)
    open(os.path.join(path, "tokenizer.json"), "w", encoding="utf-8").write(text)
    t = Tokenizer.from_file(os.path.join(path, "tokenizer.json"))
    assert t.token_to_id("<|user|>") == USER and t.token_to_id("<|assistant|>") == ASSISTANT
    assert t.encode("<|user|>அ<|assistant|>", add_special_tokens=False).ids[::2] == [USER, ASSISTANT]
    cfg = json.load(open(os.path.join(base_dir, "tokenizer_config.json"), encoding="utf-8"))
    cfg["chat_template"] = CHAT_TEMPLATE
    json.dump(cfg, open(os.path.join(path, "tokenizer_config.json"), "w", encoding="utf-8"), indent=2, ensure_ascii=False)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("set_dir"); ap.add_argument("base_model_dir"); ap.add_argument("out_dir")
    ap.add_argument("--epochs", type=int, default=3)
    ap.add_argument("--batch-tokens", type=int, default=16384, help="tokens per batch, padding counted")
    ap.add_argument("--lr", type=float, default=1e-4)
    ap.add_argument("--min-lr-ratio", type=float, default=0.1)
    ap.add_argument("--warmup-ratio", type=float, default=0.05)
    ap.add_argument("--weight-decay", type=float, default=0.1)
    ap.add_argument("--beta2", type=float, default=0.95)
    ap.add_argument("--clip", type=float, default=1.0)
    ap.add_argument("--context", type=int, default=1024)
    ap.add_argument("--evals-per-epoch", type=int, default=2)
    ap.add_argument("--gen-per-task", type=int, default=60, help="validation rows per passage task that are generated")
    ap.add_argument("--samples", type=int, default=12, help="validation questions without a passage whose answers are written to samples.txt")
    ap.add_argument("--repeat-indicqa", type=int, default=1, help="times each IndicQA training row is used per epoch (they are few)")
    ap.add_argument("--max-steps", type=int, default=0, help="stop after this many steps (for tests); 0 = all epochs")
    ap.add_argument("--limit-rows", type=int, default=0, help="use only this many training rows (for tests)")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--device", default="auto")
    a = ap.parse_args()

    from transformers import AutoModelForCausalLM
    dev = torch.device(("cuda" if torch.cuda.is_available() else "cpu") if a.device == "auto" else a.device)
    cuda = dev.type == "cuda"
    amp = (lambda: torch.autocast("cuda", dtype=torch.bfloat16)) if cuda else (lambda: torch.autocast("cpu", enabled=False))
    if cuda:
        torch.backends.cuda.matmul.allow_tf32 = True; torch.backends.cudnn.allow_tf32 = True
    torch.manual_seed(a.seed)
    os.makedirs(a.out_dir, exist_ok=True)
    if os.listdir(a.out_dir): sys.exit(f"{a.out_dir} is not empty; not overwriting")
    P = lambda f: os.path.join(a.out_dir, f)

    # ---- data
    tok = Tokenizer.from_file(os.path.join(a.base_model_dir, "tokenizer.json"))
    assert tok.token_to_id("<|reserved_0|>") == USER and tok.token_to_id("<|reserved_1|>") == ASSISTANT
    assert tok.token_to_id("<|begin_of_text|>") == BOS and tok.token_to_id("<|end_of_text|>") == EOS
    dec = lambda ids: tok.decode(ids, skip_special_tokens=True)
    train_rows = load(os.path.join(a.set_dir, "train.jsonl"))
    if a.limit_rows: train_rows = train_rows[:a.limit_rows]
    train_rows += [r for r in train_rows if r["kind"] == "indicqa"] * (a.repeat_indicqa - 1)
    val_rows = load(os.path.join(a.set_dir, "val.jsonl"))
    train = [e for e in (encode(tok, r, a.context) for r in train_rows) if e]
    kinds = ["aya", "passage"] + (["indicqa"] if any(r["kind"] == "indicqa" for r in val_rows) else [])
    val = {k: [e for e in (encode(tok, r, a.context) for r in val_rows if r["kind"] == k) if e] for k in kinds}
    qa_rows = [r for r in val_rows if r["kind"] == "indicqa" and encode(tok, r, a.context)]
    rng = random.Random(a.seed)
    gen_rows = []
    for t in EM_TASKS + ["headline"]:
        rows = [r for r in val_rows if r["task"] == t and encode(tok, r, a.context)]
        rng.shuffle(rows); gen_rows += rows[:a.gen_per_task]
    sample_rows = [r for r in val_rows if r["kind"] == "aya"]
    rng.shuffle(sample_rows); sample_rows = sample_rows[:a.samples]

    plan = [batches(train, a.batch_tokens, random.Random(a.seed * 1000 + e)) for e in range(a.epochs)]
    total = sum(len(p) for p in plan)
    if a.max_steps: total = min(total, a.max_steps)
    warmup = max(1, int(total * a.warmup_ratio))
    eval_at = {total}
    for e in range(a.epochs):
        start = sum(len(p) for p in plan[:e])
        for k in range(1, a.evals_per_epoch + 1): eval_at.add(min(total, start + len(plan[e]) * k // a.evals_per_epoch))

    # ---- model
    net = AutoModelForCausalLM.from_pretrained(a.base_model_dir).to(dev)
    decay = [p for n, p in net.named_parameters() if p.dim() >= 2]
    plain = [p for n, p in net.named_parameters() if p.dim() < 2]
    opt = torch.optim.AdamW([{"params": decay, "weight_decay": a.weight_decay}, {"params": plain, "weight_decay": 0.0}],
                            lr=a.lr, betas=(0.9, a.beta2), fused=cuda)

    def lr_at(step):
        if step < warmup: return a.lr * (step + 1) / warmup
        t = (step - warmup) / max(1, total - warmup)
        return a.lr * (a.min_lr_ratio + (1 - a.min_lr_ratio) * 0.5 * (1 + math.cos(math.pi * t)))

    import transformers
    cols = ["val_loss", "loss_aya", "loss_passage", "em_all"] + ["em_" + t for t in EM_TASKS] + ["f1_headline"]
    if qa_rows: cols += ["loss_indicqa", "em_indicqa", "f1_indicqa", "has_indicqa", "from_passage_indicqa"]
    json.dump({"settings": vars(a), "parameters": sum(p.numel() for p in net.parameters()), "device": str(dev),
               "gpu": torch.cuda.get_device_name(0) if cuda else None, "train_rows": len(train),
               "train_rows_dropped_too_long": len(train_rows) - len(train),
               "train_tokens": sum(len(p) + len(x) for p, x in train),
               "train_answer_tokens": sum(len(x) for p, x in train),
               "val_rows": {k: len(v) for k, v in val.items()}, "generated_rows": len(gen_rows),
               "steps_per_epoch": [len(p) for p in plan], "total_steps": total, "warmup_steps": warmup,
               "prompt_format": "<|begin_of_text|><|user|>{instruction}\\n\\n{input}<|assistant|>{output}<|end_of_text|>",
               "versions": {"torch": torch.__version__, "transformers": transformers.__version__,
                            "python": sys.version.split()[0]}}, open(P("run.json"), "w"), indent=1)
    open(P("log.tsv"), "w").write("step\tepoch\tlr\tloss\tgrad_norm\ttokens_per_s\tminutes\n")
    open(P("eval.tsv"), "w").write("step\tepoch\t" + "\t".join(cols) + "\tbest\n")
    open(P("samples.txt"), "w", encoding="utf-8").write("Answers generated (greedy, repetition penalty 1.1) for validation questions without a passage.\n")
    print(f"{len(train)} training rows; {total} steps; warm-up {warmup}; evaluations at {sorted(eval_at)}; device {dev}", flush=True)

    def evaluate(step, epoch):
        net.eval()
        m = {"loss_" + k: answer_loss(net, val[k], a.batch_tokens, dev, amp) for k in kinds}
        m["val_loss"] = sum(m["loss_" + k] for k in kinds) / len(kinds)
        if qa_rows:
            enc = [encode(tok, r, a.context) for r in qa_rows]
            got = generate(net, [p for p, x in enc], [min(48, a.context - len(p)) for p, x in enc], dev, amp)
            sc = [qa_scores(dec(ids), r["answers"], r["input"]) for r, ids in zip(qa_rows, got)]
            for i, c in enumerate(["em_indicqa", "f1_indicqa", "has_indicqa", "from_passage_indicqa"]):
                m[c] = sum(x[i] for x in sc) / len(sc)
        enc = [encode(tok, r, a.context) for r in gen_rows]
        got = generate(net, [p for p, x in enc], [min(len(x) + 16, 400) for p, x in enc], dev, amp)
        hit = {t: [] for t in EM_TASKS}; f1 = []
        for r, ids in zip(gen_rows, got):
            g = norm(dec(ids))
            if r["task"] == "headline": f1.append(word_f1(g, norm(r["output"])))
            else: hit[r["task"]].append(g == norm(r["output"]))
        for t in EM_TASKS: m["em_" + t] = sum(hit[t]) / max(1, len(hit[t]))
        m["em_all"] = sum(m["em_" + t] for t in EM_TASKS) / len(EM_TASKS)
        m["f1_headline"] = sum(f1) / max(1, len(f1))
        enc = [encode(tok, r, a.context) for r in sample_rows]
        got = generate(net, [p for p, x in enc], [160] * len(enc), dev, amp, penalty=1.1)
        with open(P("samples.txt"), "a", encoding="utf-8") as o:
            o.write(f"\n########## step {step} (epoch {epoch:.2f})\n")
            for r, ids in zip(sample_rows, got):
                o.write("Q: %s\nMODEL: %s\nDATA:  %s\n\n" % (r["instruction"], norm(dec(ids)), norm(r["output"])[:400]))
        net.train()
        return m

    # ---- training
    best = {"val_loss": float("inf"), "step": -1}
    step, t0, seen, last = 0, time.time(), 0, time.time()
    net.train()
    done = False
    for e, epoch_batches in enumerate(plan):
        for b, idx in enumerate(epoch_batches):
            if step >= total: done = True; break
            x, m, y = collate(train, idx, dev)
            for g in opt.param_groups: g["lr"] = lr_at(step)
            with amp():
                logits = net(input_ids=x, attention_mask=m).logits
            loss = torch.nn.functional.cross_entropy(logits[:, :-1].float().reshape(-1, logits.size(-1)),
                                                     y[:, 1:].reshape(-1), ignore_index=-100)
            opt.zero_grad(set_to_none=True)
            loss.backward()
            gn = torch.nn.utils.clip_grad_norm_(net.parameters(), a.clip)
            opt.step()
            step += 1; seen += int(m.sum())
            epoch = e + (b + 1) / len(epoch_batches)
            if step % 20 == 0 or step == total:
                now = time.time()
                open(P("log.tsv"), "a").write(f"{step}\t{epoch:.3f}\t{lr_at(step - 1):.3e}\t{loss.item():.4f}\t{float(gn):.3f}\t{seen / (now - last):.0f}\t{(now - t0) / 60:.1f}\n")
                print(f"step {step}/{total} epoch {epoch:.2f} loss {loss.item():.4f}", flush=True)
                seen, last = 0, now
            if step in eval_at:
                m_ = evaluate(step, epoch)
                is_best = m_["val_loss"] < best["val_loss"]
                if is_best:
                    best = {"step": step, "epoch": round(epoch, 3)} | m_
                    if os.path.exists(P("best")): shutil.rmtree(P("best"))
                    net.save_pretrained(P("best")); save_tokenizer(a.base_model_dir, P("best"))
                    json.dump(best, open(P("best.json"), "w"), indent=1)
                open(P("eval.tsv"), "a").write(f"{step}\t{epoch:.3f}\t" + "\t".join(f"{m_[c]:.4f}" for c in cols) + f"\t{int(is_best)}\n")
                print(f"EVAL step {step}: " + " ".join(f"{c}={m_[c]:.3f}" for c in cols[:4]) + (" (best)" if is_best else ""), flush=True)
                seen, last = 0, time.time()
        if done: break
    json.dump({"steps": step, "minutes": round((time.time() - t0) / 60, 1), "best": best}, open(P("done.json"), "w"), indent=1)
    print("done; best:", json.dumps(best), flush=True)


if __name__ == "__main__":
    main()
