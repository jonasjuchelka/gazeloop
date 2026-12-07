"""Charts + pipeline diagram for the GazeLoop result report (numbers from the v8 DONE alert, 2026-12-06 22:47 PT; 0 unreadable answers)."""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).parent
sys.path.insert(0, str(Path(__file__).parent))
from diagrams import S  # noqa: E402

CONDS = ["a", "b", "c", "d", "e"]
NAMES = {"a": "a · frames only", "b": "b · + gaze text", "c": "c · + gaze arrows", "d": "d · arrows + text", "e": "e · WRONG gaze (control)"}
COLS = {"a": "#6a4ce2", "b": "#00a383", "c": "#257de0", "d": "#e0601e", "e": "#c2185b"}  # validated: all checks pass
CATS = {  # code: (name, n, a, b, c, d, e, paper Claude Sonnet 4.6)
    "T1": ("Gaze target", 70, 50.0, 68.6, 60.0, 65.7, 25.7, 17.1),
    "T2": ("Gaze event", 114, 52.6, 58.8, 59.6, 60.5, 34.2, 56.1),
    "T3": ("Mutual gaze", 110, 21.8, 26.4, 26.4, 27.3, 26.4, 18.2),
    "T4": ("Gaze following", 67, 41.8, 76.1, 74.6, 80.6, 22.4, 11.9),
    "T5": ("Temporal gaze", 88, 38.6, 38.6, 36.4, 42.0, 36.4, 30.7),
    "T6": ("Group attention", 84, 29.8, 36.9, 34.5, 35.7, 20.2, 35.7),
}
ALL = (533, 38.6, 48.8, 46.9, 49.9, 28.1, 30.2)
DELTAS = {"b": (10.1, 5.8, 14.6), "c": (8.3, 3.8, 12.8), "d": (11.3, 6.6, 16.1), "e": (-10.5, -15.4, -5.4)}
D_MINUS_E = (21.8, 16.3, 27.0)
INK, INK2, GRID = "#191919", "#666666", "#e7e7e7"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": "#b5b5b5",
                     "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2})


def acc_chart():
    labels = [f"{k}\n{v[0]}" for k, v in CATS.items()] + ["All\n533 questions"]
    vals = {c: [v[2 + i] for v in CATS.values()] + [ALL[1 + i]] for i, c in enumerate(CONDS)}
    fig, ax = plt.subplots(figsize=(8.4, 3.3), dpi=200)
    w = 0.16
    for i, c in enumerate(CONDS):
        xs = [k + (i - 2) * w for k in range(len(labels))]
        ax.bar(xs, vals[c], w - 0.022, color=COLS[c], label=NAMES[c], zorder=2,
               hatch="////" if c == "e" else None, edgecolor="white" if c == "e" else None, linewidth=0)
        if c in ("a", "d", "e"):  # selective labels: baseline and best; b/c are in the table
            ax.text(xs[-1], vals[c][-1] + 1.2, f"{vals[c][-1]:.1f}", ha="center", va="bottom", fontsize=8,
                    color=INK, weight="bold")
    ax.axvspan(len(labels) - 1.5, len(labels) - 0.5, color="#f6f6f6", zorder=0)
    ax.set_xticks(range(len(labels)), labels, fontsize=8)
    ax.set_ylabel("accuracy (%)")
    ax.set_ylim(0, 100)
    ax.grid(axis="y", color=GRID, zorder=0)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.legend(frameon=False, ncol=5, loc="upper left", fontsize=7.4, bbox_to_anchor=(0, 1.12))
    fig.tight_layout()
    fig.savefig(HERE / "chart_acc.png")
    plt.close(fig)


