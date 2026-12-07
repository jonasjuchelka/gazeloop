"""Hand-built SVG diagrams for the Fiona report (boxes + arrows, palette from dataviz reference)."""
from html import escape

COL = {
    "blue": ("#257de0", "#e3effc"), "orange": ("#f47230", "#fde8dd"),
    "aqua": ("#00a383", "#d9f5ee"), "yellow": ("#d28e05", "#fdf1d6"),
    "violet": ("#6a4ce2", "#ebe6fc"), "gray": ("#8a8a8a", "#f1f1f1"),
}
INK, INK2 = "#191919", "#666666"
FONT = "Helvetica, Arial, 'Liberation Sans', 'DejaVu Sans', sans-serif"


class S:
    def __init__(self, w, h):
        self.w, self.h, self.items, self.markers = w, h, [], set()

    def text(self, x, y, s, fs=11, color=INK2, anchor="middle", weight="normal", italic=False):
        st = ' font-style="italic"' if italic else ""
        self.items.append(f'<text x="{x}" y="{y}" font-size="{fs}" fill="{color}" text-anchor="{anchor}" '
                          f'font-weight="{weight}"{st}>{escape(s)}</text>')

    def box(self, x, y, w, h, lines, c="blue", fs=11, rx=8, align="middle"):
        stroke, fill = COL[c]
        self.items.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" '
                          f'stroke="{stroke}" stroke-width="1.5"/>')
        lh = fs * 1.32
        y0 = y + h / 2 - (len(lines) - 1) * lh / 2 + fs * 0.36
        tx = x + w / 2 if align == "middle" else x + 10
        for i, ln in enumerate(lines):
            self.text(tx, y0 + i * lh, ln, fs=fs if i else fs + 0.5, color=INK if i == 0 else "#3d3d3d",
                      anchor="middle" if align == "middle" else "start", weight="bold" if i == 0 else "normal")

    def _marker(self, color):
        mid = "m" + color.strip("#")
        self.markers.add((mid, color))
        return mid

    def arrow(self, x1, y1, x2, y2, c="#7a7a7a", w=1.6, dash=False):
        color = COL[c][0] if c in COL else c
        d = ' stroke-dasharray="5 4"' if dash else ""
        self.items.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{w}"{d} '
                          f'marker-end="url(#{self._marker(color)})"/>')

    def path(self, d, c="#7a7a7a", w=1.6, arrow=True, fill="none", dash=False):
        color = COL[c][0] if c in COL else c
        m = f' marker-end="url(#{self._marker(color)})"' if arrow else ""
        ds = ' stroke-dasharray="5 4"' if dash else ""
        self.items.append(f'<path d="{d}" stroke="{color}" stroke-width="{w}" fill="{fill}"{m}{ds}/>')

    def raw(self, s):
        self.items.append(s)

    def render(self):
        defs = "".join(
            f'<marker id="{mid}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
            f'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{col}"/></marker>'
            for mid, col in sorted(self.markers))
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="100%" '
                f'font-family="{FONT}" role="img"><defs>{defs}</defs>'
                f'<rect width="{self.w}" height="{self.h}" fill="#ffffff"/>{"".join(self.items)}</svg>')


def chain(specs, w=760, h=86, bw=136, gap=14):
    s = S(w, h)
    for i, (c, lines) in enumerate(specs):
        x = 8 + i * (bw + gap)
        s.box(x, 12, bw, 62, lines, c, fs=10.5)
        if i:
            s.arrow(x - gap, 43, x - 1, 43)
    return s.render()


