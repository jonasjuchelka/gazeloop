---
title: GazeLoop result
---

::: {.cover}
# GazeLoop: Fiona's gaze model makes Claude better at reading social scenes

Result report · Sunday 6 Dec 2026 (updated with the control run) · Project 1 for Fiona Ryan (Darrell lab, BAIR) · prepared for Jonas Juchelka
:::

::: {.tldr}
**Bottom line**

- Giving **Claude Opus 5.5** the predictions of **Gaze-LLE** raises accuracy on all **533 GRASP-Bench gaze questions from 38.6% to 49.9%** (+11.3 points, 95% CI +6.6 to +16.1).
- **The control confirms it is the *correct* gaze that helps.** With the same arrows and text pointing at the **wrong** person, accuracy **drops to 28.1%**. Correct vs. wrong gaze: **+21.8 points** (95% CI +16.3 to +27.0).
- **All three ways of passing on gaze help, and every confidence interval stays above 0.** Text alone (+10.1) is about as good as arrows + text (+11.3); arrows alone help least (+8.3).
- **Biggest gains:** gaze following (T4, **41.8 → 80.6%**) and gaze target (T1, **50.0 → 65.7%**). **Almost none:** temporal gaze (T5, +3.4) and mutual gaze (T3, +5.5).
- **Training-free:** nothing was trained. One GPU job on Chalk plus API calls to Claude. **0 unreadable answers** in the final run.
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
5. **Claude Opus 5.5 answers every question five ways**, always with the same frames: **a** frames only · **b** + a text summary ("H1 → H2 in 7/10 frames") · **c** frames with gaze arrows · **d** arrows + text · **e** like d, but each head points at a **wrong** person (control).
6. **Scoring:** accuracy against the gold answer, and differences with a **paired bootstrap** (the same 533 questions resampled 2,000 times).

::: {.links}
**Read more:** [Gaze-LLE code and pretrained models (GitHub)](https://github.com/fkryan/gazelle) · [Ultralytics YOLO pose estimation](https://docs.ultralytics.com/tasks/pose/)
:::

## 3. Results

[[FIG:acc]]

| Category | n | a frames | b + text | c + arrows | d both | e wrong gaze | **d − a** | paper: Sonnet 4.6 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| T1&nbsp;Gaze&nbsp;target | 70 | 50.0 | 68.6 | 60.0 | 65.7 | 25.7 | **+15.7** | 17.1 |
| T2&nbsp;Gaze&nbsp;event | 114 | 52.6 | 58.8 | 59.6 | 60.5 | 34.2 | **+7.9** | 56.1 |
| T3&nbsp;Mutual&nbsp;gaze | 110 | 21.8 | 26.4 | 26.4 | 27.3 | 26.4 | **+5.5** | 18.2 |
| T4&nbsp;Gaze&nbsp;following | 67 | 41.8 | 76.1 | 74.6 | 80.6 | 22.4 | **+38.8** | 11.9 |
| T5&nbsp;Temporal&nbsp;gaze | 88 | 38.6 | 38.6 | 36.4 | 42.0 | 36.4 | **+3.4** | 30.7 |
| T6&nbsp;Group&nbsp;attention | 84 | 29.8 | 36.9 | 34.5 | 35.7 | 20.2 | **+5.9** | 35.7 |
| **All** | **533** | **38.6** | **48.8** | **46.9** | **49.9** | **28.1** | **+11.3** | **30.2** |

[[FIG:delta]]

**Every gain over a lies above 0, so the effect is real, not noise.** **The control settles the key question:** wrong gaze *lowers* accuracy by 10.5 points, and correct gaze beats wrong gaze by 21.8 points. Claude really uses Gaze-LLE's predictions, and only correct ones help. The control hurts most exactly where real gaze helps most (T1, T4), and changes little where gaze barely mattered (T3, T5).

For context only: Opus 5.5 with frames alone (38.6%) is already above the paper's Claude Sonnet 4.6 (30.2%), and **with Gaze-LLE (49.9%) it is above the best model in the paper (Gemini 3.1 Pro, 41.8%)**. These are not like-for-like: different model versions, and our own frame sampling and prompt.

::: {.links}
**Read more:** [Dror et al., significance testing for model comparisons (ACL 2018)](https://aclanthology.org/P18-1128/) · [SciPy: paired bootstrap confidence intervals](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.bootstrap.html)
:::

## 4. What to watch out for

- **Claude trusts the tool.** Wrong gaze cost 10.5 points, so Claude follows the gaze information even when its own view of the frames disagrees. A weaker gaze model could make answers *worse*. The prompt says "the gaze model can be wrong", and that was not enough. Worth testing: give Gaze-LLE's confidence (heatmap peak, in/out score) to Claude.
- **The first run had a bug, now fixed.** Opus 5.5 always thinks before it answers, and the thinking counts against the reply limit. With a 200-token limit, **about 40% of replies came back empty** (that run showed a false "no effect"). The fixed run allowed 8,000 tokens and re-asked only the empty answers with the identical prompt. **Final run: 0 unreadable answers.**
- **A run silently used old code once.** Chalk keeps a warm worker, and Python reused the previous code. Fixed in v8; the start alert now names the conditions it runs.
- **One model, one run.** Repeat once to see how much the numbers move; a second model family would show the effect is not Claude-specific.
- **Paper numbers are context, not a baseline** (see section 3).
- **Weak spots:** temporal gaze (T5) and mutual gaze (T3) barely improve. **Per-frame gaze does not capture timing or eye contact.** That is a natural research direction, not a failure to hide.
- **Tags and license:** Claude has to match our H1/H2 tags to the video's P0/P1 labels. GRASP is CC BY-NC 4.0, research use only.

::: {.links}
**Read more:** [Claude docs: thinking and how it uses max_tokens](https://platform.claude.com/docs/en/build-with-claude/thinking) · [What's new in Claude Opus 5.5 (thinking always on)](https://platform.claude.com/docs/en/models/opus-5-5/whats-new-opus-5-5)
:::

## 5. The story for Fiona, and next steps

> **Frontier models fail at gaze in GRASP-Bench. Handing Claude Gaze-LLE's predictions, with no training, lifts accuracy by 11 points and nearly doubles it on gaze following. A wrong-gaze control drops accuracy by 10 points, so it is Gaze-LLE's correct predictions that matter. The gains stop where per-frame gaze stops: timing and eye contact.** That last sentence opens a research conversation about temporal and mutual-gaze extensions of Gaze-LLE.

1. **Repeat the run once** and report the spread (about $40).
2. **Test confidence-aware prompting** (pass Gaze-LLE's heatmap peak and in/out score) to reduce over-trust.
3. **Get Trevor Darrell's OK**, then send Fiona a short email with this PDF and the GitHub repo, and ask for 15 minutes.

::: {.links}
**Read more:** [Fiona Ryan's homepage](https://fkryan.github.io/) · [Darrell group, BAIR](https://darrellgroup.github.io/)
:::
