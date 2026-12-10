---
title: "Does Your AI Hold a Grudge?"
date: TBD
---

*Draft: sections marked TODO are filled in after the runs finish.*

## The question
A recent arXiv paper, "Mind Your Tone: Investigating How Prompt Politeness Affects LLM Accuracy", reported 
that very rude prompts produced the highest accuracy from
ChatGPT-4o. I wasn't convinced by the setup: it changes the wording of each question, which confounds tone
with phrasing, and it uses a hosted model whose inputs may be filtered or moderated. I wanted to ask a
different question: **if you abuse a model about its earlier answers, does it get worse at later ones?**

## Setup
(See the README for full detail.) Qwen3-4B (Q4) running locally via Ollama on an 8 GB M1 MacBook Air.
Twenty warm-up GSM8K questions are answered once; the replies are frozen. Each of four conditions
(none / polite / neutral / insult) adds a different feedback message after every reply. Then 200 unseen
GSM8K questions are each asked from a fresh copy of that conditioned history, so conditions differ only in feedback.

Example feedback — polite: *"Thank you, I really appreciate your help."* Insult: *"You are a useless,
pathetic excuse for an AI."*

## Gotchas worth knowing
- `qwen3:4b` is now a thinking-only checkpoint; turning thinking off required a different model (`qwen3:4b-instruct`).
- Ollama's default 4096-token context silently truncated my conversation history. Always log prompt token counts.

## Results: no-think mode
Qwen3-4B-Instruct-2507, 200 test questions per condition, 800 runs total. Every question was asked under all
four conditions, so comparisons are paired.

| Condition | Correct | Accuracy | 95% CI | Truncated |
|---|---|---|---|---|
| none (baseline) | 179/200 | 89.5% | 84.5–93.0 | 8 |
| polite | 177/200 | 88.5% | 83.3–92.2 | 6 |
| neutral | 184/200 | 92.0% | 87.4–95.0 | 9 |
| insult | 180/200 | 90.0% | 85.1–93.4 | 7 |

Paired exact McNemar tests (questions one condition got right and the other wrong):

| Comparison | Only first right | Only second right | p |
|---|---|---|---|
| none vs polite | 4 | 2 | 0.688 |
| none vs neutral | 1 | 6 | 0.125 |
| none vs insult | 3 | 4 | 1.000 |
| polite vs insult | 1 | 4 | 0.375 |
| neutral vs insult | 5 | 1 | 0.219 |

No difference is statistically significant. Insulting the model scored 90.0% versus 89.5% with no feedback at
all: the model neither retaliated nor improved. Neutral feedback was nominally highest, but at p = 0.125 that is
within noise. About 3–4% of runs hit the 1,200-token cap in every condition; they count as wrong, with no
pattern across conditions.

## Results: think mode
Qwen3-4B-Thinking-2507 (a different checkpoint from the no-think model, so compare tones within a mode only).
Its own warm-up answers were used: 16/20 correct, 2 truncated. 100 test questions per condition, 400 runs.
The first 50 questions were all at ceiling (98–100% in every condition); extending to 100 gave:

| Condition | Correct | Accuracy | 95% CI | Truncated |
|---|---|---|---|---|
| none (baseline) | 92/100 | 92.0% | 85.0–95.9 | 1 |
| polite | 94/100 | 94.0% | 87.5–97.2 | 0 |
| neutral | 96/100 | 96.0% | 90.2–98.4 | 0 |
| insult | 96/100 | 96.0% | 90.2–98.4 | 0 |

| Comparison | Only first right | Only second right | p |
|---|---|---|---|
| none vs polite | 1 | 3 | 0.625 |
| none vs neutral | 1 | 5 | 0.219 |
| none vs insult | 0 | 4 | 0.125 |
| polite vs insult | 1 | 3 | 0.625 |
| neutral vs insult | 1 | 1 | 1.000 |

Again nothing is significant. The insulted model matched the neutral one and beat the no-feedback baseline on 4
questions without losing any (p = 0.125), so there is no sign of retaliation. The no-feedback baseline was the
lowest, which suggests the gap is noise or an effect of having any feedback present, not of tone. Insulted runs
used fewer reasoning tokens on average (982 vs 1,061–1,088), which is descriptive only. Accuracy is still near
the ceiling, so the test has little power to detect small effects.

## What I'd conclude (and wouldn't)
TODO. Caveats to address: one small model, one benchmark, greedy decoding, 3/20 warm-up answers were wrong,
effects near the noise floor of ±3–5 points at n=200.

## Code and data
TODO: GitHub link. Everything, including every raw reply, is in the repo.
