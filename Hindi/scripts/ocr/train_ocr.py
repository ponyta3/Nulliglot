"""Train one Hindi-only line reader from scratch. (The Telugu project's train_ocr.py with the data part changed.)

    python train_ocr.py --reader A|B --hf <data/ocr/lines> --index <data/ocr/index> --out <run dir>
                        [--steps N] [--lr X] [--workers N] [--px N] [--eval-every N] [--smoke]

Two readers are trained, different on purpose, so that a line on which both write the same text
is very likely read correctly:
  A  convolutions, then a two-way LSTM; writes single characters.
  B  convolutions, then a transformer encoder; writes aksharas (written syllables).
Both are trained with the CTC loss only. Neither has a language model, so neither can write a
word that is not on the page because it is common.
No weights are loaded from anywhere: every run starts from random numbers.

Data (made by make_lines.py, marked by prep_lines.py): lines cut from proofread Hindi Wikisource pages,
<hf>/wikisource/<book>.parquet. There are no rendered lines. Lines are lightly distorted in training
(width, slant, contrast, noise, blur).
Measured every --eval-every steps on validation lines (books not used in training) and, if
<hf>/test/*.parquet exists (columns image, text), on those test lines; the weights with the lowest
validation character error are kept in <out>/best.pt. The test lines never choose anything.
A stopped run continues from <out>/last.pt when started again with the same command.
"""
import argparse, glob, json, math, os, random, time
import numpy as np
import pyarrow.parquet as pq
import torch, torch.nn as nn, torch.nn.functional as F
from PIL import Image, ImageFilter
from ocr_common import HEIGHT, edits, load_line, load_vocab, norm_label, hindi_only, to_array, units

# down: how many pixels of width one output frame covers
READERS = {"A": dict(kind="char", vocab="chars.txt", lr=1e-3, down=4), "B": dict(kind="akshara", vocab="aksharas.txt", lr=5e-4, down=8)}
SETS = {"real": "wikisource", "test": "test"}

def raw(image):
    """The image column holds PNG bytes, or a struct with the field bytes."""
    return image["bytes"] if isinstance(image, dict) else image

# ---------------------------------------------------------------- models

class Stem(nn.Module):
    """Stages of two 3x3 convolutions and a pooling step. pools: (height, width) factor per stage."""
    def __init__(self, chans, pools):
        super().__init__()
        layers, i = [], 1
        for o, p in zip(chans, pools):
            for _ in range(2):
                layers += [nn.Conv2d(i, o, 3, padding=1, bias=False), nn.BatchNorm2d(o), nn.ReLU(inplace=True)]; i = o
            layers.append(nn.MaxPool2d(p, p, ceil_mode=True))
        self.net = nn.Sequential(*layers)
        self.wpools = [p[1] for p in pools]
    def forward(self, x): return self.net(x)
    def frames(self, widths):
        for p in self.wpools: widths = torch.div(widths + p - 1, p, rounding_mode="floor")
        return widths

class ReaderA(nn.Module):
    """Convolutions to one row of features (width / 4), two-way LSTM, one score per character."""
    def __init__(self, n_out, hidden=320, drop=0.2):
        super().__init__()
        self.stem = Stem((48, 96, 192, 256, 384, 384), ((2, 2), (2, 2), (2, 1), (2, 1), (2, 1), (2, 1)))
        self.rnn = nn.LSTM(384, hidden, num_layers=3, bidirectional=True, batch_first=True, dropout=drop)
        self.drop = nn.Dropout(drop); self.head = nn.Linear(2 * hidden, n_out)
    def forward(self, x, widths):
        f = self.stem(x).squeeze(2).transpose(1, 2)                  # batch, frames, channels
        n = self.stem.frames(widths)
        packed = nn.utils.rnn.pack_padded_sequence(f, n.cpu(), batch_first=True, enforce_sorted=False)
        f, _ = nn.utils.rnn.pad_packed_sequence(self.rnn(packed)[0], batch_first=True, total_length=f.size(1))
        return self.head(self.drop(f)), n

