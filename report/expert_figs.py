"""Hand-drawn SVG sketches for the GazeLoop expert briefing (boxes, arrows, stick people)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from diagrams import COL, INK, INK2, S, fig_arch  # noqa: E402,F401

PCOL = ["#257de0", "#e0601e", "#00a383", "#6a4ce2", "#d28e05"]


def person(s, x, y, label, c="#257de0", r=13):
    """Head circle at (x, y) with a body; label under it."""
    s.raw(f'<path d="M{x - 18},{y + 46} Q{x},{y + 14} {x + 18},{y + 46} Z" fill="#f1f1f1" stroke="#b5b5b5"/>')
    s.raw(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#ffffff" stroke="{c}" stroke-width="2"/>')
    s.text(x, y + 4, label, fs=10, color=INK, weight="bold")


def gaze(s, x1, y1, x2, y2, c="#257de0", dash=False):
    s.arrow(x1, y1, x2, y2, c=c, w=2, dash=dash)


def panel(s, x, y, w, h, title, sub):
    s.raw(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="#fbfbfb" stroke="#d6d6d6"/>')
    s.text(x + w / 2, y + 17, title, fs=10.5, color=INK, weight="bold")
    s.text(x + w / 2, y + h - 9, sub, fs=9, color=INK2)


def fig_concepts():
    s = S(760, 175)
    W, H, g = 146, 160, 7
    xs = [4 + i * (W + g) for i in range(5)]
    # 1 gaze target
    x = xs[0]; panel(s, x, 6, W, H, "Gaze target", "Where does A look?")
    person(s, x + 32, 78, "A")
    s.raw(f'<rect x="{x + 104}" y="96" width="22" height="18" rx="3" fill="#fdf1d6" stroke="#d28e05" stroke-width="1.5"/>')
    gaze(s, x + 46, 80, x + 102, 100)
    # 2 mutual gaze
    x = xs[1]; panel(s, x, 6, W, H, "Mutual gaze", "A and B look at each other")
    person(s, x + 34, 78, "A"); person(s, x + 112, 78, "B", c="#e0601e")
    gaze(s, x + 48, 74, x + 97, 74); gaze(s, x + 98, 84, x + 49, 84, c="#e0601e")
    # 3 joint attention
    x = xs[2]; panel(s, x, 6, W, H, "Joint attention", "A and B look at the same thing")
    person(s, x + 30, 70, "A"); person(s, x + 116, 70, "B", c="#e0601e")
    s.raw(f'<rect x="{x + 62}" y="112" width="22" height="16" rx="3" fill="#fdf1d6" stroke="#d28e05" stroke-width="1.5"/>')
    gaze(s, x + 40, 80, x + 64, 112); gaze(s, x + 106, 80, x + 83, 112, c="#e0601e")
    # 4 gaze shift / following over time
    x = xs[3]; panel(s, x, 6, W, H, "Following a gaze", "B turns to where A looks (time)")
    person(s, x + 30, 74, "A"); person(s, x + 72, 74, "B", c="#e0601e")
    s.raw(f'<rect x="{x + 112}" y="44" width="22" height="16" rx="3" fill="#fdf1d6" stroke="#d28e05" stroke-width="1.5"/>')
    gaze(s, x + 40, 66, x + 110, 52)
    gaze(s, x + 84, 68, x + 110, 56, c="#e0601e", dash=True)
    s.text(x + 104, 98, "t = 1 s → 2 s", fs=8.5, color=INK2)
    # 5 out of frame
    x = xs[4]; panel(s, x, 6, W, H, "Out of frame", "A looks at something not visible")
    s.raw(f'<rect x="{x + 12}" y="32" width="96" height="98" fill="none" stroke="#8a8a8a" stroke-dasharray="4 3"/>')
    person(s, x + 52, 76, "A")
    gaze(s, x + 66, 74, x + 136, 66)
    s.text(x + 60, 46, "camera frame", fs=8.5, color=INK2)
    return s.render()


def fig_timeline():
    s = S(760, 190)
    s.raw('<line x1="30" y1="95" x2="740" y2="95" stroke="#b5b5b5" stroke-width="2"/>')
    years = {2022: 112, 2023: 252, 2024: 392, 2025: 532, 2026: 660}
    for y, x in years.items():
        s.raw(f'<circle cx="{x}" cy="95" r="6" fill="#257de0"/>')
        s.text(x, 115, str(y), fs=10.5, color=INK, weight="bold")
    items = [(2022, "up", ["Egocentric gaze estimation", "(BMVC) · Ego4D (CVPR)"], "gray"),
             (2023, "down", ["Auditory attention in conversations", "(CVPR) · Werewolf Among Us"], "gray"),
             (2024, "up", ["Social interactions MMSI (CVPR oral)", "gaze anticipation (ECCV)"], "blue"),
             (2025, "down", ["Gaze-LLE (CVPR highlight)", "SocialGesture (CVPR)"], "orange"),
             (2026, "up", ["GRASP (NeurIPS) · 3D scanpaths", "(CVPR) · postdoc at BAIR"], "aqua")]
    for y, pos, lines, c in items:
        x = years[y]
        by = 18 if pos == "up" else 128
        s.box(x - 92, by, 184, 46, lines, c, fs=9.4)
        s.raw(f'<line x1="{x}" y1="{by + 46 if pos == "up" else 101}" x2="{x}" y2="{89 if pos == "up" else by}" '
              f'stroke="#b5b5b5" stroke-dasharray="3 3"/>')
    return s.render()


def fig_oldnew():
    s = S(760, 215)
    s.text(185, 16, "Earlier gaze models (2015–2024)", fs=11.5, color=INK, weight="bold")
    for i, (t, c) in enumerate([("Scene encoder", "gray"), ("Head encoder", "gray"), ("Depth model", "gray"),
                                ("Pose model", "gray")]):
        s.box(20, 28 + i * 40, 130, 32, [t], c, fs=10)
        s.arrow(150, 44 + i * 40, 196, 104)
    s.box(198, 80, 110, 48, ["Fusion network", "trained from scratch"], "gray", fs=10)
    s.arrow(308, 104, 330, 104)
    s.box(331, 84, 50, 40, ["Map"], "aqua", fs=10)
    s.text(185, 200, "25–105 million learned parameters · several models per image", fs=10, color=INK2)
    s.raw('<line x1="395" y1="20" x2="395" y2="195" stroke="#e1e1e1" stroke-width="2"/>')
    s.text(580, 16, "Gaze-LLE (Ryan et al., CVPR 2025)", fs=11.5, color=INK, weight="bold")
    s.box(412, 60, 120, 56, ["DINOv2", "one big FROZEN", "image encoder"], "blue", fs=10)
    s.arrow(532, 88, 560, 88)
    s.box(492, 140, 116, 44, ["Head prompt", "“this person”"], "orange", fs=10)
    s.arrow(560, 140, 588, 112, c="orange")
    s.box(561, 60, 112, 56, ["Small decoder", "3 transformer layers", "the only part trained"], "orange", fs=10)
    s.arrow(673, 88, 690, 88)
    s.box(691, 60, 62, 56, ["Heatmap", "+ in/out"], "aqua", fs=10)
    s.text(585, 200, "2.8–2.9 million learned parameters · trained in under 1.5 GPU-hours", fs=10, color=INK2)
    return s.render()


def fig_heatmap():
    s = S(760, 205)
    s.raw('<defs><radialGradient id="hm"><stop offset="0" stop-color="#e0601e" stop-opacity="0.95"/>'
          '<stop offset="0.5" stop-color="#f2a600" stop-opacity="0.45"/><stop offset="1" stop-color="#f2a600" '
          'stop-opacity="0"/></radialGradient></defs>')
    s.raw('<rect x="10" y="10" width="290" height="185" rx="6" fill="#ffffff" stroke="#b5b5b5"/>')
    s.raw('<circle cx="232" cy="78" r="46" fill="url(#hm)"/>')
    person(s, 60, 80, "H1"); person(s, 232, 78, "H2", c="#e0601e")
    s.raw('<rect x="211" y="57" width="42" height="42" fill="none" stroke="#e0601e" stroke-dasharray="4 3"/>')
    s.raw('<circle cx="246" cy="66" r="4" fill="#191919"/>')
    gaze(s, 74, 78, 240, 67)
    s.text(155, 182, "Gaze-LLE heatmap for H1 (orange = likely target)", fs=9.5)
    s.text(262, 58, "peak", fs=9, color=INK)
    s.arrow(305, 102, 336, 102)
    s.raw('<rect x="338" y="14" width="292" height="176" rx="8" fill="#fbfbfb" stroke="#d6d6d6"/>')
    rules = [("1.", "Peak inside a head box (enlarged ×1.6)?", "→ that person"),
             ("2.", "Else inside a person's body box?", "→ that person"),
             ("3.", "In/out score below 0.5?", "→ “outside the frame”"),
             ("4.", "Otherwise", "→ “something that is not a person”")]
    s.text(484, 34, "How a peak becomes a target", fs=10.5, color=INK, weight="bold")
    for i, (n, a, b) in enumerate(rules):
        y = 60 + i * 34
        s.text(352, y, n, fs=10, color=INK, anchor="start", weight="bold")
        s.text(370, y, a, fs=9.6, color=INK, anchor="start")
        s.text(370, y + 14, b, fs=9.6, color="#1757ac", anchor="start")
    s.arrow(630, 102, 656, 102)
    s.box(657, 72, 96, 60, ["H1 → H2", "one line per head", "per frame"], "aqua", fs=10)
    return s.render()


def fig_grasp():
    s = S(760, 218)
    names = ["T1 Gaze target · 70", "T2 Gaze event · 114", "T3 Mutual gaze · 110", "T4 Gaze following · 67",
             "T5 Temporal gaze · 88", "T6 Group attention · 84"]
    s.text(130, 16, "Gaze T1–T6 (we use these: 533)", fs=11, color=INK, weight="bold")
    for i, n in enumerate(names):
        s.box(20, 26 + i * 28, 220, 24, [n], "blue", fs=9.6, rx=5)
    s.text(395, 16, "Gesture G1–G6", fs=11, color=INK2, weight="bold")
    for i in range(6):
        s.box(300, 26 + i * 28, 190, 24, [f"G{i + 1}"], "gray", fs=9.6, rx=5)
    s.text(630, 16, "Joint gaze + gesture J1–J4", fs=11, color=INK2, weight="bold")
    for i in range(4):
        s.box(550, 26 + i * 28, 190, 24, [f"J{i + 1}"], "gray", fs=9.6, rx=5)
    s.text(380, 210, "GRASP-Bench test split: 1,196 questions in 16 categories. Short gaze names are ours (from the "
                     "category labels); numbers = questions.", fs=9.2)
    return s.render()


def fig_twoways():
    s = S(760, 214)
    s.raw('<rect x="8" y="8" width="365" height="184" rx="10" fill="#fbfbfb" stroke="#d6d6d6"/>')
    s.raw('<rect x="387" y="8" width="365" height="184" rx="10" fill="#f4f9ff" stroke="#257de0"/>')
    s.text(190, 30, "Route 1 · GRASP paper: TRAIN the generalist", fs=11, color=INK, weight="bold")
    s.box(24, 48, 100, 56, ["Open VLM", "8–9B params"], "gray", fs=10)
    s.arrow(124, 76, 150, 76)
    s.box(151, 48, 100, 56, ["RL post-training", "GRPO + SGR", "reward"], "orange", fs=10)
    s.arrow(251, 76, 274, 76)
    s.box(275, 48, 86, 56, ["Gaze score", "46.3–48.0%"], "aqua", fs=10)
    s.text(190, 132, "Needs GPUs for training and the GRASP training data.", fs=9.6)
    s.text(190, 150, "Model learns gaze reasoning inside its weights.", fs=9.6)
    s.text(570, 30, "Route 2 · GazeLoop: give it a SPECIALIST TOOL", fs=11, color=INK, weight="bold")
    s.box(400, 48, 96, 56, ["Gaze-LLE", "specialist", "(frozen)"], "orange", fs=10)
    s.arrow(496, 76, 520, 76)
    s.box(521, 48, 108, 56, ["Claude Opus 5.5", "generalist", "(unchanged)"], "violet", fs=10)
    s.arrow(629, 76, 652, 76)
    s.box(653, 48, 88, 56, ["Gaze score", "49.9%"], "aqua", fs=10)
    s.text(570, 132, "No training. Works with any model that sees images.", fs=9.6)
    s.text(570, 150, "Gaze knowledge stays in the tool; easy to swap or improve.", fs=9.6)
    s.text(380, 208, "Not like-for-like (different models and setups); it shows the two routes land in the same range.",
           fs=9.2, color=INK2)
    return s.render()


def mini_frame(s, x, y, w, h, arrows, text, wrong=False, title=""):
    s.raw(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="#ffffff" stroke="#8a8a8a"/>')
    pts = [(x + 26, y + 40), (x + w / 2, y + 34), (x + w - 26, y + 40)]
    for i, (px, py) in enumerate(pts):
        s.raw(f'<circle cx="{px}" cy="{py}" r="9" fill="#fff" stroke="{PCOL[i]}" stroke-width="1.8"/>')
        s.raw(f'<path d="M{px - 12},{py + 30} Q{px},{py + 8} {px + 12},{py + 30} Z" fill="#f1f1f1" stroke="#b5b5b5"/>')
        s.text(px, py - 13, f"P{i}", fs=8.5, color=INK2)
        if arrows or text:
            s.raw(f'<rect x="{px - 9}" y="{py + 32}" width="18" height="11" rx="2" fill="#ffe600"/>')
            s.text(px, py + 41, f"H{i + 1}", fs=8, color=INK, weight="bold")
    if arrows:
        (a, b, c) = pts
        if not wrong:
            s.arrow(a[0] + 8, a[1] - 5, c[0] - 10, c[1] - 6, c=PCOL[0], w=1.6)
            s.arrow(c[0] - 8, c[1] + 5, a[0] + 10, a[1] + 6, c=PCOL[2], w=1.6)
        else:
            s.arrow(a[0] + 9, a[1] - 2, b[0] - 10, b[1], c=PCOL[0], w=1.6)
            s.arrow(c[0] - 9, c[1], b[0] + 10, b[1] + 2, c=PCOL[2], w=1.6)
    if text:
        tx = "H1 → H2 · H3 → H2" if wrong else "H1 → H3 · H3 → H1"
        s.raw(f'<rect x="{x}" y="{y + h + 4}" width="{w}" height="18" rx="3" fill="{"#fde8dd" if wrong else "#e3effc"}"/>')
        s.text(x + w / 2, y + h + 17, tx, fs=8.6, color=INK)
    s.text(x + w / 2, y - 7, title, fs=10, color=INK, weight="bold")


def fig_conditions():
    s = S(760, 170)
    W, g = 140, 12
    specs = [("a · frames only", False, False, False), ("b · + gaze text", False, True, False),
             ("c · + gaze arrows", True, False, False), ("d · arrows + text", True, True, False),
             ("e · WRONG gaze (control)", True, True, True)]
    for i, (t, ar, tx, wr) in enumerate(specs):
        mini_frame(s, 6 + i * (W + g), 22, W, 100, ar, tx, wr, t)
    s.text(380, 164, "Same frames and question in every condition. Real gaze here: P0 and P2 look at each other. "
                     "In e the arrows point at the wrong person.", fs=9.2)
    return s.render()


def fig_bootstrap():
    s = S(760, 200)
    import random

    rnd = random.Random(4)
    s.text(110, 16, "1 · Every question scored twice", fs=10.5, color=INK, weight="bold")
    for row, (lab, p) in enumerate([("a", 0.39), ("d", 0.5)]):
        s.text(16, 44 + row * 30, lab, fs=10.5, color=INK, weight="bold", anchor="start")
        for k in range(16):
            ok = rnd.random() < p
            s.raw(f'<rect x="{30 + k * 11}" y="{32 + row * 30}" width="9" height="16" rx="2" '
                  f'fill="{"#00a383" if ok else "#e5e5e5"}"/>')
    s.text(110, 106, "green = correct · same 533 questions", fs=9, color=INK2)
    s.text(110, 122, "(16 shown)", fs=9, color=INK2)
    s.arrow(214, 70, 250, 70)
    s.text(355, 16, "2 · Resample 2,000 times", fs=10.5, color=INK, weight="bold")
    for i in range(4):
        y = 30 + i * 30
        s.raw(f'<rect x="254" y="{y}" width="200" height="22" rx="4" fill="#f4f9ff" stroke="#b6d5f8"/>')
        s.text(354, y + 15, ["draw 533 questions with replacement", "→ accuracy d − accuracy a",
                             "e.g. +12.1 points", "… 2,000 differences"][i], fs=9.2, color=INK)
    s.arrow(458, 70, 494, 70)
    s.text(625, 16, "3 · Read the middle 95%", fs=10.5, color=INK, weight="bold")
    import math

    bars = [math.exp(-((k - 12) / 5.2) ** 2) for k in range(25)]
    for k, v in enumerate(bars):
        hgt = v * 90
        s.raw(f'<rect x="{510 + k * 9}" y="{118 - hgt}" width="7" height="{hgt}" fill="#e0601e" opacity="0.75"/>')
    for xx, lab in ((537, "+6.6"), (717, "+16.1")):
        s.raw(f'<line x1="{xx}" y1="22" x2="{xx}" y2="122" stroke="#191919" stroke-dasharray="3 3"/>')
        s.text(xx, 136, lab, fs=9.5, color=INK, weight="bold")
    s.raw('<line x1="505" y1="122" x2="745" y2="122" stroke="#8a8a8a"/>')
    s.text(625, 156, "95% CI = +6.6 to +16.1 points. 0 lies far to the left,", fs=9.4)
    s.text(625, 171, "so “no effect” is not a plausible explanation.", fs=9.4)
    s.text(380, 194, "Paired = both conditions are resampled on the SAME questions, so easy/hard questions cancel out.",
           fs=9.2, color=INK2)
    return s.render()


def fig_map():
    s = S(760, 225)
    s.box(275, 85, 210, 60, ["GazeLoop today", "Gaze-LLE as a tool for Claude", "+11 points, no training"], "violet", fs=10)
    ideas = [(10, 10, "aqua", ["Temporal gaze tool (fixes T5)", "builds on her gaze anticipation", "and 3D scanpath work"]),
             (520, 10, "orange", ["Eye-contact cue (fixes T3)", "detect mutual gaze directly", "instead of two arrows"]),
             (10, 160, "blue", ["Tool inside RL training", "combine with GRASP's SGR:", "train a model to USE Gaze-LLE"]),
             (520, 160, "yellow", ["Gaze + gesture tools", "for the G and J categories", "(SocialGesture, CVPR 2025)"])]
    for x, y, c, lines in ideas:
        s.box(x, y, 230, 58, lines, c, fs=9.8)
    s.arrow(275, 100, 240, 60, c="aqua"); s.arrow(485, 100, 520, 60, c="orange")
    s.arrow(275, 130, 240, 168, c="blue"); s.arrow(485, 130, 520, 168, c="yellow")
    return s.render()


FIGS = {"concepts": fig_concepts, "timeline": fig_timeline, "oldnew": fig_oldnew, "arch": fig_arch,
        "heatmap": fig_heatmap, "grasp": fig_grasp, "twoways": fig_twoways, "conditions": fig_conditions,
        "bootstrap": fig_bootstrap, "map": fig_map}
