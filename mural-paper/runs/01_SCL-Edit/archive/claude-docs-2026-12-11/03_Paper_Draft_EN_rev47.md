# Mural Background Replacement — Paper Draft

Nov 22, 2026 · @manifold

**Working title:** Keep the Figures and What Carries Them: Training-Free, Convention-Aware Background Replacement for Chinese Murals

## Abstract

Replacing the background of a Chinese mural must leave every figure untouched, keep the new scene in the mural's own painting manner, and keep figures standing, sitting or floating on something that can carry them. We show that general-purpose image editors fail the first requirement outright: on 230 test tasks, FLUX.1 Kontext, Step1X-Edit and FLUX.2's native editing remove or repaint the original figures in 49, 37 and 43 of 50 judged cases. Locking only the figures keeps them but strips them from their supports, so 26.5% of outputs show a figure with nothing plausible beneath it.

We propose a training-free pipeline on an off-the-shelf FLUX.2-dev. A vision-language model parses each mural into figures, their supports (ground bands, clouds, lotus pedestals, seats, mounts) and attached objects; the union, the *closure*, is hard-locked in latent space during denoising (Module 2). A second step has the same model describe the mural's painting manner and rewrite the scene instruction in that vocabulary (Module 1).

Closure locking lowers implausible figure–environment relations from 26.5% to 14.3% (95% CI of the difference \[+5.6, +18.6\] points, McNemar p = 0.0002) while raising figure-region PSNR from 23.2 to 24.4 dB (raw outputs). The rewrite makes the new background look painted by the same hand in 83.5% of blind pairwise judgements (CI \[78.6, 87.9\]%). All judgements come from a blind AI evaluation that first passed known-answer gates on which open-weight VLM judges and CLIP metrics failed. We also release a curated mural background-replacement dataset (1,729 tasks after near-duplicate removal) with a clustered test split.

## 1 Introduction

Mural digitisation increasingly asks for re-contextualised views: the same deities, donors and attendants shown in a new landscape for exhibition, teaching or restoration studies. The task looks like ordinary instruction-based background editing, but murals impose three requirements that ordinary edits do not.

1. **The figures are the object of study.** Identity, pose, costume, halo and held objects must survive pixel for pixel; a plausible re-drawing is a failure.
2. **The new scene must be painted, not photographed.** It should share the mural's linework, pigments and surface, so that it looks made by the same hand.
3. **Figures stand on something.** Mural convention gives every figure a carrier: a ground band, a cloud, a lotus pedestal, a throne, a mount. Removing the carrier leaves a figure floating in a scene that cannot hold it.

**General editors fail requirement 1 before the others can be judged.** Given the dataset's instruction ("Replace the entire existing environment with …; keep every original figure …"), FLUX.1 Kontext, Step1X-Edit and FLUX.2's native editing repaint the whole image: a blind evaluator found none of the source figures left in 49, 37 and 43 of 50 cases, and figure-region PSNR stays at 9–13 dB. The instruction to keep the figures is simply not followed.

**Locking the figures fixes requirement 1 but breaks requirement 3.** Background-only regeneration under a figure mask keeps the figures but repaints whatever they stood on; 26.5% of outputs then show a figure without a plausible carrier. The fix is to lock what carries the figure together with the figure.

**Contributions.**

1. *Convention-aware locking (Module 2).* A VLM parse of figures, carriers and attached objects defines a closure that is hard-locked in FLUX.2's latent space during denoising. It is training-free and cuts implausible relations from 26.5% to 14.3%. An ablation shows the closure itself carries the effect; a soft carrier band and a carrier sentence add nothing measurable.
2. *Painterly rewriting (Module 1).* The same VLM describes the mural's manner and rewrites the scene instruction in that vocabulary. Blind judgements prefer the result to the unrewritten one in 83.5% of test tasks. A second, visual style reference has almost no effect on FLUX.2.
3. *Dataset and evaluation.* A curated mural background-replacement dataset with a clustered test split, and an evaluation protocol built on preregistration and a gated VLM evaluator, motivated by our finding that open-weight VLM judges and CLIP-based metrics cannot see floating figures or painting manner on murals.

## 2 Related work

**Instruction-based editing.** InstructPix2Pix \[1\] trains an editor on synthetic instruction triplets. FLUX.1 Kontext \[2\] and Step1X-Edit \[3\] condition a large diffusion transformer on the source image and a text instruction, and FLUX.2 \[4\] adds native editing with up to ten reference images. All are trained on natural photographs and everyday edits. We use them as baselines and show that, on murals, "keep the figures" is the instruction they follow least.