def fig_arch():
    s = S(760, 255)
    s.box(10, 55, 120, 80, ["Input image", "448 × 448 px", "+ head box of A"], "blue")
    s.arrow(130, 95, 157, 95)
    s.box(158, 55, 128, 80, ["DINOv2 encoder", "FROZEN, not trained", "sees whole scene once"], "gray")
    s.arrow(286, 95, 311, 95)
    s.box(312, 55, 112, 80, ["Scene tokens", "32 × 32 grid", "1 per 14-px patch"], "gray")
    s.arrow(424, 95, 439, 95)
    s.raw('<circle cx="452" cy="95" r="12" fill="#fde8dd" stroke="#f47230" stroke-width="1.5"/>')
    s.text(452, 100, "+", fs=16, color=INK, weight="bold")
    s.box(390, 168, 124, 60, ["Head prompt", "learned vector added", "to A's head tokens"], "orange", fs=10.5)
    s.arrow(452, 168, 452, 108, c="orange")
    s.arrow(464, 95, 489, 95)
    s.box(490, 55, 118, 80, ["Decoder · LEARNED", "3 transformer layers", "head ↔ far objects"], "orange", fs=10.5)
    s.arrow(608, 80, 631, 50)
    s.arrow(608, 110, 631, 148)
    s.box(632, 15, 120, 62, ["Heatmap 64 × 64", "where A looks"], "aqua")
    s.box(632, 122, 120, 56, ["In/out score", "target inside frame?"], "aqua")
    for i, (c, t) in enumerate([("gray", "frozen"), ("orange", "learned"), ("aqua", "output"), ("blue", "input")]):
        s.raw(f'<rect x="{12 + i * 78}" y="176" width="12" height="12" rx="3" fill="{COL[c][1]}" stroke="{COL[c][0]}"/>')
        s.text(30 + i * 78, 186, t, fs=10.5, anchor="start")
    s.text(380, 247, "Learned part ≈ 2.8M parameters (ViT-B); prior methods learn 25–105M. Scene encoded once for all people.",
           fs=10.5)
    return s.render()


def fig_graph():
    s = S(760, 240)
    s.box(10, 40, 100, 56, ["Heatmap", "of person A"], "aqua")
    s.arrow(110, 68, 134, 68)
    s.box(135, 40, 95, 56, ["Peak", "(x, y)"], "gray")
    s.arrow(230, 68, 254, 68)
    s.box(255, 40, 130, 56, ["Is the peak inside", "another head box?"], "yellow", fs=10.5)
    s.arrow(290, 96, 262, 138, c="violet")
    s.arrow(350, 96, 378, 138)
    s.text(262, 120, "yes", fs=10.5, color=COL["violet"][0], weight="bold")
    s.text(380, 120, "no", fs=10.5, weight="bold")
    s.box(200, 140, 120, 56, ["Edge A → B", "A looks at B"], "violet")
    s.box(330, 140, 120, 56, ["Object at (x, y)", "or out of frame", ], "gray", fs=10.5)
    s.text(390, 214, "(in/out score < 0.5)", fs=10)
    s.raw('<line x1="472" y1="18" x2="472" y2="225" stroke="#e7e7e7" stroke-width="1.5"/>')

    def node(x, y, t):
        s.raw(f'<circle cx="{x}" cy="{y}" r="19" fill="#ebe6fc" stroke="#6a4ce2" stroke-width="1.5"/>')
        s.text(x, y + 5, t, fs=13, color=INK, weight="bold")
    node(525, 65, "A"); node(700, 65, "B"); node(520, 185, "C"); node(705, 185, "D")
    s.arrow(545, 59, 679, 59, c="violet", w=2.2)
    s.arrow(680, 71, 546, 71, c="violet", w=2.2)
    s.raw('<rect x="590" y="165" width="50" height="36" rx="5" fill="#d9f5ee" stroke="#00a383" stroke-width="1.5"/>')
    s.text(615, 188, "cup", fs=11, color=INK)
    s.arrow(540, 185, 588, 184, c="aqua", w=2.2)
    s.arrow(685, 185, 642, 184, c="aqua", w=2.2)
    s.text(612, 40, "mutual gaze: A → B and B → A", fs=10.5, color=COL["violet"][0], weight="bold")
    s.text(612, 228, "joint attention: C and D → same object", fs=10.5, color=COL["aqua"][0], weight="bold")
    s.text(612, 120, "per frame → smooth over time", fs=10, italic=True)
    return s.render()


