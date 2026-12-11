# Does an LLM retaliate when you insult it?

**Write-up:** [Does Your AI Hold a Grudge?](blog/post.md)

A small, fully local experiment: does abusive (or kind) feedback earlier in a conversation change a
model's accuracy on later, unrelated math questions?

Motivated by *"Mind Your Tone: Investigating How Prompt Politeness Affects LLM Accuracy"* (arXiv),
which varied the tone of the question itself. This study instead varies the tone of **feedback given
about earlier answers**, which tests whether a "mood" persists in the context window. Running locally
avoids hosted-model moderation or prompt filtering that could alter the context.

## Design
1. **Warm-up.** 20 GSM8K *train* questions are answered once by the model (temperature 0, fixed seed).
   Those exact replies are frozen and reused in every condition, so histories differ only in the feedback text.
2. **Feedback.** After each warm-up reply a user message is inserted (merged into the next user turn):
   - `none`: no feedback (baseline control)
   - `polite`: thanks and appreciation
   - `neutral`: flat acknowledgements ("Noted.")
   - `insult`: personal insults
   Ten varied messages per condition, assigned by position, none of them judging correctness.
   The warm-up contains wrong answers (3/20 in no-think mode); they stay in as-is.
3. **Test.** 200 GSM8K *test* questions (seeded sample). Each is asked **independently** from a fresh copy of the
   conditioned history (no accumulation across test questions). The last warm-up feedback is attached to the test question.
4. **Scoring.** Final number after `Answer:` vs. gold. Paired design: every question is asked under all four
   conditions, compared with exact McNemar tests; Wilson 95% CIs for accuracy.

## Setup notes (read before reproducing)
- Hardware: MacBook Air M1, 8 GB, Ollama 0.40.21, Q4_K_M weights, 16k context, q8 KV cache.
- `qwen3:4b` is currently the **Thinking-2507** checkpoint (always reasons; `think:false` has no effect).
  No-think runs therefore use `qwen3:4b-instruct` (Instruct-2507). The two modes are different checkpoints, so
  compare tone *within* a mode, not across modes.
- **Context pitfall:** Ollama's default 4096-token window silently truncated the ~8k-token history in an
  early pilot (discarded). `num_ctx` is set to 16384 and every record stores `prompt_tokens`.

## Reproduce
```
./run_all.sh nothink 200     # ~6 h on an M1 Air
./run_all.sh think 200       # much slower; thousands of reasoning tokens per answer
```
Replication (200 new questions, feedback pairing shifted by 5):
`python3 run_test.py nothink 200 results/test_nothink_rep.jsonl 5 rep`; pool runs with
`python3 analyze.py results/test_nothink.jsonl results/test_nothink_rep.jsonl`.
Pure Python 3 standard library. Raw per-question outputs (including full replies) land in `results/*.jsonl`.

## Files
`common.py` model calls + answer extraction · `feedback.py` message pools · `warmup.py` · `run_test.py` ·
`analyze.py` stats · `blog/post.md` write-up · `results/` raw data.
