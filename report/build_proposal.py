"""Builds 'GazeLoop Proposal.pdf' (one page) from proposal.md + a 4-week plan sketch."""
import subprocess
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE))
from diagrams import S  # noqa: E402

OUT = HERE / "out"
OUT.mkdir(exist_ok=True)
NAME = "GazeLoop Proposal"


def fig_plan():
    s = S(760, 120)
    specs = [("aqua", ["Week 1", "Temporal gaze tool", "→ T5, T4"]),
             ("orange", ["Week 2", "Eye-contact tool", "→ T3"]),
             ("blue", ["Week 3", "Confidence + identity", "→ less over-trust"]),
             ("violet", ["Week 4", "Other models + write-up", "→ generality"])]
    bw, gap = 170, 22
    for i, (c, lines) in enumerate(specs):
        x = 8 + i * (bw + gap)
        s.box(x, 10, bw, 64, lines, c, fs=10.4)
        if i:
            s.arrow(x - gap, 42, x - 1, 42)
    s.text(380, 100, "Training-free throughout: Gaze-LLE stays frozen; only the tools around it and the prompt change.",
           fs=10)
    return s.render()


md = (HERE / "proposal.md").read_text()
body = subprocess.run(["pandoc", "-f", "markdown", "-t", "html5", "--wrap=none"], input=md,
                      capture_output=True, text=True, check=True).stdout
body = body.replace("<p>[[FIG:plan]]</p>", f'<figure class="fig">{fig_plan()}</figure>')
import re  # noqa: E402
body = re.sub(r"<table>(\s*)<colgroup>.*?</colgroup>", r"<table>\1", body, count=1, flags=re.S)
body = body.replace("<table>", '<table><colgroup><col style="width:7%"><col style="width:75%"><col style="width:18%"></colgroup>', 1)
CSS = (HERE / "build.py").read_text().split('CSS = """')[1].split('"""')[0]
CSS += """
@page { margin: 11mm 13mm 11mm 13mm; }
body { font-size: 9.4pt; line-height: 1.36; }
h1 { font-size: 16.5pt; } h2 { font-size: 11.5pt; margin: 9px 0 4px; }
.tldr p { margin: 4px 0; } .tldr { padding: 2px 12px; }
table { font-size: 8.7pt; margin: 4px 0 6px; } td:first-child { white-space: nowrap; }
ol, ul { margin: 3px 0; } li { margin: 1px 0; }
"""
html = f"<!doctype html><html><head><meta charset='utf-8'><title>{NAME}</title><style>{CSS}</style></head><body>{body}</body></html>"
(HERE / "proposal.html").write_text(html)
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page()
    pg.goto((HERE / "proposal.html").as_uri())
    pg.wait_for_timeout(300)
    pg.pdf(path=str(OUT / f"{NAME}.pdf"), format="A4", print_background=True,
           margin={"top": "11mm", "bottom": "11mm", "left": "13mm", "right": "13mm"})
    b.close()
print("ok")