def fig_ladder():
    s = S(760, 240)
    steps = [("gray", ["1 · Pixels", "the video frame"]), ("violet", ["2 · Where?", "gaze target"]),
             ("violet", ["3 · To whom?", "social attention graph"]), ("violet", ["4 · Why?", "intent, roles, persuasion"]),
             ("orange", ["5 · How do they feel?", "emotion"])]
    for i, (c, l) in enumerate(steps):
        x, y = 10 + i * 150, 160 - i * 35
        s.box(x, y, 138, 52, l, c, fs=10.5)
        if i:
            s.arrow(x - 12, y + 26 + 35, x - 1, y + 26)
    s.path("M160,218 L160,226 L586,226 L586,218", c="violet", arrow=False, w=1.5)
    s.text(373, 238, "Fiona's research: rungs 2–4 (gaze, social interaction, non-verbal reasoning)", fs=10.5,
           color=COL["violet"][0], weight="bold")
    s.text(679, 100, "your long-term goal", fs=10.5, color=COL["orange"][0], weight="bold")
    s.text(84, 150, "input", fs=10)
    return s.render()


def fig_ideation():
    s = S(760, 410)
    groups = [("violet", ["Fiona's papers (hooks)", "Gaze-LLE '25: hypothesis, social gaze", "GRASP '26: MLLMs miss who-sees-whom",
                          "MMSI '24: who talks to whom", "Werewolf '23 · SAAL '23"]),
              ("blue", ["Darrell lab themes", "Vision & language / VLMs", "Video understanding",
                        "Representation learning", "Perception-based HCI"]),
              ("orange", ["Your edge", "SAEs (Emma Pierson project)", "Claude API, agents, Chalk",
                          "Interest: attention → emotion", "Compute: Colab / Chalk GPU"])]
    for i, (c, l) in enumerate(groups):
        s.box(10 + i * 250, 10, 240, 118, l, c, fs=10.5)
        s.arrow(130 + i * 250, 128, 130 + i * 250, 150, w=1.4)
    s.raw('<line x1="97" y1="150" x2="658" y2="150" stroke="#7a7a7a" stroke-width="1.6"/>')
    pats = [["A · Apply her tool", "to her newest benchmark"], ["B · Turn a sentence of", "her paper into a test"],
            ["C · Zero-shot baseline", "for her own task"], ["D · Combine two", "of her papers"]]
    pxs = [97, 284, 471, 658]
    for x, l in zip(pxs, pats):
        s.arrow(x, 150, x, 171, w=1.4)
        s.box(x - 87, 172, 174, 56, l, "yellow", fs=10.5)
    projs = [["P1 · Gaze expert", "for MLLMs ★"], ["P2 · Social", "gaze graph"], ["P3 · What DINOv2", "knows about gaze"],
             ["P4 · Who is the speaker", "talking to?"], ["P5 · Gaze in", "Werewolf games"]]
    cx = [80, 230, 380, 530, 680]
    for x, l in zip(cx, projs):
        s.box(x - 70, 292, 140, 62, l, "aqua", fs=10.5)
    for a, b in [(0, 0), (1, 1), (1, 2), (2, 3), (3, 4)]:
        s.arrow(pxs[a], 228, cx[b], 291, w=1.4)
    s.text(380, 390, "Then: gates → weighted score → Heilmeier check (Section 5)", fs=11, italic=True)
    return s.render()


