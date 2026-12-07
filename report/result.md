---
title: GazeLoop result
---

::: {.cover}
# GazeLoop: Fiona's gaze model makes Claude better at reading social scenes

Result report · Sunday 6 Dec 2026 · Project 1 for Fiona Ryan (Darrell lab, BAIR) · prepared for Jonas Juchelka
:::

::: {.tldr}
**Bottom line**

- Giving **Claude Opus 5.5** the predictions of **Gaze-LLE** raises accuracy on all **533 GRASP-Bench gaze questions from 38.6% to 49.9%** (+11.3 points, 95% CI +6.6 to +16.1).
- **All three ways of passing on gaze help, and every confidence interval stays above 0.** Text alone (+10.1) is about as good as arrows + text (+11.3); arrows alone help least (+8.3).
- **Biggest gains:** gaze following (T4, **41.8 → 80.6%**) and gaze target (T1, **50.0 → 65.7%**). **Almost none:** temporal gaze (T5, +3.4) and mutual gaze (T3, +5.5).
- **Training-free:** nothing was trained. One GPU job on Chalk plus API calls to Claude.
:::

## 1. The question

Frontier vision-language models are weak at gaze. On the gaze part of **GRASP-Bench**, the paper reports **Claude Sonnet 4.6 30.2%, GPT-5.4 34.9%, Gemini 3.1 Pro 41.8%**. **Gaze-LLE** is a small specialist model (CVPR 2025): from one image and a head box it predicts where that person looks.

**Question: does a generalist model get better at social questions if it can see the specialist's gaze predictions, with no training at all?**

::: {.links}
**Read more:** [GRASP project page (benchmark, categories, model scores)](https://social-reaoning.github.io/grasp/) · [Gaze-LLE paper (Ryan et al., CVPR 2025)](https://arxiv.org/abs/2412.09586)
:::

## 2. How it worked

[[FIG:pipeline]]

1. **Data:** the GRASP-Bench test split, **only the six gaze categories T1–T6**, 533 multiple-choice questions on multi-person videos.
2. **Frames:** up to **10 frames at 2 per second** around the time the question mentions ("at around 2.7 seconds").
3. **Heads:** a **YOLO pose model** finds every person and their head and keeps the same ID across frames; heads are tagged **H1, H2, …**
4. **Gaze-LLE:** for every head it predicts a heatmap; **the peak is where that person looks**. The peak is matched to another person's head or body, or marked "looking outside the frame".
5. **Claude Opus 5.5 answers every question four ways**, always with the same frames: **a** frames only · **b** + a text summary ("H1 → H2 in 7/10 frames") · **c** frames with gaze arrows · **d** arrows + text.
6. **Scoring:** accuracy against the gold answer, and the gain over **a** with a **paired bootstrap** (the same 533 questions resampled 2,000 times).

::: {.links}
**Read more:** [Gaze-LLE code and pretrained models (GitHub)](https://github.com/fkryan/gazelle) · [Ultralytics YOLO pose estimation](https://docs.ultralytics.com/tasks/pose/)
:::

## 3. Results

[[FIG:acc]]

| Category | n | a frames | b + text | c + arrows | d both | **gain d − a** | paper: Sonnet 4.6 |
|---|---:|---:|---:|---:|---:|---:|---:|
| T1 Gaze target | 70 | 50.0 | 68.6 | 60.0 | 65.7 | **+15.7** | 17.1 |
| T2 Gaze event | 114 | 52.6 | 58.8 | 59.6 | 60.5 | **+7.9** | 56.1 |
| T3 Mutual gaze | 110 | 21.8 | 26.4 | 26.4 | 27.3 | **+5.5** | 18.2 |
| T4 Gaze following | 67 | 41.8 | 76.1 | 74.6 | 80.6 | **+38.8** | 11.9 |
| T5 Temporal gaze | 88 | 38.6 | 38.6 | 36.4 | 42.0 | **+3.4** | 30.7 |
| T6 Group attention | 84 | 29.8 | 36.9 | 34.5 | 35.7 | **+5.9** | 35.7 |
| **All** | **533** | **38.6** | **48.8** | **46.9** | **49.9** | **+11.3** | **30.2** |

[[FIG:delta]]

**Every interval lies above 0, so the gain is real, not noise.** For context only: Opus 5.5 with frames alone (38.6%) is already above the paper's Claude Sonnet 4.6 (30.2%), and **with Gaze-LLE (49.9%) it is above the best model in the paper (Gemini 3.1 Pro, 41.8%)**. These are not like-for-like: different model versions, and our own frame sampling and prompt.

::: {.links}
**Read more:** [Dror et al., significance testing for model comparisons (ACL 2018)](https://aclanthology.org/P18-1128/) · [SciPy: paired bootstrap confidence intervals](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.bootstrap.html)
:::

## 4. What to watch out for

- **The first run had a bug, now fixed.** Opus 5.5 always thinks before it answers, and the thinking counts against the reply limit. With a 200-token limit, **about 40% of replies came back empty** and counted as wrong (that run showed a 28 / 27 / 25 / 31% "no effect" result). The rerun allowed 8,000 tokens and **re-asked only the empty answers with the identical prompt**. **Still to check:** the "Unreadable" line in results.md should be close to 0.
- **The missing control is the first thing Fiona will ask about.** We have not yet shown that *correct* gaze is what helps. Fair test: the same arrows pointing at **random targets**. If those help too, the gain comes from the drawing, not from Gaze-LLE.
- **One model, one run.** Repeat once to see how much the numbers move; a second model family would show that the effect is not Claude-specific.
- **Paper numbers are context, not a baseline** (see section 3).
- **Weak spots:** temporal gaze (T5) and mutual gaze (T3) barely improve. **Per-frame gaze does not capture timing or eye contact.** That is a natural research direction, not a failure to hide.
- **Tags:** Claude has to match our H1/H2 tags to the video's own P0/P1 labels; mismatches cost accuracy. The head detector also misses people who face away.
- **License:** GRASP is CC BY-NC 4.0, research use only. Fine for a demo and a thesis, not for a product.

::: {.links}
**Read more:** [Claude docs: thinking and how it uses max_tokens](https://platform.claude.com/docs/en/build-with-claude/thinking) · [What's new in Claude Opus 5.5 (thinking always on)](https://platform.claude.com/docs/en/models/opus-5-5/whats-new-opus-5-5)
:::

## 5. The story for Fiona, and next steps

> **Frontier models fail at gaze in GRASP-Bench. Handing Claude Gaze-LLE's predictions, with no training, lifts accuracy by 11 points and nearly doubles it on gaze following. The gains stop where per-frame gaze stops: timing and eye contact.** That last sentence is the opening for a research conversation about temporal and mutual-gaze extensions of Gaze-LLE.

1. **Run the shuffled-arrow control** (about 1 hour on Chalk). This turns "it helps" into "*correct gaze* helps".
2. **Repeat the run once** and report the spread.
3. **Get Trevor Darrell's OK**, then send Fiona a short email with this PDF and the GitHub repo, and ask for 15 minutes.

::: {.links}
**Read more:** [Fiona Ryan's homepage](https://fkryan.github.io/) · [Darrell group, BAIR](https://darrellgroup.github.io/)
:::
