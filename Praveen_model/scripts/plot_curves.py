#!/usr/bin/env python3
"""Draw the loss and perplexity curves of one training run from its eval.tsv.

    python plot_curves.py <eval.tsv> <output.png> "<title>"

eval.tsv is written by pretrain.py (one row every 500 steps). The untrained model (step 0) is
left off the plot so the curve can be read; its values are written in a note under each panel.
"""
import csv, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BLUE, ORANGE = "#257de0", "#f47230"          # series 1 and 2 of the chart palette
TEXT, MUTED, GRID = "#191919", "#666666", "#e6e6e6"


def main():
    src, out, title = sys.argv[1], sys.argv[2], sys.argv[3]
    rows = list(csv.DictReader(open(src, encoding="utf-8"), delimiter="\t"))
    r0 = rows[0] if int(rows[0]["step"]) == 0 else None
    rows = [r for r in rows if int(r["step"]) > 0]
    step = [int(r["step"]) for r in rows]
    val = [float(r["val_loss"]) for r in rows]
    trn = [float(r["train_loss"]) for r in rows]
    ppl = [float(r["val_ppl"]) for r in rows]

    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": TEXT,
                         "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED})
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(8, 8.4), dpi=160, sharex=True)
    fig.patch.set_facecolor("white")
    for ax in (a1, a2):
        ax.set_facecolor("white")
        ax.grid(axis="y", color=GRID, linewidth=0.8); ax.set_axisbelow(True)
        for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
        ax.spines["bottom"].set_color(GRID); ax.tick_params(length=0)
        ax.set_xlim(0, step[-1] * 1.17)

    a1.plot(step, val, color=BLUE, linewidth=2, marker="o", markersize=3.5, label="Held-out loss")
    a1.plot(step, trn, color=ORANGE, linewidth=2, marker="o", markersize=3.5, label="Training loss")
    a1.annotate(f"Held-out {val[-1]:.3f}", (step[-1], val[-1]), xytext=(8, 5), textcoords="offset points", va="center")
    a1.annotate(f"Training {trn[-1]:.3f}", (step[-1], trn[-1]), xytext=(8, -6), textcoords="offset points", va="center")
    a1.set_ylabel("Loss (cross-entropy per token)")
    a1.set_title("Loss", loc="left", fontsize=11, color=TEXT)
    a1.legend(frameon=False, loc="upper right", bbox_to_anchor=(0.86, 1.0))

    a2.plot(step, ppl, color=BLUE, linewidth=2, marker="o", markersize=3.5)
    a2.annotate(f"Held-out {ppl[-1]:.2f}", (step[-1], ppl[-1]), xytext=(8, 0), textcoords="offset points", va="center")
    a2.set_ylabel("Perplexity (per Gemma token)")
    a2.set_ylim(0, None)
    a2.set_title("Held-out perplexity", loc="left", fontsize=11, color=TEXT)
    a2.set_xlabel("Training step (8,192 tokens per step)")
    a2.set_xticks([s for s in range(0, step[-1] + 1, 2000)])
    a2.set_xticklabels([f"{s:,}" for s in range(0, step[-1] + 1, 2000)])

    fig.suptitle(title, x=0.07, ha="left", fontsize=13, color=TEXT, y=0.975)
    if r0:
        fig.text(0.07, 0.012, f"The untrained model (step 0) is not drawn: loss {float(r0['val_loss']):.2f}, "
                 f"perplexity {float(r0['val_ppl']):,.0f}. Points are every 500 steps and the last step.",
                 fontsize=8.5, color=MUTED)
    fig.tight_layout(rect=(0.03, 0.03, 1, 0.96))
    fig.savefig(out, facecolor="white")
    print("written:", out)


if __name__ == "__main__":
    main()
