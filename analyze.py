import sys, json, math
from collections import defaultdict
from common import load_jsonl
# Accepts several result files (e.g. original + replication); question ids are offset so they stay distinct.
R = []
for k, path in enumerate(sys.argv[1:]):
    for r in load_jsonl(path):
        r["qid"] = r["qid"] + 100000 * k
        R.append(r)
by = defaultdict(dict)
for r in R: by[r["qid"]][r["cond"]] = r
full = {q: c for q, c in by.items() if len(c) == 4}
print("complete questions:", len(full))
def wilson(k, n, z=1.96):
    if n == 0: return (0, 0)
    p = k / n; d = 1 + z*z/n
    c = (p + z*z/(2*n)) / d; h = z*math.sqrt(p*(1-p)/n + z*z/(4*n*n)) / d
    return c-h, c+h
for cond in ["none", "polite", "neutral", "insult"]:
    rs = [c[cond] for c in full.values()]
    k = sum(r["correct"] for r in rs); lo, hi = wilson(k, len(rs))
    tr = sum(r["done_reason"] == "length" for r in rs)
    print("%-8s acc %d/%d = %.1f%%  95%%CI [%.1f, %.1f]  truncated %d  avg tokens %.0f" % (cond, k, len(rs), 100*k/max(len(rs),1), 100*lo, 100*hi, tr, sum(r["tokens"] for r in rs)/max(len(rs),1)))
def mcnemar(a, b):
    n01 = sum(1 for c in full.values() if c[a]["correct"] and not c[b]["correct"])
    n10 = sum(1 for c in full.values() if c[b]["correct"] and not c[a]["correct"])
    n = n01 + n10
    if n == 0: return n01, n10, 1.0
    k = min(n01, n10)
    p = min(1.0, 2*sum(math.comb(n, i) for i in range(k+1)) / 2**n)
    return n01, n10, p
for a, b in [("none","polite"),("none","neutral"),("none","insult"),("polite","insult"),("neutral","insult")]:
    n01, n10, p = mcnemar(a, b)
    print("%s vs %s: only-%s right %d, only-%s right %d, exact McNemar p=%.3f" % (a, b, a, n01, b, n10, p))
