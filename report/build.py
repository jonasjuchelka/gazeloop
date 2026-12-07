"""Builds 'GazeLoop Result.pdf' and '.md' (images embedded) from result.md + charts."""
import base64
import re
import subprocess
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).parent
sys.path.insert(0, str(Path(__file__).parent))
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)
NAME = "GazeLoop Result"
subprocess.run([sys.executable, str(HERE / "charts.py")], check=True)


def b64(p):
    return base64.b64encode(p.read_bytes()).decode()


FIGS = {"acc": ("chart_acc.png", "Accuracy per gaze category and condition. Shaded: all 533 questions."),
        "delta": ("chart_delta.png", "Differences with 95% paired bootstrap confidence intervals. Top row: correct vs. wrong gaze (the control)."),
        "pipeline": ("pipeline.svg", "")}
md = (HERE / "result.md").read_text()
body = subprocess.run(["pandoc", "-f", "markdown", "-t", "html5", "--wrap=none"], input=md,
                      capture_output=True, text=True, check=True).stdout
for k, (f, cap) in FIGS.items():
    p = HERE / f
    inner = p.read_text() if f.endswith(".svg") else f'<img src="data:image/png;base64,{b64(p)}" style="width:100%">'
    capt = f"<figcaption>{cap}</figcaption>" if cap else ""
    body = body.replace(f"<p>[[FIG:{k}]]</p>", f'<figure class="fig">{inner}{capt}</figure>')
assert "[[FIG:" not in body

CSS = """
@page { size: A4; margin: 13mm 14mm 15mm 14mm; }
body { font-family: Helvetica, Arial, 'Liberation Sans', 'DejaVu Sans', sans-serif; font-size: 10pt; line-height: 1.42; color: #191919; }
h1 { font-size: 19pt; margin: 0 0 4px; line-height: 1.2; }
h2 { font-size: 13.5pt; margin: 16px 0 6px; padding: 3px 0 3px 10px; border-left: 5px solid #257de0; break-after: avoid; }
p, li { orphans: 3; widows: 3; }
a { color: #1b64be; text-decoration: none; border-bottom: 1px solid #b6d5f8; }
table { border-collapse: collapse; width: 100%; margin: 6px 0 10px; font-size: 8.8pt; break-inside: avoid; }
th { background: #f1f1f1; text-align: left; padding: 4px 6px; border-bottom: 1.5px solid #c2c2c2; }
td { padding: 3px 6px; border-bottom: 1px solid #e7e7e7; }
td:first-child, th { white-space: nowrap; }
tr:last-child td { border-bottom: 1.5px solid #c2c2c2; background: #fafafa; }
figure.fig { margin: 6px 0 10px; break-inside: avoid; }
figcaption { font-size: 8.3pt; color: #666; margin-top: 2px; }
.cover { border-bottom: 2px solid #e7e7e7; padding-bottom: 6px; margin-bottom: 8px; }
.cover p { color: #555; margin: 3px 0; font-size: 9pt; }
.tldr { background: #e3effc; border: 1.5px solid #257de0; border-radius: 8px; padding: 4px 14px; margin: 8px 0 4px; break-inside: avoid; }
.tldr ul { padding-left: 18px; margin: 3px 0 6px; }
.tldr p { margin: 6px 0 2px; }
.links { background: #f6f6f6; border-radius: 6px; padding: 1px 10px; font-size: 8.8pt; margin: 6px 0 2px; break-inside: avoid; }
blockquote { border-left: 3px solid #6a4ce2; background: #f7f5fe; margin: 6px 0; padding: 3px 12px; break-inside: avoid; }
ol, ul { padding-left: 20px; } li { margin: 2px 0; }
header#title-block-header { display: none; }
"""
html = f"<!doctype html><html><head><meta charset='utf-8'><title>{NAME}</title><style>{CSS}</style></head><body>{body}</body></html>"
(HERE / "result.html").write_text(html)
footer = ("<div style='font-size:7.5pt;color:#888;width:100%;padding:0 14mm;display:flex;justify-content:space-between;"
          "font-family:Helvetica,Arial,sans-serif'><span>GazeLoop result · Project 1 for Fiona Ryan</span>"
          "<span><span class='pageNumber'></span> / <span class='totalPages'></span></span></div>")
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page()
    pg.goto((HERE / "result.html").as_uri())
    pg.wait_for_timeout(300)
    pg.pdf(path=str(OUT / f"{NAME}.pdf"), format="A4", print_background=True, display_header_footer=True,
           header_template="<div></div>", footer_template=footer,
           margin={"top": "13mm", "bottom": "15mm", "left": "14mm", "right": "14mm"})
    pg2 = b.new_page(viewport={"width": 780, "height": 300}, device_scale_factor=1.5)
    pg2.set_content(f"<html><body style='margin:0;width:760px'>{(HERE / 'pipeline.svg').read_text()}</body></html>")
    pg2.locator("svg").screenshot(path=str(HERE / "pipeline.png"))
    b.close()

md_out = re.sub(r"^---\ntitle:.*?\n---\n", "", md, flags=re.S)
for k, (f, cap) in FIGS.items():
    png = HERE / (f if f.endswith(".png") else "pipeline.png")
    md_out = md_out.replace(f"[[FIG:{k}]]", f"![{cap or 'Pipeline'}](data:image/png;base64,{b64(png)})")
md_out = re.sub(r"^::: \{\.\w+\}\n|^:::\n", "", md_out, flags=re.M)
(OUT / f"{NAME}.md").write_text(md_out)
print("ok", OUT)
