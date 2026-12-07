---
title: GazeLoop proposal
---

::: {.cover}
# Proposal: gaze tools that see time and eye contact

**A 4-week, training-free follow-up to GazeLoop on GRASP-Bench** · Jonas Juchelka (TUM, exchange student at Berkeley) · for Fiona Ryan · December 2026
:::

::: {.tldr}
**Starting point (done):** Gaze-LLE's predictions, given to Claude Opus 5.5 as arrows and text, raise accuracy on all 533 GRASP-Bench gaze questions from **38.6% to 49.9%** (+11.3 points, 95% CI +6.6 to +16.1). With the same arrows pointing at the **wrong** person, accuracy falls to **28.1%** (correct vs. wrong: +21.8, CI +16.3 to +27.0).

**The gap:** **mutual gaze (T3, 27%)** and **temporal gaze (T5, 42%)** barely improve, because Gaze-LLE is applied frame by frame. And Claude **over-trusts** the tool: wrong gaze costs 10.5 points.

**Question:** can training-free tools that describe **gaze over time** and **eye contact** close the T3/T5 gap, and can **confidence information** reduce over-trust?
:::

[[FIG:plan]]

## Plan

| Week | Build | Measured on |
|---|---|---|
| **1** | **Temporal gaze tool:** Gaze-LLE at 6 frames/s over the asked time window, smoothed per person, turned into events: "H1 looks at H3 from 1.5 to 3.0 s", "H2 shifts to H4 at 2.2 s". New condition: frames + event list. | T5, T4 |
| **2** | **Eye-contact tool:** mutual gaze when both people's gaze peaks fall in each other's head boxes for at least 2 consecutive frames: "H1 and H3 make eye contact 2.0–2.5 s". | T3 |
| **3** | **Confidence and identity:** pass Gaze-LLE's heatmap peak and in/out score; map our H tags to the video's P labels automatically. Re-run the wrong-gaze control to measure over-trust. | all, control |
| **4** | **Generality and write-up:** same tools with an open model (Qwen3.5-9B, as in the GRASP paper) and one more API model; short report and code release. | all |

## Success criteria (fixed in advance)

1. **T3 and T5:** at least **+5 points over today's best condition**, with the 95% interval above 0.
2. **Over-trust:** the wrong-gaze drop (today −10.5) **at least halved**, without losing the gain from correct gaze.
3. **Generality:** the gain from gaze tools **replicates on at least one other model family**.

## Cost and setup

- **No training.** About 1 GPU-hour on Chalk plus about $100 of API calls per full run; covered by my credits.
- Pipeline, tests and results already exist (private GitHub repo, shared on request).
- Works fully remotely; I am in Munich from January.

## What I would need from you

- **30 minutes every two weeks** for feedback.
- Your view on which GRASP gaze-event annotations are best to check the temporal tool against.
- If the results hold: whether this could become a short workshop paper with the lab (with Trevor's OK).
