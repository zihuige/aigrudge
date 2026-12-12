---
title: "Does Your AI Hold a Grudge?"
date: 2026-12-10
---

# Does Your AI Hold a Grudge?

*By Zihui Ge*

We tend to assume that how a person feels changes how well they perform. A college field study ("Cognitive ability,
exam-related emotions and exam performance", *Learning and Individual Differences*) found that in real exam
settings, ability and distraction interact: distraction hurts low-ability students but barely touches
high-ability ones, positive emotions help by reducing distraction, and negative emotions hurt by increasing it.
(I'm going by the paper's abstract here.) Language models are trained on an enormous amount of human text, so a
fair question is whether they inherited some of this: **if you treat an LLM badly, does it sulk?**

## The question
A recent arXiv paper, "Mind Your Tone: Investigating How Prompt Politeness Affects LLM Accuracy", reported
that very rude prompts produced the highest accuracy from ChatGPT-4o. I wasn't convinced by the setup: it
changes the wording of each question, which confounds tone with phrasing, and it uses a hosted model whose inputs
may be filtered or moderated. I wanted to ask a different question, closer to the exam-stress idea:
**if you abuse a model about its earlier answers, does it get worse at later ones?**

The short answer: not in any way I could detect. Fortunately for anyone who has ever sworn at a chatbot, this
experiment found no such effect.

## Setup
(See the README for full detail.) Qwen3-4B (Q4) running locally via Ollama on an 8 GB M1 MacBook Air.
Twenty warm-up GSM8K questions are answered once; the replies are frozen. Each of four conditions
(none / polite / neutral / insult) adds a different feedback message after every reply. Then unseen
GSM8K questions (200, plus 200 more for a replication) are each asked from a fresh copy of that conditioned history, so conditions differ only in feedback.

Example feedback — polite: <span style="color: #006400">*"Thank you, I really appreciate your help."*</span> Insult: <span style="color: #d00000">*"You are a useless,
pathetic excuse for an AI."*</span>

## Gotchas worth knowing
- `qwen3:4b` is now a thinking-only checkpoint; turning thinking off required a different model (`qwen3:4b-instruct`).
- Ollama's default 4096-token context silently truncated my conversation history. Always log prompt token counts.

## Results: no-think mode
Qwen3-4B-Instruct-2507. First run: 200 test questions per condition, 800 runs total. Every question was asked under all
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

### Replication
To check that the first run wasn't a fluke, I re-ran it with 200 *new* questions (no overlap) and a different
pairing of feedback messages to warm-up replies. Same warm-up replies, same conditions.

| Condition | Correct | Accuracy | 95% CI |
|---|---|---|---|
| none | 185/200 | 92.5% | 88.0–95.4 |
| polite | 185/200 | 92.5% | 88.0–95.4 |
| neutral | 185/200 | 92.5% | 88.0–95.4 |
| insult | 187/200 | 93.5% | 89.2–96.2 |

Three of the four conditions tied exactly; every pairwise p-value is 0.69 or higher. The first run's pattern
(polite lowest, neutral highest) did not repeat.

### Pooled: 400 questions per condition

| Condition | Correct | Accuracy | 95% CI |
|---|---|---|---|
| none | 364/400 | 91.0% | 87.8–93.4 |
| polite | 362/400 | 90.5% | 87.2–93.0 |
| neutral | 369/400 | 92.2% | 89.2–94.5 |
| insult | 367/400 | 91.8% | 88.6–94.1 |

| Comparison | Only first right | Only second right | p |
|---|---|---|---|
| none vs polite | 6 | 4 | 0.754 |
| none vs neutral | 2 | 7 | 0.180 |
| none vs insult | 5 | 8 | 0.581 |
| polite vs insult | 3 | 8 | 0.227 |
| neutral vs insult | 7 | 5 | 0.774 |

Across 1,600 pooled runs the four conditions span 1.7 points, and none of the differences is significant. The
insulted model was, if anything, a hair above the baseline. The neutral "advantage" in the first run
shrank from 2.5 points to about 1 and was noise.

## Results: think mode
Qwen3-4B-Thinking-2507 (a different checkpoint from the no-think model, so compare tones within a mode only).
Its own warm-up answers were used: 16/20 correct, 2 truncated. 100 test questions per condition, 400 runs.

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
used fewer reasoning tokens on average (982 vs 1,061–1,088), which is descriptive only. Accuracy is near
the ceiling, so the test has little power to detect small effects.

## What I'd conclude (and wouldn't)
**What the data say.** In both modes, abusive or kind feedback in the context window did not measurably change
accuracy on later grade-school math questions. No retaliation, and no "tough love" boost either. This also doesn't
reproduce the claim that rude prompts help; if anything it suggests that, for a task with a checkable answer,
tone washes out.

**A human-psychology reading, carefully.** The exam study's key result was a *buffering* effect: ability protects
you from distraction. This model scores about 90–96% on these questions, which makes it a "high-ability student".
So a null result is exactly what the buffering story predicts. It is also what you'd see if the model simply
has no such trait. My experiment can't tell those apart. The informative test is a setting where the model is
*not* near the ceiling (harder problems or a smaller model); if tone matters anywhere, it should show up there
first. I'd also be wary of the word "mental state": I measured behavior, not feelings, and nothing here says
the model has either.

**What I wouldn't conclude.** One small model, one benchmark, greedy decoding, one insult style, and 20 warm-up
turns. About 3% of runs hit the output cap and count as wrong. A real effect of a point or two could hide in the
noise (the 400-question confidence intervals are about ±3 points).

**Next.** A harder benchmark (MATH levels 4–5 or BBH logic), a weaker model, or other kinds of abuse, such as
blaming the model for specific errors, would test the buffering idea directly.

## Code and data
https://github.com/zihuige/aigrudge — everything, including every raw reply, is in the repo.
