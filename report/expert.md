---
title: GazeLoop expert briefing
---

::: {.cover}
# GazeLoop: the expert briefing

**Does Fiona Ryan's gaze model make Claude better at reading social scenes?** Background, method, results and talking points, so you can discuss this project as an expert.

Prepared for Jonas Juchelka · Sunday 6 Dec 2026 (updated with the control run) · Project 1 for Fiona Ryan (Darrell lab, BAIR)
:::

::: {.tldr}
**The whole project in five lines**

1. **Problem:** AI models that see video are bad at **gaze**: who looks at whom. On the gaze part of **GRASP-Bench**, the best model in the paper (Gemini 3.1 Pro) gets **41.8%**.
2. **Tool:** **Gaze-LLE** is Fiona's specialist model (CVPR 2025). Given an image and a person's head, it predicts **where that person looks**.
3. **Idea:** don't train anything. Run Gaze-LLE on the video frames and **hand its predictions to Claude** as arrows and/or text.
4. **Result:** on all **533 gaze questions**, Claude Opus 5.5 goes from **38.6% (frames only) to 49.9% (with Gaze-LLE)**, a gain of **+11.3 points** (95% CI +6.6 to +16.1).
5. **Control:** with the same arrows and text pointing at the **wrong** person, accuracy **falls to 28.1%**. Correct vs. wrong gaze: **+21.8 points** (95% CI +16.3 to +27.0). **It is Gaze-LLE's correct predictions that help.**
:::

**Your 30-second pitch:** "Video AI still can't tell who is looking at whom. Fiona's Gaze-LLE can. I plugged Gaze-LLE into Claude as a tool, with no training at all, and gaze accuracy on GRASP-Bench went from 39% to 50%, nearly doubling on gaze-following questions. With deliberately wrong gaze it drops to 28%, so it really is the correct gaze that helps. Where it doesn't help, timing and eye contact, is exactly where a temporal version of Gaze-LLE would come in."

## 1. Gaze in one page

**Gaze** is where a person is looking. For humans it is one of the strongest social signals: it shows what someone is interested in, whom they are talking to, and whom they trust or suspect. Psychologists call two people looking at the same thing **joint attention**; it develops in infancy and is seen as a building block of language and of understanding other minds.

[[FIG:concepts]]

The five ideas you need:

- **Gaze target:** the thing or person someone looks at. Computer vision calls predicting it **gaze target estimation** (older papers: **gaze following**).
- **Mutual gaze (eye contact):** two people look at each other. It needs *both* directions to be right.
- **Joint attention:** two or more people look at the same target.
- **Following a gaze over time:** B turns to look where A looks. This needs **time**, not a single frame.
- **Out of frame:** the target is not visible. Good models also output an **in/out score** for this.

**Why it is hard for AI:** eyes are only a few pixels wide in a group video, the target can be far from the head, and a general model has to reason about 3D directions from a 2D picture. General vision-language models (VLMs) are trained to describe images, not to trace lines of sight.