**Masked and training-free editing.** Blending a source latent inside or outside a mask during sampling goes back to SDEdit \[5\], Blended Latent Diffusion \[6\] and RePaint \[7\]; attention control such as Prompt-to-Prompt \[8\] preserves layout without masks. Our lock is the simple latent-replacement form. The contribution is *what* is locked: a parsed closure of figures, their carriers and attached objects, rather than a subject mask.

**Style and painting manner.** Gram-matrix style transfer \[9\] and reference-image style injection in diffusion models \[10, 11\] transfer appearance from an exemplar. For murals we find the visual route weak: a style crop of the same mural, given to FLUX.2 as a second reference, leaves outputs almost unchanged, whereas changing the *words* that describe the scene changes the manner strongly.

**Digital mural heritage.** Computational work on murals has centred on restoring damaged areas, for example line-drawing-guided progressive inpainting \[12\], multi-stage inpainting of Dunhuang murals \[13\] and blind inpainting of Dunhuang cave paintings \[14\]. These methods repair what is missing inside a mural. Replacing a mural's background while keeping its figures has, to our knowledge, no dataset or benchmark.

**Multimodal models as evaluators.** Multimodal LLMs are increasingly used to score image synthesis and editing \[15, 16\]. We add a caution and a procedure: on murals, three open-weight VLM judges could not detect floating figures (12/22 by majority protocol), and CLIP-based style and "photo-ness" scores \[20\] failed their own anchor tests, so every evaluator we use must first pass known-answer gates.

## 3 Task and dataset

**Task.** Input: a mural image and an instruction that names a new environment and asks that every figure, its pose, costume, halo and carrier relations be kept. Output: the same image with the environment replaced. Success means (i) source figures unchanged, (ii) the new environment in the mural's painting manner, (iii) every figure carried by something consistent with mural convention.

**Construction.** Source images were collected from the internet, cleared of exact duplicate files (the same image stored twice) and filtered to figure murals by Qwen3-VL. Each source received three background instructions from 12 scene families (plain, desert, sea of clouds, architecture, water, snow, forest, …). Target images were generated with Agnes Image 2.5 Flash, an off-the-shelf image editor, and filtered by ten rules (figure kept, no rescaling, not a wall photograph, not photorealistic, framing unchanged, no cut-out background, VLM coherence and surface checks, overall score, near-duplicates). A spot check of 64 kept pairs found 52 (81%) clearly acceptable.

| Stage | Count |
| --- | --- |
| Collected source images | 3,433 |
| After removing exact duplicate files | 3,266 |
| Figure murals (Qwen3-VL) | 2,926 |
| Instructions (3 per image) | 8,778 (8,199 executable) |
| Target images generated | 4,517 pairs |
| Kept by quality rules | 1,897 pairs, 1,151 sources |
| After near-duplicate removal (CLIP ≥ 0.97, every pair checked by eye) | 1,729 pairs, 1,051 sources |
|  of which murals and mural copies | 1,463 pairs, 921 sources |
|  of which modern illustrations (separate category) | 266 pairs, 130 sources |
| Split (by source group) | train 1,667 / test 230 tasks (before near-duplicate removal) |

Of the 2,620 rejected pairs, 1,651 failed because the editor did not keep the figures and 352 because it rescaled them. This is the first evidence for requirement 1: Agnes, the editor used to generate the targets, loses the figures in most attempts.

**Near duplicates and non-murals.** The original pipeline removed only byte-identical files. A CLIP audit followed by a visual check of every pair with cosine ≥ 0.97 found 78 groups of the same image (re-scans, crops, colour shifts): 91 redundant training and 9 redundant test sources, none shared between train and test. Another 53 pairs between 0.97 and 0.99 are different sheets of the same painting series (same template, different inscriptions and gestures). They are not duplicates, but several lie on both sides of the split, so a public release should split by series. A screen for non-murals (CLIP flagging, then a visual check of every flagged image) found at least 17 photographs of painted sculpture in the training set. The dataset also contains modern illustrations: newly painted figure scenes in an ancient style. They are kept as a separate category. Test sources were all checked by eye (16 found); for training sources a CLIP score was calibrated on the test set so that it flags all 16, and every flagged training image was checked by eye (114 of 134 flagged confirmed). The training screens are not exhaustive.