def fig_scores():
    rows = [("P1 · Gaze expert for MLLMs", 63), ("P2 · Social gaze graph", 57), ("P3 · What DINOv2 knows", 55),
            ("P4 · Who is the speaker talking to?", 53), ("P5 · Gaze in Werewolf games", 49),
            ("Desk tracker (contrast)", 43)]
    s = S(760, 270)
    x0, sc, top, pitch, bh = 250, 6.3, 34, 34, 20
    s.text(10, 18, "Weighted score, max 70 (my estimates)", fs=11.5, color=INK, anchor="start", weight="bold")
    for t in range(0, 71, 10):
        x = x0 + t * sc
        s.raw(f'<line x1="{x}" y1="{top - 6}" x2="{x}" y2="{top + pitch * 6 - 8}" stroke="{"#c2c2c2" if t == 0 else "#e7e7e7"}" stroke-width="1"/>')
        s.text(x, top + pitch * 6 + 8, str(t), fs=10)
    for i, (lab, v) in enumerate(rows):
        y = top + i * pitch
        w, r = v * sc, 4
        col = "#257de0" if i == 0 else "#84b9f3"
        s.raw(f'<path d="M{x0},{y} h{w - r} a{r},{r} 0 0 1 {r},{r} v{bh - 2 * r} a{r},{r} 0 0 1 -{r},{r} h-{w - r} z" fill="{col}"/>')
        s.text(x0 - 10, y + 14, lab, fs=11, color=INK, anchor="end", weight="bold" if i == 0 else "normal")
        s.text(x0 + w + 6, y + 14, str(v), fs=11, color=INK, anchor="start", weight="bold" if i == 0 else "normal")
    return s.render()


def fig_timeline():
    s = S(760, 215)
    x0, ph = 120, 27.5  # t=0 -> Sat 23:00

    def X(t): return x0 + t * ph
    rows = [("Fiona project", 40, "#257de0"), ("Chalk hackathon", 88, "#f47230"), ("Sleep", 136, "#00b894")]
    for lab, y, _ in rows:
        s.text(x0 - 10, y + 19, lab, fs=11, color=INK, anchor="end", weight="bold")
    for t, lab in [(1, "Sun 00:00"), (4, "03:00"), (7, "06:00"), (10, "09:00"), (13, "12:00"),
                   (16, "15:00"), (19, "18:00"), (22, "21:00")]:
        s.raw(f'<line x1="{X(t)}" y1="30" x2="{X(t)}" y2="172" stroke="#e7e7e7" stroke-width="1"/>')
        s.text(X(t), 190, lab, fs=9.5)

    def blk(t1, t2, y, col, lines, txt="#ffffff"):
        s.raw(f'<rect x="{X(t1) + 1}" y="{y}" width="{X(t2) - X(t1) - 2}" height="30" rx="4" fill="{col}"/>')
        for i, l in enumerate(lines):
            s.text((X(t1) + X(t2)) / 2, y + (19 if len(lines) == 1 else 13 + i * 11), l, fs=9.5 if len(lines) > 1 else 10,
                   color=txt, weight="bold")
    blk(0.5, 1.5, 40, "#257de0", [])
    s.text(X(0.5), 32, "Setup Sat 23:30 (Colab, data check)", fs=9.5, color=INK, anchor="start")
    blk(17, 20, 40, "#257de0", ["Engine + eval", "16:00–19:00"])
    blk(20, 22, 40, "#257de0", ["Analysis", "+ write-up"])
    blk(9, 15.75, 88, "#f47230", ["Chalk build (existing plan)"])
    blk(16, 16.5, 88, "#f47230", [])
    s.text(X(16.25), 132, "Pitch 15:00", fs=9.5, color=INK, weight="bold")
    blk(1.5, 9, 136, "#00b894", ["Sleep 00:30–08:00"], txt="#0b0b0b")
    s.raw(f'<line x1="{X(22)}" y1="28" x2="{X(22)}" y2="172" stroke="#191919" stroke-width="1.5" stroke-dasharray="4 3"/>')
    s.text(X(22) - 4, 205, "21:00 freeze", fs=10.5, color=INK, anchor="end", weight="bold")
    return s.render()


