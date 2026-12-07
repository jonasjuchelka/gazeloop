"""Builds 'GazeLoop Expert Briefing.pdf' and '.md' from expert.md + sketches + charts."""
import base64, re, subprocess, sys
from pathlib import Path
from playwright.sync_api import sync_playwright

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
subprocess.run([sys.executable, str(HERE / "charts.py")], check=True)
from expert_figs import FIGS as SK  # noqa: E402
OUT = HERE / "out"; OUT.mkdir(exist_ok=True); (HERE / "figs").mkdir(exist_ok=True)
NAME = "GazeLoop Expert Briefing"
CAP = {"concepts": "Five gaze ideas. Arrows show where a person looks.",
       "timeline": "Fiona Ryan's research line (selected papers from her homepage).",
       "oldnew": "Earlier gaze models versus Gaze-LLE.",
       "arch": "Inside Gaze-LLE. Gray = frozen, orange = learned, green = output.",
       "heatmap": "From Gaze-LLE's heatmap to a target label (our rules).",
       "grasp": "GRASP-Bench categories. We use the six gaze categories.",
       "twoways": "Two ways to make a general model better at gaze.",
       "conditions": "What Claude sees in each condition (sketch).",
       "bootstrap": "The paired bootstrap in three steps.",
       "map": "Follow-up research directions.",
       "pipeline": "The GazeLoop pipeline.",
       "acc": "Accuracy per gaze category and condition. Shaded: all 533 questions.",
       "delta": "Differences with 95% paired bootstrap confidence intervals. Top row: correct vs. wrong gaze (the control).",
       "paper": "Gaze accuracy: models from the GRASP paper and ours (context, not like-for-like).",
       "example": "Real frame, condition c (a One Night Ultimate Werewolf game from GRASP-Bench). Yellow H tags and arrows are ours; P labels come from the video."}
b64 = lambda p: base64.b64encode(Path(p).read_bytes()).decode()
inner = {k: fn() for k, fn in SK.items()}
inner["pipeline"] = (HERE / "pipeline.svg").read_text()
for k, f in (("acc", "chart_acc.png"), ("delta", "chart_delta.png"), ("paper", "chart_paper.png")):
    inner[k] = f'<img src="data:image/png;base64,{b64(HERE / f)}" style="width:100%">'
ex = HERE / "example_c.jpg"  # a condition-c frame from your own run (not in the repo: GRASP videos are CC BY-NC)
inner["example"] = (f'<img src="data:image/jpeg;base64,{b64(ex)}" style="width:78%;display:block;margin:0 auto">'
                    if ex.exists() else "<p><i>(example frame: put a c_XX.jpg from results as report/example_c.jpg)</i></p>")
md = (HERE / "expert.md").read_text()
body = subprocess.run(["pandoc", "-f", "markdown", "-t", "html5", "--wrap=none"], input=md,
                      capture_output=True, text=True, check=True).stdout
for k, v in inner.items():
    body = body.replace(f"<p>[[FIG:{k}]]</p>", f'<figure class="fig">{v}<figcaption>{CAP[k]}</figcaption></figure>')
assert "[[FIG:" not in body, re.findall(r"\[\[FIG:\w+\]\]", body)
CSS = (HERE / "build.py").read_text().split('CSS = """')[1].split('"""')[0]
CSS += """
td:first-child { white-space: normal; }
h2 { margin-top: 22px; }
figure.fig { break-inside: avoid; }
table { break-inside: auto; } tr { break-inside: avoid; }
"""
html = f"<!doctype html><html><head><meta charset='utf-8'><title>{NAME}</title><style>{CSS}</style></head><body>{body}</body></html>"
(HERE / "expert.html").write_text(html)
footer = ("<div style='font-size:7.5pt;color:#888;width:100%;padding:0 14mm;display:flex;justify-content:space-between;"
          "font-family:Helvetica,Arial,sans-serif'><span>GazeLoop expert briefing · prepared for Jonas Juchelka</span>"
          "<span><span class='pageNumber'></span> / <span class='totalPages'></span></span></div>")
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page()
    pg.goto((HERE / "expert.html").as_uri()); pg.wait_for_timeout(400)
    pg.pdf(path=str(OUT / f"{NAME}.pdf"), format="A4", print_background=True, display_header_footer=True,
           header_template="<div></div>", footer_template=footer,
           margin={"top": "13mm", "bottom": "15mm", "left": "14mm", "right": "14mm"})
    pg2 = b.new_page(viewport={"width": 780, "height": 400}, device_scale_factor=1.4)
    for k in list(SK) + ["pipeline"]:
        pg2.set_content(f"<html><body style='margin:0;width:760px'>{inner[k]}</body></html>")
        pg2.locator("svg").screenshot(path=str(HERE / "figs" / f"{k}.png"))
    b.close()
md_out = re.sub(r"^---\ntitle:.*?\n---\n", "", md, flags=re.S)
for k in CAP:
    src = {"acc": "chart_acc.png", "delta": "chart_delta.png", "paper": "chart_paper.png", "example": "example_c.jpg"}.get(k, f"figs/{k}.png")
    if not (HERE / src).exists():
        md_out = md_out.replace(f"[[FIG:{k}]]", "")
        continue
    mime = "jpeg" if src.endswith(".jpg") else "png"
    md_out = md_out.replace(f"[[FIG:{k}]]", f"![{CAP[k]}](data:image/{mime};base64,{b64(HERE / src)})")
md_out = re.sub(r"^::: \{\.\w+\}\n|^:::\n", "", md_out, flags=re.M)
(OUT / f"{NAME}.md").write_text(md_out)
print("ok")