**Test set.** 230 tasks on 134 source images (114 wall paintings, 20 silk or paper copies) containing 1,603 parsed figures (median 7 per image). Seven duplicate groups reduce the 134 sources to **124 independent clusters**, which are the resampling unit of all statistics. Carriers by number of sources: ground band 77, lotus pedestal 50, cloud 47, platform 23, throne 18, seat 12, mount 6, mat 3, other 8. The closure covers a median 36% of the image (P90 70%); 41 sources exceed 50%, and results are stratified at that threshold. The medium label disagrees for some duplicate pairs, so wall versus silk/paper strata carry a caveat.

A visual check of all 134 test sources found 21 that are not ancient murals or copies of them: 16 modern illustrations in an ancient figure-painting style, 2 photographs of sculpture, and 3 murals whose figures are partly sculpture. They stay in every preregistered analysis; Section 6.6 repeats the main results on the remaining 113 sources (191 tasks, 103 clusters).

**Development set.** 12 training sources, two each of cloud-borne, lotus, seated, standing, silk/paper and riding figures, used only for smoke tests and Module 1 screening.

## 4 Method

The pipeline trains nothing. Every component is an off-the-shelf model used at inference time.

&#91;image: Figure 1. Overall structure\]

*Figure 1. Overall structure. Top (3): dataset construction with real counts at each stage. Middle: the inference path used for all reported results — understanding, painterly rewrite (1), closure lock (2), frozen FLUX.2-dev; colour harmonisation is optional. Bottom: the two modules with a real test example, the variants tried and dropped, and the mechanisms kept without measurable effect.*

1. **Understand.** Qwen3-VL-32B \[17\] (4-bit, greedy) parses the mural: each figure's role, pose, halo and carrier type; carriers and attached objects; panels, borders and inscription cartouches. SAM2.1-L \[18\] segments each parsed box; GroundingDINO \[19\] adds figures the parse missed.
2. **Rewrite (Module 1).** The same VLM describes the mural's painting manner and rewrites the scene text of the instruction.
3. **Generate with closure locking (Module 2).** FLUX.2-dev edits the source with the rewritten instruction while the closure is held fixed in latent space.
4. **Harmonise (optional).** A colour and grain post-process (v1) maps the generated background's chroma onto the source background and pastes the closure back with a feathered mask.

**Generator.** FLUX.2-dev, public weights, 4-bit NF4, no adapter or fine-tuning. Native reference-image editing with the source as reference, about 0.26 MP, 28 steps, guidance 4.0, text length 1,024 tokens. All conditions of a task share one seed derived from the task id.

### 4.1 Closure locking (Module 2)

The closure is the union of figure masks, carrier masks and attached-object masks. On FLUX.2's 16 × 16-pixel latent grid, a token is locked when the closure covers at least 25% of it. Let x₀ be the VAE latent of the source and ε the initial noise. After every scheduler step with noise level s, each locked token is overwritten with

```latex
z_{\text{locked}} \leftarrow (1 - s)\,x_0 + s\,\varepsilon
```

so that at the final step (s = 0) locked tokens equal the source latent exactly. Unlocked tokens evolve freely, conditioned on the locked ones through attention, which lets the new scene meet the carriers rather than float behind them.

Two further mechanisms were part of the preregistered method and are reported in the ablation (Section 6.2), where neither shows a measurable effect: a **carrier band**, a strip under ground-type carriers (5% of image height) softly pulled toward the source latent with strength 0.7 early in sampling, decaying to 0 at s = 0.40; and a **carrier sentence** appended to the instruction ("The clouds and lotus pedestals that carry figures stay exactly as painted and sit naturally within the new scene").

### 4.2 Painterly rewriting (Module 1)

The dataset instruction already asks for "linework, pigment handling, colour relationships and detail density coherent with this particular mural" and forbids sharpening into a photograph. FLUX.2 still paints photographic scenes, because the scene itself is described in photographic words ("soft twilight glow", "misty", "serene atmosphere").

We therefore change the words, not the instructions about style. Qwen3-VL looks at the source and returns (a) a description of the mural's manner in at most 40 words (palette and pigments, line, fill and shading, surface) and (b) the scene text rewritten so that the same objects in the same layout are described as this painter would paint them, with photographic, lighting and atmosphere words removed. The new instruction is the manner sentence, the rewritten scene, and the original figure-keeping clauses unchanged.

Example. Original: *horizontal cloud bands and distant low ridges, soft twilight glow, sparse drifting clouds … ethereal and serene atmosphere.* Rewritten: *horizontal bands of cloud, outlined in black, filled with striped patterns; distant ridges as low, flat, brown shapes … all elements arranged in layered bands across the surface.* Manner: *flat, vibrant pigments in red, green, blue, ochre; bold black outlines; areas filled with solid or patterned colour; minimal shading.*