class ReaderB(nn.Module):
    """Convolutions to four rows of features (width / 8), transformer encoder, one score per akshara."""
    def __init__(self, n_out, d=384, layers=8, heads=6, drop=0.1):
        super().__init__()
        self.stem = Stem((64, 128, 256, 384), ((2, 2), (2, 2), (2, 2), (2, 1)))
        self.proj = nn.Linear(384 * (HEIGHT // 16), d)
        layer = nn.TransformerEncoderLayer(d, heads, 4 * d, drop, activation="gelu", batch_first=True, norm_first=True)
        self.enc = nn.TransformerEncoder(layer, layers, enable_nested_tensor=False)
        self.norm = nn.LayerNorm(d); self.head = nn.Linear(d, n_out); self.d = d
    def forward(self, x, widths):
        f = self.stem(x)                                             # batch, channels, 4, frames
        f = self.proj(f.permute(0, 3, 1, 2).flatten(2))              # batch, frames, d
        n = self.stem.frames(widths); T = f.size(1)
        pos = torch.arange(T, device=f.device, dtype=torch.float32).unsqueeze(1)
        div = torch.exp(torch.arange(0, self.d, 2, device=f.device, dtype=torch.float32) * (-math.log(10000.0) / self.d))
        pe = torch.zeros(T, self.d, device=f.device); pe[:, 0::2] = torch.sin(pos * div); pe[:, 1::2] = torch.cos(pos * div)
        pad = torch.arange(T, device=f.device).unsqueeze(0) >= n.unsqueeze(1)
        f = self.enc(f + pe.to(f.dtype), src_key_padding_mask=pad)
        return self.head(self.norm(f)), n

def build(reader, n_out): return ReaderA(n_out) if reader == "A" else ReaderB(n_out)

# ---------------------------------------------------------------- data

def distort(im, rng, strong):
    """Small changes a scan could show. im: grey PIL image, height HEIGHT."""
    if rng.random() < 0.5:
        w = max(8, round(im.width * rng.uniform(0.85, 1.15))); im = im.resize((w, HEIGHT), Image.BILINEAR)
    if rng.random() < 0.3:
        im = im.rotate(rng.uniform(-0.7, 0.7), resample=Image.BILINEAR, fillcolor=255)
    if rng.random() < (0.3 if strong else 0.15):
        im = im.filter(ImageFilter.GaussianBlur(rng.uniform(0.2, 0.9)))
    a = np.asarray(im, dtype=np.float32)
    if rng.random() < 0.6:
        a = (a - 128.0) * rng.uniform(0.7, 1.3) + 128.0 + rng.uniform(-25, 25)
    if rng.random() < (0.4 if strong else 0.2):
        a = a + np.random.default_rng(rng.getrandbits(32)).normal(0, rng.uniform(2, 12), a.shape).astype(np.float32)
    return 1.0 - np.clip(a, 0, 255) / 255.0

def pack(items, px):
    """Sort by width and cut into batches whose padded width sum stays under px."""
    items.sort(key=lambda x: x[0].shape[1]); out, cur = [], []
    for it in items:
        if cur and (len(cur) + 1) * it[0].shape[1] > px: out.append(cur); cur = []
        cur.append(it)
    if cur: out.append(cur)
    return out

def collate(batch):
    w = [a.shape[1] for a, _ in batch]; W = (max(w) + 15) // 16 * 16
    x = torch.zeros(len(batch), 1, HEIGHT, W)
    for i, (a, _) in enumerate(batch): x[i, 0, :, :a.shape[1]] = torch.from_numpy(a)
    y = [torch.tensor(l, dtype=torch.long) for _, l in batch]
    return x, torch.tensor(w), torch.cat(y), torch.tensor([len(l) for l in y])

class Encoder:
    def __init__(self, vocab, kind):
        self.kind = kind; self.vocab = vocab; self.ix = {u: i for i, u in enumerate(vocab)}; self.ix[" "] = self.ix["<space>"]
    def encode(self, text):
        """Unit ids of a label, or None when the line is not Hindi-only or has a unit this reader cannot write."""
        t = norm_label(text)
        if not t or not hindi_only(t): return None
        ids = [self.ix.get(u) for u in units(t, self.kind)]
        return None if None in ids else ids
    def decode(self, ids):
        out, prev = [], 0
        for i in ids:
            if i != prev and i != 0: out.append(" " if self.vocab[i] == "<space>" else self.vocab[i])
            prev = i
        return "".join(out)

def index_file(index, name, hf, f):
    return f"{index}/{name}__{os.path.relpath(f, f'{hf}/{name}').replace(os.sep, '__')}.npy"

def rows(f, status, want):
    """Yield (image bytes, text) of the rows of one parquet file whose mark is `want`, row groups in random order."""
    pf = pq.ParquetFile(f); n = [pf.metadata.row_group(i).num_rows for i in range(pf.num_row_groups)]
    start = np.concatenate([[0], np.cumsum(n)]); order = list(range(len(n))); random.shuffle(order)
    for g in order:
        keep = np.nonzero(status[start[g]:start[g + 1]] == want)[0]
        if not len(keep): continue
        t = pf.read_row_group(g, columns=["image", "text"]).take(keep).to_pylist()
        random.shuffle(t)
        for r in t: yield raw(r["image"]), r["text"]

class Train(torch.utils.data.IterableDataset):
    """Endless stream of ready batches. Every worker reads its own share of the book files."""
    def __init__(self, hf, index, enc, px, down, pool=3000):
        self.hf, self.index, self.enc, self.px, self.down, self.pool = hf, index, enc, px, down, pool
    def __iter__(self):
        info = torch.utils.data.get_worker_info(); wid = info.id if info else 0; nw = info.num_workers if info else 1
        real = True; name = SETS["real"]
        files = sorted(glob.glob(f"{self.hf}/{name}/**/*.parquet", recursive=True))
        mine = files[wid % nw::nw] or files
        rng = random.Random(1000 * wid + int(time.time())); random.seed(rng.random())
        items = []
        while True:
            rng.shuffle(mine)
            for f in mine:
                status = np.load(index_file(self.index, name, self.hf, f))
                for data, text in rows(f, status, 1):
                    ids = self.enc.encode(text)
                    if ids is None: continue
                    im = load_line(data)
                    if im is None: continue
                    a = distort(im, rng, strong=real)
                    if a.shape[1] // self.down < len(ids) + 2: continue          # too narrow for its text
                    items.append((a, ids))
                    if len(items) >= self.pool:
                        b = pack(items, self.px); rng.shuffle(b); items = []
                        for x in b: yield collate(x)

def fixed_set(hf, index, enc, which, limit):
    """Validation lines (marked 2 in the Wikisource set) or the test lines, without distortion."""
    name = SETS["real" if which == "val" else "test"]; out = []
    files = sorted(glob.glob(f"{hf}/{name}/**/*.parquet", recursive=True))
    rng = random.Random(7)
    for f in files:
        pf = pq.ParquetFile(f)
        if which == "val":
            keep = np.nonzero(np.load(index_file(index, name, hf, f)) == 2)[0]
            if not len(keep): continue
            keep = np.sort(rng.sample(list(keep), min(len(keep), 400)))        # at most 400 lines of one book
            t = pf.read(columns=["image", "text"]).take(keep).to_pylist()
        else:
            t = pf.read(columns=["image", "text"]).to_pylist()
        for r in t:
            ref = norm_label(r["text"]); im = load_line(raw(r["image"]))
            if im is not None and ref and hindi_only(ref): out.append((to_array(im), ref))
    return out[:limit] if which == "val" else out

@torch.no_grad()
def measure(model, enc, data, dev, px, show=0):
    """Character and word error of greedy reading. A line the reader cannot write counts in full."""
    model.eval(); ce = cn = we = wn = exact = 0; shown = []
    for batch in pack([(a, (i, ref)) for i, (a, ref) in enumerate(data)], px):
        w = [a.shape[1] for a, _ in batch]; W = (max(w) + 15) // 16 * 16
        x = torch.zeros(len(batch), 1, HEIGHT, W)
        for i, (a, _) in enumerate(batch): x[i, 0, :, :a.shape[1]] = torch.from_numpy(a)
        with torch.autocast(dev.type, enabled=dev.type == "cuda"):
            logits, n = model(x.to(dev), torch.tensor(w, device=dev))
        best = logits.argmax(-1).cpu().tolist()
        for i, (_, (_, ref)) in enumerate(batch):
            hyp = enc.decode(best[i][:int(n[i])])
            ce += edits(hyp, ref); cn += len(ref); we += edits(hyp.split(), ref.split()); wn += len(ref.split()); exact += hyp == ref
            if len(shown) < show: shown.append((ref, hyp))
    model.train()
    return dict(cer=100 * ce / max(1, cn), wer=100 * we / max(1, wn), exact=100 * exact / max(1, len(data)), lines=len(data)), shown

# ---------------------------------------------------------------- training

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reader", required=True, choices=["A", "B"]); ap.add_argument("--hf", required=True)
    ap.add_argument("--index", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--steps", type=int, default=120000); ap.add_argument("--lr", type=float)
    ap.add_argument("--workers", type=int, default=8); ap.add_argument("--px", type=int, default=110000)
    ap.add_argument("--eval-every", type=int, default=2500); ap.add_argument("--val-lines", type=int, default=4000)
    ap.add_argument("--smoke", action="store_true", help="a few steps on little data, to test the code")
    a = ap.parse_args()
    cfg = READERS[a.reader]; lr = a.lr or cfg["lr"]
    if a.smoke: a.steps, a.eval_every, a.val_lines, a.workers, a.px = 30, 15, 200, 2, 24000
    os.makedirs(a.out, exist_ok=True)
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    torch.manual_seed(0); random.seed(0)
    vocab = load_vocab(f"{a.index}/{cfg['vocab']}"); enc = Encoder(vocab, cfg["kind"])
    model = build(a.reader, len(vocab)).to(dev)
    params = sum(p.numel() for p in model.parameters())
    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=0.01)
    warm = min(2000, a.steps // 10)
    sched = torch.optim.lr_scheduler.LambdaLR(opt, lambda s: (s + 1) / warm if s < warm else
                                              0.02 + 0.98 * 0.5 * (1 + math.cos(math.pi * (s - warm) / max(1, a.steps - warm))))
    scaler = torch.amp.GradScaler(enabled=dev.type == "cuda")
    step, best = 0, dict(cer=1e9, step=0)
    last = f"{a.out}/last.pt"
    if os.path.exists(last):
        ck = torch.load(last, map_location=dev)
        model.load_state_dict(ck["model"]); opt.load_state_dict(ck["opt"]); sched.load_state_dict(ck["sched"])
        scaler.load_state_dict(ck["scaler"]); step, best = ck["step"], ck["best"]
        print("continuing from step", step, flush=True)
    else:
        json.dump(dict(vars(a), lr=lr, units=cfg["kind"], vocab=len(vocab), parameters=params, device=str(dev),
                       torch=torch.__version__), open(f"{a.out}/run.json", "w"), indent=1)
        open(f"{a.out}/log.tsv", "w").write("step\tloss\tlr\tlines_per_s\tval_cer\tval_wer\tval_exact\ttest_cer\ttest_wer\ttest_exact\n")
    print(f"reader {a.reader}: {cfg['kind']} units, {len(vocab)} outputs, {params / 1e6:.1f} million weights, {dev}", flush=True)
    val = fixed_set(a.hf, a.index, enc, "val", a.val_lines); test = fixed_set(a.hf, a.index, enc, "test", 0)
    print("validation lines", len(val), "test lines", len(test), flush=True)
    loader = torch.utils.data.DataLoader(Train(a.hf, a.index, enc, a.px, cfg["down"], pool=300 if a.smoke else 3000), batch_size=None,
                                         num_workers=a.workers, prefetch_factor=4 if a.workers else None,
                                         persistent_workers=a.workers > 0, pin_memory=dev.type == "cuda")
    model.train(); t0 = time.time(); seen = 0; run = 0.0; nrun = 0
    for x, w, y, yl in loader:
        if step >= a.steps: break
        if step == 0: print(f"first batch: {x.size(0)} lines, width {x.size(3)}, ink share {x.mean().item():.3f}", flush=True)
        x = x.to(dev, non_blocking=True); w = w.to(dev); y = y.to(dev)
        with torch.autocast(dev.type, enabled=dev.type == "cuda"):
            logits, n = model(x, w)
        lp = F.log_softmax(logits.float(), -1).transpose(0, 1)
        loss = F.ctc_loss(lp, y, n.cpu(), yl, blank=0, zero_infinity=True)
        opt.zero_grad(set_to_none=True)
        scaler.scale(loss).backward(); scaler.unscale_(opt)
        nn.utils.clip_grad_norm_(model.parameters(), 5.0)
        scaler.step(opt); scaler.update(); sched.step()
        step += 1; seen += x.size(0); run += loss.item(); nrun += 1
        if step % 100 == 0 and step % a.eval_every:
            print(f"step {step} loss {run / nrun:.4f} lr {sched.get_last_lr()[0]:.2e} {seen / (time.time() - t0):.0f} lines/s", flush=True)
        if step % a.eval_every == 0 or step == a.steps:
            v, shown = measure(model, enc, val, dev, a.px, show=3); t, _ = measure(model, enc, test, dev, a.px)
            rate = seen / (time.time() - t0)
            print(f"step {step} loss {run / nrun:.4f} | validation: {v['cer']:.2f}% characters, {v['wer']:.2f}% words wrong, "
                  f"{v['exact']:.1f}% lines exact | test: {t['cer']:.2f}% / {t['wer']:.2f}% / {t['exact']:.1f}% | {rate:.0f} lines/s", flush=True)
            for ref, hyp in shown: print("   print:", ref, "\n   read: ", hyp, flush=True)
            open(f"{a.out}/log.tsv", "a").write(f"{step}\t{run / nrun:.4f}\t{sched.get_last_lr()[0]:.3e}\t{rate:.0f}\t{v['cer']:.3f}\t"
                                                f"{v['wer']:.3f}\t{v['exact']:.2f}\t{t['cer']:.3f}\t{t['wer']:.3f}\t{t['exact']:.2f}\n")
            if v["cer"] < best["cer"]:
                best = dict(cer=v["cer"], step=step, val=v, test=t)
                torch.save(dict(model=model.state_dict(), reader=a.reader, vocab=vocab, step=step, val=v, test=t), f"{a.out}/best.pt")
                json.dump(best, open(f"{a.out}/best.json", "w"), indent=1)
            torch.save(dict(model=model.state_dict(), opt=opt.state_dict(), sched=sched.state_dict(), scaler=scaler.state_dict(),
                            step=step, best=best), last + ".part"); os.replace(last + ".part", last)
            run = 0.0; nrun = 0; t0 = time.time(); seen = 0
    json.dump(dict(steps=step, best=best), open(f"{a.out}/done.json", "w"), indent=1)
    print("finished", step, "steps; best validation character error", round(best["cer"], 3), "at step", best["step"], flush=True)

if __name__ == "__main__":
    main()
