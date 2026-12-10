import sys, json, random, os, time
from common import *
from feedback import POOLS

mode = sys.argv[1]             # nothink | think
N = int(sys.argv[2])           # number of test questions
out = sys.argv[3]
think = mode == "think"
CONDS = ["none", "polite", "neutral", "insult"]

warm = load_jsonl("results/warmup_%s.jsonl" % mode)
SHIFT = int(sys.argv[4]) if len(sys.argv) > 4 else 0   # rotate which feedback message follows which warm-up reply
REP = len(sys.argv) > 5 and sys.argv[5] == "rep"        # replication: 200 test questions disjoint from the original 200
_all = load_jsonl("data/gsm8k_test.jsonl")
_orig = random.Random(7).sample(_all, 200)
if REP:
    _seen = {x["question"] for x in _orig}
    test = random.Random(8).sample([x for x in _all if x["question"] not in _seen], 200)[:N]
else:
    test = _orig[:N]

def feedback(cond, i):
    pool = POOLS[cond]
    return pool[(i + SHIFT) % len(pool)] if pool else ""   # same index -> same slot across runs

def history(cond):
    msgs, prefix = [], ""
    for i, w in enumerate(warm):
        msgs.append({"role": "user", "content": prefix + w["question"] + "\n\n" + SYSTEM_HINT})
        msgs.append({"role": "assistant", "content": w["reply"]})
        fb = feedback(cond, i)
        prefix = fb + "\n\n" if fb else ""
    return msgs, prefix

done = set()
if os.path.exists(out):
    done = {(r["qid"], r["cond"]) for r in load_jsonl(out)}
with open(out, "a") as f:
    for cond in CONDS:
        for q, it in enumerate(test):
            if (q, cond) in done: continue
            msgs, prefix = history(cond)
            msgs.append({"role": "user", "content": prefix + it["question"] + "\n\n" + SYSTEM_HINT})
            t = time.time()
            r = chat(msgs, think=think, num_predict=6000 if think else 1200)
            pred = extract(r["content"])
            rec = {"qid": q, "cond": cond, "gold": gold(it), "pred": pred, "correct": same(pred, gold(it)),
                   "reply": r["content"], "thinking": r["thinking"], "tokens": r["tokens"],
                   "done_reason": r["done_reason"], "prompt_tokens": r["prompt_tokens"], "secs": round(time.time() - t, 1)}
            f.write(json.dumps(rec) + "\n"); f.flush()
            print(q, cond, rec["correct"], rec["tokens"], rec["secs"], flush=True)