def delta_chart():
    fig, ax = plt.subplots(figsize=(8.4, 2.7), dpi=200)
    items = [("d − e · correct vs. WRONG gaze", D_MINUS_E, "#191919")] + \
            [(f"{NAMES[c]} − a", DELTAS[c], COLS[c]) for c in ("e", "d", "c", "b")]
    rows = items[::-1]
    for y, (lab, (d, lo, hi), col) in enumerate(rows):
        ax.plot([lo, hi], [y, y], color=col, lw=2.2, solid_capstyle="round", zorder=2)
        ax.plot([d], [y], "o", ms=8, color=col, mec="white", mew=1.5, zorder=3)
        ax.text(hi + 0.6, y, f"{d:+.1f}  ({lo:+.1f} to {hi:+.1f})", va="center", fontsize=8.3, color=INK,
                weight="bold" if lab.startswith("d − e") else "normal")
    ax.axvline(0, color=INK2, lw=1, ls=(0, (4, 3)))
    ax.text(0.4, len(rows) - 0.4, "0 = no effect", fontsize=7.5, color=INK2, va="center")
    ax.axhspan(len(rows) - 1.5, len(rows) - 0.5, color="#f6f6f6", zorder=0)
    ax.set_yticks(range(len(rows)), [r[0] for r in rows], fontsize=8.2)
    ax.set_xlim(-18, 38)
    ax.set_ylim(-0.6, len(rows) - 0.2)
    ax.set_xlabel("difference in accuracy points, with 95% CI · paired bootstrap, 533 questions")
    ax.grid(axis="x", color=GRID, zorder=0)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.tick_params(axis="y", length=0)
    fig.tight_layout()
    fig.savefig(HERE / "chart_delta.png")
    plt.close(fig)


def paper_chart():
    rows = [("Qwen3-VL-8B-Thinking", 28.1, "z"), ("Qwen3-VL-8B-Instruct", 28.3, "z"), ("Claude Sonnet 4.6", 30.2, "z"),
            ("Qwen3.5-9B", 32.8, "z"), ("GPT-5.4", 34.9, "z"), ("Video-R1-7B", 37.1, "z"),
            ("Claude Opus 5.5, frames only (ours, a)", 38.6, "o"), ("Gemini 3.1 Pro", 41.8, "z"),
            ("Qwen3-VL-8B + SGR (RL-trained)", 46.3, "t"), ("Qwen3.5-9B + SGR (RL-trained)", 48.0, "t"),
            ("Claude Opus 5.5 + Gaze-LLE (ours, d)", 49.9, "o")]
    col = {"z": "#257de0", "t": "#00a383", "o": "#e0601e"}
    lab = {"z": "paper: no extra training", "t": "paper: RL-trained on GRASP (SGR)", "o": "ours: training-free"}
    fig, ax = plt.subplots(figsize=(8.4, 3.6), dpi=200)
    seen = set()
    for i, (n, v, g) in enumerate(rows):
        ax.barh(i, v, 0.68, color=col[g], label=None if g in seen else lab[g], zorder=2)
        seen.add(g)
        ax.text(v + 0.6, i, f"{v:.1f}", va="center", fontsize=8, color=INK, weight="bold" if g == "o" else "normal")
    ax.set_yticks(range(len(rows)), [r[0] for r in rows], fontsize=8.2)
    ax.set_xlim(0, 60)
    ax.set_xlabel("GRASP-Bench gaze accuracy (%)")
    ax.grid(axis="x", color=GRID, zorder=0)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.legend(frameon=False, loc="lower right", fontsize=8)
    fig.tight_layout()
    fig.savefig(HERE / "chart_paper.png")
    plt.close(fig)


def pipeline_svg():
    s = S(760, 150)
    specs = [("gray", ["GRASP-Bench clip", "533 gaze questions", "≤10 frames at 2 fps"]),
             ("blue", ["YOLO pose", "finds every head", "tags H1, H2, …"]),
             ("orange", ["Gaze-LLE", "Fiona, CVPR 2025", "where each head looks"]),
             ("aqua", ["Gaze cues", "arrows on frames and/or", "text “H1 → H2 in 7/10”"]),
             ("violet", ["Claude Opus 5.5", "answers A–F", "5 conditions a–e"]),
             ("yellow", ["Score", "vs. gold answer", "paired bootstrap CI"])]
    bw, gap = 110, 17
    for i, (c, lines) in enumerate(specs):
        x = 6 + i * (bw + gap)
        s.box(x, 14, bw, 70, lines, c, fs=9.6)
        if i:
            s.arrow(x - gap, 49, x - 1, 49)
    s.text(380, 112, "Training-free: no model is trained. Gaze-LLE and YOLO run on one Chalk H100; Claude is called through the API.",
           fs=10)
    s.text(380, 132, "Condition a gets the same frames without any gaze cue, so a vs. b/c/d isolates the effect of the gaze model.",
           fs=10)
    return s.render()


if __name__ == "__main__":
    acc_chart()
    delta_chart()
    paper_chart()
    (HERE / "pipeline.svg").write_text(pipeline_svg())
    print("charts ok")
