#!/usr/bin/env python3
"""Draw three curves of one training run: training loss, validation loss and perplexity.

    python plot_curves.py <run folder> <output folder> <file prefix> "<model name>"

The run folder holds the two tables written by pretrain.py:
  log.tsv    the training loss, one row every 50 steps (mean loss of those 50 steps)
  eval.tsv   the loss and perplexity on the held-out validation slice, one row every 500 steps
Three pictures are written: <prefix>_training_loss.png, <prefix>_validation_loss.png and
<prefix>_perplexity.png. The first 500 steps are left off so the curves can be read; the
starting values are written in a note under each picture.
"""
import csv, os, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BLUE, ORANGE = "#257de0", "#f47230"          # series 1 and 2 of the chart palette
TEXT, MUTED, GRID = "#191919", "#666666", "#e6e6e6"
FIRST = 500                                   # first step drawn


def table(path):
    return list(csv.DictReader(open(path, encoding="utf-8"), delimiter="\t"))


def draw(out, title, ylabel, x, y, color, end_label, note, markers, zero=False):
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": TEXT,
                         "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED})
    fig, ax = plt.subplots(figsize=(8, 4.8), dpi=160)
    fig.patch.set_facecolor("white"); ax.set_facecolor("white")
    ax.grid(axis="y", color=GRID, linewidth=0.8); ax.set_axisbelow(True)
    for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(GRID); ax.tick_params(length=0)
    ax.plot(x, y, color=color, linewidth=2, marker="o" if markers else None, markersize=3.5)
    ax.annotate(end_label, (x[-1], y[-1]), xytext=(8, 0), textcoords="offset points", va="center")
    ax.set_xlim(0, x[-1] * 1.12)
    if zero: ax.set_ylim(0, None)
    ticks = list(range(0, x[-1] + 1, 2000))
    ax.set_xticks(ticks); ax.set_xticklabels([f"{t:,}" for t in ticks])
    ax.set_xlabel("Training step (8,192 tokens per step)"); ax.set_ylabel(ylabel)
    fig.suptitle(title, x=0.07, ha="left", fontsize=13, color=TEXT, y=0.965)
    fig.text(0.07, 0.015, note, fontsize=8.5, color=MUTED)
    fig.tight_layout(rect=(0.03, 0.04, 1, 0.94))
    fig.savefig(out, facecolor="white"); plt.close(fig)
    print("written:", out)


def main():
    run, out_dir, prefix, name = sys.argv[1:5]
    os.makedirs(out_dir, exist_ok=True)
    log, ev = table(os.path.join(run, "log.tsv")), table(os.path.join(run, "eval.tsv"))
    ev0 = ev[0]
    log_d = [r for r in log if int(r["step"]) >= FIRST]
    ev_d = [r for r in ev if int(r["step"]) >= FIRST]

    x = [int(r["step"]) for r in log_d]; y = [float(r["loss"]) for r in log_d]
    draw(os.path.join(out_dir, f"{prefix}_training_loss.png"), f"{name}: training loss",
         "Training loss (cross-entropy per token)", x, y, ORANGE, f"{y[-1]:.3f}",
         f"Mean loss of each 50 training steps. Steps before {FIRST} are not drawn; "
         f"the first value (step {log[0]['step']}) is {float(log[0]['loss']):.2f}.", markers=False)

    x = [int(r["step"]) for r in ev_d]; y = [float(r["val_loss"]) for r in ev_d]
    draw(os.path.join(out_dir, f"{prefix}_validation_loss.png"), f"{name}: validation loss",
         "Validation loss (cross-entropy per token)", x, y, BLUE, f"{y[-1]:.3f}",
         f"Held-out slice, never trained on; measured every 500 steps and at the last step. "
         f"Untrained model (step 0, not drawn): {float(ev0['val_loss']):.2f}.", markers=True)

    y = [float(r["val_ppl"]) for r in ev_d]
    draw(os.path.join(out_dir, f"{prefix}_perplexity.png"), f"{name}: validation perplexity",
         "Perplexity (per Gemma token)", x, y, BLUE, f"{y[-1]:.2f}",
         f"exp(validation loss), same held-out slice. Untrained model (step 0, not drawn): "
         f"{float(ev0['val_ppl']):,.0f}.", markers=True, zero=True)


if __name__ == "__main__":
    main()