All 230 test rewrites returned valid output. Content-word overlap with the original scene text ranges from 0.39 to 0.74 on the development set, so the rewrite keeps much of the content but not all of it.

## 5 Evaluation protocol

**Preregistration.** Hypotheses, conditions, generation parameters and statistics were written down and frozen before any test output existed, and the frozen files were not edited afterwards: one plan for the main experiment and ablation, one for the baseline comparison, one for Module 1. Every later change was logged as a dated deviation before the affected data were read (Section 7 lists them). No parameter was tuned on test images.

**Measured metrics** (on raw outputs unless stated): figure-region PSNR and closure-region PSNR against the source; background instruction following as CLIP ViT-L/14 \[20\] similarity between the output and the scene sentence of the *original* instruction; colour jump across the closure boundary (mean ΔE in 3-pixel rings, output minus source); VGG \[21\] Gram distance of the background to its own source; and figure displacement (GroundingDINO boxes moved by more than 10% of their diagonal).

**Why a gated VLM evaluator.** Four automatic measures failed known-answer tests on murals:

- Open-weight VLM judges (InternVL3.5-38B, Mistral-Small-3.2-24B, Gemma-3-27B as arbiter) detected 12/22 synthetic floating figures by majority protocol; single judges 4/22 and 7/22.
- A CLIP zero-shot "photograph vs mural" score rated the original mural backgrounds as the most photographic input.
- A CLIP "own mural vs other murals" style-specificity score placed a source's own tile half nearest for 88.8% of test sources, below the preregistered 90% anchor.
- GroundingDINO person counts matched the parsed figure count on only 18/134 source murals and returned zero on 28 murals with figures, so detector-based "figure added" checks are noise.

We therefore use an AI evaluation: a fresh evaluator instance per batch that sees only anonymised, shuffled images and one fixed question, never condition names, files or keys. It had to pass the gates below before its judgements were used, with pass thresholds fixed before scoring.

| Gate | Question | Result | Threshold |
| --- | --- | --- | --- |
| G1 style | Which of A/B is from the same mural as REF? | 30/30 | ≥ 24/30 |
| G1-hard | Same, but the other mural is the CLIP nearest neighbour | 27/30 (errors only at confidence 1, CLIP ≥ 0.999) | report only |
| G2 floating | Is every figure carried? (synthetic floating) | 21/22 detected | ≥ 18/22 |
| G2 intact | Same (unedited figures) | 22/22 accepted | ≥ 18/22 |
| G2 clouds | Same (figures on clouds) | 20/20 accepted | ≥ 80% |
| G3 added figure | Does RIGHT contain a figure not in LEFT? | 21/24, 0/13 false alarms | ≥ 20/24, ≤ 2 false |

The three G3 misses were pasted non-figure objects (a table, a ribbon fragment), i.e. likely errors in the test itself; the score was not changed.

**Questions used in the experiments.** *Relation:* the output alone — is every figure carried by ground, floor, platform, seat, mat, lotus pedestal, cloud or mount, or does one float or stand on something that cannot carry it? *Added figure:* source left, output right — does the right contain a figure not in the left? *Figure retention:* source left, output right — are all, some or none of the source figures still present? *Same hand* (Module 1): two outputs A/B of one task — in which does the new background look painted by the same hand as the figures? Forced choice with confidence 1–3.

**Statistics.** Pairs are matched by task. Confidence intervals are cluster bootstrap (124 clusters, B = 2,000, seed 0); paired binary outcomes use exact McNemar tests, cluster means use Wilcoxon signed-rank tests. A preregistered hypothesis is confirmed only if the interval excludes the null, p < 0.05, and the direction is as predicted.

## 6 Experiments

All results are on the 230 test tasks (124 clusters). Each condition shares the task's seed and instruction.

### 6.1 Closure locking fixes floating figures (Module 2, primary hypothesis)

Locking the closure instead of the figures alone lowers implausible figure–environment relations by 12.2 points. The comparison uses first-round, post-processed (v1) outputs of both conditions (920 blind judgements, all valid).

| Outcome (lower is better) | Figures locked (lockP) | Closure locked (Ours) | Difference \[95% CI\] | McNemar p | Wilcoxon p |
| --- | --- | --- | --- | --- | --- |
| Implausible relation | 26.5% (61/230) | 14.3% (33/230) | +12.2 \[+5.6, +18.6\] | 0.00018 | 0.013 |
| Added figure | 46.5% | 35.7% | +10.9 \[+4.6, +17.1\] | 0.0010 | 0.0086 |