::: {.links}
**Read more:** [Joint attention (Wikipedia)](https://en.wikipedia.org/wiki/Joint_attention) · [Chong et al., Detecting Attended Visual Targets in Video (VideoAttentionTarget dataset)](https://arxiv.org/abs/2003.02501)
:::

## 2. Who Fiona Ryan is

**Fiona Ryan** is a **postdoc at UC Berkeley (BAIR) with Trevor Darrell** since July 2026. She did her **PhD in Computer Science at Georgia Tech**, advised by **Judy Hoffman and James Rehg**. In her words: *"My research interests are in computer vision and robotics, with a focus on modeling human behavior."*

[[FIG:timeline]]

**The thread through her work:** gaze and attention (egocentric gaze, auditory attention, gaze anticipation, Gaze-LLE, 3D scanpaths) and **multi-person social interaction** (Werewolf Among Us, MMSI, SocialGesture, GRASP). GazeLoop sits exactly where the two meet: **her gaze model applied to her group's social-reasoning benchmark.**

::: {.links}
**Read more:** [Fiona Ryan's homepage (all papers)](https://fkryan.github.io/) · [Darrell group, BAIR](https://darrellgroup.github.io/)
:::

## 3. Gaze-LLE: what it is and how it works

**Gaze-LLE** ("Gaze Target Estimation via Large-Scale Learned Encoders", Ryan, Bati, Lee, Bolya, Hoffman, Rehg, **CVPR 2025 Highlight**) answers one question: **given an image and the head box of one person, where is that person looking?**

**The key idea:** earlier models stacked many separate networks (a scene encoder, a head encoder, depth and pose models) and trained them together. Gaze-LLE instead **reuses one big pretrained image encoder, DINOv2, and keeps it frozen**. Only a **small decoder** is trained.

[[FIG:oldnew]]

**Inside the model, step by step:**

[[FIG:arch]]

1. **DINOv2** turns the whole 448 × 448 image into a grid of feature vectors ("scene tokens"). DINOv2 is a self-supervised image encoder from Meta; it learned general visual features from a large image collection without labels. It runs **once per image**, no matter how many people are in it.
2. **Head prompt:** to say *which* person to follow, Gaze-LLE takes that person's head box as a mask and **adds a learned vector** to the scene tokens at the head's position.
3. **Decoder:** **3 transformer layers** let the head tokens "look at" the rest of the scene; then 2 small convolution layers produce the output.
4. **Output:** a **64 × 64 heatmap** (values 0–1; high = likely gaze target) and an **in/out score** (1 = the target is inside the frame).

**Numbers worth knowing (from the paper):**

| | Gaze-LLE | Earlier methods |
|---|---|---|
| Learned parameters | **2.8M (ViT-B) / 2.9M (ViT-L)** | 25M to 105M |
| GazeFollow (images), AUC | **0.958** (ViT-L) | lower |
| VideoAttentionTarget, AUC / in-out AP | **0.937 / 0.903** (ViT-L) | lower |
| Training time | **under 1.5 GPU-hours** | much longer |

**AUC** here measures how well the heatmap ranks the true target location above other locations (1.0 = perfect). **AP in/out** measures how well it detects "looking outside the frame".

**Which model we used:** `gazelle_dinov2_vitl14_inout`, the large (ViT-L) version trained on GazeFollow and then VideoAttentionTarget, **with the in/out head**. Six versions are released (ViT-B or ViT-L; with or without in/out; one fine-tuned on ChildPlay).

**Why it is the perfect tool for an LLM:** small, fast, one image at a time, **one prediction per person**, and the output (a point plus in/out) is easy to turn into an arrow or a sentence.

::: {.links}
**Read more:** [Gaze-LLE paper (arXiv 2412.09586)](https://arxiv.org/abs/2412.09586) · [Gaze-LLE code and models (GitHub)](https://github.com/fkryan/gazelle)
:::

## 4. GRASP and GRASP-Bench

**GRASP** ("Learning to Ground Social Reasoning in Multi-Person Non-Verbal Interactions", **NeurIPS 2026**) is a dataset and benchmark for **non-verbal social reasoning in group videos**. Authors include Junho Kim, James Rehg, **Fiona Ryan**, Bolin Lai and Sangmin Lee.

- **Size:** 290K question–answer pairs over 46K videos (749 hours), built from 215K gaze events and 88K pointing gestures.
- **GRASP-Bench** is the test split: **1,196 multiple-choice questions in 16 categories**. People in each video carry labels **P0, P1, …** that the questions refer to.
- The clips we saw come from recorded games of **One Night Ultimate Werewolf**, a social deduction game of the same kind as in Fiona's earlier *Werewolf Among Us* dataset.

[[FIG:grasp]]

**What the paper does:** it trains open 8–9B models with reinforcement learning and a new reward (**SGR**) that rewards reasoning about the **correct participants**, not just the final answer. That lifts open models to **46.3–48.0% on gaze**.

**Gaze scores reported in the paper:** Claude Sonnet 4.6 30.2 · GPT-5.4 34.9 · Gemini 3.1 Pro 41.8 · Qwen3.5-9B + SGR 48.0 (best).

::: {.links}
**Read more:** [GRASP project page](https://social-reaoning.github.io/grasp/) · [GRASP paper (arXiv 2605.15764)](https://arxiv.org/abs/2605.15764)
:::

## 5. The idea: give the generalist a specialist tool

There are two ways to make a general model better at a narrow skill like gaze:

[[FIG:twoways]]

**GazeLoop takes route 2.** It belongs to two research traditions:

- **Tool use / visual programming:** a language model calls specialist vision modules instead of doing everything itself (e.g. ViperGPT, which writes Python that calls vision models, with no training).
- **Visual prompting:** drawing marks onto an image to steer a multimodal model (e.g. Set-of-Mark prompting, which labels image regions with numbers). Our arrows and H tags are a visual prompt.

**Why this is interesting for Fiona:** it turns Gaze-LLE from "a model with a benchmark score" into **a component that makes frontier models better at social reasoning**, on her group's own benchmark.

::: {.links}
**Read more:** [ViperGPT: tool use for visual reasoning (arXiv)](https://arxiv.org/abs/2303.08128) · [Set-of-Mark visual prompting (arXiv)](https://arxiv.org/abs/2310.11441)
:::

## 6. What we built, step by step

[[FIG:pipeline]]

1. **Questions:** load GRASP-Bench from Hugging Face (gated; needs an accepted licence and a token) and keep the **533 gaze questions** (T1 70, T2 114, T3 110, T4 67, T5 88, T6 84).
2. **Frames:** read the time in the question ("at around 2.7 seconds", "between 2.5 and 4.5 seconds") and take frames at **2 per second**, **1.5 s before and after**, **at most 10**. Without a time: 10 frames over the whole clip.
3. **Heads:** **YOLO11 pose** finds every person and 17 body keypoints. The **head box** is built from nose, eyes and ears. **ByteTrack** keeps the same ID for a person across frames, so tags (H1, H2, …) stay stable.
4. **Gaze:** **Gaze-LLE** runs once per frame with all head boxes. Each heatmap's peak is turned into a target:

[[FIG:heatmap]]

5. **Drawing:** yellow **H tags** on every head; for conditions c/d a **colored arrow** from each head to its gaze peak; "OUT" if the person looks outside the frame.
6. **Text summary** (conditions b/d): per frame, e.g. `t=2.5s: H1 → H3; H2 → outside the frame`, plus "Most frequent: H1 → H3 in 7/9 frames where H1 is visible".
7. **Claude Opus 5.5** gets the frames (resized to 768 px), the condition's note, the question and options, and must reply with JSON `{"answer": "C", "reason": "…"}`. Opus 5.5 always thinks first (adaptive thinking, default effort "medium").
8. **Scoring:** compare with the gold answer; paired bootstrap for the gains (section 8).

**A real frame from condition c:**

[[FIG:example]]

Note the two label systems: **P0–P5 come from the video**, the **yellow H1–H6 are ours**. Claude must match them (here H1 sits on P4, H2 on P0). **H2 OUT** means Gaze-LLE thinks that person looks outside the frame.

**Where it ran:** one **Chalk** job on an **NVIDIA H100**: about 10 minutes for heads and gaze on 533 clips; the Claude calls run 10 at a time. Progress goes to your phone (**ntfy**), results by email.

::: {.links}
**Read more:** [Ultralytics YOLO pose estimation](https://docs.ultralytics.com/tasks/pose/) · [ByteTrack tracker (arXiv)](https://arxiv.org/abs/2110.06864)
:::

## 7. The five conditions: a fair comparison

[[FIG:conditions]]

| | What Claude gets | What it tests |
|---|---|---|
| **a** | frames only | the baseline: Claude on its own |
| **b** | frames + gaze **text** | does Gaze-LLE help as words? |
| **c** | frames with gaze **arrows** | does it help as a picture? |
| **d** | arrows + text | both together |
| **e** | like d, but every head points at a **wrong** person | the **control**: is it the *correct* gaze that helps? |

**Why this design is fair:** every condition uses **the same frames, the same question and the same model**. The only thing that changes is the gaze information. So any difference between a and d must come from that information. Condition e then separates "**correct** gaze helps" from "**any** drawing or extra text helps".

::: {.links}
**Read more:** [Claude docs: how images are sent to the model](https://platform.claude.com/docs/en/build-with-claude/vision) · [Set-of-Mark: why drawing on images steers models](https://arxiv.org/abs/2310.11441)
:::

## 8. The statistics, explained simply

**Accuracy** = share of the 533 questions answered correctly. A gain of 11 points could, in principle, be luck. The **paired bootstrap** checks that:

[[FIG:bootstrap]]

**How to read a 95% confidence interval (CI):** "if we repeated the study with other, similar questions, the gain would land in this range 95% of the time". **If the whole interval is above 0, the effect is clear.** If it crosses 0, say "no clear effect", never "it helps".

::: {.links}
**Read more:** [Dror et al., significance testing for model comparisons (ACL 2018)](https://aclanthology.org/P18-1128/) · [SciPy: paired bootstrap confidence intervals](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.bootstrap.html)
:::

## 9. Results

[[FIG:acc]]

| Category | n | a frames | b + text | c + arrows | d both | e wrong | **d − a** | paper: Sonnet 4.6 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| T1&nbsp;Gaze&nbsp;target | 70 | 50.0 | 68.6 | 60.0 | 65.7 | 25.7 | **+15.7** | 17.1 |
| T2&nbsp;Gaze&nbsp;event | 114 | 52.6 | 58.8 | 59.6 | 60.5 | 34.2 | **+7.9** | 56.1 |
| T3&nbsp;Mutual&nbsp;gaze | 110 | 21.8 | 26.4 | 26.4 | 27.3 | 26.4 | **+5.5** | 18.2 |
| T4&nbsp;Gaze&nbsp;following | 67 | 41.8 | 76.1 | 74.6 | 80.6 | 22.4 | **+38.8** | 11.9 |
| T5&nbsp;Temporal&nbsp;gaze | 88 | 38.6 | 38.6 | 36.4 | 42.0 | 36.4 | **+3.4** | 30.7 |
| T6&nbsp;Group&nbsp;attention | 84 | 29.8 | 36.9 | 34.5 | 35.7 | 20.2 | **+5.9** | 35.7 |
| **All** | **533** | **38.6** | **48.8** | **46.9** | **49.9** | **28.1** | **+11.3** | **30.2** |

[[FIG:delta]]

**What the numbers say:**

- **The control is clear: correct gaze beats wrong gaze by +21.8 points (95% CI +16.3 to +27.0).** Wrong gaze even pulls Claude *below* frames-only (28.1 vs 38.6%), so Claude really uses the tool's information, and only correct information helps. Wrong gaze hurts most where real gaze helps most (T1, T4) and changes little where gaze barely mattered (T3, T5): exactly the pattern you expect if the gaze content is what drives the answers.
- **All three gaze conditions beat frames-only, with every interval above 0.** Text alone (+10.1) is almost as good as arrows + text (+11.3). Arrows alone (+8.3) help least, probably because Claude must still match arrows to people.
- **Huge gains where the question is "where does this person look?"** (T1, T4): that is exactly what Gaze-LLE outputs per frame. T4 nearly doubles (41.8 → 80.6%).
- **Small gains where per-frame gaze is not enough:** eye contact (T3) needs both directions to be precise at once; timing questions (T5) need the *order* of events across frames; group questions (T6) need counting over many people. In T5, arrows alone even score slightly *below* frames-only (36.4 vs 38.6).

**Context with the paper's models** (not a like-for-like comparison: different model versions, our own frame sampling and prompt):

[[FIG:paper]]

::: {.links}
**Read more:** [GRASP paper: full model table (arXiv)](https://arxiv.org/abs/2605.15764) · [GRASP project page: categories and scores](https://social-reaoning.github.io/grasp/)
:::

## 10. What went wrong on the way (and what it teaches)

| Problem | Cause | Fix | Lesson |
|---|---|---|---|
| Job crashed at start (v1/v2) | a Python package (scikit-learn) missing in the Chalk image | added it, plus automatic install-and-retry (v3) | test the image with a tiny smoke run first |
| "Transport error" when queueing | network hiccup between Mac and Chalk | retry the queue step 5 times (v4) | anything over the network needs retries |
| A running job restarted | running `start` again redeploys and replaces it | rule: never `start` while a job runs | know what your commands touch |
| **First results showed "no effect" (28/27/25/31%)** | **Opus 5.5 always thinks first; thinking counts against max_tokens; with 200 tokens about 40% of replies were empty** | 8,000 tokens; re-ask only the empty answers with the identical prompt (v6) | **always count unreadable answers before reading accuracy** |
| Rerun sent no emails | unclear; they work again since v8 | errors now also go to your phone | log every side effect, not just the main result |
| **The v7 control run silently used the old code** | Chalk keeps a warm worker; Python reused the modules already loaded from the last run | each code version gets its own folder and old modules are dropped (v8); the start alert names the conditions | **check that the code you think runs is the code that runs** |

The empty-answer bug is the most important lesson: **a broken measurement looked like a scientific result ("gaze doesn't help")**. Checking the raw answers turned a false negative into a clear positive.

::: {.links}
**Read more:** [Claude docs: thinking and max_tokens](https://platform.claude.com/docs/en/build-with-claude/thinking) · [What's new in Claude Opus 5.5 (thinking always on)](https://platform.claude.com/docs/en/models/opus-5-5/whats-new-opus-5-5)
:::

## 11. Questions Fiona or Trevor will ask, and your answers

| Question | Your answer |
|---|---|
| **Is it the gaze, or just the extra drawing?** | It is the gaze. Condition **e** has the same arrows and text, but pointing at the wrong person: accuracy drops to 28.1%. Correct beats wrong by **+21.8 points** (CI +16.3 to +27.0). |
| **Does Claude blindly trust the tool?** | Partly, yes: wrong gaze cost 10.5 points even though the prompt says the model can be wrong. Next step: pass Gaze-LLE's confidence (heatmap peak, in/out score) so Claude can weigh it. |
| **Are your numbers comparable to the paper?** | Only as context. Same 533 gaze questions, but a newer model, our own frame sampling and prompt. The fair comparison is **a vs. d inside our setup**. |
| **How do you map your H tags to the P labels?** | Claude does it from the image. It is a known error source; next step is to match tags to P boxes automatically. |
| **Why not fine-tune instead?** | Training-free shows the tool's value in a day, with no GPUs for training, and works with any model. Combining both (training a model to *use* Gaze-LLE) is a natural next step. |
| **Why do eye contact and timing not improve?** | Gaze-LLE works per frame. Eye contact needs two precise directions at once; timing needs order over frames. That is where a temporal gaze model would help. |
| **Would it work with GPT or Gemini?** | Not tested yet. The pipeline is model-agnostic; it needs only an API key. |
| **How stable is the result?** | One run so far. The interval (+6.6 to +16.1) is far from 0, but a repeat run would show the spread. |
| **What did it cost?** | The first pass used about 6.8M input and 0.38M output tokens, roughly $35 at $4 / $20 per million. Plus GPU minutes on Chalk. |
| **Licence?** | GRASP is CC BY-NC 4.0: research use only. |

::: {.links}
**Read more:** [MMSI: Fiona's group on multi-party social interactions (CVPR 2024)](https://sangmin-git.github.io/projects/MMSI/) · [Werewolf Among Us dataset (arXiv)](https://arxiv.org/abs/2212.08279)
:::

## 12. Where this could go: research directions

[[FIG:map]]

1. **Temporal gaze tool (for T5):** give Claude gaze *tracks over time* instead of single frames. This connects to Fiona's gaze anticipation (ECCV 2024) and 3D scanpath forecasting (CVPR 2026).
2. **Eye-contact cue (for T3):** detect mutual gaze directly and state it ("H1 and H3 make eye contact at 2.5–3.0 s").
3. **Tool inside training:** combine with GRASP's SGR reward and train an open model to *call* Gaze-LLE.
4. **Gaze + gesture:** add a pointing-gesture tool for the gesture (G) and joint (J) categories.

::: {.links}
**Read more:** [Fiona's papers on gaze anticipation and scanpaths (homepage)](https://fkryan.github.io/) · [GRASP: the SGR reward (project page)](https://social-reaoning.github.io/grasp/)
:::

## 13. Glossary

| Term | Meaning |
|---|---|
| **VLM** | vision-language model: a model that takes images (or video frames) and text and answers in text (Claude, GPT, Gemini, Qwen-VL). |
| **DINOv2** | Meta's self-supervised image encoder; produces general visual features without labels. |
| **ViT-B / ViT-L** | Vision Transformer, base or large size. |
| **Frozen** | weights are not changed during training; only other parts learn. |
| **Heatmap** | a grid of scores over the image; the highest point is the predicted gaze target. |
| **In/out score** | probability that the gaze target is inside the image. |
| **AUC / L2 / AP** | gaze metrics: ranking quality of the heatmap / distance between predicted and true point / quality of in/out detection. |
| **Training-free** | no model weights are changed; only how models are combined. |
| **Visual prompt** | marks drawn onto an image (tags, arrows) to steer a model. |
| **Paired bootstrap** | resampling the same questions for both conditions to get a confidence interval for the difference. |
| **Adaptive thinking** | Opus 5.5 reasons before answering; those tokens count against max_tokens. |
| **Chalk volume / ntfy** | cloud disk where the job saves everything / the phone alerts service. |

## 14. Run it yourself

All commands run on your Mac in `~/hypoloop` with `conda activate hypoloop`. They are light; the work happens on Chalk.

| Command | What it does |
|---|---|
| `python gazeloop/chalk/gaze_tools.py status` | shows the phone alerts so far (safe while a job runs) |
| `python gazeloop/chalk/gaze_tools.py fetch` | downloads the results (answers.csv, charts, examples) to `gazeloop/results` |
| `python gazeloop/chalk/gaze_tools.py logs` | shows the job log and any error |
| `python gazeloop/chalk/gaze_job.py start` | starts a run (**only when no job is running**). Finished work is reused, only new parts are computed. |

::: {.links}
**Read more:** [ntfy: phone alerts from scripts](https://docs.ntfy.sh/) · [Gaze-LLE demo code and models (GitHub)](https://github.com/fkryan/gazelle)
:::
