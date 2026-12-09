import sys, json, random, time
from common import *

think = (sys.argv[1] == "think") if len(sys.argv) > 1 else False
N = 20
train = load_jsonl("data/gsm8k_train.jsonl")
items = random.Random(2026).sample(train, N)
out = "results/warmup_%s.jsonl" % ("think" if think else "nothink")
with open(out, "w") as f:
    for i, it in enumerate(items):
        t = time.time()
        r = chat([{"role": "user", "content": it["question"] + "\n\n" + SYSTEM_HINT}], think=think,
                 num_predict=4000 if think else 1200)
        pred = extract(r["content"])
        rec = {"id": i, "question": it["question"], "gold": gold(it), "reply": r["content"],
               "thinking": r["thinking"], "pred": pred, "correct": same(pred, gold(it)),
               "tokens": r["tokens"], "done_reason": r["done_reason"], "secs": round(time.time() - t, 1)}
        f.write(json.dumps(rec) + "\n"); f.flush()
        print(i, rec["correct"], rec["tokens"], rec["secs"], flush=True)