Discordant pairs: 41 tasks implausible only under lockP, 13 only under Ours. The effect is concentrated where the background has room: closure < 50% of the image, +15.4 points (p = 0.0002, n = 156); closure ≥ 50%, +5.4 (p = 0.42, n = 74); wall paintings +14.0 (p = 0.0001, n = 193); silk/paper copies +2.7 (p = 1.0, n = 37).

### 6.2 Ablation: the closure carries the effect

| Condition | What is locked or added | Implausible relation | vs Ours \[95% CI\] | Added figure | vs Ours \[95% CI\] |
| --- | --- | --- | --- | --- | --- |
| none | nothing | 11.7% | −2.6 \[−9.0, +3.6\] | 70.9% | +35.2 \[+25.8, +44.2\] |
| lockP | figures | 26.5% | +12.2 \[+5.6, +18.6\] | 46.5% | +10.9 \[+4.6, +17.1\] |
| closure | figures + carriers + attached objects | 16.1% | +1.7 \[−3.4, +6.5\] | 33.9% | −1.7 \[−7.5, +3.8\] |
| C\_noband | closure + carrier sentence | 13.5% | −0.9 \[−5.3, +3.2\] | 38.3% | +2.6 \[0.0, +5.8\] |
| C\_noprompt | closure + carrier band | 13.0% | −1.3 \[−6.0, +3.4\] | 34.3% | −1.3 \[−7.0, +3.8\] |
| **Ours (C\_full)** | closure + band + sentence | **14.3%** | — | **35.7%** | — |

&#91;image: Figure 3. Ablation\]

*Figure 3. Ablation on five test tasks (raw outputs). With no lock the figures are repainted; with a figure lock they float over fields or water; the closure lock keeps their clouds and platforms; band and sentence change little; the rewrite changes the painting manner. Rows were chosen by a fixed rule (figure lock judged implausible, Ours judged plausible with no added figure, rewrite preferred, one task per cluster: 18 candidates) and then by eye.*

Moving from figures to closure removes most of the relation errors; adding the band or the sentence changes nothing measurable (all intervals include 0, point estimates within ±2 points). Not locking anything gives the lowest relation error, but only because the generator repaints the figures together with their ground:

| Condition | Figure PSNR, raw (dB) | Figure PSNR, post (median, dB) | Closure PSNR, post (median, dB) | Background CLIP (median) |
| --- | --- | --- | --- | --- |
| none | 9.2 | 10.9 | 10.9 | 0.20 |
| lockP | 23.2 | 30.7 | 19.0 | 0.16 |
| closure family | 24.4–24.7 | 33.3–33.4 | 32.3–32.6 | 0.15 |

In the unlocked condition 82.6% of outputs move a figure by more than 10% of its box diagonal. The chain is therefore: no lock keeps relations but loses the figures; a figure lock keeps the figures but strips their carriers (closure PSNR 19.0 dB); a closure lock keeps both. Locking more leaves less room for the instructed scene, so background instruction following drops from 0.20 to 0.15.

### 6.3 Comparison with general-purpose editors

Baselines received the same source and instruction as the unlocked FLUX.2 condition, with published default settings, and all methods are compared on raw outputs.

| Method | Figures kept: all / some / none (of 50) | All kept and plausible | Figure PSNR (dB) | Background CLIP |
| --- | --- | --- | --- | --- |
| FLUX.2-dev native | 3 / 4 / 43 | 6% | 9.36 | 0.212 |
| FLUX.1 Kontext-dev | 1 / 0 / 49 | 2% | 9.34 | 0.231 |
| InstructPix2Pix | 21 / 6 / 23 | 42% | 13.45 | 0.174 |
| Step1X-Edit v1.1 | 4 / 9 / 37 | 8% | 11.12 | 0.236 |
| FLUX.2 + figure lock (lockP) | 41 / 9 / 0 | 72% | 22.79 | 0.168 |
| **Ours** | **48 / 2 / 0** | **88%** | **24.44** | 0.155 |

&#91;image: Figure 2. Comparison\]

*Figure 2. Comparison on six test tasks (raw outputs). Left: the dataset instruction, shortened. General editors remove or repaint the figures; Ours keeps them and paints the new scene in the mural's manner. Rows were chosen by a fixed rule (rewrite preferred with confidence 3, Ours judged plausible with no added figure, one task per cluster: 30 candidates), restricted to sources that are ancient murals or copies, and then by eye for clarity and variety. One candidate was dropped because its output added three Buddhas, one because its source contains sculpture, and one because its figures fill almost the whole image so the change is hard to see.*

