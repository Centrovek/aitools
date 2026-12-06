#!/usr/bin/env python3
"""Context size test using each model's built-in num_ctx (no num_ctx in the request).
Recall of codes hidden at start/middle/end, speed and GPU share.
Usage: python3 context_test_builtin.py [model ...]   (default: every model in MODELS)
Each size is a fill target: the prompt fills about 65% of it, so the largest size should equal the built-in num_ctx.
"""
import json, os, sys, urllib.request

HOST = os.environ.get("OLLAMA_URL", "http://localhost:11434")
ALL_MODELS = {"gpt-oss:20b-8k": [8192], "gemma4:12b-it-qat-256k": [65536, 131072, 262144],
              "gemma4:e4b-128k": [32768, 65536, 131072],
              "gemma4:12b-it-qat": [4096],  # no built-in num_ctx: Ollama's default (4096 on this GPU)
              "gemma4:26b-a4b-iq3s-30k": [8192, 16384, 30720]}
MODELS = {m: ALL_MODELS[m] for m in sys.argv[1:]} if len(sys.argv) > 1 else ALL_MODELS

CODES = {"ALPHA": "7391", "BRAVO": "4826", "CHARLIE": "1574"}

def call(path, body=None):
    req = urllib.request.Request(HOST + path, json.dumps(body).encode() if body else None,
                                 {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=900) as r:
        return json.load(r)

def build(ctx):
    n = int(ctx * 0.65 * 4 / 70)   # aim to fill roughly 50-75% of the context
    lines = [f"def helper_{i}(value):  return value + {i}  # routine utility" for i in range(n)]
    for pos, (k, v) in zip((n - 5, n // 2, 5), reversed(list(CODES.items()))):
        lines.insert(pos, f"SECRET_{k} = {v}")
    return "\n".join(lines) + "\n\nWhat are the values of SECRET_ALPHA, SECRET_BRAVO and SECRET_CHARLIE?"

rows = []
for model in MODELS:
    for ctx in MODELS[model]:
        try:
            r = call("/api/chat", {"model": model, "stream": False,
                     "messages": [{"role": "user", "content": build(ctx)}]})
            text = r["message"].get("content", "").replace(",", " ")
            found = sum(v in text for v in CODES.values())
            speed = r.get("eval_count", 0) / (r.get("eval_duration", 0) / 1e9 or float("inf"))
            m = next((m for m in call("/api/ps")["models"] if m["name"] == model), {})
            gpu = f"{100 * m.get('size_vram', 0) / m['size']:.0f}%" if m.get("size") else "n/a"
            row = (f"| {model} | {ctx} | {m.get('context_length', 'n/a')} | {r.get('prompt_eval_count', 'n/a')} "
                   f"| {found}/3 | {speed:.1f} | {gpu} | {r.get('total_duration', 0) / 1e9:.0f} |")
        except Exception as e:
            row = f"| {model} | {ctx} | ERROR: {e} |"
        print(row, flush=True)
        rows.append(row)

print("\n| Model | Requested | Loaded | Prompt tokens | Recall | Tokens/s | On GPU | Seconds |")
print("|---|---|---|---|---|---|---|---|")
print("\n".join(rows))
