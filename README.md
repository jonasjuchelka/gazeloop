# GazeLoop: Gaze-LLE as a training-free tool for Claude

**Question:** does a general vision-language model get better at social gaze questions if it can see the predictions of a specialist gaze model, with no training at all?

**Setup:** [Gaze-LLE](https://github.com/fkryan/gazelle) (Ryan et al., CVPR 2025) predicts where every person in a frame looks. We hand those predictions to **Claude Opus 5.5** as arrows on the frames and/or as text, and measure accuracy on all **533 gaze questions (T1–T6) of [GRASP-Bench](https://social-reaoning.github.io/grasp/)**.

![Pipeline](docs/pipeline.png)

## Result (6 Dec 2026)

| Condition | What Claude gets | Accuracy | Gain over a (95% CI) |
|---|---|---:|---:|
| a | frames only | 38.6% | n/a |
| b | frames + gaze text | 48.8% | +10.1 [+5.8, +14.6] |
| c | frames with gaze arrows | 46.9% | +8.3 [+3.8, +12.8] |
| d | arrows + text | **49.9%** | **+11.3 [+6.6, +16.1]** |
| e | like d, but every head points at a **wrong** person (control) | 28.1% | −10.5 [−15.4, −5.4] |

**Control: correct vs. wrong gaze (d − e) = +21.8 points [+16.3, +27.0]**, so it is Gaze-LLE's *correct* predictions that help; wrong gaze even pulls Claude below frames-only. All gains of b/c/d have 95% paired-bootstrap intervals above 0. Final run: 0 unreadable answers. The largest gain is on gaze following (T4: 41.8 → 80.6%). Temporal gaze (T5, +3.4) and mutual gaze (T3, +5.5) barely improve.

![Accuracy per category](docs/chart_acc.png)
![Gains with confidence intervals](docs/chart_delta.png)

![Context: GRASP paper models vs. ours](docs/chart_paper.png)

Full write-up: [docs/GazeLoop_Result.pdf](docs/GazeLoop_Result.pdf) · Next step: [docs/GazeLoop_Proposal.pdf](docs/GazeLoop_Proposal.pdf) (temporal and eye-contact gaze tools, 4 weeks, training-free).

## What Claude sees in each condition

![Conditions a–e](docs/conditions.png)

## Gaze-LLE in one picture

![Gaze-LLE architecture](docs/gaze_lle.png)

From Gaze-LLE's heatmap to a target label:

![Heatmap to target](docs/heatmap_to_target.png)

## How it works

1. **Questions:** GRASP-Bench test split from Hugging Face (`interlive/GRASP`, gated), gaze categories T1–T6 only.
2. **Frames:** up to 10 frames at 2 fps around the time the question mentions (±1.5 s).
3. **Heads:** YOLO11 pose + ByteTrack; head box from nose/eyes/ears; stable tags H1, H2, …
4. **Gaze:** `gazelle_dinov2_vitl14_inout`; the heatmap peak is matched to a head (box ×1.6), then a body box, else "outside the frame" (in/out < 0.5) or "not a person".
5. **Claude:** five conditions (a–e) with identical frames and question; reply as JSON `{"answer", "reason"}`.
6. **Scoring:** accuracy per category; paired bootstrap (2,000 resamples) for each gain and for d − e.

## Run it (Chalk)

Everything heavy runs on a Chalk H100; the job resumes where it stopped and only computes what is missing.

```bash
# secrets in Chalk: ANTHROPIC_API_KEY, HF_TOKEN (GRASP access), GMAIL_APP_PASSWORD (optional, for emails)
python chalk/gaze_job.py start        # queue the job (never while another run is active)
python chalk/gaze_tools.py status     # phone alerts so far (ntfy)
python chalk/gaze_tools.py logs       # log and errors from the Chalk volume
python chalk/gaze_tools.py fetch      # results -> results/out/
```

Options (env): `GAZE_N`, `GAZE_GPU`, `GAZE_MODEL` (default `claude-opus-5-5`), `GAZE_RUN`, `GAZE_TOPIC`. Before making this repo public, change the default ntfy topic and the email address in `chalk/gaze_job.py`.

**Tests** (no GPU, no API): `python -m pytest -q tests`

## Watch out

- **Claude trusts the tool:** wrong gaze cost 10.5 points although the prompt says the gaze model can be wrong.
- **Chalk reuses warm workers:** `chalk/gaze_job.py` drops cached `gaze` modules so a new run really uses new code; the start alert names the conditions.
- **Claude Opus 5.5 always thinks before answering, and the thinking counts against `max_tokens`.** With 200 tokens about 40% of replies were empty; the code now uses 8,000 and re-asks only empty answers.
- Paper scores (Claude Sonnet 4.6 30.2, GPT-5.4 34.9, Gemini 3.1 Pro 41.8) are context, not a baseline: different models, frame sampling and prompts.
- GRASP is **CC BY-NC 4.0** (research only). No dataset frames are stored in this repo.

## Layout

```
gaze/     core.py (parsing, targets, prompts, stats) · pipeline.py (stages) · backends.py (YOLO, Gaze-LLE, Claude) · notify.py (email)
chalk/    gaze_job.py (Chalk function + start) · gaze_tools.py (status/logs/fetch, safe while running)
tests/    end-to-end test with fake models
report/   scripts for the result PDF and the expert briefing
docs/     charts and the result PDF
```