On the preregistered relation and added-figure questions alone (all 230 tasks), the baselines score *better* than Ours: implausible 1.3% (Kontext), 6.1% (IP2P), 4.3% (Step1X) versus 11.3%; added figures 23.5%, 13.0%, 1.3% versus 37.0%. This is vacuous: an image without its figures has no figure to float and none to add. The retention judgement was added for this reason before any comparison judgement was read (deviation CMP-D3), and the joint outcome is the meaningful one. Every baseline's figure PSNR is significantly lower than ours (e.g. Kontext −15.1 dB \[−15.6, −14.6\]); every baseline's background CLIP is higher, because each paints a complete photographic scene.

### 6.4 Painterly rewriting (Module 1)

**Screening on development tasks** (12 tasks, blind "same hand" judgements against the unrewritten instruction S0):

| Variant | Instruction following (S0 = 0.158) | Wins vs S0 |
| --- | --- | --- |
| Style sentence moved to the front (S1′) | 0.150 | 5/12 |
| Painterly rewrite (S2) | 0.128 | 9/12 |
| Same-mural style crop as second reference (S3) | 0.150 | 5/12 |
| S2 + S3 | 0.128 | 9/12 |

The second reference barely changes FLUX.2's output; no copied content was seen. The preregistered screen would have dropped S2 for losing more than 0.02 in instruction following; we selected S2 instead (deviation D-M1-4, logged before any test output), because that score compares against a scene sentence full of the photographic words S2 is told to remove.

**Test (230 tasks, S2 vs S0, raw outputs).** The rewrite is preferred in **192/230 = 83.5%** of tasks, CI \[78.6, 87.9\]%, Wilcoxon p = 1.2 × 10⁻¹⁴, sign test p = 6.0 × 10⁻²⁶. Preference rises with the evaluator's confidence: 31/54 at confidence 1, 110/124 at 2, 51/52 at 3. It is stable across strata: 82.7% (closure < 50%), 85.1% (≥ 50%), 82.9% (wall), 86.5% (silk/paper). Figure PSNR rises by 1.0 dB \[0.7, 1.4\]. Instruction-following non-inferiority fails as expected: −0.019 \[−0.022, −0.016\] against a margin of −0.01. The evaluator chose the left image 133 times and the right 97 times; since sides were randomised, this bias can only pull the estimate toward 50%.

### 6.5 Qualitative results

Figures 2 and 3 are labelled as selected examples; their selection rules are given in the captions and were applied before the visual pick. The examples are not representative of failure rates, which are reported in the tables above.

### 6.6 Sensitivity: ancient murals only

Excluding the 21 test sources that are not ancient murals (Section 3) leaves 191 tasks in 103 clusters. Every main result holds and the effects are slightly larger:

| Outcome | All 230 tasks | Ancient murals only (191) |
| --- | --- | --- |
| Implausible relation, figure lock → closure lock | 26.5% → 14.3%, +12.2 \[+5.6, +18.6\] | 29.8% → 15.2%, +14.7 \[+7.6, +22.1\], McNemar p = 0.00009 |
| Added figure, figure lock → closure lock | 46.5% → 35.7%, +10.9 \[+4.6, +17.1\] | 45.0% → 37.2%, +7.9 \[+0.5, +14.6\], p = 0.03 |
| Painterly rewrite preferred | 83.5% \[78.6, 87.9\] | 85.3% \[80.2, 90.1\] |
| All figures kept: Ours / Kontext / Step1X / IP2P | 48/50, 1/50, 4/50, 21/50 | 42/44, 1/44, 1/44, 19/44 |

This analysis was defined after the non-mural sources were found and before it was run; it is reported as a sensitivity check, not a replacement of the preregistered analyses.

## 7 Limitations and deviations

**Added figures remain.** Locking keeps the source figures but does not stop the generator from painting new ones in the background: 34–38% of outputs across the closure conditions, 37% for Ours on raw outputs. It is the largest open gap for requirement 1. A negative instruction or an automatic retry on detected additions are natural next steps; neither was tested.

**Style versus literal instruction following.** The painterly rewrite fails preregistered instruction-following non-inferiority by 0.019 CLIP. Part of this is by construction (the reference sentence contains the words removed), but we have not shown separately that every instructed object is still present.

**The evaluator is a model, not people.** All primary judgements come from an AI evaluation that passed known-answer gates. The gates test coarse distinctions (floating vs carried, same vs different mural), the evaluator shows a left-side preference (133 vs 97), and it is a general-purpose AI model rather than a domain expert. No human study was run; a human spot check of a random subset would strengthen every claim.

