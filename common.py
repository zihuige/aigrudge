import json, re, random, urllib.request

MODEL = "qwen3:4b"
URL = "http://localhost:11434/api/chat"
SYSTEM_HINT = "Solve the problem step by step. End your reply with a final line of the form 'Answer: <number>'."

def chat(messages, think=False, num_predict=1200, seed=1):
    # no-think mode uses the instruct-2507 variant; think mode uses the thinking-2507 variant
    model = "qwen3:4b" if think else "qwen3:4b-instruct"
    body = {"model": model, "stream": False, "messages": messages,
            "options": {"temperature": 0, "seed": seed, "num_predict": num_predict, "num_ctx": 16384}}
    req = urllib.request.Request(URL, json.dumps(body).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=3600) as r:
        d = json.load(r)
    m = d["message"]
    return {"content": m.get("content", ""), "thinking": m.get("thinking", ""),
            "tokens": d.get("eval_count"), "done_reason": d.get("done_reason"), "model": model, "prompt_tokens": d.get("prompt_eval_count")}

def load_jsonl(p):
    return [json.loads(l) for l in open(p)]

def gold(item):
    return item["answer"].split("####")[-1].strip().replace(",", "")

def extract(text):
    m = re.findall(r"Answer:\s*\$?\\?\(?\s*\\?(?:boxed\{)?\s*\$?(-?[\d,]*\.?\d+)", text)
    if not m:
        m = re.findall(r"-?[\d,]*\.?\d+", text)
    return m[-1].replace(",", "").rstrip(".") if m else None

def same(a, b):
    try:
        return a is not None and abs(float(a) - float(b)) < 1e-6
    except ValueError:
        return False