def fig_outreach():
    s = S(760, 175)
    row1 = [("blue", ["1 · Weekend demo", "one number + failure cases"]), ("violet", ["2 · Email Fiona", "4 sentences + repo link"]),
            ("violet", ["3 · 15-min meeting", "before ~Dec 18 (fly Dec 21)"])]
    row2 = [("yellow", ["4 · 1-page proposal", "Heilmeier answers + plan"]), ("orange", ["5 · Trevor Darrell's OK", "lab host, Berkeley side"]),
            ("aqua", ["6 · Kolisch signs (TUM)", "remote from Munich, ~March"])]
    xs = [10, 270, 530]
    for i, (c, l) in enumerate(row1):
        s.box(xs[i], 10, 220, 56, l, c, fs=10.5)
        if i:
            s.arrow(xs[i] - 40, 38, xs[i] - 1, 38)
    s.arrow(640, 66, 640, 103)
    for i, (c, l) in enumerate(row2):
        x = xs[2 - i]
        s.box(x, 104, 220, 56, l, c, fs=10.5)
        if i:
            s.arrow(x + 260, 132, x + 221, 132)
    return s.render()


FIGS = {
    "arch": (fig_arch, "Figure 1 · Gaze-LLE architecture (after Fig. 2 in [1]). Only the orange parts are trained."),
    "graph": (fig_graph, "Figure 2 · From one heatmap to social signals: the engine shared by P1, P2, P4 and P5."),
    "ladder": (fig_ladder, "Figure 3 · From pixels to feelings. Gaze is the measurable first step toward emotion."),
    "ideation": (fig_ideation, "Figure 4 · How the five projects were generated: three sources, four patterns."),
    "p1": (lambda: chain([("blue", ["GRASP-Bench", "~100 gaze questions"]), ("gray", ["Heads + Gaze-LLE", "per sampled frame"]),
                          ("violet", ["Gaze summary", "\"P2 → P1 in 6/8\""]), ("orange", ["Claude, 3 conditions", "none · text · arrows"]),
                          ("aqua", ["Accuracy", "per category ± CI"])]), "P1 pipeline"),
    "p2": (lambda: chain([("blue", ["Video clip", "or LAEO frames"]), ("gray", ["Heads + Gaze-LLE", "all people, one pass"]),
                          ("violet", ["Peak → target", "head / object / out"]), ("orange", ["Graph rules", "mutual · joint"]),
                          ("aqua", ["F1 vs labels", "+ animated graph"])]), "P2 pipeline"),
    "p3": (lambda: chain([("blue", ["GazeFollow subset", "head box + gaze point"]), ("gray", ["Frozen DINOv2", "head tokens, 12 layers"]),
                          ("orange", ["Linear probe", "→ gaze direction"]), ("violet", ["SAE on tokens", "\"direction\" features"]),
                          ("aqua", ["Ablate a feature", "does AUC drop?"])]), "P3 pipeline"),
    "p4": (lambda: chain([("blue", ["MMSI utterances", "speaker + time window"]), ("gray", ["Players left → right", "= head boxes"]),
                          ("gray", ["Gaze-LLE", "on the speaker"]), ("orange", ["Most-looked-at", "player = addressee"]),
                          ("aqua", ["Accuracy vs labels", "+ fuse with text"])]), "P4 pipeline"),
    "p5": (lambda: chain([("blue", ["Werewolf games", "video · text · votes"]), ("gray", ["P2 engine", "attention per player"]),
                          ("orange", ["Features", "attention share, mutual"]), ("violet", ["Predict votes", "leave-games-out"]),
                          ("aqua", ["Compare", "vs transcript-only"])]), "P5 pipeline"),
    "scores": (fig_scores, "Figure 5 · Weighted scores. P1 leads; P2 is its engine; P3 is the thesis backup."),
    "timeline": (fig_timeline, "Figure 6 · Saturday night to Sunday 21:00 (Pacific time), around the Chalk pitch."),
    "outreach": (fig_outreach, "Figure 7 · From the demo to Trevor Darrell's OK."),
}