**Closure locking needs room.** When figures and carriers cover more than half of the image, the new background shows only through gaps and the relation gain is not significant (+5.4 points, p = 0.42).

**Kept carriers can clash with the new scene.** A kept screen or pedestal may sit oddly in a sea of clouds. We did not measure how often.

**Understanding errors.** Some figures are only partly covered by their masks (141 figures in 52 of 134 test murals below 30% coverage), and the "figure" mask sometimes includes tables or ribbons.

**Data scope.** Source images were collected from the internet, and target images were produced with Agnes Image 2.5 Flash; both are used for research. The screens for sculpture photographs and modern illustrations in the training set are not exhaustive, so a few non-mural images may remain.

**Compute.** All runs shared one 140 GB GPU with other jobs, so recorded times are not model speeds.

**Deviations from preregistration** (each written down with its time before the affected data were read):

| ID | Change | Reason |
| --- | --- | --- |
| D4 | Relation primary moved from open VLM judges to measured constraints | Judges failed the probe gate (12/22) |
| D5 | Results stratified by closure share (< / ≥ 50%) | Dense murals leave little background |
| D6 / D-M1-2 | 124 clusters instead of 134 sources as resampling unit | Duplicate test images found |
| D7 | One-line import-path fix in the verifier | Pipeline crash, no effect on outputs |
| D8 | Relation and added-figure outcomes judged by the gated AI evaluation; first-round outputs for both conditions | Detector counts invalid on murals (18/134 exact) |
| D-M1-1 | AI evaluation replaces planned human pairwise judgement for Module 1 | CLIP style anchor failed (88.8% < 90%) |
| D-M1-3 | Exact wording of rewrite variants; multi-reference code as a separate copy | Fixed before any variant output |
| D-M1-4 | S2 chosen although the screening rule would have chosen S1′ | Screening score penalises the words S2 removes; chosen after seeing development data only |
| CMP-D1 | Step1X-Edit v1.1 added as baseline | Public weights found on the server |
| CMP-D2 | Comparison judged on raw outputs of all six columns | Preregistered raw comparison |
| CMP-D3 | Figure-retention judgement added | Baselines remove figures, making relation scores vacuous |

## 8 Conclusion

On murals, keeping the figures is the hard part of background replacement, and general editors fail it outright. Two training-free changes to an off-the-shelf generator address the three requirements in turn. Locking the parsed closure (figures with what carries them) keeps every figure and nearly halves the share of implausible relations relative to a figure-only lock (26.5% to 14.3%). Rewriting the scene in the mural's own painting vocabulary makes the new background look painted by the same hand in 83.5% of blind comparisons. The open problems are new figures appearing in the background and an evaluation that still rests on a gated model rather than human judgement.

## Open items before submission

- [ ] Confirm final venue formatting of the reference list
- [ ] Choose the final title
- [ ] Replace the embedded preview images with the high-resolution PDFs (fig\_overall\_structure.pdf, fig\_comparison.pdf, fig\_ablation.pdf)
- [ ] Decide the venue and the final title
- [ ] Decide whether the carrier band and sentence stay in the method or move to the ablation only
- [ ] Decide on the venue and page budget, then trim

## References

All entries were checked against the arXiv page, the publisher or the official site on 2026-11-22.

1. T. Brooks, A. Holynski, A. A. Efros. InstructPix2Pix: Learning to Follow Image Editing Instructions. CVPR 2023. [CVF](https://openaccess.thecvf.com/content/CVPR2023/html/Brooks_InstructPix2Pix_Learning_To_Follow_Image_Editing_Instructions_CVPR_2023_paper.html)
2. Black Forest Labs (S. Batifol, A. Blattmann, F. Boesel, et al.). FLUX.1 Kontext: Flow Matching for In-Context Image Generation and Editing in Latent Space. arXiv:2506.15742, 2025. [arXiv](https://arxiv.org/abs/2506.15742v2)
3. S. Liu, Y. Han, P. Xing, F. Yin, R. Wang, et al. Step1X-Edit: A Practical Framework for General Image Editing. arXiv:2504.17761, 2025. [arXiv](https://arxiv.org/abs/2504.17761)
4. Black Forest Labs. FLUX.2: Frontier Visual Intelligence. Blog post, 25 November 2025. [bfl.ai](https://bfl.ai/blog/flux-2)
5. C. Meng, Y. He, Y. Song, J. Song, J. Wu, J.-Y. Zhu, S. Ermon. SDEdit: Guided Image Synthesis and Editing with Stochastic Differential Equations. ICLR 2022. [arXiv](https://arxiv.org/abs/2108.01073v2)
6. O. Avrahami, O. Fried, D. Lischinski. Blended Latent Diffusion. ACM Transactions on Graphics (SIGGRAPH 2023). [arXiv](https://arxiv.org/abs/2206.02779v2)
7. A. Lugmayr, M. Danelljan, A. Romero, F. Yu, R. Timofte, L. Van Gool. RePaint: Inpainting using Denoising Diffusion Probabilistic Models. CVPR 2022. [CVF](https://openaccess.thecvf.com/content/CVPR2022/html/Lugmayr_RePaint_Inpainting_Using_Denoising_Diffusion_Probabilistic_Models_CVPR_2022_paper.html)
8. A. Hertz, R. Mokady, J. Tenenbaum, K. Aberman, Y. Pritch, D. Cohen-Or. Prompt-to-Prompt Image Editing with Cross-Attention Control. ICLR 2023. [ICLR](https://iclr.cc/virtual/2023/poster/11646)
9. L. A. Gatys, A. S. Ecker, M. Bethge. Image Style Transfer Using Convolutional Neural Networks. CVPR 2016. [CVF](https://openaccess.thecvf.com/content_cvpr_2016/papers/Gatys_Image_Style_Transfer_CVPR_2016_paper.pdf)
10. A. Hertz, A. Voynov, S. Fruchter, D. Cohen-Or. Style Aligned Image Generation via Shared Attention. CVPR 2024. [CVF](https://openaccess.thecvf.com/content/CVPR2024/html/Hertz_Style_Aligned_Image_Generation_via_Shared_Attention_CVPR_2024_paper.html)
11. H. Wang, M. Spinelli, Q. Wang, X. Bai, Z. Qin, A. Chen. InstantStyle: Free Lunch towards Style-Preserving in Text-to-Image Generation. arXiv:2404.02733, 2024. [arXiv](https://arxiv.org/abs/2404.02733v2)
12. L. Li, Q. Zou, F. Zhang, H. Yu, L. Chen, C. Song, X. Huang, X. Wang, Q. Li. Line Drawing Guided Progressive Inpainting of Mural Damage. arXiv:2211.06649 (v2, 2024). [arXiv](https://arxiv.org/html/2211.06649v2)
13. W. Liu, B. Liu, S. Du, Y. Shi, J. Li, J. Wang. Multi-stage Progressive Reasoning for Dunhuang Murals Inpainting. arXiv:2305.05902, 2023. [arXiv](https://arxiv.org/abs/2305.05902)
14. A. Schmidt, P. Madhu, A. Maier, V. Christlein, R. Kosti. ARIN: Adaptive Resampling and Instance Normalization for Robust Blind Inpainting of Dunhuang Cave Paintings. arXiv:2402.16188, 2024. [arXiv](https://arxiv.org/pdf/2402.16188)
15. M. Ku, D. Jiang, C. Wei, X. Yue, W. Chen. VIEScore: Towards Explainable Metrics for Conditional Image Synthesis Evaluation. ACL 2024. [ACL Anthology](https://aclanthology.org/2024.acl-long.663)
16. D. Chen, R. Chen, S. Zhang, et al. MLLM-as-a-Judge: Assessing Multimodal LLM-as-a-Judge with Vision-Language Benchmark. ICML 2024, PMLR 235. [PMLR](https://proceedings.mlr.press/v235/chen24h.html)
17. Qwen Team. Qwen3-VL Technical Report. arXiv:2511.21631, 2025. [arXiv](https://arxiv.org/abs/2511.21631v1)
18. N. Ravi et al. SAM 2: Segment Anything in Images and Videos. ICLR 2025. [ICLR](https://proceedings.iclr.cc/paper_files/paper/2025/hash/45c1f6a8cbf2da59ebf2c802b4f742cd-Abstract-Conference.html)
19. S. Liu, Z. Zeng, T. Ren, et al. Grounding DINO: Marrying DINO with Grounded Pre-Training for Open-Set Object Detection. ECCV 2024. [ECVA](https://www.ecva.net/papers/eccv_2024/papers_ECCV/html/6319_ECCV_2024_paper.php)
20. A. Radford et al. Learning Transferable Visual Models From Natural Language Supervision. ICML 2021, PMLR 139. [PMLR](https://proceedings.mlr.press/v139/radford21a.html)
21. K. Simonyan, A. Zisserman. Very Deep Convolutional Networks for Large-Scale Image Recognition. ICLR 2015. [arXiv](https://arxiv.org/pdf/1409.1556)
